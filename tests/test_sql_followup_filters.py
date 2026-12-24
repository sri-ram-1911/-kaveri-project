import json

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage, HumanMessage

from src.sql_chain import (SqlChain, _answer_value, _date_range, _missing_prior_filters,
                           _repair_product_revenue_aggregate, _repair_unrequested_date_filter,
                           _where_predicates, _validate_date_scope,
                           _validate_product_revenue)


def test_follow_up_preserves_entity_filter_when_year_changes():
    previous = (
        "SELECT SUM(o.total_amount) FROM orders o JOIN customers c ON c.customer_id=o.customer_id "
        "WHERE c.country = 'Germany' AND o.order_date >= '2024-01-01' "
        "AND o.order_date < '2025-01-01'"
    )
    follow_up = (
        "SELECT SUM(o.total_amount) FROM orders o JOIN customers c ON c.customer_id=o.customer_id "
        "WHERE c.country = 'Germany' AND o.order_date >= '2023-01-01' "
        "AND o.order_date < '2024-01-01'"
    )

    assert _missing_prior_filters(previous, follow_up, "And in 2023?") == []


def test_follow_up_accepts_joined_country_filter_equivalent_to_customer_subquery():
    previous = ("SELECT SUM(total_amount) FROM orders WHERE customer_id IN "
                "(SELECT customer_id FROM customers WHERE country = 'Germany') "
                "AND order_date >= '2023-01-01' AND order_date < '2024-01-01'")
    follow_up = ("SELECT p.product_name FROM orders o JOIN customers c ON c.customer_id=o.customer_id "
                 "JOIN order_items oi ON oi.order_id=o.order_id JOIN products p ON p.product_id=oi.product_id "
                 "WHERE c.country = 'Germany' AND o.order_date >= '2023-01-01' "
                 "AND o.order_date < '2024-01-01' AND o.status <> 'cancelled'")
    assert _missing_prior_filters(previous, follow_up,
                                  "Which product earned the most from them that year?") == []


def test_where_parser_keeps_between_and_and_subquery_conditions_intact():
    sql = ("SELECT * FROM orders WHERE customer_id IN (SELECT customer_id FROM customers "
           "WHERE country = 'Germany') AND order_date BETWEEN '2023-01-01' AND '2023-12-31' "
           "AND status != 'Cancelled'")
    assert _where_predicates(sql) == [
        "customer_id IN (SELECT customer_id FROM customers WHERE country = 'Germany')",
        "order_date BETWEEN '2023-01-01' AND '2023-12-31'",
        "status != 'Cancelled'",
    ]


def test_date_range_equivalence_accepts_half_open_form_on_follow_up():
    previous = ("SELECT SUM(total_amount) FROM orders WHERE customer_id IN "
                "(SELECT customer_id FROM customers WHERE country='Germany') "
                "AND order_date BETWEEN '2023-01-01' AND '2023-12-31' "
                "AND status != 'Cancelled'")
    follow_up = ("SELECT p.product_name FROM products p JOIN order_items oi "
                 "ON p.product_id=oi.product_id JOIN orders o ON o.order_id=oi.order_id "
                 "JOIN customers c ON c.customer_id=o.customer_id "
                 "WHERE c.country='Germany' AND o.order_date >= '2023-01-01' "
                 "AND o.order_date < '2024-01-01' AND o.status != 'Cancelled' "
                 "GROUP BY p.product_name ORDER BY SUM(oi.line_total) DESC LIMIT 1")
    assert _date_range(_where_predicates(previous)) == _date_range(_where_predicates(follow_up))
    assert _missing_prior_filters(previous, follow_up,
                                  "Which product earned the most from them that year?") == []


def test_follow_up_rejects_dropped_country_filter_when_year_changes():
    previous = (
        "SELECT SUM(o.total_amount) FROM orders o JOIN customers c ON c.customer_id=o.customer_id "
        "WHERE c.country = 'Germany' AND o.order_date >= '2024-01-01' "
        "AND o.order_date < '2025-01-01'"
    )
    follow_up = "SELECT SUM(o.total_amount) FROM orders o WHERE o.order_date >= '2023-01-01'"

    assert _missing_prior_filters(previous, follow_up, "And in 2023?") == ["c.country = 'Germany'"]


