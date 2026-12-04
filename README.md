# Text to SQL with a Clarification Engine

An AI-assisted app that translates a user's question into PostgreSQL, asks a follow-up when the request is ambiguous, and shows the results. It uses Python, Gemini, Pydantic, and PostgreSQL.

## Project highlights

- Natural-language-to-SQL generation using the live database schema as context.
- A clarification step for ambiguous requests instead of silently guessing.
- SQLGlot parsing and schema checks before any generated SQL is executed.
- Read-only PostgreSQL transactions, a statement timeout, and a result-row cap.
- FastAPI backend with a lightweight browser UI and interactive API docs.

## How it works

1. FastAPI inspects the configured PostgreSQL schemas.
2. Gemini receives the schema and the conversation context.
3. If the request is ambiguous, the app returns one follow-up question.
4. Otherwise, SQLGlot validates the generated query against inspected tables.
5. PostgreSQL executes the query in a read-only transaction; the app returns the SQL and results.

## Example questions

Try these after configuring the demo database:

- `Show each customer and their city`
- `Show each customer's total spending`
- `Which customer has placed the most orders?`
- `Show the total value of orders by customer city`
- `Show the best customers` (to exercise the clarification flow)

## Demo database

The local setup script creates two sample tables:

- `customers` — customer name and city.
- `orders` — customer reference, order total, and order date.

The `orders.customer_id` foreign key references `customers.id`, so the demo supports joins and aggregation questions.

The UI is served by FastAPI; interactive API documentation is available at `/docs`.

## Setup on Windows

Use Python 3.11 or newer. From this directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The workspace is under OneDrive, so avoid putting real credentials in `.env` where they may sync. Instead, set up a local demo database and store its URL in your Windows user environment:

```powershell
. .\scripts\setup_local_database.ps1
```

The script prompts for your local PostgreSQL administrator password without putting it in the command line. It creates a `text_to_sql_demo` database, sample `customers` and `orders` tables, and a dedicated read-only role with a generated password. It stores `DATABASE_URL` in the Windows user environment, not the project folder. It stops without changes if the demo database or role already exists.

Set the Gemini API key using the masked input window:

```powershell
. .\scripts\set_gemini_api_key.ps1
```

This opens a masked text box so you can paste the full key. It saves `GEMINI_API_KEY` in your Windows user environment. Do not share either password or API key in chat. Restart VS Code after setting the variables if you open a new terminal there; the setup scripts also set them in the current PowerShell session.

Optional non-secret settings can still go in `.env`:

```dotenv
GEMINI_MODEL=gemini-3.5-flash-lite
ALLOWED_SCHEMAS=public
MAX_RESULT_ROWS=100
STATEMENT_TIMEOUT_MS=5000
```

Start the app:

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. Configure multiple schemas as a comma-separated `ALLOWED_SCHEMAS` value.

## API

- `GET /health` — process health check.
- `GET /api/schema` — inspect tables and columns in allowed schemas.
- `POST /api/query` — ask a question or answer a clarification.
- `GET /docs` — interactive OpenAPI documentation.

Example request:

```json
{
  "question": "Show the five customers with the most orders last month",
  "conversation_history": []
}
```

If clarification is needed, the response has `"status": "clarification"` and a `clarification_question`. Send the user's answer as the next `question`, including previous user and assistant messages in `conversation_history`. When ready, the response has `"status": "ready"`, the generated `sql`, an explanation, and the query results.

## Safety notes

- Only one `SELECT` query against an inspected, schema-qualified table is accepted. Other schemas, unknown tables, multiple statements, locks, `SELECT INTO`, and known side-effecting or sensitive PostgreSQL functions are rejected.
- Every query runs inside a PostgreSQL read-only transaction with a statement timeout and a maximum result size.
- These checks are defense in depth, not a replacement for a least-privilege database role. Use a dedicated read-only account, restrict `ALLOWED_SCHEMAS`, and avoid connecting this demo to sensitive production data.
- Schema names and identifiers are sent to Gemini to generate SQL. Do not use this with data or metadata you are not allowed to share with the configured model provider.
- The app does not train a model; this is an LLM-powered application, not a model-training pipeline.

Run the test suite:

```powershell
python -m pytest
```

The tests cover clarification/ready response validation and read-only SQL safety rules.

## Interview preparation

See [INTERVIEW_PREP.md](./INTERVIEW_PREP.md) for a project walkthrough, sample interview answers, and a study checklist for the technologies used.
