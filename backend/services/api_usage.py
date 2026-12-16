"""API provider usage monitoring."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from time import monotonic

from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)


@dataclass(frozen=True)
class APIUsage:
    """Immutable API usage snapshot."""

    provider: str
    plan: str
    active: bool
    subscription_end: str
    requests_used: int
    daily_limit: int
    checked_at: datetime

    @property
    def requests_remaining(self) -> int:
        """Return the remaining daily request capacity."""
        return max(0, self.daily_limit - self.requests_used)

    @property
    def usage_percentage(self) -> float:
        """Return the percentage of daily capacity used."""
        if self.daily_limit == 0:
            return 0.0

        return self.requests_used / self.daily_limit * 100

    @property
    def available_percentage(self) -> float:
        """Return the percentage of remaining capacity."""
        if self.daily_limit == 0:
            return 0.0

        return self.requests_remaining / self.daily_limit * 100


class APIUsageService:
    """Monitor and cache API provider usage."""

    def __init__(
        self,
        client: APIFootballClient,
        cache_seconds: float = 300.0,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        """Initialize the monitoring service."""
        if cache_seconds < 0:
            raise ValueError("Cache duration cannot be negative.")

        self._client = client
        self._cache_seconds = cache_seconds
        self._clock = clock
        self._cached_usage: APIUsage | None = None
        self._cached_at = 0.0

    def get_usage(
        self,
        force_refresh: bool = False,
    ) -> APIUsage:
        """Return cached or refreshed API usage."""
        now = self._clock()

        if (
            not force_refresh
            and self._cached_usage is not None
            and now - self._cached_at < self._cache_seconds
        ):
            return self._cached_usage

        status = self._client.get_status()

        subscription = status.get("subscription")
        requests = status.get("requests")

        if not isinstance(subscription, dict):
            raise FootballAPIError("Invalid subscription information.")

        if not isinstance(requests, dict):
            raise FootballAPIError("Invalid request usage information.")

        plan = subscription.get("plan")
        active = subscription.get("active")
        subscription_end = subscription.get("end")
        requests_used = requests.get("current")
        daily_limit = requests.get("limit_day")

        if (
            not isinstance(plan, str)
            or not isinstance(active, bool)
            or not isinstance(subscription_end, str)
        ):
            raise FootballAPIError("Invalid subscription values.")

        if (
            type(requests_used) is not int
            or type(daily_limit) is not int
            or requests_used < 0
            or daily_limit < 0
        ):
            raise FootballAPIError("Invalid request usage values.")

        usage = APIUsage(
            provider="API-Football",
            plan=plan,
            active=active,
            subscription_end=subscription_end,
            requests_used=requests_used,
            daily_limit=daily_limit,
            checked_at=datetime.now(UTC),
        )

        self._cached_usage = usage
        self._cached_at = self._clock()

        return usage
