"""Application configuration."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).parents[2]


@dataclass(frozen=True)
class Settings:
    """Immutable application settings."""

    api_football_key: str = field(repr=False)
    api_football_base_url: str = "https://v3.football.api-sports.io"
    api_football_timeout: float = 15.0


def load_settings() -> Settings:
    """Load application settings from the environment."""
    load_dotenv(PROJECT_DIR / ".env")

    api_key = os.getenv("API_FOOTBALL_KEY", "").strip()

    if not api_key:
        raise RuntimeError("API_FOOTBALL_KEY is not configured.")

    return Settings(api_football_key=api_key)
