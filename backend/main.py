"""FastAPI application entrypoint.

Initializes the database engine, profiles the schema on startup,
and mounts all route modules.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import get_settings
from backend.session import SessionManager
from mcp_server.db import init_engine
from mcp_server.profiler import format_schema_for_llm, profile_schema

# Module-level state — populated on startup
schema_cache: dict[str, Any] | None = None
_schema_overview_text: str = ""
session_manager = SessionManager()


def get_schema_overview() -> str:
    return _schema_overview_text


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB engine and profile schema. Shutdown: cleanup."""
    global schema_cache, _schema_overview_text

    settings = get_settings()
    engine = init_engine(settings.database_url)

    schema_cache = await profile_schema(engine)
    _schema_overview_text = format_schema_for_llm(schema_cache)

    yield

    await engine.dispose()


app = FastAPI(
    title="DataScope",
    description="Natural language data exploration agent",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount route modules
from backend.routes.ask import router as ask_router
from backend.routes.export import router as export_router
from backend.routes.schema import router as schema_router

app.include_router(ask_router)
app.include_router(schema_router)
app.include_router(export_router)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
