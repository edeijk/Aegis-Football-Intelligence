"""Tests for the AEGIS Football Intelligence application."""

from fastapi.testclient import TestClient

from backend.core.version import APP_NAME, APP_VERSION
from backend.main import app

client = TestClient(
    app,
    cookies={"aegis_language": "en"},
)


def test_health_endpoint() -> None:
    """Verify that the health endpoint returns valid data."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": APP_NAME,
        "version": APP_VERSION,
    }


def test_homepage() -> None:
    """Verify that the application homepage is available."""
    response = client.get("/")

    assert response.status_code == 200
    assert "Football Intelligence" in response.text
    assert "Desktop Analysis" in response.text
    assert "Pitchside" in response.text
    assert "Training Ground" in response.text
    assert "Presentation" in response.text


def test_stylesheet() -> None:
    """Verify that the application stylesheet is available."""
    response = client.get("/static/css/main.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]


def test_api_documentation() -> None:
    """Verify that the API documentation is available."""
    response = client.get("/docs")

    assert response.status_code == 200


def test_unknown_endpoint() -> None:
    """Verify that unknown endpoints return HTTP 404."""
    response = client.get("/unknown-endpoint")

    assert response.status_code == 404


def test_homepage_competition_navigation() -> None:
    """Verify navigation to the operational competition module."""
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert '<html lang="nl">' in response.text
    assert 'href="/competition"' in response.text
    assert "BESCHIKBAAR" in response.text
    assert "Open competitie" in response.text


def test_homepage_application_version() -> None:
    """Verify that the homepage displays the application version."""
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert f"Build {APP_VERSION}" in response.text


def test_homepage_default_language() -> None:
    """Verify that Dutch is the default application language."""
    with TestClient(app) as local_client:
        response = local_client.get("/")

    assert response.status_code == 200
    assert '<html lang="nl">' in response.text
    assert "Overzicht" in response.text
    assert "Wedstrijdprogramma" in response.text
    assert "Open competitie" in response.text


def test_homepage_english_language() -> None:
    """Verify that English remains available."""
    with TestClient(
        app,
        cookies={"aegis_language": "en"},
    ) as local_client:
        response = local_client.get("/")

    assert response.status_code == 200
    assert '<html lang="en">' in response.text
    assert "Overview" in response.text
    assert "Open Competition" in response.text


def test_homepage_fixture_module() -> None:
    """Verify that the fixture module is operational."""
    with TestClient(app) as local_client:
        response = local_client.get("/")

    assert response.status_code == 200
    assert 'href="/fixtures"' in response.text
    assert "Open wedstrijdprogramma" in response.text
