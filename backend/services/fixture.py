"""Football fixture intelligence service."""

from datetime import UTC, datetime
from typing import Any

from pydantic import ValidationError

from backend.models.fixture import (
    Fixture,
    FixtureScore,
    FixtureSnapshot,
    FixtureStatus,
    FixtureTeam,
    FixtureVenue,
    MatchScore,
)
from backend.providers.api_football import (
    APIFootballClient,
    FootballAPIError,
)


class FixtureIntelligenceService:
    """Retrieve and validate football fixture data."""

    def __init__(
        self,
        client: APIFootballClient,
    ) -> None:
        """Initialize the fixture intelligence service."""
        self._client = client

    def get_fixtures(
        self,
        competition_id: int,
        season: int,
    ) -> tuple[Fixture, ...]:
        """Retrieve validated competition fixtures."""
        payload = self._client.get(
            "/fixtures",
            params={
                "league": competition_id,
                "season": season,
            },
        )

        records = payload.get("response")

        if not isinstance(records, list):
            raise FootballAPIError("Invalid fixture response.")

        try:
            fixtures = tuple(
                sorted(
                    (self._parse_fixture(record) for record in records),
                    key=lambda fixture: (
                        fixture.kickoff,
                        fixture.fixture_id,
                    ),
                )
            )

            for fixture in fixtures:
                if (
                    fixture.competition_id != competition_id
                    or fixture.season != season
                ):
                    raise FootballAPIError(
                        "Unexpected fixture competition or season."
                    )

                if fixture.home_team.team_id == fixture.away_team.team_id:
                    raise FootballAPIError("Fixture contains identical teams.")

            fixture_ids = {fixture.fixture_id for fixture in fixtures}

            if len(fixture_ids) != len(fixtures):
                raise FootballAPIError("Duplicate fixture identifiers.")

            return fixtures

        except (
            KeyError,
            TypeError,
            AttributeError,
            ValidationError,
        ):
            raise FootballAPIError("Invalid fixture data.") from None

    def get_snapshot(
        self,
        competition_id: int,
        season: int,
    ) -> FixtureSnapshot:
        """Retrieve a complete fixture snapshot."""
        fixtures = self.get_fixtures(
            competition_id,
            season,
        )

        return FixtureSnapshot(
            competition_id=competition_id,
            season=season,
            fixtures=fixtures,
            retrieved_at=datetime.now(UTC),
        )

    @staticmethod
    def _parse_team(
        record: dict[str, Any],
    ) -> FixtureTeam:
        """Convert provider data into a fixture team."""
        return FixtureTeam(
            team_id=record["id"],
            name=record["name"],
            logo_url=record.get("logo"),
            winner=record.get("winner"),
        )

    @staticmethod
    def _parse_score(
        record: dict[str, Any],
    ) -> MatchScore:
        """Convert provider data into a match score."""
        return MatchScore(
            home=record["home"],
            away=record["away"],
        )

    @classmethod
    def _parse_fixture(
        cls,
        record: dict[str, Any],
    ) -> Fixture:
        """Convert provider data into a validated fixture."""
        fixture = record["fixture"]
        league = record["league"]
        teams = record["teams"]
        venue = fixture["venue"]
        status = fixture["status"]
        score = record["score"]

        return Fixture(
            fixture_id=fixture["id"],
            competition_id=league["id"],
            competition_name=league["name"],
            season=league["season"],
            round_name=league["round"],
            kickoff=fixture["date"],
            referee=fixture.get("referee"),
            venue=FixtureVenue(
                venue_id=venue.get("id"),
                name=venue.get("name"),
                city=venue.get("city"),
            ),
            status=FixtureStatus(
                short=status["short"],
                long=status["long"],
                elapsed=status.get("elapsed"),
                extra=status.get("extra"),
            ),
            home_team=cls._parse_team(teams["home"]),
            away_team=cls._parse_team(teams["away"]),
            goals=cls._parse_score(record["goals"]),
            score=FixtureScore(
                halftime=cls._parse_score(score["halftime"]),
                fulltime=cls._parse_score(score["fulltime"]),
                extratime=cls._parse_score(score["extratime"]),
                penalty=cls._parse_score(score["penalty"]),
            ),
        )
