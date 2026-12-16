"""Tests for the football fixture web routes."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.providers.api_football import FootballAPIError
from backend.routes import fixture as fixture_route
from tests.test_fixture_dashboard import (
    make_dashboard,
    make_fixture,
)


@pytest.fixture
def mock_dashboard(
    monkeypatch: pytest.MonkeyPatch,
) -> Mock:
    """Supply synthetic dashboard data to the web route."""
    dashboard = make_dashboard(
        make_fixture(1, 1, "FT", 2, 1),
        make_fixture(2, 2, "NS"),
        make_fixture(3, 34, "NS"),
    )

    get_dashboard = Mock(return_value=dashboard)

    monkeypatch.setattr(
        fixture_route.dashboard_service,
        "get_dashboard",
        get_dashboard,
    )

    return get_dashboard


def test_fixture_page(
    mock_dashboard: Mock,
) -> None:
    """Verify successful fixture page rendering."""
    with TestClient(app) as client:
        response = client.get("/fixtures")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert 'lang="nl"' in response.text
    assert "Wedstrijdcentrum" in response.text

    mock_dashboard.assert_called_once_with(
        force_refresh=False,
    )


def test_default_matchweek(
    mock_dashboard: Mock,
) -> None:
    """Verify the earliest upcoming matchweek is selected."""
    with TestClient(app) as client:
        response = client.get("/fixtures")

    assert response.status_code == 200
    assert "Home Club 2" in response.text
    assert "Away Club 2" in response.text
    assert "Home Club 1" not in response.text
    assert "Home Club 3" not in response.text


def test_first_matchweek(
    mock_dashboard: Mock,
) -> None:
    """Verify completed fixtures in the first matchweek."""
    with TestClient(app) as client:
        response = client.get("/fixtures?matchweek=1")

    assert response.status_code == 200
    assert "Home Club 1" in response.text
    assert "Away Club 1" in response.text
    assert "Afgelopen" in response.text
    assert "Home Club 2" not in response.text


def test_final_matchweek(
    mock_dashboard: Mock,
) -> None:
    """Verify upcoming fixtures in the final matchweek."""
    with TestClient(app) as client:
        response = client.get("/fixtures?matchweek=34")

    assert response.status_code == 200
    assert "Home Club 3" in response.text
    assert "Away Club 3" in response.text
    assert "Gepland" in response.text
    assert "Home Club 1" not in response.text


def test_local_kickoff_time(
    mock_dashboard: Mock,
) -> None:
    """Verify UTC kickoff conversion to Amsterdam time."""
    with TestClient(app) as client:
        response = client.get("/fixtures?matchweek=2")

    assert response.status_code == 200
    assert "20:00" in response.text


def test_fixture_page_refresh(
    mock_dashboard: Mock,
) -> None:
    """Verify refresh preserves the selected matchweek."""
    with TestClient(app) as client:
        response = client.get(
            "/fixtures?matchweek=34&refresh=true",
        )

    assert response.status_code == 200
    assert "Home Club 3" in response.text

    mock_dashboard.assert_called_once_with(
        force_refresh=True,
    )


def test_completed_season(
    mock_dashboard: Mock,
) -> None:
    """Select the final matchweek when all matches finished."""
    mock_dashboard.return_value = make_dashboard(
        make_fixture(1, 1, "FT", 2, 0),
        make_fixture(2, 34, "FT", 1, 1),
    )

    with TestClient(app) as client:
        response = client.get("/fixtures")

    assert response.status_code == 200
    assert "Home Club 2" in response.text
    assert "Home Club 1" not in response.text


def test_empty_season(
    mock_dashboard: Mock,
) -> None:
    """Verify rendering when no fixtures are available."""
    mock_dashboard.return_value = make_dashboard()

    with TestClient(app) as client:
        response = client.get("/fixtures")

    assert response.status_code == 200
    assert "Geen speelronde beschikbaar" in response.text


@pytest.mark.parametrize(
    "matchweek",
    ["0", "-1", "invalid"],
)
def test_invalid_matchweek(
    mock_dashboard: Mock,
    matchweek: str,
) -> None:
    """Reject invalid matchweek query parameters."""
    with TestClient(app) as client:
        response = client.get(
            "/fixtures",
            params={"matchweek": matchweek},
        )

    assert response.status_code == 422

    mock_dashboard.assert_not_called()


def test_unavailable_matchweek(
    mock_dashboard: Mock,
) -> None:
    """Verify an unavailable matchweek returns HTTP 404."""
    with TestClient(app) as client:
        response = client.get("/fixtures?matchweek=99")

    assert response.status_code == 404
    assert "De geselecteerde speelronde is niet beschikbaar." in response.text


@pytest.mark.parametrize(
    "error",
    [
        FootballAPIError("Provider unavailable."),
        RuntimeError("Configuration unavailable."),
    ],
)
def test_fixture_provider_unavailable(
    mock_dashboard: Mock,
    error: Exception,
) -> None:
    """Verify graceful provider failure handling."""
    mock_dashboard.side_effect = error

    with TestClient(app) as client:
        response = client.get("/fixtures")

    assert response.status_code == 503
    assert (
        "Wedstrijdgegevens zijn tijdelijk niet beschikbaar." in response.text
    )
    assert str(error) not in response.text


def test_english_fixture_page(
    mock_dashboard: Mock,
) -> None:
    """Verify English fixture page localization."""
    with TestClient(app) as client:
        client.cookies.set("aegis_language", "en")

        response = client.get("/fixtures?matchweek=2")

    assert response.status_code == 200
    assert 'lang="en"' in response.text
    assert "Match Centre" in response.text
    assert "Scheduled" in response.text


def test_unsupported_language(
    mock_dashboard: Mock,
) -> None:
    """Verify fallback to the default Dutch language."""
    with TestClient(app) as client:
        client.cookies.set("aegis_language", "unknown")

        response = client.get("/fixtures")

    assert response.status_code == 200
    assert 'lang="nl"' in response.text
    assert "Wedstrijdcentrum" in response.text


def test_english_provider_error(
    mock_dashboard: Mock,
) -> None:
    """Verify provider errors respect the language choice."""
    mock_dashboard.side_effect = FootballAPIError("Provider unavailable.")

    with TestClient(app) as client:
        client.cookies.set("aegis_language", "en")

        response = client.get("/fixtures")

    assert response.status_code == 503
    assert "Fixture data is temporarily unavailable." in response.text
