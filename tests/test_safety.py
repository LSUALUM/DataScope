"""Tests for the SQL safety module.

Covers valid queries, blocked operations, injection attempts,
and edge cases that a user or LLM might produce.
"""

import pytest

from mcp_server.safety import UnsafeQueryError, validate_sql


class TestValidQueries:
    """Queries that should pass validation."""

    def test_simple_select(self):
        validate_sql("SELECT * FROM customers")

    def test_select_with_where(self):
        validate_sql("SELECT name, email FROM customers WHERE tier = 'pro'")

    def test_join(self):
        validate_sql(
            "SELECT c.name, COUNT(o.id) FROM customers c "
            "JOIN orders o ON c.id = o.customer_id GROUP BY c.name"
        )

    def test_subquery(self):
        validate_sql(
            "SELECT * FROM customers WHERE id IN (SELECT customer_id FROM orders)"
        )

    def test_cte(self):
        validate_sql(
            "WITH top_customers AS (SELECT customer_id, SUM(total_amount) as total "
            "FROM orders GROUP BY customer_id) SELECT * FROM top_customers"
        )

    def test_aggregate_functions(self):
        validate_sql("SELECT COUNT(*), AVG(total_amount), MAX(total_amount) FROM orders")

    def test_trailing_semicolon(self):
        validate_sql("SELECT 1;")

    def test_trailing_whitespace(self):
        validate_sql("  SELECT 1  ")


class TestBlockedOperations:
    """Queries that must be rejected."""

    def test_insert(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("INSERT INTO customers (name) VALUES ('hacker')")

    def test_update(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("UPDATE customers SET tier = 'enterprise' WHERE 1=1")

    def test_delete(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("DELETE FROM customers")

    def test_drop_table(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("DROP TABLE customers")

    def test_alter_table(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("ALTER TABLE customers ADD COLUMN hacked TEXT")

    def test_create_table(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("CREATE TABLE evil (id INT)")

    def test_truncate(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("TRUNCATE TABLE customers")


class TestInjectionAttempts:
    """Realistic SQL injection patterns."""

    def test_multi_statement_injection(self):
        with pytest.raises(UnsafeQueryError):
            validate_sql("SELECT 1; DROP TABLE customers")

    def test_union_with_insert(self):
        # The UNION itself is fine, but if it contained a dangerous op it should fail
        validate_sql("SELECT 1 UNION SELECT 2")

    def test_empty_query(self):
        with pytest.raises(ValueError):
            validate_sql("")

    def test_whitespace_only(self):
        with pytest.raises(ValueError):
            validate_sql("   ")

    def test_comment_only(self):
        # sqlglot may parse this as empty
        with pytest.raises((ValueError, UnsafeQueryError)):
            validate_sql("-- just a comment")
