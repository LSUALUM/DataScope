"""LangGraph ReAct agent for data exploration.

Uses a tool-calling loop: the LLM decides which tool to call (query_database,
describe_table, list_tables), observes the result, and either calls another
tool or produces a final answer with chart suggestion.
"""

from __future__ import annotations

import json
from typing import Any

from langgraph.prebuilt import create_react_agent

from backend.agent.chart_picker import pick_chart
from backend.agent.prompts import build_system_prompt
from backend.agent.tools import describe_table, list_tables, query_database
from backend.config import get_llm, get_settings
from backend.models import AskResponse, ChartSpec, QueryResult
from backend.session import Session

TOOLS = [query_database, describe_table, list_tables]


async def run_agent(
    question: str,
    schema_overview: str,
    session: Session,
) -> AskResponse:
    """Run the ReAct agent on a user question and return a structured response."""
    settings = get_settings()
    llm = get_llm()

    dialect = "SQLite" if settings.is_sqlite else "PostgreSQL"
    system_prompt = build_system_prompt(
        schema_overview=schema_overview,
        session_context=session.format_context(),
        dialect=dialect,
    )

    agent = create_react_agent(
        model=llm,
        tools=TOOLS,
        prompt=system_prompt,
    )

    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]},
    )

    # Extract the final answer from the last AI message
    messages = result.get("messages", [])
    answer_text = ""
    last_query_result: dict[str, Any] | None = None

    for msg in messages:
        if hasattr(msg, "type") and msg.type == "ai" and msg.content:
            answer_text = msg.content
        # Capture the last tool response that looks like query results
        if hasattr(msg, "type") and msg.type == "tool" and msg.name == "query_database":
            try:
                tool_output = json.loads(msg.content) if isinstance(msg.content, str) else msg.content
                if isinstance(tool_output, dict) and "rows" in tool_output:
                    last_query_result = tool_output
            except (json.JSONDecodeError, TypeError):
                pass

    # Build chart spec and query result if we got data back
    chart: ChartSpec | None = None
    query_result: QueryResult | None = None
    sql_used = ""

    if last_query_result and "rows" in last_query_result:
        columns = [c["name"] for c in last_query_result.get("columns", [])]
        rows = last_query_result["rows"]

        chart = pick_chart(columns, rows)
        query_result = QueryResult(
            columns=last_query_result.get("columns", []),
            rows=rows,
            row_count=last_query_result.get("row_count", len(rows)),
            total_count=last_query_result.get("total_count", len(rows)),
            truncated=last_query_result.get("truncated", False),
            sql=sql_used,
        )

        # Try to extract the SQL from tool call args
        for msg in messages:
            if hasattr(msg, "type") and msg.type == "ai" and hasattr(msg, "tool_calls"):
                for tc in (msg.tool_calls or []):
                    if tc.get("name") == "query_database":
                        sql_used = tc.get("args", {}).get("sql", "")
                        query_result.sql = sql_used

        # Store in session for follow-up context
        session.add_result(
            question=question,
            sql=sql_used,
            answer=answer_text,
            rows=rows,
            columns=columns,
        )

    return AskResponse(
        answer=answer_text,
        query_result=query_result,
        chart=chart,
        session_id=session.session_id,
    )
