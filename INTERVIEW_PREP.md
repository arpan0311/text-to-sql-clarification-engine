# Interview Prep: Text-to-SQL with a Clarification Engine

Use this as a study guide, not a script to memorize word for word. Be ready to explain each part in your own words and to distinguish what the current demo does from what you would add before production.

## 60-second project introduction

> I built a Text-to-SQL demo using Python, FastAPI, PostgreSQL, and Gemini. The app inspects the configured database schema and gives that schema plus the conversation context to Gemini. If a request is ambiguous, it asks a follow-up question; otherwise, it returns a structured SQL decision. I treat the generated SQL as untrusted: Pydantic validates the response shape, SQLGlot parses the SQL and checks it against the allowed tables, and PostgreSQL executes it in a read-only transaction with a timeout and row limit. I added tests for the clarification flow, successful query flow, and SQL safety rules. It is a learning/demo project; before making it public, I would add authentication and rate limiting and use a hosted database with safe sample data.

Only claim work you understand and can explain. If asked, describe how you tested each part rather than implying the tests prove the system is production-safe.

## Explain the request flow

1. The browser sends the user's question to `POST /api/query`.
2. FastAPI validates the request with a Pydantic model.
3. The app inspects allowed PostgreSQL schemas and builds the schema context.
4. Gemini returns either a clarification question or a ready-to-run SQL decision.
5. Pydantic validates the decision; SQLGlot parses the SQL and checks that it is one `SELECT` referencing only inspected, schema-qualified tables.
6. SQLAlchemy executes the accepted query in a read-only transaction. A statement timeout and result-row limit bound the work.
7. FastAPI returns the clarification or the SQL, explanation, and rows to the browser.

## Likely interview questions

### Why ask for clarification instead of generating SQL immediately?

Natural-language requests can be ambiguous. Asking one focused follow-up avoids silently choosing a meaning that could produce misleading results. The conversation history lets the next request include the user's answer.

### Why use Pydantic and SQLGlot?

Pydantic validates incoming data and the structured shape of the model's decision. SQLGlot parses SQL into a syntax tree, so the app can check statement types and table references more reliably than with string matching. Neither one makes generated SQL inherently trustworthy; the app also restricts schemas and uses database-side read-only controls.

### What prevents the model from changing data?

The app rejects statements other than a single `SELECT`, rejects tables outside the inspected allowlist, and blocks several risky constructs and functions. It also executes accepted SQL in a read-only transaction with a timeout and row cap. The database login should still be least-privilege and read-only; application checks are defense in depth.

### How are the tests structured?

The API-flow tests replace the database and Gemini services with fakes, so they can check that clarification does not execute SQL and that a ready decision returns rows without making external calls. SQL-safety tests check both accepted queries and rejected cases such as writes, multiple statements, unknown schemas, and blocked functions.

### What are the limitations?

The current app is a local demo without user authentication, rate limiting, or production deployment configuration. Gemini can be temporarily unavailable or return invalid output. SQL validation reduces risk but is not a complete security boundary. Database metadata is sent to the configured model provider, so only use schemas you are authorized to share.

### What would you improve next?

For a public deployment, I would add authentication, request rate limits, safer production secret management, structured provider error handling/retries, and monitoring. I would also add integration tests against a disposable PostgreSQL database and test more adversarial SQL cases.

## Topics to master

Study these in roughly this order. Be able to define each idea and point to where it appears in the project.

1. **SQL and PostgreSQL**
   - `SELECT`, `WHERE`, `ORDER BY`, `JOIN`, `GROUP BY`, aggregates, primary keys, and foreign keys.
   - Schemas, roles, grants, transactions, and the difference between read-only and read-write access.
2. **Python basics**
   - Functions, classes, imports, type hints, exceptions, lists/dictionaries, and virtual environments.
   - Environment variables and why credentials should not be hard-coded or committed.
3. **HTTP and FastAPI**
   - Client/server, routes, JSON request/response bodies, HTTP status codes, and REST basics.
   - How FastAPI uses Pydantic models to validate requests and document endpoints.
4. **Pydantic**
   - Models, field constraints, optional fields, literals/enums, and validation errors.
   - Why the model response has distinct `clarification` and `ready` states.
5. **LLMs and Gemini**
   - Prompt context, structured output, temperature, hallucinations, and API errors.
   - Why model output must be validated; why temporary `503` provider errors differ from an invalid API key.
6. **SQLAlchemy**
   - Engine, connection, transaction, schema inspection, and executing parameterized values.
   - Why this project wraps the query in a read-only transaction and applies a timeout.
7. **SQL parsing and safety**
   - What an abstract syntax tree (AST) is and how SQLGlot parses a query.
   - Allowlisting versus blocklisting, and why regex/string checks alone are not sufficient.
8. **Testing with pytest**
   - Arrange/act/assert, fakes, monkeypatching, parameterized tests, and why API tests avoid live Gemini calls.
9. **Deployment and web security**
   - Environment variables, HTTPS, authentication, rate limiting, logs, health checks, and least privilege.
   - Why a local demo URL is not a public deployment.

## Practice before an interview

- Explain the request flow without reading the list above.
- Draw the flow from browser to FastAPI to Gemini/PostgreSQL and back.
- Run one clear request and one ambiguous request, then explain the different responses.
- Explain one allowed SQL test and two rejected SQL tests.
- Be honest about limitations and describe the first production improvements you would make.
