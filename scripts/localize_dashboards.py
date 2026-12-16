"""Apply localization to competition and fixture templates."""

import re
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "backend" / "templates"

SHARED_LABELS = {
    "Professional Football Analytics": "brand.description",
    "Refresh data": "common.refresh",
    "Data unavailable": "error.title",
    "Season": "common.season",
    "Total goals": "fixtures.total_goals",
    "Goals per match": "fixtures.goals_per_match",
    "N/A": "common.na",
    "Data retrieved:": "common.retrieved",
    "Source:": "common.source",
}

COMPETITION_LABELS = {
    "COMPETITION INTELLIGENCE": "competition.eyebrow",
    "Competition Overview": "competition.title",
    "Professional league performance analysis": ("competition.subtitle"),
    "Season period": "competition.season_period",
    "Clubs": "competition.clubs",
    "Competition participants": "competition.participants",
    "League leader": "competition.leader",
    "points": "competition.points",
    "Matches played": "competition.played",
    "Completed league matches": "competition.completed",
    "Goals scored this season": "competition.goals_description",
    "Competition scoring average": "competition.average",
    "League Standings": "competition.standings",
    "Competition performance and recent form": (
        "competition.standings_description"
    ),
    "No standings available.": "competition.no_standings",
    "Points Distribution": "competition.distribution",
    "Relative competition performance": (
        "competition.distribution_description"
    ),
    "Data Provider Monitoring": "provider.title",
    "API-Football subscription and usage": "provider.subtitle",
    "Active": "provider.active",
    "Inactive": "provider.inactive",
    "Daily limit": "provider.limit",
    "Requests used": "provider.used",
    "Remaining": "provider.remaining",
    "Available capacity": "provider.capacity",
    "Subscription expiration": "provider.expiration",
    "Status checked (UTC)": "provider.checked",
    "Dashboard cache": "provider.cache",
    "300 seconds": "provider.cache_duration",
    "Provider usage is currently unavailable.": ("provider.unavailable"),
    "POS": "table.position",
    "CLUB": "table.club",
    "P": "table.played",
    "W": "table.won",
    "D": "table.drawn",
    "L": "table.lost",
    "GF": "table.goals_for",
    "GA": "table.goals_against",
    "GD": "table.goal_difference",
    "PTS": "table.points",
    "PPG": "table.points_per_game",
    "FORM": "table.form",
    "P: Played": "legend.played",
    "W: Won": "legend.won",
    "D: Drawn": "legend.drawn",
    "L: Lost": "legend.lost",
    "GF: Goals for": "legend.goals_for",
    "GA: Goals against": "legend.goals_against",
    "GD: Goal difference": "legend.goal_difference",
    "PPG: Points per game": "legend.points_per_game",
}

FIXTURE_LABELS = {
    "FIXTURE INTELLIGENCE": "fixtures.eyebrow",
    "Match Centre": "fixtures.title",
    "Competition fixtures, results and matchweek analysis": (
        "fixtures.subtitle"
    ),
    "NETHERLANDS": "country.upper",
    "Eredivisie Match Centre": "fixtures.banner",
    "Season progress": "fixtures.progress",
    "Total fixtures": "fixtures.total",
    "Regular-season matches": "fixtures.regular_season",
    "Completed": "fixtures.completed",
    "Finished matches": "fixtures.finished",
    "Upcoming": "fixtures.upcoming",
    "Not started": "fixtures.not_started",
    "Postponed": "fixtures.postponed",
    "Awaiting rescheduling": "fixtures.rescheduling",
    "Known completed scores": "fixtures.known_scores",
    "Completed matches with scores": "fixtures.scored_matches",
    "Live matches:": "fixtures.live",
    "Other statuses:": "fixtures.other",
    "Timezone:": "fixtures.timezone",
    "Matchweek Schedule": "fixtures.schedule",
    "Select a competition matchweek": ("fixtures.select_matchweek"),
    "Previous": "common.previous",
    "Next": "common.next",
    "Matchweek": "fixtures.matchweek",
    "Go": "common.go",
    "No matchweek available": "fixtures.no_matchweek",
    "matches": "common.matches",
    "HOME": "common.home",
    "AWAY": "common.away",
    "TBD": "fixtures.to_be_determined",
    "Half-time:": "fixtures.halftime",
    "Referee:": "fixtures.referee",
    "No fixtures available for this matchweek.": ("fixtures.no_fixtures"),
}


def expression(key: str) -> str:
    """Create a Jinja translation expression."""
    return '{{ t("' + key + '") }}'


