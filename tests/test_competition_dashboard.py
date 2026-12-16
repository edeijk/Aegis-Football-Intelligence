"""Tests for the competition dashboard service."""

from datetime import UTC, date, datetime
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from backend.core.config import Settings
from backend.core.version import APP_VERSION
from backend.main import app
from backend.models.competition import (
    CompetitionInfo,
    CompetitionSnapshot,
    StandingEntry,
)
from backend.providers.api_football import FootballAPIError
from backend.routes import competition as competition_route
from backend.services import competition_dashboard
from backend.services.api_usage import APIUsage
from backend.services.competition_dashboard import (
    CompetitionDashboard,
    CompetitionDashboardService,
)


@pytest.fixture
def snapshot() -> CompetitionSnapshot:
    """Create a synthetic competition snapshot."""
    return CompetitionSnapshot(
        competition=CompetitionInfo(
            competition_id=88,
            name="Eredivisie",
            country="Netherlands",
            season=2026,
            season_start=date(2026, 8, 7),
            season_end=date(2027, 5, 23),
            current=True,
        ),
        standings=(
            StandingEntry(
                rank=1,
                team_id=1,
                team_name="Test Club A",
                played=2,
                won=1,
                drawn=1,
                lost=0,
                goals_for=4,
                goals_against=2,
                goal_difference=2,
                points=4,
                form="WD",
            ),
            StandingEntry(
                rank=2,
                team_id=2,
                team_name="Test Club B",
                played=2,
                won=0,
                drawn=1,
                lost=1,
                goals_for=2,
                goals_against=4,
                goal_difference=-2,
                points=1,
                form="LD",
            ),
        ),
        retrieved_at=datetime(2026, 12, 16, tzinfo=UTC),
    )


@pytest.fixture
def api_usage() -> APIUsage:
    """Create synthetic API usage information."""
    return APIUsage(
        provider="API-Football",
        plan="Pro",
        active=True,
        subscription_end="2027-03-12T12:55:44+00:00",
        requests_used=125,
        daily_limit=7500,
        checked_at=datetime(2026, 12, 16, tzinfo=UTC),
    )


@pytest.fixture
def dashboard(
    snapshot: CompetitionSnapshot,
    api_usage: APIUsage,
) -> CompetitionDashboard:
    """Create a complete competition dashboard."""
    return CompetitionDashboard(
        snapshot=snapshot,
        api_usage=api_usage,
    )


def test_dashboard_calculations(
    dashboard: CompetitionDashboard,
) -> None:
    """Verify competition KPI calculations."""
    assert dashboard.matches_played == 2
    assert dashboard.total_goals == 6
    assert dashboard.goals_per_match == 3.0
    assert dashboard.maximum_points == 4


def test_empty_standings(
    snapshot: CompetitionSnapshot,
) -> None:
    """Verify dashboard calculations without standings."""
    empty_snapshot = snapshot.model_copy(
        update={"standings": ()},
    )

    dashboard = CompetitionDashboard(
        snapshot=empty_snapshot,
        api_usage=None,
    )

    assert dashboard.matches_played == 0
    assert dashboard.total_goals == 0
    assert dashboard.goals_per_match is None
    assert dashboard.maximum_points == 1
    assert empty_snapshot.leader is None
    assert empty_snapshot.team_count == 0


def test_zero_matches(
    snapshot: CompetitionSnapshot,
) -> None:
    """Verify calculations before the season starts."""
    team = snapshot.standings[0].model_copy(
        update={
            "played": 0,
            "won": 0,
            "drawn": 0,
            "lost": 0,
            "goals_for": 0,
            "goals_against": 0,
            "goal_difference": 0,
            "points": 0,
            "form": None,
        },
    )

    empty_season = snapshot.model_copy(
        update={"standings": (team,)},
    )

    dashboard = CompetitionDashboard(
        snapshot=empty_season,
        api_usage=None,
    )

    assert dashboard.matches_played == 0
    assert dashboard.goals_per_match is None
    assert dashboard.maximum_points == 1
    assert team.points_per_game is None


