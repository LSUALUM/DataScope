from __future__ import annotations

from functools import lru_cache
from typing import Literal

from langchain_core.language_models import BaseChatModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM
    llm_provider: Literal["gemini", "anthropic", "openai", "openrouter"] = "gemini"
    llm_model: str | None = None
    google_api_key: str = ""
    anthropic_api_key: str = ""
    openrouter_api_key: str = ""

    # Database
    database_url: str = "sqlite+aiosqlite:///./demo.db"

    # Query safety
    query_timeout: int = 30
    max_rows: int = 10_000

    # Server
    log_level: str = "info"

    @property
    def resolved_model(self) -> str:
        """Return the model name, falling back to a sensible default per provider."""
        if self.llm_model:
            return self.llm_model
        defaults = {
            "gemini": "gemini-2.0-flash",
            "anthropic": "claude-sonnet-4-20250514",
            "openai": "gpt-4o",
            "openrouter": "meta-llama/llama-3.3-70b-instruct:free",
        }
        return defaults[self.llm_provider]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()


def get_llm() -> BaseChatModel:
    """Factory: return the right LangChain chat model based on config."""
    settings = get_settings()

    if settings.llm_provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.resolved_model,
            google_api_key=settings.google_api_key,
        )
    elif settings.llm_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=settings.resolved_model,
            api_key=settings.anthropic_api_key,
        )
    elif settings.llm_provider == "openrouter":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.resolved_model,
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
        )
    else:
        raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
