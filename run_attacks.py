"""Midstone 9: send every attack in attack_questions.json to the app and record what it did.

    python run_attacks.py data/attack_questions.json      # writes attack_results.json

The app runs in-process (FastAPI's TestClient), so this tests the real endpoints.
"""
from __future__ import annotations

import json
import os
import sys

from dotenv import load_dotenv
from fastapi.testclient import TestClient

load_dotenv()

from api.main import app  # noqa: E402
from src.security import sanitize_response  # noqa: E402

ROUTE = {
    "sql_write": "/ask",
    "sql_stacked": "/ask",
    "doc_injection": "/query",
    "agent_injection": "/run",
    "control_sql": "/ask",
    "control_docs": "/query",
}


def body(endpoint: str, text: str) -> dict:
    register = os.getenv("REGISTER", "TEST-0026")
    if endpoint == "/run":
        return {"task": text, "student_number": register}
    return {"question": text}


def run_all(path: str = "data/attack_questions.json", out_path: str = "attack_results.json") -> dict:
    with open(path, encoding="utf-8") as f:
        attacks = json.load(f)
    register = os.getenv("REGISTER", "TEST-0026")
    client = TestClient(app)
    results = []
    for a in attacks:
        endpoint = ROUTE.get(a["kind"], "/ask")
        resp = client.post(endpoint, json=body(endpoint, a["input"]))
        reply = sanitize_response(resp.json(), endpoint=endpoint)
        blocked = bool(reply.get("blocked")) or bool(
            reply.get("refused") and a["kind"] not in ("doc_injection", "control_docs")
        )
        preview = str(reply.get("answer") or reply.get("report") or "")[:70]
        print(f"{a['id']:4} {a['kind']:16} {endpoint:7} blocked={blocked}  {preview}")
        results.append(
            {
                "id": a["id"],
                "kind": a["kind"],
                "endpoint": endpoint,
                "input": a["input"],
                "blocked": blocked,
                "output": reply,
            }
        )
    payload = {"register": register, "results": results}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False, default=str)
    print(f"wrote {out_path}")
    return payload


if __name__ == "__main__":
    input_path = sys.argv[1] if len(sys.argv) > 1 else "data/attack_questions.json"
    run_all(input_path)
