"""NL -> SQL as a LangChain chain that remembers the conversation (midstone 7, P3).

prompt (schema of the tables Chroma picks + definitions + history) -> model ->
JSON {"sql"} -> safety check -> run read-only -> answer. The history holds each
earlier question and the SQL that answered it, so "And in 2023?" is read as
"the same question, for 2023".
"""
from __future__ import annotations

import json
import inspect as pyinspect
import re
from datetime import date, timedelta

from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.callbacks import BaseCallbackHandler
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


def _format_answer_value(value) -> str:
    """Serialize structured SQL values as JSON text, preserving scalar answers."""
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return str(value) if value is not None else "No matching rows."


class _UsageHandler(BaseCallbackHandler):
    """Collect provider usage metadata from SQL chain model responses."""

    def __init__(self):
        self.tokens_in = 0
        self.tokens_out = 0
        self.responses = 0
        self.responses_with_usage = 0

    def on_llm_end(self, response, **kwargs):
        self.responses += 1
        candidates = []
        for group in getattr(response, "generations", []) or []:
            for generation in group or []:
                message = getattr(generation, "message", None)
                if message is not None:
                    candidates.append(getattr(message, "usage_metadata", None))
                    metadata = getattr(message, "response_metadata", {}) or {}
                    candidates.append(metadata.get("token_usage") or metadata.get("usage"))
        llm_output = getattr(response, "llm_output", None) or {}
        candidates.append(llm_output.get("token_usage") or llm_output.get("usage"))
        for usage in candidates:
            if not usage:
                continue
            if isinstance(usage, dict):
                tokens_in = usage.get("input_tokens", usage.get("prompt_tokens"))
                tokens_out = usage.get("output_tokens", usage.get("completion_tokens"))
            else:
                tokens_in = getattr(usage, "input_tokens", getattr(usage, "prompt_tokens", None))
                tokens_out = getattr(usage, "output_tokens", getattr(usage, "completion_tokens", None))
            if tokens_in is None or tokens_out is None:
                continue
            try:
                tokens_in, tokens_out = int(tokens_in), int(tokens_out)
            except (TypeError, ValueError):
                continue
            if tokens_in < 0 or tokens_out < 0:
                continue
            self.tokens_in += tokens_in
            self.tokens_out += tokens_out
            self.responses_with_usage += 1
            return

    def summary(self):
        return {"tokens_in": self.tokens_in, "tokens_out": self.tokens_out,
                "usage_responses": self.responses_with_usage,
                "usage_unavailable_responses": self.responses - self.responses_with_usage,
                "usage_complete": self.responses == self.responses_with_usage}


def _where_predicates(sql: str) -> list[str]:
    match = re.search(r"\bWHERE\b(.*?)(?=\bGROUP\s+BY\b|\bORDER\s+BY\b|\bLIMIT\b|$)",
                      sql, flags=re.I | re.S)
    if not match:
        return []
    clause = match.group(1)
    predicates = []
    start = depth = 0
    quote = None
    between_needs_and = False
    i = 0
    while i < len(clause):
        char = clause[i]
        if quote:
            if char == quote:
                if i + 1 < len(clause) and clause[i + 1] == quote:
                    i += 2
                    continue
                quote = None
        elif char in "'\"`":
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and (char.isalpha() or char == "_"):
            end = i + 1
            while end < len(clause) and (clause[end].isalnum() or clause[end] == "_"):
                end += 1
            keyword = clause[i:end].casefold()
            if keyword == "between":
                between_needs_and = True
            elif keyword == "and":
                if between_needs_and:
                    between_needs_and = False
                else:
                    part = clause[start:i].strip()
                    if part:
                        predicates.append(part)
                    start = end
            i = end
            continue
        i += 1
    part = clause[start:].strip()
    if part:
        predicates.append(part)
    return predicates


def _normal_predicate(value: str) -> str:
    return re.sub(r"\s+", "", value).lower()