def test_dashboard_cache(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: CompetitionDashboard,
) -> None:
    """Verify that repeated requests reuse cached data."""
    service = CompetitionDashboardService()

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
    dashboard: CompetitionDashboard,
) -> None:
    """Verify that forced refresh bypasses the cache."""
    service = CompetitionDashboardService()

    refreshed = CompetitionDashboard(
        snapshot=dashboard.snapshot,
        api_usage=dashboard.api_usage,
    )

    retrieve = Mock(
        side_effect=[dashboard, refreshed],
    )

    monkeypatch.setattr(
        service,
        "_retrieve_dashboard",
        retrieve,
    )

    first = service.get_dashboard()
    second = service.get_dashboard(force_refresh=True)

    assert first is dashboard
    assert second is refreshed
    assert first is not second
    assert retrieve.call_count == 2


def test_cache_expiration(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: CompetitionDashboard,
) -> None:
    """Verify automatic refresh after cache expiration."""
    service = CompetitionDashboardService(
        cache_seconds=300.0,
    )

    clock = Mock(return_value=100.0)
    retrieve = Mock(return_value=dashboard)

    monkeypatch.setattr(
        competition_dashboard,
        "monotonic",
        clock,
    )

    monkeypatch.setattr(
        service,
        "_retrieve_dashboard",
        retrieve,
    )

    service.get_dashboard()

    clock.return_value = 399.0
    service.get_dashboard()

    assert retrieve.call_count == 1

    clock.return_value = 400.0
    service.get_dashboard()

    assert retrieve.call_count == 2


@pytest.fixture
def provider_mocks(
    monkeypatch: pytest.MonkeyPatch,
    snapshot: CompetitionSnapshot,
    api_usage: APIUsage,
) -> tuple[Mock, Mock, Mock]:
    """Replace external provider dependencies with mocks."""
    settings = Settings(
        api_football_key="test-key",
    )

    client = Mock()
    competition_service = Mock()
    usage_service = Mock()

    competition_service.get_snapshot.return_value = snapshot
    usage_service.get_usage.return_value = api_usage

    monkeypatch.setattr(
        competition_dashboard,
        "load_settings",
        Mock(return_value=settings),
    )

    monkeypatch.setattr(
        competition_dashboard,
        "APIFootballClient",
        Mock(return_value=client),
    )

    monkeypatch.setattr(
        competition_dashboard,
        "CompetitionService",
        Mock(return_value=competition_service),
    )

    monkeypatch.setattr(
        competition_dashboard,
        "APIUsageService",
        Mock(return_value=usage_service),
    )

    return client, competition_service, usage_service


def test_retrieve_dashboard(
    provider_mocks: tuple[Mock, Mock, Mock],
    snapshot: CompetitionSnapshot,
    api_usage: APIUsage,
) -> None:
    """Verify successful dashboard data retrieval."""
    client, competition_service, usage_service = provider_mocks

    service = CompetitionDashboardService()
    dashboard = service.get_dashboard()

    assert dashboard.snapshot == snapshot
    assert dashboard.api_usage == api_usage

    competition_service.get_snapshot.assert_called_once_with(
        88,
        2026,
    )

    usage_service.get_usage.assert_called_once_with()
    client.close.assert_called_once_with()


def test_usage_provider_failure(
    provider_mocks: tuple[Mock, Mock, Mock],
    snapshot: CompetitionSnapshot,
) -> None:
    """Keep football data available when monitoring fails."""
    client, _, usage_service = provider_mocks

    usage_service.get_usage.side_effect = FootballAPIError(
        "Usage unavailable.",
    )

    service = CompetitionDashboardService()
    dashboard = service.get_dashboard()

    assert dashboard.snapshot == snapshot
    assert dashboard.api_usage is None

    client.close.assert_called_once_with()