def test_follow_up_without_new_year_preserves_all_previous_filters():
    previous = (
        "SELECT SUM(o.total_amount) FROM orders o JOIN customers c ON c.customer_id=o.customer_id "
        "WHERE c.country = 'Germany' AND o.order_date >= '2023-01-01' "
        "AND o.order_date < '2024-01-01'"
    )
    follow_up = "SELECT p.product_name FROM products p WHERE p.category = 'Tea'"

    assert _missing_prior_filters(previous, follow_up, "Which product earned the most from them that year?") == [
        "c.country = 'Germany'", "o.order_date >= '2023-01-01'", "o.order_date < '2024-01-01'"
    ]


def test_chain_retries_model_output_when_a_follow_up_filter_is_dropped(monkeypatch):
    omitted_filter = (
        "SELECT p.product_name FROM order_items oi "
        "JOIN orders o ON o.order_id=oi.order_id "
        "JOIN products p ON p.product_id=oi.product_id "
        "WHERE o.order_date >= '2023-01-01' AND o.order_date < '2024-01-01' "
        "AND o.status != 'Cancelled' "
        "GROUP BY p.product_name ORDER BY SUM(oi.line_total) DESC LIMIT 1"
    )
    corrected = omitted_filter.replace(
        "WHERE o.order_date", "JOIN customers c ON c.customer_id=o.customer_id WHERE c.country = 'Germany' AND o.order_date"
    )
    fake_model = FakeListChatModel(responses=[
        json.dumps({"sql": omitted_filter}), json.dumps({"sql": corrected})
    ])
    monkeypatch.setattr("src.sql_chain.schema_index.tables_for", lambda _question: [
        "customers", "order_items", "orders", "products"
    ])
    monkeypatch.setattr("src.sql_chain.schema_for", lambda _tables: "test schema")
    monkeypatch.setattr("src.sql_chain.run_select", lambda _sql: (["product_name"], [["Handloom Saree"]]))
    chain = SqlChain(llm=fake_model)
    chain.history.add_user_message("And in 2023?")
    chain.history.add_ai_message(json.dumps({
        "sql": "SELECT SUM(o.total_amount) FROM orders o JOIN customers c "
               "ON c.customer_id=o.customer_id WHERE c.country = 'Germany' "
               "AND o.order_date >= '2023-01-01' AND o.order_date < '2024-01-01'"
    }))

    result = chain.ask("Which product earned the most from them that year?")

    assert "c.country = 'Germany'" in result["sql"]
    assert result["answer_value"]


def test_conversation_history_is_passed_when_generating_follow_up_sql(monkeypatch):
    generated = iter([
        json.dumps({"sql": "SELECT SUM(total_amount) FROM orders WHERE order_date >= '2024-01-01'"}),
        json.dumps({"sql": "SELECT SUM(total_amount) FROM orders WHERE order_date >= '2023-01-01'"}),
    ])
    calls = []

    class RecordingChain:
        def invoke(self, inputs):
            calls.append({**inputs, "history": list(inputs["history"])})
            return next(generated)

    monkeypatch.setattr("src.sql_chain.schema_index.tables_for", lambda _question: ["orders"])
    monkeypatch.setattr("src.sql_chain.schema_for", lambda _tables: "test schema")
    monkeypatch.setattr("src.sql_chain.run_select", lambda _sql: (["total"], [[10.0]]))
    chain = SqlChain(llm=FakeListChatModel(responses=["unused", "unused"]))
    chain.chain = RecordingChain()

    chain.ask("What was revenue in 2024?")
    chain.ask("And in 2023?")

    history = calls[1]["history"]
    assert len(history) == 2
    assert isinstance(history[0], HumanMessage)
    assert history[0].content == "What was revenue in 2024?"
    assert isinstance(history[1], AIMessage)
    previous_turn = json.loads(history[1].content)
    assert "2024" in previous_turn["sql"]
    assert previous_turn["answer_value"] == 10.0


