"""Dashboard service for football fixture intelligence."""

from dataclasses import dataclass
from threading import Lock
from time import monotonic

from backend.core.config import load_settings
from backend.models.fixture import Fixture, FixtureSnapshot
from backend.providers.api_football import APIFootballClient
from backend.services.fixture import FixtureIntelligenceService


@dataclass(frozen=True)
class FixtureDashboard:
    """Fixture dashboard data and calculated metrics."""

    snapshot: FixtureSnapshot

    @property
    def total_fixtures(self) -> int:
        """Return the total number of fixtures."""
        return self.snapshot.fixture_count

    @property
    def completed_count(self) -> int:
        """Return the number of completed fixtures."""
        return len(self.snapshot.completed_fixtures)

    @property
    def upcoming_count(self) -> int:
        """Return the number of upcoming fixtures."""
        return len(self.snapshot.upcoming_fixtures)

    @property
    def live_count(self) -> int:
        """Return the number of live fixtures."""
        return len(self.snapshot.live_fixtures)

    @property
    def postponed_count(self) -> int:
        """Return the number of postponed fixtures."""
        return sum(
            fixture.status.short == "PST" for fixture in self.snapshot.fixtures
        )

    @property
    def other_count(self) -> int:
        """Return fixtures outside the primary status groups."""
        return (
            self.total_fixtures
            - self.completed_count
            - self.upcoming_count
            - self.live_count
            - self.postponed_count
        )

    @property
    def scored_fixtures(self) -> tuple[Fixture, ...]:
        """Return completed fixtures with available scores."""
        return tuple(
            fixture
            for fixture in self.snapshot.completed_fixtures
            if fixture.goals.is_available
        )

    @property
    def total_goals(self) -> int | None:
        """Return total goals from known completed scores."""
        scores = [
            goals
            for fixture in self.scored_fixtures
            if (goals := fixture.goals.total_goals) is not None
        ]

        return sum(scores) if scores else None

    @property
    def goals_per_match(self) -> float | None:
        """Calculate average goals per match with a known score."""
        total = self.total_goals
        count = len(self.scored_fixtures)

        if total is None or count == 0:
            return None

        return total / count

    @property
    def home_wins(self) -> int:
        """Return the number of home wins."""
        return self._count_results("HOME_WIN")

    @property
    def draws(self) -> int:
        """Return the number of drawn matches."""
        return self._count_results("DRAW")

    @property
    def away_wins(self) -> int:
        """Return the number of away wins."""
        return self._count_results("AWAY_WIN")

    @property
    def season_progress(self) -> float | None:
        """Calculate the percentage of completed fixtures."""
        if self.total_fixtures == 0:
            return None

        return self.completed_count / self.total_fixtures * 100

    def _count_results(self, result: str) -> int:
        """Count completed fixtures with the selected result."""
        return sum(
            fixture.result == result
            for fixture in self.snapshot.completed_fixtures
        )

    def get_matchweek(
        self,
        matchweek: int,
    ) -> tuple[Fixture, ...]:
        """Return fixtures belonging to a selected matchweek."""
        return tuple(
            fixture
            for fixture in self.snapshot.fixtures
            if fixture.matchweek == matchweek
        )


class FixtureDashboardService:
    """Retrieve and cache fixture dashboard snapshots."""

    def __init__(
        self,
        competition_id: int = 88,
        season: int = 2026,
        cache_seconds: float = 300.0,
    ) -> None:
        """Initialize the fixture dashboard service."""
        if cache_seconds < 0:
            raise ValueError("Cache duration cannot be negative.")

        self._competition_id = competition_id
        self._season = season
        self._cache_seconds = cache_seconds

        self._cached_at = 0.0
        self._cached_dashboard: FixtureDashboard | None = None

        self._lock = Lock()

    def get_dashboard(
        self,
        force_refresh: bool = False,
    ) -> FixtureDashboard:
        """Return a cached or newly retrieved dashboard."""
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

    def _retrieve_dashboard(self) -> FixtureDashboard:
        """Retrieve fixture data from the configured provider."""
        settings = load_settings()
        client = APIFootballClient(settings)

        try:
            service = FixtureIntelligenceService(client)

            snapshot = service.get_snapshot(
                self._competition_id,
                self._season,
            )

            return FixtureDashboard(snapshot=snapshot)

        finally:
            client.close()
