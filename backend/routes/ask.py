"""POST /api/ask — send a natural language question, get an answer + chart."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from backend.agent.graph import run_agent
from backend.models import AskRequest, AskResponse
from backend.rate_limit import rate_limiter

router = APIRouter()


@router.post("/api/ask", response_model=AskResponse)
async def ask(request: Request, body: AskRequest) -> AskResponse:
    """Process a natural language question about the database."""
    client_ip = request.client.host if request.client else "unknown"

    if not rate_limiter.is_allowed(client_ip):
        remaining = rate_limiter.remaining(client_ip)
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. You can ask up to 10 questions per hour. Try again later.",
        )

    from backend.main import get_schema_overview, session_manager

    session = session_manager.get(body.session_id)
    schema_overview = get_schema_overview()

    try:
        response = await run_agent(
            question=body.question,
            schema_overview=schema_overview,
            session=session,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {e}")

    return response