def test_multicolumn_product_winner_extracts_name_from_actual_result_row():
    columns = ["product_id", "product_name", "total_revenue"]
    actual_rows = [["P033", "Handloom Saree", 9428.88]]
    assert _answer_value("Which product earned the most from them that year?", columns, actual_rows) == "Handloom Saree"


def test_explicit_order_row_count_repairs_distinct_customer_count(monkeypatch):
    bad_sql = (
        "SELECT COUNT(DISTINCT o.customer_id) FROM orders AS o "
        "JOIN customers AS c ON c.customer_id = o.customer_id WHERE c.country = 'Germany'"
    )
    monkeypatch.setattr("src.sql_chain.schema_index.tables_for", lambda _question: ["customers", "orders"])
    monkeypatch.setattr("src.sql_chain.schema_for", lambda _tables: "test schema")

    def execute(sql):
        assert "COUNT(*)" in sql
        assert "COUNT(DISTINCT" not in sql
        return ["count"], [[241]]

    monkeypatch.setattr("src.sql_chain.run_select", execute)
    chain = SqlChain(llm=FakeListChatModel(responses=[json.dumps({"sql": bad_sql})]))

    result = chain.ask(
        "How many orders were placed by customers in Germany across all years? "
        "Count order rows, not unique customers."
    )

    assert result["answer_value"] == 241
    assert result["sql"].startswith("SELECT COUNT(*)")
    assert chain.last_repairs == [{"rule": "count_order_rows_not_unique_customers", "replacements": 1}]


def test_product_revenue_query_must_use_line_total_and_exclude_cancelled():
    question = "Which product earned the most from them that year?"
    with pytest.raises(ValueError, match="line_total"):
        _validate_product_revenue(question, "SELECT SUM(o.total_amount) FROM orders o")
    with pytest.raises(ValueError, match="cancelled"):
        _validate_product_revenue(question, "SELECT SUM(oi.line_total) FROM order_items oi")


def test_follow_up_repairs_quantity_aggregate_to_business_revenue_and_executes(monkeypatch):
    bad_sql = (
        "SELECT p.product_name, SUM(oi.quantity) AS revenue FROM order_items oi "
        "JOIN orders o ON o.order_id=oi.order_id "
        "JOIN products p ON p.product_id=oi.product_id "
        "WHERE o.order_date >= '2023-01-01' "
        "AND o.order_date < '2024-01-01' AND o.status <> 'cancelled' "
        "GROUP BY p.product_name ORDER BY SUM(oi.quantity) DESC LIMIT 1"
    )
    monkeypatch.setattr("src.sql_chain.schema_index.tables_for", lambda _question: [
        "customers", "order_items", "orders", "products"
    ])
    monkeypatch.setattr("src.sql_chain.schema_for", lambda _tables: "test schema")

    def execute(sql):
        assert "SUM(oi.line_total)" in sql
        assert "SUM(oi.quantity)" not in sql
        assert "JOIN customers AS c ON c.customer_id = o.customer_id" in sql
        assert "c.country = 'Germany'" in sql
        assert "o.status <> 'cancelled'" in sql
        return ["product_name", "revenue"], [["Handloom Saree", 1234.56]]

    monkeypatch.setattr("src.sql_chain.run_select", execute)
    chain = SqlChain(llm=FakeListChatModel(responses=[json.dumps({"sql": bad_sql})]))
    chain.history.add_user_message("What was total revenue from Germany in 2023?")
    chain.history.add_ai_message(json.dumps({
        "sql": "SELECT SUM(o.total_amount) FROM orders o JOIN customers c "
               "ON c.customer_id=o.customer_id WHERE c.country='Germany' "
               "AND o.order_date >= '2023-01-01' AND o.order_date < '2024-01-01'"
    }))

    result = chain.ask("Which product earned the most from them that year?")

    assert result["answer_value"] == "Handloom Saree"
    assert chain.last_repairs == [
        {"rule": "product_revenue_uses_line_total", "replacements": 2},
        {"rule": "preserve_prior_customer_country_filter", "predicate": "c.country = 'Germany'"},
    ]


