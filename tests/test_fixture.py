"""Tests for football fixture models and services."""

from datetime import UTC, datetime
from typing import Any
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from backend.models.fixture import MatchScore
from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)
from backend.services.fixture import FixtureIntelligenceService


@pytest.fixture
def fixture_record() -> dict[str, Any]:
    """Return a synthetic completed football fixture."""
    return {
        "fixture": {
            "id": 1001,
            "referee": "Test Referee",
            "date": "2026-08-07T18:00:00+00:00",
            "venue": {
                "id": 101,
                "name": "Test Stadium",
                "city": "Test City",
            },
            "status": {
                "short": "FT",
                "long": "Match Finished",
                "elapsed": 90,
                "extra": 4,
            },
        },
        "league": {
            "id": 88,
            "name": "Test Competition",
            "season": 2026,
            "round": "Regular Season - 1",
        },
        "teams": {
            "home": {
                "id": 10,
                "name": "Test Club A",
                "winner": True,
            },
            "away": {
                "id": 20,
                "name": "Test Club B",
                "winner": False,
            },
        },
        "goals": {
            "home": 3,
            "away": 1,
        },
        "score": {
            "halftime": {"home": 1, "away": 0},
            "fulltime": {"home": 3, "away": 1},
            "extratime": {"home": None, "away": None},
            "penalty": {"home": None, "away": None},
        },
    }


@pytest.fixture
def client() -> Mock:
    """Return a mocked API-Football client."""
    return Mock(spec=APIFootballClient)


def test_get_fixtures(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Retrieve and validate a completed fixture."""
    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)
    fixtures = service.get_fixtures(88, 2026)

    assert len(fixtures) == 1

    fixture = fixtures[0]

    assert fixture.fixture_id == 1001
    assert fixture.competition_id == 88
    assert fixture.season == 2026
    assert fixture.matchweek == 1
    assert fixture.home_team.name == "Test Club A"
    assert fixture.away_team.name == "Test Club B"
    assert fixture.status.is_completed
    assert fixture.goals.total_goals == 4
    assert fixture.result == "HOME_WIN"
    assert fixture.score.halftime.home == 1
    assert fixture.score.halftime.away == 0
    assert fixture.venue.name == "Test Stadium"

    client.get.assert_called_once_with(
        "/fixtures",
        params={
            "league": 88,
            "season": 2026,
        },
    )


def test_get_snapshot(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Retrieve a structured fixture snapshot."""
    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)
    snapshot = service.get_snapshot(88, 2026)

    assert snapshot.fixture_count == 1
    assert len(snapshot.completed_fixtures) == 1
    assert not snapshot.upcoming_fixtures
    assert not snapshot.live_fixtures
    assert snapshot.matchweeks == (1,)
    assert snapshot.source == "API-Football"
    assert snapshot.retrieved_at.tzinfo == UTC


def test_upcoming_fixture(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Preserve unknown scores for upcoming fixtures."""
    fixture_record["fixture"]["status"] = {
        "short": "NS",
        "long": "Not Started",
        "elapsed": None,
        "extra": None,
    }

    fixture_record["fixture"]["referee"] = None
    fixture_record["fixture"]["venue"]["id"] = None
    fixture_record["teams"]["home"]["winner"] = None
    fixture_record["teams"]["away"]["winner"] = None

    fixture_record["goals"] = {
        "home": None,
        "away": None,
    }

    for period in fixture_record["score"]:
        fixture_record["score"][period] = {
            "home": None,
            "away": None,
        }

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)
    snapshot = service.get_snapshot(88, 2026)

    fixture = snapshot.fixtures[0]

    assert fixture.status.is_upcoming
    assert not fixture.status.is_completed
    assert fixture.goals.home is None
    assert fixture.goals.away is None
    assert fixture.goals.total_goals is None
    assert not fixture.goals.is_available
    assert fixture.result is None
    assert fixture.referee is None
    assert fixture.venue.venue_id is None
    assert len(snapshot.upcoming_fixtures) == 1


@pytest.mark.parametrize(
    ("home", "away", "expected"),
    [
        (3, 1, "HOME_WIN"),
        (1, 3, "AWAY_WIN"),
        (2, 2, "DRAW"),
        (0, 0, "DRAW"),
    ],
)
def test_fixture_result(
    client: Mock,
    fixture_record: dict[str, Any],
    home: int,
    away: int,
    expected: str,
) -> None:
    """Classify completed match outcomes."""
    fixture_record["goals"] = {
        "home": home,
        "away": away,
    }

    fixture_record["score"]["fulltime"] = {
        "home": home,
        "away": away,
    }

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)
    fixture = service.get_fixtures(88, 2026)[0]

    assert fixture.result == expected


def test_live_fixture(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Identify a live fixture without a final result."""
    fixture_record["fixture"]["status"] = {
        "short": "2H",
        "long": "Second Half",
        "elapsed": 65,
    }

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)
    snapshot = service.get_snapshot(88, 2026)

    assert len(snapshot.live_fixtures) == 1
    assert not snapshot.completed_fixtures
    assert snapshot.fixtures[0].result is None


