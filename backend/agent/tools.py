"""LangChain tool wrappers that call the MCP server functions directly.

Instead of going through MCP stdio transport (which adds complexity),
we import the MCP server modules and call them in-process. This is simpler
for a single-process deployment while keeping the MCP server as a clean
abstraction boundary.
"""

from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from mcp_server.db import execute_query, get_engine
from mcp_server.profiler import profile_schema
from mcp_server.safety import UnsafeQueryError, validate_sql


@tool
async def query_database(sql: str) -> dict[str, Any]:
    """Execute a read-only SQL query against the database.

    Args:
        sql: A SELECT query to run. Only SELECT statements are allowed.

    Returns:
        Dict with keys: columns, rows, row_count, total_count, truncated.
        If there's an error, returns {"error": "message"}.
    """
    try:
        validate_sql(sql)
    except (UnsafeQueryError, ValueError) as e:
        return {"error": str(e)}

    try:
        rows, columns, total_count = await execute_query(sql, row_limit=10_000, timeout=30)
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


@tool
async def describe_table(table_name: str) -> dict[str, Any]:
    """Get detailed metadata for a specific database table.

    Args:
        table_name: The name of the table to describe.

    Returns:
        Dict with columns, primary_key, row_count, and sample_rows.
    """
    engine = get_engine()
    schema = await profile_schema(engine)
    table_info = schema["tables"].get(table_name)
    if table_info is None:
        return {"error": f"Table '{table_name}' not found. Available: {list(schema['tables'].keys())}"}
    return table_info


@tool
async def list_tables() -> list[dict[str, Any]]:
    """List all available database tables with their row counts.

    Returns:
        List of dicts with 'name' and 'row_count' for each table.
    """
    engine = get_engine()
    schema = await profile_schema(engine)
    return [
        {"name": name, "row_count": info["row_count"]}
        for name, info in schema["tables"].items()
    ]
