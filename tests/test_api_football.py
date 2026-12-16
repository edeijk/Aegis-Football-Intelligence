"""Tests for the API-Football data provider."""

from typing import Any

import httpx
import pytest

from backend.core.config import Settings
from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)


def create_client(
    payload: dict[str, Any],
    status_code: int = 200,
) -> APIFootballClient:
    """Create a client with a mocked HTTP response."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["x-apisports-key"] == "test-key"

        return httpx.Response(
            status_code=status_code,
            json=payload,
        )

    return APIFootballClient(
        settings=Settings(api_football_key="test-key"),
        transport=httpx.MockTransport(handler),
    )


def test_get_status() -> None:
    """Verify subscription and request information."""
    client = create_client(
        {
            "errors": [],
            "response": {
                "subscription": {
                    "plan": "Pro",
                    "active": True,
                },
                "requests": {
                    "current": 0,
                    "limit_day": 7500,
                },
            },
        }
    )

    try:
        result = client.get_status()

        assert result["subscription"]["plan"] == "Pro"
        assert result["requests"]["limit_day"] == 7500

    finally:
        client.close()


def test_http_error() -> None:
    """Verify handling of unsuccessful HTTP responses."""
    client = create_client({}, status_code=403)

    try:
        with pytest.raises(FootballAPIError, match="HTTP 403"):
            client.get_status()

    finally:
        client.close()


def test_api_error() -> None:
    """Verify handling of provider errors."""
    client = create_client(
        {
            "errors": {"key": "Invalid API key"},
            "response": [],
        }
    )

    try:
        with pytest.raises(
            FootballAPIError,
            match="reported an error",
        ):
            client.get_status()

    finally:
        client.close()


def test_missing_response() -> None:
    """Verify handling of missing response data."""
    client = create_client({"errors": []})

    try:
        with pytest.raises(
            FootballAPIError,
            match="response data is missing",
        ):
            client.get_status()

    finally:
        client.close()


def test_invalid_status_structure() -> None:
    """Verify handling of unexpected status data."""
    client = create_client(
        {
            "errors": [],
            "response": [],
        }
    )

    try:
        with pytest.raises(
            FootballAPIError,
            match="Unexpected API status structure",
        ):
            client.get_status()

    finally:
        client.close()


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://example.com",
        "http://example.com",
        "//example.com",
        "/standings?league=88",
        "/../status",
        "/standings//invalid",
        "",
    ],
)
def test_invalid_endpoint(endpoint: str) -> None:
    """Verify that unsafe API endpoints are rejected."""

    def handler(request: httpx.Request) -> httpx.Response:
        pytest.fail("Unsafe endpoint reached HTTP transport.")

    client = APIFootballClient(
        settings=Settings(api_football_key="test-key"),
        transport=httpx.MockTransport(handler),
    )

    try:
        with pytest.raises(
            FootballAPIError,
            match="Invalid API endpoint",
        ):
            client.get(endpoint)

    finally:
        client.close()


def test_connection_error() -> None:
    """Verify handling of network connection failures."""

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(
            "Connection failed.",
            request=request,
        )

    client = APIFootballClient(
        settings=Settings(api_football_key="test-key"),
        transport=httpx.MockTransport(handler),
    )

    try:
        with pytest.raises(
            FootballAPIError,
            match="Unable to connect",
        ):
            client.get_status()

    finally:
        client.close()


def test_invalid_json() -> None:
    """Verify handling of invalid JSON responses."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            text="Invalid JSON response",
        )

    client = APIFootballClient(
        settings=Settings(api_football_key="test-key"),
        transport=httpx.MockTransport(handler),
    )

    try:
        with pytest.raises(
            FootballAPIError,
            match="invalid JSON",
        ):
            client.get_status()

    finally:
        client.close()


def test_invalid_response_structure() -> None:
    """Verify handling of unexpected response structures."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            json=[],
        )

    client = APIFootballClient(
        settings=Settings(api_football_key="test-key"),
        transport=httpx.MockTransport(handler),
    )

    try:
        with pytest.raises(
            FootballAPIError,
            match="Unexpected API response structure",
        ):
            client.get_status()

    finally:
        client.close()
