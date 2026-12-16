"""API-Football data provider."""

import re
from typing import Any

import httpx

from backend.core.config import Settings


class FootballAPIError(RuntimeError):
    """Raised when a football API request fails."""


class APIFootballClient:
    """Client for the API-Football service."""

    def __init__(
        self,
        settings: Settings,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        """Initialize the HTTP client."""
        self._client = httpx.Client(
            base_url=settings.api_football_base_url,
            headers={
                "x-apisports-key": settings.api_football_key,
            },
            timeout=settings.api_football_timeout,
            transport=transport,
        )

    def get(
        self,
        endpoint: str,
        params: dict[str, str | int] | None = None,
    ) -> dict[str, Any]:
        """Retrieve and validate an API response."""
        if not re.fullmatch(r"/[a-zA-Z0-9_/-]+", endpoint):
            raise FootballAPIError("Invalid API endpoint.")

        if "//" in endpoint:
            raise FootballAPIError("Invalid API endpoint.")
        try:
            response = self._client.get(
                endpoint,
                params=params,
            )
            response.raise_for_status()
            payload = response.json()

        except httpx.HTTPStatusError as exc:
            raise FootballAPIError(
                f"API returned HTTP {exc.response.status_code}."
            ) from None

        except httpx.RequestError:
            raise FootballAPIError(
                "Unable to connect to API-Football."
            ) from None

        except ValueError:
            raise FootballAPIError("API returned invalid JSON.") from None

        if not isinstance(payload, dict):
            raise FootballAPIError("Unexpected API response structure.")

        if payload.get("errors"):
            raise FootballAPIError("API-Football reported an error.")

        if "response" not in payload:
            raise FootballAPIError("API response data is missing.")

        return payload

    def get_status(self) -> dict[str, Any]:
        """Retrieve subscription and usage information."""
        payload = self.get("/status")
        status = payload["response"]

        if not isinstance(status, dict):
            raise FootballAPIError("Unexpected API status structure.")

        return {
            "subscription": status.get("subscription"),
            "requests": status.get("requests"),
        }

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._client.close()
