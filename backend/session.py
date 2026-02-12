"""Conversation session manager.

Tracks per-session context so follow-up questions ("break that down by region")
can reference previous query results without the user re-explaining.
Keeps the last N results and prunes old context to stay within token budgets.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class QueryMemory:
    """A single remembered query result."""
    question: str
    sql: str
    summary: str
    row_count: int
    columns: list[str]
    sample_rows: list[dict[str, Any]]  # first 5 rows only


@dataclass
class Session:
    session_id: str
    history: list[QueryMemory] = field(default_factory=list)
    max_history: int = 3

    def add_result(
        self,
        question: str,
        sql: str,
        answer: str,
        rows: list[dict[str, Any]],
        columns: list[str],
    ) -> None:
        memory = QueryMemory(
            question=question,
            sql=sql,
            summary=answer[:500],
            row_count=len(rows),
            columns=columns,
            sample_rows=rows[:5],
        )
        self.history.append(memory)

        # Prune old entries
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]

    def format_context(self) -> str:
        """Format recent history as text for the agent's system prompt."""
        if not self.history:
            return "No previous queries in this session."

        parts = []
        for i, mem in enumerate(self.history, 1):
            parts.append(
                f"[Query {i}] Q: {mem.question}\n"
                f"  SQL: {mem.sql}\n"
                f"  Result: {mem.row_count} rows, columns: {', '.join(mem.columns)}\n"
                f"  Summary: {mem.summary}"
            )
        return "\n\n".join(parts)

    def get_last_result_rows(self) -> list[dict[str, Any]]:
        """Return the full sample rows of the most recent query (for CSV export)."""
        if not self.history:
            return []
        return self.history[-1].sample_rows


class SessionManager:
    """Manages multiple conversation sessions."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def get(self, session_id: str) -> Session:
        if session_id not in self._sessions:
            self._sessions[session_id] = Session(session_id=session_id)
        return self._sessions[session_id]

    def delete(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    def list_sessions(self) -> list[str]:
        return list(self._sessions.keys())
