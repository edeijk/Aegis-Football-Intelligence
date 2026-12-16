"""Tests for competition intelligence."""

from datetime import date
from typing import Any
from unittest.mock import Mock

import pytest

from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)
from backend.services.competition import CompetitionService


@pytest.fixture
def competition_payload() -> dict[str, Any]:
    """Return synthetic competition information."""
    return {
        "response": [
            {
                "league": {
                    "id": 88,
                    "name": "Eredivisie",
                    "logo": None,
                },
                "country": {
                    "name": "Netherlands",
                },
                "seasons": [
                    {
                        "year": 2026,
                        "start": "2026-08-07",
                        "end": "2027-05-23",
                        "current": True,
                    },
                ],
            },
        ],
    }


@pytest.fixture
def standings_payload() -> dict[str, Any]:
    """Return synthetic competition standings."""
    return {
        "response": [
            {
                "league": {
                    "id": 88,
                    "season": 2026,
                    "standings": [
                        [
                            {
                                "rank": 1,
                                "team": {
                                    "id": 1001,
                                    "name": "Synthetic FC",
                                    "logo": None,
                                },
                                "all": {
                                    "played": 10,
                                    "win": 7,
                                    "draw": 2,
                                    "lose": 1,
                                    "goals": {
                                        "for": 22,
                                        "against": 8,
                                    },
                                },
                                "goalsDiff": 14,
                                "points": 23,
                                "form": "WWDWL",
                            },
                        ],
                    ],
                },
            },
        ],
    }


@pytest.fixture
def client() -> Mock:
    """Return a mocked football API client."""
    return Mock(spec=APIFootballClient)


def test_get_competition(
    client: Mock,
    competition_payload: dict[str, Any],
) -> None:
    """Verify competition data conversion."""
    client.get.return_value = competition_payload
    service = CompetitionService(client)

    result = service.get_competition(88, 2026)

    assert result.competition_id == 88
    assert result.name == "Eredivisie"
    assert result.country == "Netherlands"
    assert result.season == 2026
    assert result.season_start == date(2026, 8, 7)
    assert result.current is True

    client.get.assert_called_once_with(
        "/leagues",
        params={"id": 88, "season": 2026},
    )


def test_get_standings(
    client: Mock,
    standings_payload: dict[str, Any],
) -> None:
    """Verify standings data conversion."""
    client.get.return_value = standings_payload
    service = CompetitionService(client)

    result = service.get_standings(88, 2026)

    assert len(result) == 1

    entry = result[0]

    assert entry.rank == 1
    assert entry.team_name == "Synthetic FC"
    assert entry.played == 10
    assert entry.won == 7
    assert entry.drawn == 2
    assert entry.lost == 1
    assert entry.goals_for == 22
    assert entry.goals_against == 8
    assert entry.goal_difference == 14
    assert entry.points == 23
    assert entry.form == "WWDWL"
    assert entry.points_per_game == pytest.approx(2.3)

    client.get.assert_called_once_with(
        "/standings",
        params={"league": 88, "season": 2026},
    )


def test_get_snapshot(
    client: Mock,
    competition_payload: dict[str, Any],
    standings_payload: dict[str, Any],
) -> None:
    """Verify the complete competition snapshot."""
    client.get.side_effect = [
        competition_payload,
        standings_payload,
    ]

    service = CompetitionService(client)
    snapshot = service.get_snapshot(88, 2026)

    assert snapshot.competition.name == "Eredivisie"
    assert snapshot.team_count == 1
    assert snapshot.source == "API-Football"
    assert snapshot.retrieved_at.tzinfo is not None
    assert snapshot.leader is not None
    assert snapshot.leader.points == 23
    assert client.get.call_count == 2


def test_empty_response(client: Mock) -> None:
    """Verify rejection of missing competition records."""
    client.get.return_value = {"response": []}
    service = CompetitionService(client)

    with pytest.raises(
        FootballAPIError,
        match="Expected one competition record",
    ):
        service.get_competition(88, 2026)


def test_invalid_competition(
    client: Mock,
    competition_payload: dict[str, Any],
) -> None:
    """Verify rejection of incomplete competition data."""
    del competition_payload["response"][0]["league"]

    client.get.return_value = competition_payload
    service = CompetitionService(client)

    with pytest.raises(
        FootballAPIError,
        match="Invalid competition data",
    ):
        service.get_competition(88, 2026)


def test_invalid_standings(
    client: Mock,
    standings_payload: dict[str, Any],
) -> None:
    """Verify rejection of incomplete standings data."""
    entry = standings_payload["response"][0]["league"]["standings"][0][0]

    del entry["points"]

    client.get.return_value = standings_payload
    service = CompetitionService(client)

    with pytest.raises(
        FootballAPIError,
        match="Invalid standings data",
    ):
        service.get_standings(88, 2026)


def test_empty_standings(
    client: Mock,
    competition_payload: dict[str, Any],
    standings_payload: dict[str, Any],
) -> None:
    """Verify handling of an empty standings table."""
    standings_payload["response"][0]["league"]["standings"] = [[]]

    client.get.side_effect = [
        competition_payload,
        standings_payload,
    ]

    service = CompetitionService(client)
    snapshot = service.get_snapshot(88, 2026)

    assert snapshot.team_count == 0
    assert snapshot.leader is None


def test_duplicate_standings(
    client: Mock,
    standings_payload: dict[str, Any],
) -> None:
    """Verify rejection of duplicate team entries."""
    entries = standings_payload["response"][0]["league"]["standings"][0]

    entries.append(entries[0].copy())

    client.get.return_value = standings_payload
    service = CompetitionService(client)

    with pytest.raises(
        FootballAPIError,
        match="Duplicate standings entries",
    ):
        service.get_standings(88, 2026)


def test_provider_failure(client: Mock) -> None:
    """Verify propagation of provider failures."""
    client.get.side_effect = FootballAPIError("Connection failed.")

    service = CompetitionService(client)

    with pytest.raises(
        FootballAPIError,
        match="Connection failed",
    ):
        service.get_snapshot(88, 2026)
