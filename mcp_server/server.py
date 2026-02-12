"""FastMCP server for database access.

Exposes tools for querying, describing tables, and listing schema info.
Exposes resources for the full schema profile (used by the agent on init).
"""

from __future__ import annotations

import os
import sys
from typing import Any

from fastmcp import FastMCP

from .db import execute_query, init_engine
from .profiler import format_schema_for_llm, profile_schema
from .safety import UnsafeQueryError, validate_sql

mcp = FastMCP("datascope-db")

_schema_cache: dict[str, Any] | None = None


async def _ensure_schema() -> dict[str, Any]:
    global _schema_cache
    if _schema_cache is None:
        from .db import get_engine
        _schema_cache = await profile_schema(get_engine())
    return _schema_cache


@mcp.tool()
async def run_query(sql: str) -> dict:
    """Execute a read-only SQL query and return results with column metadata."""
    try:
        validate_sql(sql)
    except UnsafeQueryError as e:
        return {"error": str(e)}
    except ValueError as e:
        return {"error": f"Invalid SQL: {e}"}

    try:
        rows, columns, total_count = await execute_query(
            sql,
            row_limit=int(os.getenv("MAX_ROWS", "10000")),
            timeout=int(os.getenv("QUERY_TIMEOUT", "30")),
        )
    except TimeoutError as e:
        return {"error": str(e)}
    except Exception as e:
        return {"error": f"Query failed: {e}"}

    return {
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "total_count": total_count,
        "truncated": total_count > len(rows),
    }


@mcp.tool()
async def describe_table(table_name: str) -> dict:
    """Get detailed metadata for a table: columns, types, nullable flags, FK relationships, and sample rows."""
    schema = await _ensure_schema()
    table_info = schema["tables"].get(table_name)
    if table_info is None:
        return {"error": f"Table '{table_name}' not found. Available: {list(schema['tables'].keys())}"}
    return table_info


@mcp.tool()
async def list_tables() -> list[dict]:
    """List all tables with their row counts."""
    schema = await _ensure_schema()
    return [
        {"name": name, "row_count": info["row_count"]}
        for name, info in schema["tables"].items()
    ]


@mcp.tool()
async def get_relationships() -> list[dict]:
    """Return all foreign key relationships between tables."""
    schema = await _ensure_schema()
    return schema["relationships"]


@mcp.resource("schema://overview")
async def schema_overview() -> str:
    """Full database profile as structured text for agent context."""
    schema = await _ensure_schema()
    return format_schema_for_llm(schema)


def main() -> None:
    """Entry point: initialize DB engine and run the MCP server."""
    db_url = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./demo.db")
    init_engine(db_url)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
