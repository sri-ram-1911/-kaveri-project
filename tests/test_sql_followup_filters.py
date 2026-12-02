from src.sql_chain import _missing_prior_filters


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
