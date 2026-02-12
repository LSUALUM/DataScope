"""GET /api/schema — return the database schema metadata."""

from __future__ import annotations

from fastapi import APIRouter

from backend.models import SchemaResponse, TableInfo

router = APIRouter()


@router.get("/api/schema", response_model=SchemaResponse)
async def get_schema() -> SchemaResponse:
    """Return profiled schema metadata for the schema browser sidebar."""
    from backend.main import schema_cache

    if schema_cache is None:
        return SchemaResponse(tables=[], relationships=[])

    tables = [
        TableInfo(
            name=name,
            row_count=info["row_count"],
            columns=[
                {"name": c["name"], "type": c["type"]}
                for c in info["columns"]
            ],
        )
        for name, info in schema_cache["tables"].items()
    ]

    return SchemaResponse(
        tables=tables,
        relationships=schema_cache.get("relationships", []),
    )
