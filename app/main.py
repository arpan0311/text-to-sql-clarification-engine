import logging
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from google.genai.errors import APIError
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.schemas import QueryRequest, QueryResponse, SchemaResponse
from app.services import DatabaseService, GeminiService, QuerySafetyError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Text to SQL with a Clarification Engine",
    description="Translate natural-language questions into read-only PostgreSQL queries.",
    version="0.1.0",
)
static_directory = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=static_directory), name="static")


@lru_cache
def get_database() -> DatabaseService:
    return DatabaseService(get_settings())


@lru_cache
def get_gemini() -> GeminiService:
    return GeminiService(get_settings())


def service_unavailable(error: RuntimeError) -> HTTPException:
    logger.error("%s", error)
    return HTTPException(status_code=503, detail=str(error))


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(static_directory / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/schema", response_model=SchemaResponse)
def get_schema() -> SchemaResponse:
    try:
        return get_database().inspect_schema()
    except RuntimeError as error:
        raise service_unavailable(error) from error
    except SQLAlchemyError as error:
        logger.exception("Database schema inspection failed")
        raise HTTPException(status_code=503, detail="Could not inspect the configured database schema.") from error


@app.post("/api/query", response_model=QueryResponse)
def query_database(request: QueryRequest) -> QueryResponse:
    try:
        database = get_database()
        schema = database.inspect_schema()
    except RuntimeError as error:
        raise service_unavailable(error) from error
    except SQLAlchemyError as error:
        logger.exception("Database schema inspection failed")
        raise HTTPException(status_code=503, detail="Could not inspect the configured database schema.") from error

    try:
        decision = get_gemini().decide(
            question=request.question,
            conversation_history=[
                message.model_dump() for message in request.conversation_history
            ],
            schema=schema,
        )
    except RuntimeError as error:
        raise service_unavailable(error) from error
    except APIError as error:
        raise HTTPException(status_code=502, detail="The Gemini request failed. Check the API key and model configuration.") from error
    except ValueError as error:
        logger.exception("Gemini response validation failed")
        raise HTTPException(status_code=502, detail="Gemini returned an invalid query decision.") from error

    if decision.status == "clarification":
        return QueryResponse(
            status="clarification",
            clarification_question=decision.clarification_question,
        )

    try:
        columns, rows = database.execute_read_only(decision.sql or "", schema.tables)
    except QuerySafetyError as error:
        logger.warning("Rejected generated SQL: %s", error)
        raise HTTPException(status_code=422, detail=str(error)) from error
    except SQLAlchemyError as error:
        logger.exception("Read-only query execution failed")
        raise HTTPException(status_code=422, detail="The generated query could not be executed against this database.") from error

    return QueryResponse(
        status="ready",
        sql=decision.sql,
        explanation=decision.explanation,
        columns=columns,
        rows=rows,
        row_count=len(rows),
    )