def test_competition_provider_failure(
    provider_mocks: tuple[Mock, Mock, Mock],
) -> None:
    """Verify error propagation and connection cleanup."""
    client, competition_service, usage_service = provider_mocks

    competition_service.get_snapshot.side_effect = FootballAPIError(
        "Competition unavailable."
    )

    service = CompetitionDashboardService()

    with pytest.raises(
        FootballAPIError,
        match="Competition unavailable",
    ):
        service.get_dashboard()

    usage_service.get_usage.assert_not_called()
    client.close.assert_called_once_with()


@pytest.mark.parametrize(
    ("language", "distribution", "monitoring", "points", "ppg"),
    [
        (
            "nl",
            "Puntenverdeling",
            "Databronmonitoring",
            "PTN",
            "PPW",
        ),
        (
            "en",
            "Points Distribution",
            "Data Provider Monitoring",
            "PTS",
            "PPG",
        ),
    ],
)
def test_competition_page(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: CompetitionDashboard,
    language: str,
    distribution: str,
    monitoring: str,
    points: str,
    ppg: str,
) -> None:
    """Verify competition page rendering in both languages."""
    get_dashboard = Mock(return_value=dashboard)

    monkeypatch.setattr(
        competition_route.dashboard_service,
        "get_dashboard",
        get_dashboard,
    )

    with TestClient(
        app,
        cookies={"aegis_language": language},
    ) as client:
        response = client.get("/competition")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert f'<html lang="{language}">' in response.text
    assert "Eredivisie" in response.text
    assert f"Build {APP_VERSION}" in response.text
    assert "Test Club A" in response.text
    assert "Test Club B" in response.text
    assert distribution in response.text
    assert monitoring in response.text
    assert f"<th>{points}</th>" in response.text
    assert f"<th>{ppg}</th>" in response.text
    assert "/static/css/main.css" in response.text
    assert "/static/css/competition.css" in response.text

    get_dashboard.assert_called_once_with(
        force_refresh=False,
    )


def test_competition_page_refresh(
    monkeypatch: pytest.MonkeyPatch,
    dashboard: CompetitionDashboard,
) -> None:
    """Verify that refresh requests bypass the cache."""
    get_dashboard = Mock(return_value=dashboard)

    monkeypatch.setattr(
        competition_route.dashboard_service,
        "get_dashboard",
        get_dashboard,
    )

    with TestClient(app) as client:
        response = client.get(
            "/competition?refresh=true",
        )

    assert response.status_code == 200

    get_dashboard.assert_called_once_with(
        force_refresh=True,
    )


@pytest.mark.parametrize(
    "error",
    [
        FootballAPIError("Provider unavailable."),
        RuntimeError("Configuration unavailable."),
    ],
)
@pytest.mark.parametrize(
    ("language", "message"),
    [
        (
            "nl",
            "Competitiegegevens zijn tijdelijk niet beschikbaar.",
        ),
        (
            "en",
            "Competition data is temporarily unavailable.",
        ),
    ],
)
def test_competition_page_unavailable(
    monkeypatch: pytest.MonkeyPatch,
    error: RuntimeError,
    language: str,
    message: str,
) -> None:
    """Verify localized and sanitized provider error handling."""
    get_dashboard = Mock(side_effect=error)

    monkeypatch.setattr(
        competition_route.dashboard_service,
        "get_dashboard",
        get_dashboard,
    )

    with TestClient(
        app,
        cookies={"aegis_language": language},
    ) as client:
        response = client.get("/competition")

    assert response.status_code == 503
    assert f'<html lang="{language}">' in response.text
    assert message in response.text
    assert str(error) not in response.text

    get_dashboard.assert_called_once_with(
        force_refresh=False,
    )


def test_homepage_application_version() -> None:
    """Verify that the homepage displays the application version."""
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert f"Build {APP_VERSION}" in response.text
