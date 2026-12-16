"""Tests for API usage monitoring."""

from collections.abc import Iterator
from typing import Any
from unittest.mock import Mock

import pytest

from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)
from backend.services.api_usage import APIUsageService


@pytest.fixture
def status_payload() -> dict[str, Any]:
    """Return a synthetic provider status response."""
    return {
        "subscription": {
            "plan": "Pro",
            "active": True,
            "end": "2027-03-12T12:55:44+00:00",
        },
        "requests": {
            "current": 125,
            "limit_day": 7500,
        },
    }


@pytest.fixture
def client(
    status_payload: dict[str, Any],
) -> Mock:
    """Return a mocked API client."""
    mock_client = Mock(spec=APIFootballClient)
    mock_client.get_status.return_value = status_payload

    return mock_client


def test_usage_calculation(client: Mock) -> None:
    """Verify API usage calculations."""
    service = APIUsageService(client)
    usage = service.get_usage()

    assert usage.provider == "API-Football"
    assert usage.plan == "Pro"
    assert usage.active is True
    assert usage.requests_used == 125
    assert usage.daily_limit == 7500
    assert usage.requests_remaining == 7375
    assert usage.usage_percentage == pytest.approx(1.6666667)
    assert usage.available_percentage == pytest.approx(98.3333333)
    assert usage.checked_at.tzinfo is not None


def test_cached_usage(client: Mock) -> None:
    """Verify that repeated requests use cached data."""
    service = APIUsageService(client)

    first = service.get_usage()
    second = service.get_usage()

    assert first is second
    client.get_status.assert_called_once()


def test_force_refresh(client: Mock) -> None:
    """Verify that forced refresh bypasses the cache."""
    service = APIUsageService(client)

    first = service.get_usage()
    second = service.get_usage(force_refresh=True)

    assert first is not second
    assert client.get_status.call_count == 2


def test_cache_expiration(client: Mock) -> None:
    """Verify cache expiration without waiting."""
    times: Iterator[float] = iter([0.0, 0.0, 301.0, 301.0])

    service = APIUsageService(
        client,
        cache_seconds=300.0,
        clock=lambda: next(times),
    )

    first = service.get_usage()
    second = service.get_usage()

    assert first is not second
    assert client.get_status.call_count == 2


def test_zero_daily_limit(
    client: Mock,
    status_payload: dict[str, Any],
) -> None:
    """Verify handling of a zero daily limit."""
    status_payload["requests"]["limit_day"] = 0

    service = APIUsageService(client)
    usage = service.get_usage()

    assert usage.requests_remaining == 0
    assert usage.usage_percentage == 0.0
    assert usage.available_percentage == 0.0


def test_exceeded_daily_limit(
    client: Mock,
    status_payload: dict[str, Any],
) -> None:
    """Verify handling of exceeded daily capacity."""
    status_payload["requests"]["current"] = 8000

    service = APIUsageService(client)
    usage = service.get_usage()

    assert usage.requests_remaining == 0
    assert usage.available_percentage == 0.0
    assert usage.usage_percentage > 100.0


def test_negative_cache_duration(client: Mock) -> None:
    """Verify rejection of negative cache duration."""
    with pytest.raises(
        ValueError,
        match="Cache duration cannot be negative",
    ):
        APIUsageService(
            client,
            cache_seconds=-1.0,
        )


@pytest.mark.parametrize(
    ("section", "message"),
    [
        ("subscription", "Invalid subscription information"),
        ("requests", "Invalid request usage information"),
    ],
)
def test_invalid_status_structure(
    client: Mock,
    status_payload: dict[str, Any],
    section: str,
    message: str,
) -> None:
    """Verify rejection of invalid status structures."""
    status_payload[section] = None

    service = APIUsageService(client)

    with pytest.raises(FootballAPIError, match=message):
        service.get_usage()


@pytest.mark.parametrize(
    ("section", "field", "value", "message"),
    [
        (
            "subscription",
            "plan",
            None,
            "Invalid subscription values",
        ),
        (
            "subscription",
            "active",
            "yes",
            "Invalid subscription values",
        ),
        (
            "subscription",
            "end",
            None,
            "Invalid subscription values",
        ),
        (
            "requests",
            "current",
            -1,
            "Invalid request usage values",
        ),
        (
            "requests",
            "limit_day",
            -1,
            "Invalid request usage values",
        ),
        (
            "requests",
            "current",
            "125",
            "Invalid request usage values",
        ),
        (
            "requests",
            "limit_day",
            "7500",
            "Invalid request usage values",
        ),
        (
            "requests",
            "current",
            True,
            "Invalid request usage values",
        ),
    ],
)
def test_invalid_status_values(
    client: Mock,
    status_payload: dict[str, Any],
    section: str,
    field: str,
    value: Any,
    message: str,
) -> None:
    """Verify rejection of invalid provider values."""
    status_payload[section][field] = value

    service = APIUsageService(client)

    with pytest.raises(FootballAPIError, match=message):
        service.get_usage()


def test_provider_failure(client: Mock) -> None:
    """Verify propagation of provider failures."""
    client.get_status.side_effect = FootballAPIError("Connection failed.")

    service = APIUsageService(client)

    with pytest.raises(
        FootballAPIError,
        match="Connection failed",
    ):
        service.get_usage()
