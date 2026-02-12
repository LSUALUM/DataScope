# DataScope

A self-hosted data exploration tool that lets you ask plain-English questions about your databases and get back answers, charts, and explanations. Connects to Postgres or SQLite through an MCP server, routes queries through a LangChain agent, and renders results in a React frontend.

## Quick Start (Local Dev)

```bash
# 1. Clone and enter the project
cd datascope

# 2. Install Python dependencies
uv sync --extra dev

# 3. Generate demo data
python seed_data/seed_sqlite.py

# 4. Set up environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY (free tier: https://aistudio.google.com/apikey)

# 5. Start the backend
uv run uvicorn backend.main:app --reload --port 8000

# 6. In another terminal, start the frontend
cd frontend && npm install && npm run dev
```

Visit **http://localhost:3000** and start asking questions about the demo e-commerce dataset.

## Architecture

```
Frontend (React + Vite + TailwindCSS + Recharts)
    |
    | REST API
    v
FastAPI Backend
    |-- LangChain Agent (ReAct pattern, Gemini/Claude)
    |   |-- query_database (SQL execution)
    |   |-- describe_table (schema lookup)
    |   |-- list_tables (table listing)
    |-- Session Manager (conversation context)
    |-- Chart Picker (heuristic visualization)
    |
    v
MCP Server (FastMCP)
    |-- SQL safety validation (sqlglot)
    |-- Schema profiling
    |-- Query execution with timeout + row cap
    |
    v
PostgreSQL / SQLite
```

## Connecting Your Own Database

1. Update `DATABASE_URL` in `.env`:
   ```
   # PostgreSQL
   DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname

   # SQLite
   DATABASE_URL=sqlite+aiosqlite:///./your_data.db
   ```
2. Restart the backend. The schema profiler runs on startup and auto-discovers your tables.

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_API_KEY` | Yes (if using Gemini) | - | Google AI API key |
| `LLM_PROVIDER` | No | `gemini` | `gemini`, `anthropic`, or `openai` |
| `LLM_MODEL` | No | auto | Model name override |
| `DATABASE_URL` | No | `sqlite+aiosqlite:///./demo.db` | Database connection string |
| `QUERY_TIMEOUT` | No | `30` | Max query execution time (seconds) |
| `MAX_ROWS` | No | `10000` | Maximum rows returned per query |

## Docker Compose (Full Stack)

```bash
cp .env.example .env
# Edit .env with your API key
docker compose up
```

This starts Postgres, the backend, and the frontend. Visit **http://localhost:3000**.

## Running Tests

```bash
uv sync --extra dev
uv run pytest tests/ -v
```

## Demo Dataset

The included e-commerce dataset contains:
- **800 customers** across 5 regions with free/pro/enterprise tiers
- **150 products** in 5 categories (Electronics, Office Supplies, Software, Furniture, Accessories)
- **5,000 orders** spanning 18 months with seasonal patterns
- **11,000+ order items** with realistic quantities and pricing
- **889 support tickets** correlating with product categories

## Why I Built This

Wanted to explore how MCP servers, LangChain agents, and structured schema profiling work together for data workflows. This project demonstrates the full pipeline from natural language question to SQL execution to visualization.
