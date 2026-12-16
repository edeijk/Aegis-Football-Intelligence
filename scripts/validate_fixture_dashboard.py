"""Validate the live fixture dashboard service."""

from backend.services.fixture_dashboard import (
    FixtureDashboardService,
)


def main() -> None:
    """Validate fixture dashboard metrics and cache reuse."""
    service = FixtureDashboardService()

    dashboard = service.get_dashboard()

    print("=" * 65)
    print("AEGIS FOOTBALL INTELLIGENCE")
    print("FIXTURE DASHBOARD VALIDATION")
    print("=" * 65)

    print(f"\nTotal fixtures: {dashboard.total_fixtures}")
    print(f"Completed: {dashboard.completed_count}")
    print(f"Upcoming: {dashboard.upcoming_count}")
    print(f"Live: {dashboard.live_count}")
    print(f"Postponed: {dashboard.postponed_count}")
    print(f"Other: {dashboard.other_count}")

    print(f"\nTotal goals: {dashboard.total_goals}")
    print(f"Home wins: {dashboard.home_wins}")
    print(f"Draws: {dashboard.draws}")
    print(f"Away wins: {dashboard.away_wins}")

    average = dashboard.goals_per_match

    if average is not None:
        print(f"Goals per match: {average:.2f}")

    progress = dashboard.season_progress

    if progress is not None:
        print(f"Season progress: {progress:.2f}%")

    print("\nMATCHWEEK VALIDATION")
    print("-" * 65)

    matchweek = dashboard.get_matchweek(1)

    print(f"Matchweek 1 fixtures: {len(matchweek)}")

    for fixture in matchweek:
        print(
            f"{fixture.home_team.name:25} "
            f"{fixture.goals.home} - {fixture.goals.away} "
            f"{fixture.away_team.name}"
        )

    print("\nCACHE VALIDATION")
    print("-" * 65)

    cached_dashboard = service.get_dashboard()

    cache_reused = cached_dashboard is dashboard

    print(f"Cached dashboard reused: {cache_reused}")

    status_total = (
        dashboard.completed_count
        + dashboard.upcoming_count
        + dashboard.live_count
        + dashboard.postponed_count
        + dashboard.other_count
    )

    result_total = dashboard.home_wins + dashboard.draws + dashboard.away_wins

    status_valid = status_total == dashboard.total_fixtures

    results_valid = result_total == len(dashboard.scored_fixtures)

    print("\nINTEGRITY VALIDATION")
    print("-" * 65)

    print(f"Status totals match: {status_valid}")
    print(f"Result totals match: {results_valid}")

    if not all(
        (
            cache_reused,
            status_valid,
            results_valid,
            dashboard.total_fixtures > 0,
            len(matchweek) == 9,
        )
    ):
        raise SystemExit(1)

    print("\nFIXTURE DASHBOARD VALIDATION PASSED")


if __name__ == "__main__":
    main()
