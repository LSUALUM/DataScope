"""Schema profiling — introspect the database on startup.

Builds a metadata cache with table names, column types, foreign keys,
row counts, and sample rows. This gives the LLM agent context about
the database structure before the user asks anything.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import AsyncEngine

from .db import execute_raw


async def profile_schema(engine: AsyncEngine) -> dict[str, Any]:
    """Introspect the database and return a structured schema profile."""

    tables: dict[str, Any] = {}
    relationships: list[dict[str, str]] = []

    # SQLAlchemy's inspect needs to run in the connection's sync context
    async with engine.connect() as conn:
        inspector = await conn.run_sync(lambda sync_conn: inspect(sync_conn))

        table_names = await conn.run_sync(
            lambda sync_conn: inspect(sync_conn).get_table_names()
        )

        for table_name in table_names:
            columns = await conn.run_sync(
                lambda sync_conn, t=table_name: inspect(sync_conn).get_columns(t)
            )
            pk = await conn.run_sync(
                lambda sync_conn, t=table_name: inspect(sync_conn).get_pk_constraint(t)
            )
            fks = await conn.run_sync(
                lambda sync_conn, t=table_name: inspect(sync_conn).get_foreign_keys(t)
            )

            col_info = [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col.get("nullable", True),
                }
                for col in columns
            ]

            # Row count
            count_result = await execute_raw(f"SELECT COUNT(*) FROM {table_name}")
            row_count = count_result[0][0] if count_result else 0

            # Sample rows (5 rows for context)
            sample_result = await execute_raw(
                f"SELECT * FROM {table_name} LIMIT 5"
            )
            sample_rows = [
                {col["name"]: val for col, val in zip(col_info, row)}
                for row in sample_result
            ]

            tables[table_name] = {
                "columns": col_info,
                "primary_key": pk.get("constrained_columns", []) if pk else [],
                "row_count": row_count,
                "sample_rows": sample_rows,
            }

            # Collect foreign key relationships
            for fk in fks:
                for local_col, referred_col in zip(
                    fk["constrained_columns"], fk["referred_columns"]
                ):
                    relationships.append({
                        "from_table": table_name,
                        "from_column": local_col,
                        "to_table": fk["referred_table"],
                        "to_column": referred_col,
                    })

    return {"tables": tables, "relationships": relationships}


def format_schema_for_llm(schema: dict[str, Any]) -> str:
    """Format the schema profile as readable text for the LLM system prompt."""
    lines = ["DATABASE SCHEMA OVERVIEW", "=" * 40, ""]

    for table_name, info in schema["tables"].items():
        lines.append(f"TABLE: {table_name} ({info['row_count']:,} rows)")
        for col in info["columns"]:
            nullable = "NULL" if col["nullable"] else "NOT NULL"
            pk_marker = " [PK]" if col["name"] in info.get("primary_key", []) else ""
            lines.append(f"  - {col['name']}: {col['type']} {nullable}{pk_marker}")
        lines.append("")

    if schema["relationships"]:
        lines.append("RELATIONSHIPS")
        lines.append("-" * 30)
        for rel in schema["relationships"]:
            lines.append(
                f"  {rel['from_table']}.{rel['from_column']} -> "
                f"{rel['to_table']}.{rel['to_column']}"
            )
        lines.append("")

    return "\n".join(lines)
