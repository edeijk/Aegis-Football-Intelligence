"""Competition dashboard data service."""

from dataclasses import dataclass
from threading import Lock
from time import monotonic

from backend.core.config import load_settings
from backend.models.competition import CompetitionSnapshot
from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)
from backend.services.api_usage import APIUsage, APIUsageService
from backend.services.competition import CompetitionService


@dataclass(frozen=True)
class CompetitionDashboard:
    """Combined football and provider dashboard data."""

    snapshot: CompetitionSnapshot
    api_usage: APIUsage | None

    @property
    def matches_played(self) -> int:
        """Return the number of completed league matches."""
        return sum(team.played for team in self.snapshot.standings) // 2

    @property
    def total_goals(self) -> int:
        """Return the total number of league goals."""
        return sum(team.goals_for for team in self.snapshot.standings)

    @property
    def goals_per_match(self) -> float | None:
        """Return average goals per completed match."""
        if self.matches_played == 0:
            return None

        return self.total_goals / self.matches_played

    @property
    def maximum_points(self) -> int:
        """Return a positive scale for the points chart."""
        return max(
            1,
            max(
                (team.points for team in self.snapshot.standings),
                default=0,
            ),
        )


class CompetitionDashboardService:
    """Retrieve and cache competition dashboard data."""

    def __init__(
        self,
        competition_id: int = 88,
        season: int = 2026,
        cache_seconds: float = 300.0,
    ) -> None:
        """Initialize dashboard configuration."""
        self._competition_id = competition_id
        self._season = season
        self._cache_seconds = cache_seconds
        self._cached_at = 0.0
        self._cached_dashboard: CompetitionDashboard | None = None
        self._lock = Lock()

    def get_dashboard(
        self,
        force_refresh: bool = False,
    ) -> CompetitionDashboard:
        """Return cached or refreshed dashboard data."""
        with self._lock:
            now = monotonic()

            if (
                not force_refresh
                and self._cached_dashboard is not None
                and now - self._cached_at < self._cache_seconds
            ):
                return self._cached_dashboard

            dashboard = self._retrieve_dashboard()

            self._cached_dashboard = dashboard
            self._cached_at = monotonic()

            return dashboard

    def _retrieve_dashboard(self) -> CompetitionDashboard:
        """Retrieve live competition and provider data."""
        settings = load_settings()
        client = APIFootballClient(settings)

        try:
            competition_service = CompetitionService(client)

            snapshot = competition_service.get_snapshot(
                self._competition_id,
                self._season,
            )

            usage_service = APIUsageService(client)

            try:
                usage = usage_service.get_usage()
            except FootballAPIError:
                usage = None

            return CompetitionDashboard(
                snapshot=snapshot,
                api_usage=usage,
            )

        finally:
            client.close()
