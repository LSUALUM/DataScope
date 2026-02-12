"""Pydantic request/response models for the API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


# ── Requests ──────────────────────────────────────────────────────────


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(default="default")


# ── Responses ─────────────────────────────────────────────────────────


class ChartSpec(BaseModel):
    """Describes what chart to render on the frontend."""
    chart_type: str = Field(
        ..., description="One of: bar, line, scatter, grouped_bar, stat, table"
    )
    x_column: str | None = None
    y_column: str | None = None
    y2_column: str | None = None
    title: str = ""


class QueryResult(BaseModel):
    columns: list[dict[str, str]] = []
    rows: list[dict[str, Any]] = []
    row_count: int = 0
    total_count: int = 0
    truncated: bool = False
    sql: str = ""


class AskResponse(BaseModel):
    answer: str
    query_result: QueryResult | None = None
    chart: ChartSpec | None = None
    session_id: str


class TableInfo(BaseModel):
    name: str
    row_count: int
    columns: list[dict[str, str]] = []


class SchemaResponse(BaseModel):
    tables: list[TableInfo]
    relationships: list[dict[str, str]]


class ErrorResponse(BaseModel):
    error: str
    detail: str = ""