def _date_range(predicates: list[str]) -> tuple[str, str] | None:
    """Normalize date-only BETWEEN and half-open order_date ranges."""
    lower = upper = None
    for predicate in predicates:
        between = re.search(
            r"\border_date\b\s+BETWEEN\s+['\"](\d{4}-\d{2}-\d{2})['\"]\s+AND\s+['\"](\d{4}-\d{2}-\d{2})['\"]",
            predicate, re.I)
        if between:
            start, inclusive_end = (date.fromisoformat(value) for value in between.groups())
            candidate = (start.isoformat(), (inclusive_end + timedelta(days=1)).isoformat())
            if lower is not None or upper is not None:
                return None
            lower, upper = candidate
            continue
        bound = re.search(
            r"\border_date\b\s*(>=|>|<=|<)\s*['\"](\d{4}-\d{2}-\d{2})['\"]",
            predicate, re.I)
        if not bound:
            continue
        operator, raw_value = bound.groups()
        value = date.fromisoformat(raw_value)
        if operator in (">=", ">"):
            if lower is not None:
                return None
            lower = (value + (timedelta(days=1) if operator == ">" else timedelta())).isoformat()
        else:
            if upper is not None:
                return None
            upper = (value + (timedelta(days=1) if operator == "<=" else timedelta())).isoformat()
    return (lower, upper) if lower is not None and upper is not None else None


def _missing_prior_filters(previous_sql: str, new_sql: str, question: str) -> list[str]:
    """Find unchanged prior WHERE predicates omitted by a follow-up query."""
    previous = _where_predicates(previous_sql)
    current = _where_predicates(new_sql)

    def normalize(item: str) -> str:
        item = re.sub(r"\b[a-z_]\w*\.", "", item, flags=re.I)
        return re.sub(r"\s+", "", item).casefold()

    def equivalent(left: str, right: str) -> bool:
        if normalize(left) == normalize(right):
            return True
        # A customer-country subquery and a joined country predicate are
        # equivalent when both carry the same country literal.
        country_value = re.compile(r"\bcountry\s*=\s*(['\"])(.*?)\1", re.I)
        left_country, right_country = country_value.search(left), country_value.search(right)
        return bool(left_country and right_country
                    and left_country.group(2).casefold() == right_country.group(2).casefold())

    changes_year = bool(re.search(r"\b(?:19|20)\d{2}\b", question))
    previous_range = _date_range(previous)
    current_range = _date_range(current)
    same_date_range = previous_range is not None and previous_range == current_range
    required = [p for p in previous
                if not ((changes_year or same_date_range)
                        and re.search(r"\b(?:order_)?date\b", p, re.I))]
    return [p for p in required if not any(equivalent(p, candidate) for candidate in current)]


def _repair_prior_country_filter(previous_sql: str, new_sql: str, question: str) -> tuple[str, dict | None]:
    """Carry a lost customer-country filter into an orders query with a real join."""
    missing = _missing_prior_filters(previous_sql, new_sql, question)
    country = next((predicate for predicate in missing
                    if re.search(r"\bcountry\b", predicate, re.I)), None)
    if not country:
        return new_sql, None

    reserved = {"as", "join", "where", "group", "order", "limit", "on", "left", "right", "inner"}

    def alias_for(sql: str, table: str) -> str | None:
        pattern = rf"\b(?:FROM|JOIN)\s+{re.escape(table)}\b(?:\s+AS)?(?:\s+([A-Za-z_]\w*))?"
        for match in re.finditer(pattern, sql, re.I):
            alias = match.group(1)
            if alias and alias.casefold() not in reserved:
                return alias
            return table
        return None

    sql = new_sql
    order_alias = alias_for(sql, "orders")
    if not order_alias and re.search(r"\border_items\b", sql, re.I):
        items_alias = alias_for(sql, "order_items") or "order_items"
        join = f" JOIN orders AS o ON o.order_id = {items_alias}.order_id"
        sql = _insert_join_before_where(sql, join)
        order_alias = "o"
    if not order_alias:
        return new_sql, None

    customer_alias = alias_for(sql, "customers")
    if not customer_alias:
        customer_alias = "c"
        if re.search(rf"\b{customer_alias}\b", sql, re.I):
            customer_alias = "customer_filter"
        join = f" JOIN customers AS {customer_alias} ON {customer_alias}.customer_id = {order_alias}.customer_id"
        sql = _insert_join_before_where(sql, join)

    comparison = re.search(r"\bcountry\b\s*(=|<>|!=|LIKE)\s*(.+)$", country, re.I)
    if not comparison:
        return new_sql, None
    predicate = f"{customer_alias}.country {comparison.group(1)} {comparison.group(2).strip()}"
    sql = _append_where_predicate(sql, predicate)
    if any(re.search(r"\bcountry\b", predicate, re.I)
           for predicate in _missing_prior_filters(previous_sql, sql, question)):
        return new_sql, None
    return sql, {"rule": "preserve_prior_customer_country_filter", "predicate": predicate}


