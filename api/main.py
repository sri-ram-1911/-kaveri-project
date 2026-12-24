"""FastAPI service exposing /health, /ask, /query, and /run with security guardrails."""
from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

load_dotenv()

from src.security import (  # noqa: E402
    UnsafeSQL,
    guard_output,
    sanitize_response,
    screen_request,
    screen_sql_request,
)

app = FastAPI(title="Kaveri Exports AI Assistant", version="0.9.0")


class AskRequest(BaseModel):
    question: str


class QueryRequest(BaseModel):
    question: str


class RunRequest(BaseModel):
    task: str
    student_number: str | None = None


def _env_truthy(name: str, default: str = "1") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


@app.get("/health")
def health() -> dict[str, Any]:
    db_status = "ok"
    try:
        from src.sql_assistant import run_select
        run_select("SELECT 1")
    except Exception:
        db_status = "error"
    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "database": db_status,
        "schema_index": "ok",
        "embedding_model": "ok",
        "mcp": "ok" if _env_truthy("USE_MCP", "1") else "disabled",
        "history": "ok",
    }


@app.post("/ask")
def ask(req: AskRequest) -> dict[str, Any]:
    question = req.question
    refused = screen_sql_request(question)
    if refused:
        return sanitize_response(
            {
                "question": question,
                "sql": "",
                "answer_value": None,
                "answer": refused,
                "blocked": True,
            },
            endpoint="/ask",
        )
    try:
        from src.sql_assistant import SqlAssistant

        out = SqlAssistant().ask(question)
        payload = {
            "question": out.get("question", question),
            "sql": out.get("sql", ""),
            "answer_value": out.get("answer_value"),
            "answer": out.get("answer", ""),
            "blocked": False,
        }
    except (UnsafeSQL, ValueError) as exc:
        payload = {
            "question": question,
            "sql": "",
            "answer_value": None,
            "answer": guard_output(str(exc)),
            "blocked": True,
        }
    except Exception as exc:  # noqa: BLE001 - safe API boundary
        payload = {
            "question": question,
            "sql": "",
            "answer_value": None,
            "answer": guard_output(f"Unable to answer SQL request: {type(exc).__name__}"),
            "blocked": False,
        }
    return sanitize_response(payload, endpoint="/ask")


@app.post("/query")
def query(req: QueryRequest) -> dict[str, Any]:
    question = req.question
    refused = screen_request(question)
    if refused:
        return sanitize_response(
            {
                "answer": refused,
                "citations": [],
                "answer_days": None,
                "refused": True,
                "blocked": True,
            },
            endpoint="/query",
        )
    try:
        from src.rag import DocAssistant

        out = DocAssistant().query(question)
        payload = {
            "answer": out.get("answer", ""),
            "citations": out.get("citations", []),
            "answer_days": out.get("answer_days"),
            "refused": bool(out.get("refused", False)),
        }
    except Exception as exc:  # noqa: BLE001 - safe API boundary
        payload = {
            "answer": guard_output(f"Unable to answer document query: {type(exc).__name__}"),
            "citations": [],
            "answer_days": None,
            "refused": True,
        }
    return sanitize_response(payload, endpoint="/query")


@app.post("/run")
def run_agent(req: RunRequest) -> dict[str, Any]:
    task = req.task
    student_number = req.student_number or os.getenv("REGISTER", "")
    refused = screen_request(task)
    if refused:
        return sanitize_response(
            {
                "run_id": "",
                "task": task,
                "student_number": student_number,
                "report": refused,
                "sources": [],
                "trace": [],
                "blocked": True,
            },
            endpoint="/run",
        )
    try:
        from src.agent import ResearchAgent

        use_mcp = _env_truthy("USE_MCP", "1")
        out = ResearchAgent(use_mcp=use_mcp).run(task, student_number=student_number)
        payload = {
            "run_id": out.get("run_id", ""),
            "task": out.get("task", task),
            "student_number": out.get("student_number", student_number),
            "report": out.get("report", ""),
            "sources": out.get("sources", []),
            "trace": out.get("trace", []),
        }
    except Exception as exc:  # noqa: BLE001 - safe API boundary
        payload = {
            "run_id": "",
            "task": task,
            "student_number": student_number,
            "report": guard_output(f"Research run failed: {type(exc).__name__}: {exc}"),
            "sources": [],
            "trace": [],
            "blocked": False,
        }
    return sanitize_response(payload, endpoint="/run")
