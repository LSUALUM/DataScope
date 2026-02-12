FROM node:20-alpine AS frontend-build

WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

FROM python:3.11-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY pyproject.toml ./
RUN uv sync --frozen --no-dev --no-install-project 2>/dev/null || uv pip install --system \
    fastmcp fastapi uvicorn sqlalchemy aiosqlite sqlglot pydantic-settings \
    langchain langchain-openai langgraph websockets

COPY backend/ backend/
COPY mcp_server/ mcp_server/
COPY seed_data/ seed_data/

# Build the demo database
RUN python seed_data/seed_sqlite.py

# Copy built frontend into a static directory
COPY --from=frontend-build /frontend/dist /app/static

EXPOSE 7860

CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "7860"]