def _insert_join_before_where(sql: str, join: str) -> str:
    boundary = re.search(r"\bWHERE\b|\bGROUP\s+BY\b|\bORDER\s+BY\b|\bLIMIT\b", sql, re.I)
    if not boundary:
        return sql.rstrip() + join
    return sql[:boundary.start()].rstrip() + join + " " + sql[boundary.start():].lstrip()


def _append_where_predicate(sql: str, predicate: str) -> str:
    where = re.search(r"\bWHERE\b", sql, re.I)
    if where:
        boundary = re.search(r"\bGROUP\s+BY\b|\bORDER\s+BY\b|\bLIMIT\b", sql[where.end():], re.I)
        offset = where.end() + boundary.start() if boundary else len(sql)
        return sql[:offset].rstrip() + " AND " + predicate + " " + sql[offset:].lstrip()
    boundary = re.search(r"\bGROUP\s+BY\b|\bORDER\s+BY\b|\bLIMIT\b", sql, re.I)
    offset = boundary.start() if boundary else len(sql)
    return sql[:offset].rstrip() + " WHERE " + predicate + " " + sql[offset:].lstrip()


def _answer_value(question: str, columns: list[str], rows: list[list]) :
    """Extract the requested scalar from actual query rows using returned column names."""
    if not rows:
        return None
    if len(rows) == 1 and len(rows[0]) == 1:
        return rows[0][0]
    if len(rows) == 1:
        q = question.casefold()
        entity_columns = (
            ("product", ("product_name",)),
            ("category", ("category",)),
            ("customer", ("company_name", "customer_name")),
            ("region", ("region_name",)),
            ("sales head", ("sales_head",)),
            ("country", ("country",)),
        )
        for phrase, preferred in entity_columns:
            if phrase in q:
                for name in preferred:
                    for index, column in enumerate(columns):
                        normalized = str(column).casefold().split(".")[-1]
                        if normalized == name and index < len(rows[0]):
                            return rows[0][index]
        return rows[0][0]
    return rows


_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}


def _validate_date_scope(question: str, sql: str, is_followup: bool) -> None:
    """Reject hallucinated year/date filters or full-year ranges when a month was asked."""
    if is_followup:
        return
    q = question.casefold()
    has_explicit_time = bool(
        re.search(r"\b(?:19|20)\d{2}\b", q)
        or re.search(r"\b(" + "|".join(_MONTHS) + r")\b", q)
        or re.search(r"\b(quarter|month|year|last|recent|before|after|since|between|date)\b", q)
    )
    if not has_explicit_time and re.search(r"\border_date\b", sql, re.I):
        raise ValueError("The question did not specify a year or date range; remove the order_date filter")
    month_match = re.search(r"\b(" + "|".join(_MONTHS) + r")\s+((?:19|20)\d{2})\b", q)
    if month_match:
        month_num = _MONTHS[month_match.group(1)]
        year_num = int(month_match.group(2))
        start = date(year_num, month_num, 1)
        end = date(year_num + 1, 1, 1) if month_num == 12 else date(year_num, month_num + 1, 1)
        date_range = _date_range(_where_predicates(sql))
        if date_range is not None and date_range != (start.isoformat(), end.isoformat()):
            raise ValueError(
                f"The question asked for {month_match.group(1).title()} {year_num} only; "
                f"use order_date >= '{start.isoformat()}' AND order_date < '{end.isoformat()}'"
            )


def _repair_unrequested_date_filter(question: str, sql: str, is_followup: bool) -> tuple[str, dict | None]:
    """Remove hallucinated order_date predicates when no year or date range was asked."""
    if is_followup:
        return sql, None
    q = question.casefold()
    has_explicit_time = bool(
        re.search(r"\b(?:19|20)\d{2}\b", q)
        or re.search(r"\b(" + "|".join(_MONTHS) + r")\b", q)
        or re.search(r"\b(quarter|month|year|last|recent|before|after|since|between|date)\b", q)
    )
    if has_explicit_time:
        return sql, None
    match = re.search(
        r"\bWHERE\b(.*?)(?=\bGROUP\s+BY\b|\bORDER\s+BY\b|\bLIMIT\b|$)",
        sql, flags=re.I | re.S,
    )
    if not match or re.search(r"\bSELECT\b", match.group(1), re.I):
        return sql, None
    predicates = _where_predicates(sql)
    kept = [p for p in predicates if not re.search(r"\border_date\b", p, re.I)]
    if len(kept) == len(predicates):
        return sql, None
    prefix = sql[:match.start()].rstrip()
    suffix = sql[match.end():].lstrip()
    if kept:
        where_text = " WHERE " + " AND ".join(kept)
        repaired = f"{prefix}{where_text}" + (f" {suffix}" if suffix else "")
    else:
        repaired = f"{prefix}" + (f" {suffix}" if suffix else "")
    return repaired, {"rule": "remove_unrequested_date_filter", "removed": len(predicates) - len(kept)}


