"""Tests for the football fixture dashboard service."""

from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from backend.models.fixture import (
    Fixture,
    FixtureScore,
    FixtureSnapshot,
    FixtureStatus,
    FixtureTeam,
    FixtureVenue,
    MatchScore,
)
from backend.providers.api_football import FootballAPIError
from backend.services import fixture_dashboard as dashboard_module
from backend.services.fixture_dashboard import (
    FixtureDashboard,
    FixtureDashboardService,
)


def make_fixture(
    fixture_id: int,
    matchweek: int,
    status: str = "FT",
    home: int | None = None,
    away: int | None = None,
) -> Fixture:
    """Create a synthetic football fixture."""
    goals = MatchScore(home=home, away=away)

    return Fixture(
        fixture_id=fixture_id,
        competition_id=88,
        competition_name="Eredivisie",
        season=2026,
        round_name=f"Regular Season - {matchweek}",
        kickoff=datetime(2026, 8, 7, 18, 0, tzinfo=UTC),
        venue=FixtureVenue(
            venue_id=1,
            name="Test Stadium",
            city="Test City",
        ),
        status=FixtureStatus(
            short=status,
            long=status,
        ),
        home_team=FixtureTeam(
            team_id=fixture_id * 2,
            name=f"Home Club {fixture_id}",
        ),
        away_team=FixtureTeam(
            team_id=fixture_id * 2 + 1,
            name=f"Away Club {fixture_id}",
        ),
        goals=goals,
        score=FixtureScore(
            halftime=MatchScore(),
            fulltime=goals if status == "FT" else MatchScore(),
            extratime=MatchScore(),
            penalty=MatchScore(),
        ),
    )


def make_dashboard(*fixtures: Fixture) -> FixtureDashboard:
    """Create a synthetic fixture dashboard."""
    snapshot = FixtureSnapshot(
        competition_id=88,
        season=2026,
        fixtures=fixtures,
        retrieved_at=datetime(2026, 12, 16, tzinfo=UTC),
    )

    return FixtureDashboard(snapshot=snapshot)


@pytest.fixture
def dashboard() -> FixtureDashboard:
    """Return a dashboard with mixed fixture statuses."""
    return make_dashboard(
        make_fixture(1, 1, "FT", 3, 1),
        make_fixture(2, 1, "FT", 0, 0),
        make_fixture(3, 1, "FT", 1, 2),
        make_fixture(4, 2, "FT"),
        make_fixture(5, 2, "NS"),
        make_fixture(6, 2, "PST"),
        make_fixture(7, 2, "2H", 4, 2),
        make_fixture(8, 2, "CANC"),
    )


def test_dashboard_status_counts(
    dashboard: FixtureDashboard,
) -> None:
    """Verify fixture status classification."""
    assert dashboard.total_fixtures == 8
    assert dashboard.completed_count == 4
    assert dashboard.upcoming_count == 1
    assert dashboard.live_count == 1
    assert dashboard.postponed_count == 1
    assert dashboard.other_count == 1


def test_dashboard_goal_calculations(
    dashboard: FixtureDashboard,
) -> None:
    """Verify calculations use known completed scores."""
    assert len(dashboard.scored_fixtures) == 3
    assert dashboard.total_goals == 7
    assert dashboard.goals_per_match == pytest.approx(7 / 3)


def test_dashboard_match_results(
    dashboard: FixtureDashboard,
) -> None:
    """Verify completed match result calculations."""
    assert dashboard.home_wins == 1
    assert dashboard.draws == 1
    assert dashboard.away_wins == 1


def test_season_progress(
    dashboard: FixtureDashboard,
) -> None:
    """Verify season completion percentage."""
    assert dashboard.season_progress == pytest.approx(50.0)


def test_get_matchweek(
    dashboard: FixtureDashboard,
) -> None:
    """Verify fixtures are filtered by matchweek."""
    assert len(dashboard.get_matchweek(1)) == 3
    assert len(dashboard.get_matchweek(2)) == 5
    assert dashboard.get_matchweek(34) == ()


def test_empty_dashboard() -> None:
    """Verify an empty snapshot is handled correctly."""
    dashboard = make_dashboard()

    assert dashboard.total_fixtures == 0
    assert dashboard.completed_count == 0
    assert dashboard.upcoming_count == 0
    assert dashboard.live_count == 0
    assert dashboard.postponed_count == 0
    assert dashboard.other_count == 0

    assert dashboard.scored_fixtures == ()
    assert dashboard.total_goals is None
    assert dashboard.goals_per_match is None
    assert dashboard.season_progress is None

    assert dashboard.home_wins == 0
    assert dashboard.draws == 0
    assert dashboard.away_wins == 0


