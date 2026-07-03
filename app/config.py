"""Application settings loaded from environment / .env file."""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed settings sourced from environment variables.

    Required:
        DATABASE_URL: SQLAlchemy PostgreSQL connection string, e.g.
            postgresql+psycopg2://user:pass@localhost:5432/secureai
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    database_url: str = Field(..., description="SQLAlchemy database URL")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance.

    A clear error is raised at first access if DATABASE_URL is missing.
    """
    return Settings()
