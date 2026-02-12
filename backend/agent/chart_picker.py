"""Heuristic chart type selection based on result shape.

No LLM calls — just looks at column count, types, and names to decide
the best visualization. This keeps chart rendering fast and predictable.
"""

from __future__ import annotations

from typing import Any

from backend.models import ChartSpec

# Heuristics for guessing if a column is a date/time
_DATE_HINTS = {"date", "time", "created", "updated", "month", "year", "quarter", "day", "week"}

# Heuristics for guessing if a column is categorical
_CAT_HINTS = {"name", "category", "status", "type", "region", "tier", "priority", "subcategory"}


def _is_numeric(values: list[Any]) -> bool:
    """Check if a column's sample values look numeric."""
    for v in values[:20]:
        if v is None:
            continue
        if not isinstance(v, (int, float)):
            try:
                float(v)
            except (ValueError, TypeError):
                return False
    return True


def _is_date_like(col_name: str) -> bool:
    name_lower = col_name.lower()
    return any(hint in name_lower for hint in _DATE_HINTS)


def _is_categorical(col_name: str, values: list[Any]) -> bool:
    name_lower = col_name.lower()
    if any(hint in name_lower for hint in _CAT_HINTS):
        return True
    # If few unique values relative to total, treat as categorical
    unique = set(str(v) for v in values[:100] if v is not None)
    return len(unique) <= 20


def pick_chart(columns: list[str], rows: list[dict[str, Any]]) -> ChartSpec:
    """Decide chart type from column names and data shape.

    Rules:
      - 1 numeric column only -> stat card
      - 1 date + 1 numeric -> line chart
      - 1 categorical + 1 numeric -> bar chart
      - 1 categorical + 2 numeric -> grouped bar
      - 2 numeric -> scatter plot
      - Otherwise -> table
    """
    if not rows or not columns:
        return ChartSpec(chart_type="table", title="Results")

    # Classify each column
    numeric_cols: list[str] = []
    date_cols: list[str] = []
    cat_cols: list[str] = []

    for col in columns:
        values = [row.get(col) for row in rows]

        if _is_date_like(col):
            date_cols.append(col)
        elif _is_numeric(values):
            numeric_cols.append(col)
        elif _is_categorical(col, values):
            cat_cols.append(col)
        else:
            cat_cols.append(col)

    # Single aggregate value (e.g., "SELECT COUNT(*) ...")
    if len(rows) == 1 and len(numeric_cols) == 1 and not cat_cols and not date_cols:
        return ChartSpec(
            chart_type="stat",
            y_column=numeric_cols[0],
            title=numeric_cols[0].replace("_", " ").title(),
        )

    # Time series
    if len(date_cols) >= 1 and len(numeric_cols) >= 1:
        return ChartSpec(
            chart_type="line",
            x_column=date_cols[0],
            y_column=numeric_cols[0],
            title=f"{numeric_cols[0].replace('_', ' ').title()} over Time",
        )

    # Categorical + 2 numeric -> grouped bar
    if len(cat_cols) >= 1 and len(numeric_cols) >= 2:
        return ChartSpec(
            chart_type="grouped_bar",
            x_column=cat_cols[0],
            y_column=numeric_cols[0],
            y2_column=numeric_cols[1],
            title=f"{numeric_cols[0]} vs {numeric_cols[1]} by {cat_cols[0]}",
        )

    # Categorical + 1 numeric -> bar chart
    if len(cat_cols) >= 1 and len(numeric_cols) >= 1:
        return ChartSpec(
            chart_type="bar",
            x_column=cat_cols[0],
            y_column=numeric_cols[0],
            title=f"{numeric_cols[0].replace('_', ' ').title()} by {cat_cols[0].replace('_', ' ').title()}",
        )

    # 2 numeric -> scatter
    if len(numeric_cols) >= 2 and not cat_cols:
        return ChartSpec(
            chart_type="scatter",
            x_column=numeric_cols[0],
            y_column=numeric_cols[1],
            title=f"{numeric_cols[0]} vs {numeric_cols[1]}",
        )

    return ChartSpec(chart_type="table", title="Results")
