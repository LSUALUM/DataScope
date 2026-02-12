"""Database connection and query execution.

Handles both SQLite (local dev) and PostgreSQL (production) through
SQLAlchemy's async engine. Enforces row limits and query timeouts.
"""

from __future__ import annotations

import asyncio
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

_engine: AsyncEngine | None = None


def init_engine(database_url: str) -> AsyncEngine:
    """Create and cache the async SQLAlchemy engine."""
    global _engine

    connect_args: dict[str, Any] = {}
    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False

    _engine = create_async_engine(
        database_url,
        echo=False,
        connect_args=connect_args,
    )
    return _engine


def get_engine() -> AsyncEngine:
    if _engine is None:
        raise RuntimeError("Database engine not initialized. Call init_engine() first.")
    return _engine


async def execute_query(
    sql: str,
    row_limit: int = 10_000,
    timeout: int = 30,
) -> tuple[list[dict[str, Any]], list[dict[str, str]], int]:
    """Execute a SELECT query and return (rows, columns, total_count).

    rows: list of dicts, one per row, capped at row_limit.
    columns: list of {"name": str, "type": str} describing each column.
    total_count: actual number of rows the query would return (before cap).
    """
    engine = get_engine()

    async with engine.connect() as conn:
        try:
            result = await asyncio.wait_for(
                conn.execute(text(sql)),
                timeout=timeout,
            )
        except asyncio.TimeoutError:
            raise TimeoutError(
                f"Query exceeded {timeout}s timeout. Try adding filters or LIMIT."
            )

        # Use SQLAlchemy's keys() which works consistently across backends
        col_names = list(result.keys())
        column_info = [{"name": name, "type": "unknown"} for name in col_names]

        all_rows = result.mappings().fetchall()
        total_count = len(all_rows)
        capped_rows = [dict(row) for row in all_rows[:row_limit]]

        return capped_rows, column_info, total_count


async def execute_raw(sql: str) -> list[tuple]:
    """Execute raw SQL and return tuples. Used internally by the profiler."""
    engine = get_engine()
    async with engine.connect() as conn:
        result = await conn.execute(text(sql))
        return [tuple(row) for row in result.fetchall()]
