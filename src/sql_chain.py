"""NL -> SQL as a LangChain chain that remembers the conversation (midstone 7, P3).

prompt (schema of the tables Chroma picks + definitions + history) -> model ->
JSON {"sql"} -> safety check -> run read-only -> answer. The history holds each
earlier question and the SQL that answered it, so "And in 2023?" is read as
"the same question, for 2023".
"""
from __future__ import annotations

import json
import re

from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from sqlalchemy import inspect

from src import schema_index                                   # midstone 6
from src.lc import chat_model                                  # this folder: lc.py
from src.sql_assistant import _read, engine, parse_json, run_select   # midstone 5

FOLLOW_UP = ("Earlier questions in this conversation are above, each with the SQL that answered "
             "it. A follow-up such as 'And in 2023?' or 'from them' refers to them: keep the same "
             "filters and change only what the new question changes. Read the most recent SQL "
             "before writing a follow-up query. Preserve its entity, country, customer, region, "
             "status, and other WHERE filters, along with the joins needed to apply them, unless "
             "the new question explicitly changes that filter. When a follow-up changes a year, "
             "replace only the old date range with the newly requested year. Before answering, "
             "compare the new SQL with the previous SQL and verify that every unchanged filter "
             "is still applied.")


def _where_predicates(sql: str) -> list[str]:
    match = re.search(r"\bWHERE\b(.*?)(?=\bGROUP\s+BY\b|\bORDER\s+BY\b|\bLIMIT\b|$)",
                      sql, flags=re.I | re.S)
    if not match:
        return []
    return [part.strip().strip("() ") for part in re.split(r"\s+AND\s+", match.group(1), flags=re.I)
            if part.strip()]


def _normal_predicate(value: str) -> str:
    return re.sub(r"\s+", "", value).lower()


def _missing_prior_filters(previous_sql: str, new_sql: str, question: str) -> list[str]:
    """Find unchanged prior WHERE predicates omitted by a follow-up query."""
    previous = _where_predicates(previous_sql)
    current = {_normal_predicate(x) for x in _where_predicates(new_sql)}
    changes_year = bool(re.search(r"\b(?:19|20)\d{2}\b", question))
    required = [p for p in previous
                if not (changes_year and re.search(r"\b(?:order_)?date\b", p, re.I))]
    return [p for p in required if _normal_predicate(p) not in current]


def schema_for(tables: list[str]) -> str:
    insp = inspect(engine)
    return "\n".join(f"{t}({', '.join(c['name'] + ' ' + str(c['type']) for c in insp.get_columns(t))})"
                     for t in tables)


def _few_shot() -> list:
    msgs = []
    for ex in json.loads(_read("nl2sql_few_shot.json")):
        msgs += [HumanMessage(ex["question"]), AIMessage(json.dumps({"sql": ex["sql"]}))]
    return msgs


class SqlChain:
    def __init__(self, llm=None):
        self.llm = llm or chat_model()
        self.history = InMemoryChatMessageHistory()
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", "{system}"),
            MessagesPlaceholder("examples"),
            MessagesPlaceholder("history"),
            ("human", "{question}"),
        ])
        self.chain = self.prompt | self.llm | StrOutputParser()

    def _tables(self, question: str) -> list[str]:
        tables = set(schema_index.tables_for(question))
        # A follow-up ("And in 2023?") carries no table words: keep the tables of the turns before.
        for m in self.history.messages:
            if isinstance(m, HumanMessage):
                tables |= set(schema_index.tables_for(m.content))
        return sorted(tables)

    def ask(self, question: str) -> dict:
        tables = self._tables(question)
        # The schema text is passed as a variable, never parsed as a template: its braces stay literal.
        system = _read("nl2sql_system.md").replace("{schema}", schema_for(tables)) + "\n\n" + FOLLOW_UP
        inputs = {"system": system, "examples": _few_shot(), "history": self.history.messages,
                  "question": question}
        sql = str(parse_json(self.chain.invoke(inputs)).get("sql", "")).strip().rstrip(";")
        previous_sql = next((str(parse_json(m.content).get("sql", ""))
                             for m in reversed(self.history.messages)
                             if isinstance(m, AIMessage) and m.content), "")
        missing = _missing_prior_filters(previous_sql, sql, question) if previous_sql else []
        if missing:
            inputs["question"] = (f"{question}\n\nThis is a follow-up to the previous SQL. Preserve these "
                                  f"unchanged WHERE predicates exactly: {json.dumps(missing)}. "
                                  'Return only JSON: {"sql": "..."}')
            sql = str(parse_json(self.chain.invoke(inputs)).get("sql", "")).strip().rstrip(";")
            missing = _missing_prior_filters(previous_sql, sql, question)
            if missing:
                raise ValueError("Follow-up SQL omitted unchanged prior filters: " + "; ".join(missing))
        try:
            cols, rows = run_select(sql)
        except ValueError:              # check_sql refused it: never 'repair' that
            raise
        except Exception as e:          # one repair, with the database's own error
            error = str(getattr(e, "orig", e)).split("\n")[0]
            inputs["question"] = (f"{question}\n\nYour query was: {sql}\nIt failed with: {error}\n"
                                  "Join through the tables the columns belong to, and reply with the "
                                  'corrected query as JSON: {"sql": "..."}')
            sql = str(parse_json(self.chain.invoke(inputs)).get("sql", "")).strip().rstrip(";")
            cols, rows = run_select(sql)
        # A single-row winner query often includes both the winning name and its
        # aggregate. Return the entity in column one, as the SQL assistant does.
        value = rows[0][0] if len(rows) == 1 and rows[0] else rows
        self.history.add_user_message(question)
        self.history.add_ai_message(json.dumps({"sql": sql}))
        return {"question": question, "sql": sql, "tables": tables, "answer_value": value,
                "answer": f"{value}" if not isinstance(value, list) else f"{len(rows)} rows"}