def test_scoreless_draw() -> None:
    """Verify a known zero score is not treated as missing."""
    dashboard = make_dashboard(
        make_fixture(1, 1, "FT", 0, 0),
    )

    assert dashboard.total_goals == 0
    assert dashboard.goals_per_match == 0.0
    assert dashboard.draws == 1
    assert dashboard.season_progress == 100.0


def test_missing_completed_score() -> None:
    """Verify missing scores do not affect result totals."""
    dashboard = make_dashboard(
        make_fixture(1, 1, "FT"),
    )

    assert dashboard.completed_count == 1
    assert dashboard.scored_fixtures == ()
    assert dashboard.total_goals is None
    assert dashboard.goals_per_match is None
    assert dashboard.home_wins == 0
    assert dashboard.draws == 0
    assert dashboard.away_wins == 0


def test_upcoming_season() -> None:
    """Verify season progress before the first match."""
    dashboard = make_dashboard(
        make_fixture(1, 1, "NS"),
    )

    assert dashboard.season_progress == 0.0
    assert dashboard.total_goals is None


def test_negative_cache_duration() -> None:
    """Reject invalid cache configuration."""
    with pytest.raises(
        ValueError,
        match="Cache duration cannot be negative",
    ):
        FixtureDashboardService(cache_seconds=-1)


def test_dashboard_cache(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: FixtureDashboard,
) -> None:
    """Verify cached dashboard reuse."""
    service = FixtureDashboardService()
    retrieve = Mock(return_value=dashboard)

    monkeypatch.setattr(
        service,
        "_retrieve_dashboard",
        retrieve,
    )

    first = service.get_dashboard()
    second = service.get_dashboard()

    assert first is second
    retrieve.assert_called_once_with()


def test_force_refresh(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: FixtureDashboard,
) -> None:
    """Verify explicit refresh bypasses the cache."""
    service = FixtureDashboardService()
    updated = make_dashboard()

    retrieve = Mock(side_effect=[dashboard, updated])

    monkeypatch.setattr(
        service,
        "_retrieve_dashboard",
        retrieve,
    )

    assert service.get_dashboard() is dashboard
    assert service.get_dashboard(force_refresh=True) is updated
    assert retrieve.call_count == 2


def test_cache_expiration(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: FixtureDashboard,
) -> None:
    """Verify dashboard refresh after cache expiration."""
    service = FixtureDashboardService(cache_seconds=300)
    updated = make_dashboard()

    clock = Mock(return_value=100.0)
    retrieve = Mock(side_effect=[dashboard, updated])

    monkeypatch.setattr(
        dashboard_module,
        "monotonic",
        clock,
    )
    monkeypatch.setattr(
        service,
        "_retrieve_dashboard",
        retrieve,
    )

    assert service.get_dashboard() is dashboard

    clock.return_value = 399.0

    assert service.get_dashboard() is dashboard
    assert retrieve.call_count == 1

    clock.return_value = 400.0

    assert service.get_dashboard() is updated
    assert retrieve.call_count == 2


def test_retrieve_dashboard(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: FixtureDashboard,
) -> None:
    """Verify provider integration and client cleanup."""
    settings = Mock()
    client = Mock()
    fixture_service = Mock()

    fixture_service.get_snapshot.return_value = dashboard.snapshot

    load_settings = Mock(return_value=settings)
    client_factory = Mock(return_value=client)
    service_factory = Mock(return_value=fixture_service)

    monkeypatch.setattr(
        dashboard_module,
        "load_settings",
        load_settings,
    )
    monkeypatch.setattr(
        dashboard_module,
        "APIFootballClient",
        client_factory,
    )
    monkeypatch.setattr(
        dashboard_module,
        "FixtureIntelligenceService",
        service_factory,
    )

    service = FixtureDashboardService()
    result = service.get_dashboard()

    assert result.snapshot == dashboard.snapshot

    load_settings.assert_called_once_with()
    client_factory.assert_called_once_with(settings)
    service_factory.assert_called_once_with(client)

    fixture_service.get_snapshot.assert_called_once_with(
        88,
        2026,
    )

    client.close.assert_called_once_with()


def test_provider_failure_closes_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify client cleanup if provider retrieval fails."""
    client = Mock()
    fixture_service = Mock()

    fixture_service.get_snapshot.side_effect = FootballAPIError(
        "Provider unavailable."
    )

    monkeypatch.setattr(
        dashboard_module,
        "load_settings",
        Mock(),
    )
    monkeypatch.setattr(
        dashboard_module,
        "APIFootballClient",
        Mock(return_value=client),
    )
    monkeypatch.setattr(
        dashboard_module,
        "FixtureIntelligenceService",
        Mock(return_value=fixture_service),
    )

    service = FixtureDashboardService()

    with pytest.raises(
        FootballAPIError,
        match="Provider unavailable",
    ):
        service.get_dashboard()

    client.close.assert_called_once_with()
