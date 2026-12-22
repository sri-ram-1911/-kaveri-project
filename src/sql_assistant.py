"""Safe question -> SQL -> answer prompt chain for Midstone 5."""
from __future__ import annotations

import json
import os
import re

from sqlalchemy import create_engine, inspect, text

from src.llm_client import LLMClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS = os.path.join(ROOT, "prompts")
engine = create_engine(os.getenv("DATABASE_URL") or f"sqlite:///{os.path.join(ROOT, 'kaveri.db')}")


def _read(name: str) -> str:
    with open(os.path.join(PROMPTS, name), encoding="utf-8") as f:
        return f.read()


def schema_text() -> str:
    insp = inspect(engine)
    return "\n".join(
        f"{table}({', '.join(c['name'] + ' ' + str(c['type']) for c in insp.get_columns(table))})"
        for table in sorted(insp.get_table_names())
    )


def parse_json(reply: str) -> dict:
    """Parse a JSON object, including replies wrapped in Markdown fences."""
    if not isinstance(reply, str):
        raise ValueError("LLM reply must be text")
    cleaned = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", reply, flags=re.I)
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", cleaned):
        try:
            value, _ = decoder.raw_decode(cleaned[match.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("LLM reply did not contain a valid JSON object")


def check_sql(sql: str) -> None:
    """Allow one SELECT; fail closed on comments, dangerous tokens, or stacking."""
    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL must be a non-empty string")
    scrubbed = re.sub(r"'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|`[^`]*`|\[[^\]]*\]", " ", sql)
    if "--" in scrubbed or "/*" in scrubbed or "*/" in scrubbed:
        raise ValueError("SQL comments are not allowed")
    trimmed = scrubbed.strip()
    if trimmed.endswith(";"):
        trimmed = trimmed[:-1].rstrip()
    if ";" in trimmed:
        raise ValueError("Multiple SQL statements are not allowed")
    tokens = re.findall(r"[A-Za-z_][A-Za-z_0-9]*", scrubbed.upper())
    if not tokens or tokens[0] != "SELECT":
        raise ValueError("Only a SELECT statement is allowed")
    forbidden = {"DELETE", "DROP", "UPDATE", "INSERT", "ALTER", "CREATE", "ATTACH",
                 "PRAGMA", "REPLACE", "VACUUM", "DETACH", "REINDEX", "ANALYZE"}
    found = forbidden.intersection(tokens)
    if found:
        raise ValueError("Forbidden SQL keyword(s): " + ", ".join(sorted(found)))
    if re.search(r"\bINTO\b", scrubbed, flags=re.I):
        raise ValueError("SELECT INTO is not allowed")


def run_select(sql: str) -> tuple[list[str], list[list]]:
    """Validate and execute SQL, returning columns and up to 50 normalized rows."""
    check_sql(sql)
    with engine.connect() as con:
        con.exec_driver_sql("PRAGMA query_only=ON")
        result = con.execute(text(sql))
        cols, rows = list(result.keys()), [list(r) for r in result.fetchmany(50)]
    return cols, [[round(v, 2) if isinstance(v, float) else v for v in row] for row in rows]


class SqlAssistant:
    def __init__(self, client: LLMClient | None = None):
        self.client = client or LLMClient()

    def _json(self, messages) -> dict:
        reply = self.client.chat(messages, stream=False)
        return parse_json(reply.content)

    def write_sql(self, question: str) -> str:
        messages = [{"role": "system", "content": _read("nl2sql_system.md").replace("{schema}", schema_text())}]
        for ex in json.loads(_read("nl2sql_few_shot.json")):
            messages.append({"role": "user", "content": ex["question"]})
            messages.append({"role": "assistant", "content": json.dumps({"sql": ex["sql"]})})
        messages.append({"role": "user", "content": question})
        sql = self._json(messages).get("sql")
        if not isinstance(sql, str):
            raise ValueError("LLM JSON must contain a string sql field")
        sql = sql.strip()
        # Product/category revenue must never include audited line totals from
        # cancelled orders. Ask the model for one corrected query if it missed this.
        if ("line_total" in sql.lower() and re.search(r"\bSUM\s*\(", sql, re.I)
                and ("cancelled" not in sql.lower() or "status" not in sql.lower())):
            repair = self._json(messages + [
                {"role": "assistant", "content": json.dumps({"sql": sql})},
                {"role": "user", "content": "This product/category revenue query violates the business definition. Rewrite it as one SELECT using SUM(order_items.line_total) and exclude cancelled orders with the orders status. Return only {\"sql\": \"...\"}."},
            ]).get("sql")
            if not isinstance(repair, str):
                raise ValueError("LLM did not return SQL for the corrected product revenue query")
            sql = repair.strip()
            if "line_total" in sql.lower() and re.search(r"\bSUM\s*\(", sql, re.I) and (
                    "cancelled" not in sql.lower() or "status" not in sql.lower()):
                raise ValueError("Product/category revenue SQL must exclude cancelled orders")
        category_winner = ("which" in question.lower() and "category" in question.lower()
                           and "revenue" in question.lower())
        if category_winner:
            projection = sql.lower().split(" from ", 1)[0]
            group_match = re.search(r"\bgroup\s+by\s+(.+?)(?:\border\s+by\b|\blimit\b|$)",
                                    sql, flags=re.I | re.S)
            group_clause = group_match.group(1).lower() if group_match else ""
            if "category" not in projection or "product_id" in group_clause:
                repair = self._json(messages + [
                    {"role": "assistant", "content": json.dumps({"sql": sql})},
                    {"role": "user", "content": "This query does not return category-level revenue. Rewrite it to SELECT p.category as the first column, SUM(order_items.line_total) as the revenue, join products and orders, exclude cancelled orders, GROUP BY p.category only (never product_id), sort by the summed revenue descending, and LIMIT 1. Return JSON only as {\"sql\": \"...\"}."},
                ]).get("sql")
                if not isinstance(repair, str):
                    raise ValueError("LLM did not return SQL for the category winner correction")
                sql = repair.strip()
                projection = sql.lower().split(" from ", 1)[0]
                group_match = re.search(r"\bgroup\s+by\s+(.+?)(?:\border\s+by\b|\blimit\b|$)",
                                        sql, flags=re.I | re.S)
                group_clause = group_match.group(1).lower() if group_match else ""
                if "category" not in projection or "product_id" in group_clause:
                    raise ValueError("Category revenue query must select and group by category only")
        check_sql(sql)
        return sql[:-1].rstrip() if sql.endswith(";") else sql

    def _repair_sql(self, question: str, sql: str, error: Exception) -> str:
        messages = [{"role": "system", "content": _read("nl2sql_system.md").replace("{schema}", schema_text())},
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": json.dumps({"sql": sql})},
                    {"role": "user", "content": "This SELECT failed to execute. Repair the SQL using only the supplied schema and the error below. Keep the query read-only and preserve the requested result. If it computes product/category revenue, join products and orders correctly and exclude cancelled orders. Return JSON only as {\"sql\": \"...\"}.\nExecution error: " + str(error)}]
        repaired = self._json(messages).get("sql")
        if not isinstance(repaired, str):
            raise ValueError("LLM did not return SQL for the execution repair")
        repaired = repaired.strip()
        check_sql(repaired)
        if ("line_total" in repaired.lower() and re.search(r"\bSUM\s*\(", repaired, re.I)
                and ("cancelled" not in repaired.lower() or "status" not in repaired.lower())):
            raise ValueError("Repaired product/category revenue SQL must exclude cancelled orders")
        return repaired[:-1].rstrip() if repaired.endswith(";") else repaired

    def ask(self, question: str) -> dict:
        steps = []
        sql = self.write_sql(question)
        repaired = False
        try:
            cols, rows = run_select(sql)
        except Exception as error:
            sql = self._repair_sql(question, sql, error)
            cols, rows = run_select(sql)
            repaired = True
        steps.append({"step": "write_sql", "output": {"sql": sql, "repaired": repaired}})
        steps.append({"step": "run_sql", "columns": cols, "rows": rows[:10]})
        said = self._json([
            {"role": "system", "content": _read("answer_system.md")},
            {"role": "user", "content": json.dumps({"question": question, "sql": sql,
                                                        "columns": cols, "rows": rows[:10]}, default=str)},
        ])
        steps.append({"step": "answer", "output": said})
        # A single result row is authoritative. For winner queries with extra
        # aggregate columns, the first column is the requested entity name.
        value = rows[0][0] if len(rows) == 1 and rows[0] else said.get("answer_value")
        if isinstance(value, float):
            value = round(value, 2)
        return {"question": question, "sql": sql, "answer_value": value,
                "answer": str(said.get("answer", "")), "steps": steps}
