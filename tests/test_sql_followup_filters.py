import json

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage, HumanMessage

from src.sql_chain import SqlChain, _missing_prior_filters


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
