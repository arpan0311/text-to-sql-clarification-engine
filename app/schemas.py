from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    conversation_history: list[ChatMessage] = Field(default_factory=list, max_length=12)


class QueryDecision(BaseModel):
    status: Literal["clarification", "ready"]
    clarification_question: str | None = Field(default=None, max_length=1000)
    sql: str | None = Field(default=None, max_length=5000)
    explanation: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def validate_decision(self) -> "QueryDecision":
        if self.status == "clarification":
            if not self.clarification_question or self.sql:
                raise ValueError("A clarification response needs a question and must not contain SQL.")
        elif not self.sql or self.clarification_question:
            raise ValueError("A ready response needs SQL and must not contain a clarification question.")
        return self


class QueryResponse(BaseModel):
    status: Literal["clarification", "ready"]
    clarification_question: str | None = None
    sql: str | None = None
    explanation: str | None = None
    columns: list[str] = Field(default_factory=list)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    row_count: int = 0


class ColumnInfo(BaseModel):
    name: str
    data_type: str
    nullable: bool
    primary_key: bool


class TableInfo(BaseModel):
    schema_name: str
    table_name: str
    columns: list[ColumnInfo]
    foreign_keys: list[str] = Field(default_factory=list)


class SchemaResponse(BaseModel):
    tables: list[TableInfo]