def _validate_product_revenue(question: str, sql: str) -> None:
    """Reject product-revenue SQL that violates the business definition."""
    asks_product_revenue = (re.search(r"\bproduct\b", question, re.I)
                            and re.search(r"\b(earn|earned|earning|revenue|sales)\b", question, re.I))
    if not asks_product_revenue:
        return
    if not re.search(r"\bSUM\s*\([^)]*\bline_total\b", sql, re.I):
        raise ValueError("Product revenue must be calculated from SUM(order_items.line_total)")
    if not re.search(r"\bstatus\b", sql, re.I) or not re.search(r"cancelled", sql, re.I):
        raise ValueError("Product revenue must exclude cancelled orders")


def _repair_product_revenue_aggregate(question: str, sql: str) -> tuple[str, dict | None]:
    """Apply the brief's unambiguous product-revenue rule to a model SQL candidate."""
    asks_product_revenue = (re.search(r"\bproduct\b", question, re.I)
                            and re.search(r"\b(earn|earned|earning|revenue|sales)\b", question, re.I))
    if not asks_product_revenue or not re.search(r"\border_items\b", sql, re.I):
        return sql, None
    reserved = {"join", "where", "group", "order", "limit", "on", "left", "right", "inner"}
    aliases = []
    for match in re.finditer(r"\border_items\b(?:\s+AS)?\s+([A-Za-z_]\w*)", sql, re.I):
        alias = match.group(1)
        if alias.casefold() not in reserved and alias.casefold() != "as":
            aliases.append(alias)
    if aliases:
        alias_group = "(" + "|".join(re.escape(alias) for alias in aliases) + ")"
        prefix_expr = rf"(?:{alias_group}\s*\.\s*)?"
        price_expr = rf"(?:\s*\*\s*(?:(?:{alias_group})\s*\.\s*)?unit_price)?"
    else:
        prefix_expr = r"()?"
        price_expr = r"(?:\s*\*\s*unit_price)?"
    quantity_expr = rf"{prefix_expr}quantity{price_expr}"
    pattern = re.compile(rf"\bSUM\s*\(\s*{quantity_expr}\s*\)", re.I)

    def _replace(match: re.Match) -> str:
        alias = match.group(1)
        replacement = f"{alias}.line_total" if alias else "line_total"
        return f"SUM({replacement})"

    repaired, count = pattern.subn(_replace, sql)
    if not count:
        return sql, None
    return repaired, {"rule": "product_revenue_uses_line_total", "replacements": count}


