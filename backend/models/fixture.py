"""Validated football fixture data models."""

from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class FixtureTeam(BaseModel):
    """Team participating in a football fixture."""

    model_config = ConfigDict(frozen=True)

    team_id: int = Field(gt=0)
    name: str = Field(min_length=1)
    logo_url: str | None = None
    winner: bool | None = None


class FixtureVenue(BaseModel):
    """Venue information for a football fixture."""

    model_config = ConfigDict(frozen=True)

    venue_id: int | None = Field(default=None, gt=0)
    name: str | None = None
    city: str | None = None


class FixtureStatus(BaseModel):
    """Current operational status of a fixture."""

    model_config = ConfigDict(frozen=True)

    short: str = Field(min_length=1)
    long: str = Field(min_length=1)
    elapsed: int | None = Field(default=None, ge=0)
    extra: int | None = Field(default=None, ge=0)

    @property
    def is_completed(self) -> bool:
        """Return whether the fixture finished normally."""
        return self.short in {"FT", "AET", "PEN"}

    @property
    def is_upcoming(self) -> bool:
        """Return whether the fixture has not started."""
        return self.short in {"NS", "TBD"}

    @property
    def is_live(self) -> bool:
        """Return whether the fixture is in progress."""
        return self.short in {
            "1H",
            "HT",
            "2H",
            "ET",
            "BT",
            "P",
            "LIVE",
        }


class MatchScore(BaseModel):
    """Home and away goals for a match period."""

    model_config = ConfigDict(frozen=True)

    home: int | None = Field(default=None, ge=0)
    away: int | None = Field(default=None, ge=0)

    @property
    def is_available(self) -> bool:
        """Return whether both scores are available."""
        return self.home is not None and self.away is not None

    @property
    def total_goals(self) -> int | None:
        """Return total goals when both scores are available."""
        if self.home is None or self.away is None:
            return None

        return self.home + self.away


class FixtureScore(BaseModel):
    """Score information for individual match periods."""

    model_config = ConfigDict(frozen=True)

    halftime: MatchScore
    fulltime: MatchScore
    extratime: MatchScore
    penalty: MatchScore


class Fixture(BaseModel):
    """Validated football fixture."""

    model_config = ConfigDict(frozen=True)

    fixture_id: int = Field(gt=0)
    competition_id: int = Field(gt=0)
    competition_name: str = Field(min_length=1)
    season: int = Field(ge=1900)
    round_name: str = Field(min_length=1)

    kickoff: datetime
    referee: str | None = None

    venue: FixtureVenue
    status: FixtureStatus

    home_team: FixtureTeam
    away_team: FixtureTeam

    goals: MatchScore
    score: FixtureScore

    @field_validator("kickoff")
    @classmethod
    def validate_kickoff(
        cls,
        value: datetime,
    ) -> datetime:
        """Require timezone-aware kickoff information."""
        if value.utcoffset() is None:
            raise ValueError("Kickoff must include a timezone.")

        return value

    @property
    def matchweek(self) -> int | None:
        """Extract a regular-season matchweek number."""
        prefix = "Regular Season - "

        if not self.round_name.startswith(prefix):
            return None

        value = self.round_name.removeprefix(prefix)

        if not value.isascii() or not value.isdecimal():
            return None

        number = int(value)

        return number if number > 0 else None

    @property
    def result(self) -> str | None:
        """Return the completed match goal-based outcome."""
        if not self.status.is_completed:
            return None

        home = self.goals.home
        away = self.goals.away

        if home is None or away is None:
            return None

        if home > away:
            return "HOME_WIN"

        if away > home:
            return "AWAY_WIN"

        return "DRAW"


class FixtureSnapshot(BaseModel):
    """Validated collection of competition fixtures."""

    model_config = ConfigDict(frozen=True)

    competition_id: int = Field(gt=0)
    season: int = Field(ge=1900)
    fixtures: tuple[Fixture, ...]
    retrieved_at: datetime
    source: str = "API-Football"

    @property
    def fixture_count(self) -> int:
        """Return the total number of fixtures."""
        return len(self.fixtures)

    @property
    def completed_fixtures(self) -> tuple[Fixture, ...]:
        """Return completed fixtures."""
        return tuple(
            fixture for fixture in self.fixtures if fixture.status.is_completed
        )

    @property
    def upcoming_fixtures(self) -> tuple[Fixture, ...]:
        """Return fixtures that have not started."""
        return tuple(
            fixture for fixture in self.fixtures if fixture.status.is_upcoming
        )

    @property
    def live_fixtures(self) -> tuple[Fixture, ...]:
        """Return fixtures currently in progress."""
        return tuple(
            fixture for fixture in self.fixtures if fixture.status.is_live
        )

    @property
    def matchweeks(self) -> tuple[int, ...]:
        """Return available regular-season matchweeks."""
        weeks = {
            week
            for fixture in self.fixtures
            if (week := fixture.matchweek) is not None
        }

        return tuple(sorted(weeks))
