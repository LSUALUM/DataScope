"""GET /api/export — download the last query result as CSV."""

from __future__ import annotations

import csv
import io

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

router = APIRouter()


@router.get("/api/export")
async def export_csv(session_id: str = Query(default="default")) -> StreamingResponse:
    """Export the most recent query result for a session as a CSV file."""
    from backend.main import session_manager

    session = session_manager.get(session_id)
    rows = session.get_last_result_rows()

    if not rows:
        return StreamingResponse(
            io.StringIO("No results to export.\n"),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=empty.csv"},
        )

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=datascope_export.csv"},
    )
