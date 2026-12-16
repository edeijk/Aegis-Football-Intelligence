"""Validate live fixture data and competition consistency."""

from collections import Counter
from dataclasses import dataclass

from backend.core.config import load_settings
from backend.models.competition import CompetitionSnapshot
from backend.models.fixture import FixtureSnapshot
from backend.providers.api_football import APIFootballClient
from backend.services.competition import CompetitionService
from backend.services.fixture import FixtureIntelligenceService

COMPETITION_ID = 88
SEASON = 2026

EXPECTED_TEAMS = 18
EXPECTED_MATCHWEEKS = 34
EXPECTED_FIXTURES = 306
EXPECTED_FIXTURES_PER_WEEK = 9


@dataclass
class TeamTotals:
    """Calculated team performance totals."""

    played: int = 0
    won: int = 0
    drawn: int = 0
    lost: int = 0
    goals_for: int = 0
    goals_against: int = 0

    @property
    def points(self) -> int:
        """Calculate points from match results."""
        return self.won * 3 + self.drawn

    def add_match(
        self,
        goals_for: int,
        goals_against: int,
    ) -> None:
        """Update team totals using a completed match."""
        self.played += 1
        self.goals_for += goals_for
        self.goals_against += goals_against

        if goals_for > goals_against:
            self.won += 1

        elif goals_for < goals_against:
            self.lost += 1

        else:
            self.drawn += 1


def print_check(
    description: str,
    passed: bool,
) -> None:
    """Print a validation result."""
    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {description}")


def validate_schedule(
    snapshot: FixtureSnapshot,
) -> bool:
    """Validate regular-season schedule completeness."""
    fixtures = snapshot.fixtures

    fixture_ids = {fixture.fixture_id for fixture in fixtures}

    home_counts = Counter(fixture.home_team.team_id for fixture in fixtures)

    away_counts = Counter(fixture.away_team.team_id for fixture in fixtures)

    team_ids = set(home_counts) | set(away_counts)

    matchweek_counts = Counter(fixture.matchweek for fixture in fixtures)

    team_pairs = Counter(
        (
            fixture.home_team.team_id,
            fixture.away_team.team_id,
        )
        for fixture in fixtures
    )

    expected_team_matches = EXPECTED_TEAMS - 1

    checks = [
        (
            "Expected fixture count",
            snapshot.fixture_count == EXPECTED_FIXTURES,
        ),
        (
            "Unique fixture identifiers",
            len(fixture_ids) == snapshot.fixture_count,
        ),
        (
            "Expected team count",
            len(team_ids) == EXPECTED_TEAMS,
        ),
        (
            "Expected matchweeks",
            snapshot.matchweeks == tuple(range(1, EXPECTED_MATCHWEEKS + 1)),
        ),
        (
            "Nine fixtures per matchweek",
            len(matchweek_counts) == EXPECTED_MATCHWEEKS
            and all(
                count == EXPECTED_FIXTURES_PER_WEEK
                for count in matchweek_counts.values()
            ),
        ),
        (
            "Seventeen home fixtures per club",
            len(home_counts) == EXPECTED_TEAMS
            and all(
                count == expected_team_matches
                for count in home_counts.values()
            ),
        ),
        (
            "Seventeen away fixtures per club",
            len(away_counts) == EXPECTED_TEAMS
            and all(
                count == expected_team_matches
                for count in away_counts.values()
            ),
        ),
        (
            "Unique home-away team combinations",
            len(team_pairs) == EXPECTED_FIXTURES
            and all(count == 1 for count in team_pairs.values()),
        ),
    ]

    print("\nSCHEDULE VALIDATION")
    print("-" * 65)

    for description, passed in checks:
        print_check(description, passed)

    print(f"\nUnique teams: {len(team_ids)}")
    print(f"Unique fixture IDs: {len(fixture_ids)}")
    print(f"Matchweeks: {len(snapshot.matchweeks)}")

    return all(passed for _, passed in checks)


def calculate_team_totals(
    snapshot: FixtureSnapshot,
) -> tuple[dict[int, TeamTotals], int]:
    """Calculate team totals from completed fixtures."""
    totals: dict[int, TeamTotals] = {}
    missing_scores = 0

    for fixture in snapshot.fixtures:
        home_id = fixture.home_team.team_id
        away_id = fixture.away_team.team_id

        home_totals = totals.setdefault(
            home_id,
            TeamTotals(),
        )

        away_totals = totals.setdefault(
            away_id,
            TeamTotals(),
        )

        if not fixture.status.is_completed:
            continue

        home_goals = fixture.goals.home
        away_goals = fixture.goals.away

        if home_goals is None or away_goals is None:
            missing_scores += 1
            continue

        home_totals.add_match(home_goals, away_goals)
        away_totals.add_match(away_goals, home_goals)

    return totals, missing_scores


