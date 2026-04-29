"""
config.py — Application-wide settings loaded from environment variables.
Uses Pydantic BaseSettings for type-safe config with .env file support.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """All application runtime settings sourced from environment variables."""

    # ── AI / External APIs ──────────────────────────────────────────────────
    GEMINI_API_KEY: str
    NEWS_API_KEY: str
    EXCHANGERATE_API_KEY: str

    # ── Database ─────────────────────────────────────────────────────────────
    MONGODB_URL: str

    # ── App ──────────────────────────────────────────────────────────────────
    SECRET_KEY: str
    APP_NAME: str = "MarketMind AI"
    DEBUG_MODE: bool = False
    DEMO_MODE: bool = False

    # ── Derived / Immutable ──────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]
    API_VERSION: str = "v1"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Return a cached singleton of Settings (created once per process)."""
    return Settings()


# Module-level shortcut — importable directly
settings: Settings = get_settings()
