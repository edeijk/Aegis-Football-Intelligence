"""Tests for the application configuration."""

from pathlib import Path

import pytest

from backend.core import config


def test_load_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify loading settings from the environment."""
    monkeypatch.setattr(
        config,
        "load_dotenv",
        lambda path: False,
    )

    monkeypatch.setenv(
        "API_FOOTBALL_KEY",
        "test-api-key",
    )

    settings = config.load_settings()

    assert settings.api_football_key == "test-api-key"
    assert settings.api_football_timeout == 15.0
    assert settings.api_football_base_url == (
        "https://v3.football.api-sports.io"
    )


def test_missing_api_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify rejection of missing API credentials."""
    monkeypatch.setattr(
        config,
        "load_dotenv",
        lambda path: False,
    )

    monkeypatch.delenv(
        "API_FOOTBALL_KEY",
        raising=False,
    )

    with pytest.raises(
        RuntimeError,
        match="API_FOOTBALL_KEY is not configured",
    ):
        config.load_settings()


def test_load_local_env(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Verify loading credentials from a local env file."""
    env_file = tmp_path / ".env"

    env_file.write_text(
        "API_FOOTBALL_KEY=local-test-key\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        config,
        "PROJECT_DIR",
        tmp_path,
    )

    monkeypatch.delenv(
        "API_FOOTBALL_KEY",
        raising=False,
    )

    settings = config.load_settings()

    assert settings.api_football_key == "local-test-key"


def test_api_key_not_in_repr() -> None:
    """Verify that settings repr does not expose secrets."""
    settings = config.Settings(
        api_football_key="secret-test-key",
    )

    assert "secret-test-key" not in repr(settings)