def print_fixture_summary(
    snapshot: FixtureSnapshot,
) -> None:
    """Print fixture status and result statistics."""
    status_counts = Counter(
        fixture.status.short for fixture in snapshot.fixtures
    )

    result_counts = Counter(
        fixture.result
        for fixture in snapshot.completed_fixtures
        if fixture.result is not None
    )

    known_goals = [
        goals
        for fixture in snapshot.completed_fixtures
        if (goals := fixture.goals.total_goals) is not None
    ]

    print("\nFIXTURE SUMMARY")
    print("-" * 65)

    print(f"Total fixtures: {snapshot.fixture_count}")
    print(f"Completed: {len(snapshot.completed_fixtures)}")
    print(f"Upcoming: {len(snapshot.upcoming_fixtures)}")
    print(f"Live: {len(snapshot.live_fixtures)}")

    print("\nMATCH STATUS DISTRIBUTION")

    for status, count in sorted(status_counts.items()):
        print(f"{status:10} {count:>5}")

    print("\nMATCH RESULTS")

    print(f"Home wins: {result_counts['HOME_WIN']}")
    print(f"Draws: {result_counts['DRAW']}")
    print(f"Away wins: {result_counts['AWAY_WIN']}")
    print(f"Total known goals: {sum(known_goals)}")

    if known_goals:
        average = sum(known_goals) / len(known_goals)

        print(f"Goals per scored match: {average:.2f}")


def reconcile_standings(
    fixture_snapshot: FixtureSnapshot,
    competition_snapshot: CompetitionSnapshot,
) -> bool:
    """Compare calculated team totals with provider standings."""
    totals, missing_scores = calculate_team_totals(
        fixture_snapshot,
    )

    standings = competition_snapshot.standings

    standings_ids = {standing.team_id for standing in standings}

    team_sets_match = set(totals) == standings_ids

    print("\nCROSS-SERVICE DATA RECONCILIATION")
    print("-" * 65)

    print_check("Matching team identifiers", team_sets_match)

    print_check(
        "Completed fixtures have known scores",
        missing_scores == 0,
    )

    print()

    mismatches = 0

    for standing in standings:
        calculated = totals.get(standing.team_id)

        if calculated is None:
            mismatches += 1
            print(f"[FAIL] {standing.team_name}: missing team")
            continue

        comparisons = {
            "played": (calculated.played, standing.played),
            "won": (calculated.won, standing.won),
            "drawn": (calculated.drawn, standing.drawn),
            "lost": (calculated.lost, standing.lost),
            "goals_for": (
                calculated.goals_for,
                standing.goals_for,
            ),
            "goals_against": (
                calculated.goals_against,
                standing.goals_against,
            ),
            "points": (calculated.points, standing.points),
        }

        differences = {
            field: values
            for field, values in comparisons.items()
            if values[0] != values[1]
        }

        if not differences:
            print(f"[PASS] {standing.team_name}")
            continue

        mismatches += 1

        print(f"[FAIL] {standing.team_name}")

        for field, values in differences.items():
            calculated_value, provider_value = values

            print(
                f"    {field}: "
                f"calculated={calculated_value}, "
                f"provider={provider_value}"
            )

    print("\nRECONCILIATION SUMMARY")

    print(f"Teams compared: {len(standings)}")
    print(f"Teams with differences: {mismatches}")
    print(f"Completed matches missing scores: {missing_scores}")

    return team_sets_match and missing_scores == 0 and mismatches == 0


def main() -> None:
    """Execute live fixture and standings validation."""
    settings = load_settings()
    client = APIFootballClient(settings)

    try:
        fixture_service = FixtureIntelligenceService(client)
        competition_service = CompetitionService(client)

        fixture_snapshot = fixture_service.get_snapshot(
            COMPETITION_ID,
            SEASON,
        )

        competition_snapshot = competition_service.get_snapshot(
            COMPETITION_ID,
            SEASON,
        )

        print("=" * 65)
        print("AEGIS FOOTBALL INTELLIGENCE")
        print("LIVE FIXTURE VALIDATION")
        print("=" * 65)

        print(f"\nCompetition: {competition_snapshot.competition.name}")

        print(f"Season: {SEASON}/{SEASON + 1}")
        print(f"Fixture retrieval: {fixture_snapshot.retrieved_at}")
        print(f"Competition retrieval: {competition_snapshot.retrieved_at}")

        schedule_valid = validate_schedule(fixture_snapshot)

        print_fixture_summary(fixture_snapshot)

        reconciliation_valid = reconcile_standings(
            fixture_snapshot,
            competition_snapshot,
        )

        print("\nFINAL VALIDATION")
        print("-" * 65)

        print_check("Schedule validation", schedule_valid)

        print_check(
            "Standings reconciliation",
            reconciliation_valid,
        )

        if not schedule_valid or not reconciliation_valid:
            raise SystemExit(1)

        print("\nLIVE FIXTURE VALIDATION PASSED")

    finally:
        client.close()


if __name__ == "__main__":
    main()