def replace_labels(
    content: str,
    labels: dict[str, str],
) -> str:
    """Translate visible text without modifying HTML attributes."""
    segments = re.split(
        r"(\{\{.*?\}\}|\{%.*?%\}|<[^>]*>)",
        content,
        flags=re.DOTALL,
    )

    alternatives = "|".join(
        re.escape(label)
        for label in sorted(
            labels,
            key=len,
            reverse=True,
        )
    )

    pattern = re.compile(r"(?<![\w.-])(?:" + alternatives + r")(?![\w.-])")

    def replacement(match: re.Match[str]) -> str:
        label = match.group()
        translated = expression(labels[label])

        if label.endswith(":"):
            translated += ":"

        return translated

    for index in range(0, len(segments), 2):
        segments[index] = pattern.sub(
            replacement,
            segments[index],
        )

    return "".join(segments)


def replace_expression(
    content: str,
    original: str,
    replacement: str,
) -> str:
    """Replace a required template expression."""
    if original not in content:
        raise ValueError(f"Expected template expression not found: {original}")

    return content.replace(original, replacement)


def localize_competition(content: str) -> str:
    """Localize the competition dashboard."""
    content = replace_labels(
        content,
        SHARED_LABELS | COMPETITION_LABELS,
    )

    replacements = {
        "{{ competition.country }}": (
            "{{ country_text(competition.country) }}"
        ),
        "{{ result }}": "{{ form_text(result) }}",
        "{{ leader.team_name if leader else 'N/A' }}": (
            '{{ leader.team_name if leader else t("common.na") }}'
        ),
        "{{ leader.points if leader else 'N/A' }}": (
            '{{ number(leader.points) if leader else t("common.na") }}'
        ),
        "{{ usage.daily_limit }}": ("{{ number(usage.daily_limit) }}"),
        "{{ usage.requests_used }}": ("{{ number(usage.requests_used) }}"),
        "{{ usage.requests_remaining }}": (
            "{{ number(usage.requests_remaining) }}"
        ),
        "{{ error }}": "{{ t(error) }}",
        "<title>Competition Intelligence | AEGIS</title>": (
            '<title>{{ t("competition.title") }} | AEGIS</title>'
        ),
    }

    for original, replacement in replacements.items():
        content = replace_expression(
            content,
            original,
            replacement,
        )

    content = re.sub(
        r"competition\.(season_start|season_end)"
        r"\.strftime\(\s*'%d %b %Y'\s*\)",
        r"date(competition.\1)",
        content,
    )

    content = re.sub(
        r"'%\.2f'\|format\(\s*"
        r"(dashboard\.goals_per_match|"
        r"team\.points_per_game|"
        r"usage\.available_percentage)\s*\)",
        r"number(\1, 2)",
        content,
    )

    content = re.sub(
        r"usage\.checked_at\.strftime\("
        r"\s*'%d %b %Y %H:%M:%S'\s*\)",
        "date(usage.checked_at) }} {{ usage.checked_at.strftime('%H:%M:%S')",
        content,
    )

    content = re.sub(
        r"snapshot\.retrieved_at\.strftime\("
        r"\s*'%d %B %Y · %H:%M:%S'\s*\)",
        "date(snapshot.retrieved_at) }} · "
        "{{ snapshot.retrieved_at.strftime('%H:%M:%S')",
        content,
    )

    return content


def localize_fixtures(content: str) -> str:
    """Localize the fixture dashboard."""
    content = replace_labels(
        content,
        SHARED_LABELS | FIXTURE_LABELS,
    )

    replacements = {
        '{{ kickoff.strftime("%a, %d %b %Y") }}': (
            "{{ date(kickoff, include_weekday=True) }}"
        ),
        "{{ fixture.status.long }}": (
            "{{ status_text(fixture.status.short, fixture.status.long) }}"
        ),
        '{{ "%.1f"|format(dashboard.season_progress) }}': (
            "{{ number(dashboard.season_progress, 1) }}"
        ),
        '{{ "%.2f"|format(dashboard.goals_per_match) }}': (
            "{{ number(dashboard.goals_per_match, 2) }}"
        ),
        'else "N/A"': 'else t("common.na")',
        "{{ error }}": "{{ t(error) }}",
    }

    for original, replacement in replacements.items():
        content = replace_expression(
            content,
            original,
            replacement,
        )

    content = re.sub(
        r"dashboard\.snapshot\.retrieved_at\.strftime\("
        r'\s*"%d %b %Y %H:%M:%S"\s*\)',
        "date(dashboard.snapshot.retrieved_at) }} "
        "{{ dashboard.snapshot.retrieved_at.strftime('%H:%M:%S')",
        content,
    )

    return content


def main() -> None:
    """Migrate both dashboard templates."""
    competition_path = TEMPLATES_DIR / "competition.html"
    fixture_path = TEMPLATES_DIR / "fixtures.html"

    competition = localize_competition(
        competition_path.read_text(encoding="utf-8")
    )

    fixtures = localize_fixtures(fixture_path.read_text(encoding="utf-8"))

    for path, content in (
        (competition_path, competition),
        (fixture_path, fixtures),
    ):
        path.write_text(
            content,
            encoding="utf-8",
            newline="\n",
        )

        print(f"Localized: {path.name}")


if __name__ == "__main__":
    main()