def test_duplicate_fixture_identifiers(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Reject duplicate fixture identifiers."""
    client.get.return_value = {
        "response": [
            fixture_record,
            fixture_record,
        ],
    }

    service = FixtureIntelligenceService(client)

    with pytest.raises(
        FootballAPIError,
        match="Duplicate fixture identifiers",
    ):
        service.get_fixtures(88, 2026)


def test_unexpected_competition(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Reject fixtures from another competition."""
    fixture_record["league"]["id"] = 999

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)

    with pytest.raises(
        FootballAPIError,
        match="Unexpected fixture competition or season",
    ):
        service.get_fixtures(88, 2026)


def test_unexpected_season(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Reject fixtures from another season."""
    fixture_record["league"]["season"] = 2025

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)

    with pytest.raises(
        FootballAPIError,
        match="Unexpected fixture competition or season",
    ):
        service.get_fixtures(88, 2026)


def test_identical_teams(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Reject fixtures containing identical teams."""
    fixture_record["teams"]["away"]["id"] = 10

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)

    with pytest.raises(
        FootballAPIError,
        match="Fixture contains identical teams",
    ):
        service.get_fixtures(88, 2026)


def test_invalid_response(client: Mock) -> None:
    """Reject an invalid fixture response."""
    client.get.return_value = {
        "response": {},
    }

    service = FixtureIntelligenceService(client)

    with pytest.raises(
        FootballAPIError,
        match="Invalid fixture response",
    ):
        service.get_fixtures(88, 2026)


def test_invalid_fixture_data(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Reject a fixture with missing required data."""
    del fixture_record["teams"]

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)

    with pytest.raises(
        FootballAPIError,
        match="Invalid fixture data",
    ):
        service.get_fixtures(88, 2026)


def test_empty_fixture_snapshot(client: Mock) -> None:
    """Support a competition without available fixtures."""
    client.get.return_value = {
        "response": [],
    }

    service = FixtureIntelligenceService(client)
    snapshot = service.get_snapshot(88, 2026)

    assert snapshot.fixture_count == 0
    assert not snapshot.matchweeks
    assert not snapshot.completed_fixtures


def test_naive_kickoff(
    client: Mock,
    fixture_record: dict[str, Any],
) -> None:
    """Reject kickoff information without a timezone."""
    fixture_record["fixture"]["date"] = datetime(
        2026,
        8,
        7,
        18,
        0,
    ).isoformat()

    client.get.return_value = {
        "response": [fixture_record],
    }

    service = FixtureIntelligenceService(client)

    with pytest.raises(
        FootballAPIError,
        match="Invalid fixture data",
    ):
        service.get_fixtures(88, 2026)


def test_negative_score() -> None:
    """Reject negative goal values."""
    with pytest.raises(ValidationError):
        MatchScore(home=-1, away=0)


def test_zero_score() -> None:
    """Preserve a valid scoreless result."""
    score = MatchScore(home=0, away=0)

    assert score.is_available
    assert score.total_goals == 0


def test_missing_score() -> None:
    """Distinguish unknown scores from zero goals."""
    score = MatchScore(home=None, away=None)

    assert not score.is_available
    assert score.total_goals is None
