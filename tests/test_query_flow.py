from fastapi.testclient import TestClient

import app.main as main
from app.schemas import QueryDecision, SchemaResponse


class FakeDatabase:
    def __init__(self):
        self.executed_sql = None

    def inspect_schema(self):
        return SchemaResponse(tables=[])

    def execute_read_only(self, sql, tables):
        self.executed_sql = sql
        return ["name"], [{"name": "Ada"}]


class FakeGemini:
    def __init__(self, decision):
        self.decision = decision

    def decide(self, **kwargs):
        return self.decision


def test_ambiguous_request_returns_clarification_without_execution(monkeypatch):
    database = FakeDatabase()
    monkeypatch.setattr(main, "get_database", lambda: database)
    monkeypatch.setattr(
        main,
        "get_gemini",
        lambda: FakeGemini(
            QueryDecision(
                status="clarification",
                clarification_question="Which date range should I use?",
            )
        ),
    )

    response = TestClient(main.app).post(
        "/api/query",
        json={"question": "Show me the best customers"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "clarification"
    assert response.json()["clarification_question"] == "Which date range should I use?"
    assert database.executed_sql is None


def test_ready_request_returns_generated_sql_and_rows(monkeypatch):
    database = FakeDatabase()
    sql = "SELECT public.customers.name FROM public.customers"
    monkeypatch.setattr(main, "get_database", lambda: database)
    monkeypatch.setattr(
        main,
        "get_gemini",
        lambda: FakeGemini(
            QueryDecision(status="ready", sql=sql, explanation="Customer names.")
        ),
    )

    response = TestClient(main.app).post(
        "/api/query",
        json={"question": "Show all customer names"},
    )

    assert response.status_code == 200
    assert response.json()["sql"] == sql
    assert response.json()["rows"] == [{"name": "Ada"}]
    assert database.executed_sql == sql
