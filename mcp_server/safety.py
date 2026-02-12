"""SQL validation — reject anything that isn't a read-only SELECT.

Uses sqlglot for AST-level parsing rather than regex, which catches
things like `SELECT * FROM x; DROP TABLE y` that naive string checks miss.
"""

from __future__ import annotations

import sqlglot
from sqlglot import exp

_BLOCKED_TYPES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Create,
    exp.Alter,
    exp.Command,
    exp.TruncateTable,
)


class UnsafeQueryError(Exception):
    """Raised when a query contains disallowed operations."""


def validate_sql(sql: str) -> None:
    """Parse SQL and reject non-SELECT statements.

    Raises:
        UnsafeQueryError: if the query is not a plain SELECT.
        ValueError: if the SQL cannot be parsed at all.
    """
    sql_stripped = sql.strip().rstrip(";")

    if not sql_stripped:
        raise ValueError("Empty query")

    try:
        statements = sqlglot.parse(sql_stripped)
    except sqlglot.errors.ParseError as e:
        raise ValueError(f"Could not parse SQL: {e}") from e

    if not statements:
        raise ValueError("No SQL statements found")

    if len(statements) > 1:
        raise UnsafeQueryError("Multiple statements are not allowed")

    stmt = statements[0]

    if stmt is None:
        raise ValueError("Parsed statement is None")

    if isinstance(stmt, _BLOCKED_TYPES):
        raise UnsafeQueryError(
            f"Only SELECT queries are allowed. Got: {type(stmt).__name__}"
        )

    # Also catch blocked ops nested inside CTEs or subqueries
    for node in stmt.walk():
        if isinstance(node, _BLOCKED_TYPES):
            raise UnsafeQueryError(
                f"Blocked operation found in subexpression: {type(node).__name__}"
            )
