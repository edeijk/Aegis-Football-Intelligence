"""Football competition data models."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CompetitionInfo(BaseModel):
    """Football competition and season information."""

    model_config = ConfigDict(frozen=True)

    competition_id: int = Field(gt=0)
    name: str = Field(min_length=1)
    country: str = Field(min_length=1)
    season: int = Field(ge=1900)
    season_start: date
    season_end: date
    current: bool
    logo_url: str | None = None


class StandingEntry(BaseModel):
    """Team performance within a competition."""

    model_config = ConfigDict(frozen=True)

    rank: int = Field(gt=0)
    team_id: int = Field(gt=0)
    team_name: str = Field(min_length=1)
    team_logo: str | None = None
    played: int = Field(ge=0)
    won: int = Field(ge=0)
    drawn: int = Field(ge=0)
    lost: int = Field(ge=0)
    goals_for: int = Field(ge=0)
    goals_against: int = Field(ge=0)
    goal_difference: int
    points: int
    form: str | None = None

    @property
    def points_per_game(self) -> float | None:
        """Return average points per played match."""
        if self.played == 0:
            return None

        return self.points / self.played


class CompetitionSnapshot(BaseModel):
    """Validated competition information and standings."""

    model_config = ConfigDict(frozen=True)

    competition: CompetitionInfo
    standings: tuple[StandingEntry, ...]
    retrieved_at: datetime
    source: str = "API-Football"

    @property
    def team_count(self) -> int:
        """Return the number of teams in the standings."""
        return len(self.standings)

    @property
    def leader(self) -> StandingEntry | None:
        """Return the current competition leader."""
        if not self.standings:
            return None

        return min(
            self.standings,
            key=lambda entry: entry.rank,
        )
