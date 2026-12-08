"""Tests for the AEGIS Football Intelligence application."""

from fastapi.testclient import TestClient

from backend.main import APP_NAME, APP_VERSION, app

client = TestClient(app)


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