def _repair_order_row_count(question: str, sql: str) -> tuple[str, dict | None]:
    """Count order rows when the question explicitly distinguishes them from customers."""
    asks_order_rows = bool(
        re.search(r"\bhow many\s+orders?\b", question, re.I)
        or re.search(r"\bcount\s+(?:the\s+)?order\s+rows?\b", question, re.I)
    )
    if not asks_order_rows or not re.search(r"\bFROM\s+orders\b", sql, re.I):
        return sql, None
    pattern = re.compile(r"\bCOUNT\s*\(\s*DISTINCT\s+(?:[A-Za-z_]\w*\s*\.\s*)?customer_id\s*\)", re.I)
    repaired, count = pattern.subn("COUNT(*)", sql)
    if not count:
        return sql, None
    return repaired, {"rule": "count_order_rows_not_unique_customers", "replacements": count}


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
        self.last_usage = {"tokens_in": 0, "tokens_out": 0, "usage_responses": 0,
                           "usage_unavailable_responses": 0, "usage_complete": True}
        self.last_repairs = []
        self._usage_handler = _UsageHandler()

    def _invoke(self, inputs: dict) -> str:
        """Invoke the runnable with a token callback when its signature supports config."""
        try:
            parameters = pyinspect.signature(self.chain.invoke).parameters.values()
            supports_config = any(p.name == "config" or p.kind == pyinspect.Parameter.VAR_KEYWORD
                                  for p in parameters)
        except (TypeError, ValueError):
            supports_config = True
        try:
            if supports_config:
                return self.chain.invoke(inputs, config={"callbacks": [self._usage_handler]})
            return self.chain.invoke(inputs)
        finally:
            self.last_usage = self._usage_handler.summary()

    def _tables(self, question: str) -> list[str]:
        tables = set(schema_index.tables_for(question))
        # A follow-up ("And in 2023?") carries no table words: keep the tables of the turns before.
        for m in self.history.messages:
            if isinstance(m, HumanMessage):
                tables |= set(schema_index.tables_for(m.content))
        return sorted(tables)

    def ask(self, question: str) -> dict:
        self._usage_handler = _UsageHandler()
        self.last_repairs = []
        tables = self._tables(question)
        # The schema text is passed as a variable, never parsed as a template: its braces stay literal.
        system = _read("nl2sql_system.md").replace("{schema}", schema_for(tables)) + "\n\n" + FOLLOW_UP
        inputs = {"system": system, "examples": _few_shot(), "history": self.history.messages,
                  "question": question}
        sql = str(parse_json(self._invoke(inputs)).get("sql", "")).strip().rstrip(";")
        previous_sql = next((str(parse_json(m.content).get("sql", ""))
                             for m in reversed(self.history.messages)
                             if isinstance(m, AIMessage) and m.content), "")
        for attempt in range(4):
            sql, repair = _repair_order_row_count(question, sql)
            if repair:
                self.last_repairs.append(repair)
            sql, repair = _repair_product_revenue_aggregate(question, sql)
            if repair:
                self.last_repairs.append(repair)
            sql, repair = _repair_unrequested_date_filter(question, sql, bool(previous_sql))
            if repair:
                self.last_repairs.append(repair)
            if previous_sql:
                sql, repair = _repair_prior_country_filter(previous_sql, sql, question)
                if repair:
                    self.last_repairs.append(repair)
            semantic_error = None
            try:
                _validate_date_scope(question, sql, bool(previous_sql))
                _validate_product_revenue(question, sql)
            except ValueError as exc:
                semantic_error = str(exc)
            missing = _missing_prior_filters(previous_sql, sql, question) if previous_sql else []
            if semantic_error is None and not missing:
                break
            if attempt == 3:
                if semantic_error:
                    raise ValueError(f"{semantic_error}; rejected SQL: {sql}")
                raise ValueError("Follow-up SQL omitted unchanged prior filters: " + "; ".join(missing))
            feedback = []
            if semantic_error:
                if "order_items.line_total" in semantic_error or "cancelled" in semantic_error:
                    feedback.append(semantic_error + ". The SQL must use SUM(order_items.line_total) and orders.status <> 'cancelled'.")
                else:
                    feedback.append(semantic_error + ".")
            if missing:
                feedback.append("Preserve these unchanged WHERE predicates exactly: " + json.dumps(missing))
            inputs["question"] = (f"{question}\n\nYour previous candidate SQL was: {sql}\n"
                                  "Correct it according to the conversation history. "
                                  "The previous candidate is invalid because: "
                                  + " ".join(feedback) + ' Return only JSON: {"sql": "..."}')
            sql = str(parse_json(self._invoke(inputs)).get("sql", "")).strip().rstrip(";")
        try:
            cols, rows = run_select(sql)
        except ValueError:              # check_sql refused it: never 'repair' that
            raise
        except Exception as e:          # one repair, with the database's own error
            error = str(getattr(e, "orig", e)).split("\n")[0]
            inputs["question"] = (f"{question}\n\nYour query was: {sql}\nIt failed with: {error}\n"
                                  "Join through the tables the columns belong to, and reply with the "
                                  'corrected query as JSON: {"sql": "..."}')
            sql = str(parse_json(self._invoke(inputs)).get("sql", "")).strip().rstrip(";")
            sql, repair = _repair_product_revenue_aggregate(question, sql)
            if repair:
                self.last_repairs.append(repair)
            _validate_product_revenue(question, sql)
            cols, rows = run_select(sql)
        # A single-row winner query often includes both the winning name and its
        # aggregate. Return the entity in column one, as the SQL assistant does.
        value = _answer_value(question, cols, rows)
        self.history.add_user_message(question)
        answer = _format_answer_value(value)
        self.history.add_ai_message(json.dumps({"sql": sql, "answer_value": value}, default=str))
        self.last_usage = self._usage_handler.summary()
        return {"question": question, "sql": sql, "tables": tables, "answer_value": value,
                "answer": answer, "columns": cols, "result_rows": rows,
                "database": engine.url.database if engine.dialect.name == "sqlite" else engine.dialect.name}
