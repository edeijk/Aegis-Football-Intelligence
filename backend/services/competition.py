"""Football competition intelligence service."""

from datetime import UTC, datetime
from typing import Any

from pydantic import ValidationError

from backend.models.competition import (
    CompetitionInfo,
    CompetitionSnapshot,
    StandingEntry,
)
from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)


class CompetitionService:
    """Retrieve and validate football competition data."""

    def __init__(
        self,
        client: APIFootballClient,
    ) -> None:
        """Initialize the competition service."""
        self._client = client

    def get_competition(
        self,
        competition_id: int,
        season: int,
    ) -> CompetitionInfo:
        """Retrieve competition and season information."""
        payload = self._client.get(
            "/leagues",
            params={
                "id": competition_id,
                "season": season,
            },
        )

        record = self._single_record(payload)

        try:
            league = record["league"]
            country = record["country"]

            season_data = next(
                item for item in record["seasons"] if item["year"] == season
            )

            if league["id"] != competition_id:
                raise FootballAPIError("Unexpected competition identifier.")

            return CompetitionInfo(
                competition_id=league["id"],
                name=league["name"],
                country=country["name"],
                season=season_data["year"],
                season_start=season_data["start"],
                season_end=season_data["end"],
                current=season_data["current"],
                logo_url=league.get("logo"),
            )

        except (
            KeyError,
            TypeError,
            AttributeError,
            StopIteration,
            ValidationError,
        ):
            raise FootballAPIError("Invalid competition data.") from None

    def get_standings(
        self,
        competition_id: int,
        season: int,
    ) -> tuple[StandingEntry, ...]:
        """Retrieve validated competition standings."""
        payload = self._client.get(
            "/standings",
            params={
                "league": competition_id,
                "season": season,
            },
        )

        record = self._single_record(payload)

        try:
            league = record["league"]

            if league["id"] != competition_id or league["season"] != season:
                raise FootballAPIError(
                    "Unexpected standings competition or season."
                )

            groups = league["standings"]

            if not isinstance(groups, list) or len(groups) != 1:
                raise FootballAPIError("Expected a single standings group.")

            entries = groups[0]

            if not isinstance(entries, list):
                raise FootballAPIError("Invalid standings entries.")

            standings = tuple(
                sorted(
                    (self._parse_standing(entry) for entry in entries),
                    key=lambda entry: entry.rank,
                )
            )

            team_ids = {entry.team_id for entry in standings}

            ranks = {entry.rank for entry in standings}

            if len(team_ids) != len(standings) or len(ranks) != len(standings):
                raise FootballAPIError("Duplicate standings entries.")

            return standings

        except (
            KeyError,
            TypeError,
            AttributeError,
            ValidationError,
        ):
            raise FootballAPIError("Invalid standings data.") from None

    def get_snapshot(
        self,
        competition_id: int,
        season: int,
    ) -> CompetitionSnapshot:
        """Retrieve a complete competition snapshot."""
        competition = self.get_competition(
            competition_id,
            season,
        )

        standings = self.get_standings(
            competition_id,
            season,
        )

        return CompetitionSnapshot(
            competition=competition,
            standings=standings,
            retrieved_at=datetime.now(UTC),
        )

    @staticmethod
    def _single_record(
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Validate a single-record API response."""
        records = payload.get("response")

        if (
            not isinstance(records, list)
            or len(records) != 1
            or not isinstance(records[0], dict)
        ):
            raise FootballAPIError("Expected one competition record.")

        return records[0]

    @staticmethod
    def _parse_standing(
        entry: dict[str, Any],
    ) -> StandingEntry:
        """Convert provider data into a standings entry."""
        team = entry["team"]
        totals = entry["all"]
        goals = totals["goals"]

        return StandingEntry(
            rank=entry["rank"],
            team_id=team["id"],
            team_name=team["name"],
            team_logo=team.get("logo"),
            played=totals["played"],
            won=totals["win"],
            drawn=totals["draw"],
            lost=totals["lose"],
            goals_for=goals["for"],
            goals_against=goals["against"],
            goal_difference=entry["goalsDiff"],
            points=entry["points"],
            form=entry.get("form"),
        )