def test_schema_index_keeps_customer_bridge_ahead_of_irrelevant_semantic_matches(monkeypatch):
    import numpy as np
    from src import schema_index

    class SemanticCollection:
        def count(self):
            return 4

        def query(self, **_kwargs):
            return {"ids": [["order_items", "regions", "orders", "products"]],
                    "distances": [[0.1, 0.2, 0.3, 0.4]]}

    monkeypatch.setattr(schema_index, "collection", lambda: SemanticCollection())
    monkeypatch.setattr(schema_index, "embed", lambda _texts: np.asarray([[0.0]]))
    monkeypatch.setattr(schema_index, "table_descriptions", lambda: {
        "customers": "customers", "orders": "orders", "regions": "regions",
        "products": "products", "order_items": "order_items",
    })

    assert schema_index.tables_for("What was revenue from Germany in 2024?")[:2] == ["orders", "customers"]
    assert schema_index.tables_for("Which product earned the most from Germany that year?") == [
        "order_items", "orders", "products", "customers"
    ]


def test_date_scope_validation_rejects_hallucinated_year_and_full_year_for_month():
    with pytest.raises(ValueError, match="remove the order_date filter"):
        _validate_date_scope(
            "What is the total revenue from customers in Australia?",
            "SELECT SUM(o.total_amount) FROM orders o JOIN customers c ON c.customer_id = o.customer_id WHERE c.country = 'Australia' AND o.order_date >= '2023-01-01' AND o.order_date < '2024-01-01'",
            False,
        )
    with pytest.raises(ValueError, match="January 2024"):
        _validate_date_scope(
            "What were total sales in January 2024?",
            "SELECT SUM(total_amount) FROM orders WHERE order_date >= '2024-01-01' AND order_date < '2025-01-01'",
            False,
        )
    _validate_date_scope(
        "What were total sales in January 2024?",
        "SELECT SUM(total_amount) FROM orders WHERE order_date >= '2024-01-01' AND order_date < '2024-02-01'",
        False,
    )


def test_sql_repairs_handle_quantity_times_price_and_unrequested_date_filter():
    sql = ("SELECT p.category, ROUND(SUM(oi.quantity * oi.unit_price), 2) FROM order_items AS oi "
           "JOIN orders AS o ON o.order_id = oi.order_id JOIN products AS p ON p.product_id = oi.product_id "
           "WHERE o.status <> 'cancelled' GROUP BY p.category ORDER BY SUM(oi.quantity * oi.unit_price) DESC LIMIT 1")
    repaired, info = _repair_product_revenue_aggregate(
        "Which product category has the highest revenue?", sql
    )
    assert "SUM(oi.line_total)" in repaired
    assert "unit_price" not in repaired
    assert info == {"rule": "product_revenue_uses_line_total", "replacements": 2}

    region_sql = ("SELECT r.region_name FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id "
                  "JOIN regions AS r ON r.region_id = c.region_id "
                  "WHERE o.order_date >= '2023-01-01' AND o.order_date < '2024-01-01' GROUP BY r.region_name")
    repaired_region, date_info = _repair_unrequested_date_filter(
        "Which region has the highest total sales revenue?", region_sql, False
    )
    assert "order_date" not in repaired_region
    assert "WHERE" not in repaired_region
    assert "GROUP BY r.region_name" in repaired_region
    assert date_info == {"rule": "remove_unrequested_date_filter", "removed": 2}

    country_sql = ("SELECT SUM(o.total_amount) FROM orders o JOIN customers c ON c.customer_id = o.customer_id "
                   "WHERE c.country = 'Australia' AND o.order_date >= '2023-01-01' AND o.order_date < '2024-01-01'")
    repaired_country, _ = _repair_unrequested_date_filter(
        "What is the total revenue from customers in Australia?", country_sql, False
    )
    assert repaired_country == "SELECT SUM(o.total_amount) FROM orders o JOIN customers c ON c.customer_id = o.customer_id WHERE c.country = 'Australia'"
