"""POST /api/ask — send a natural language question, get an answer + chart."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.agent.graph import run_agent
from backend.models import AskRequest, AskResponse, ErrorResponse

router = APIRouter()


@router.post("/api/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    """Process a natural language question about the database."""
    from backend.main import get_schema_overview, session_manager

    session = session_manager.get(request.session_id)
    schema_overview = get_schema_overview()

    try:
        response = await run_agent(
            question=request.question,
            schema_overview=schema_overview,
            session=session,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {e}")

    return response
