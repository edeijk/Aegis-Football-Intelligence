"""Localize the existing AEGIS application templates."""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
LOCALES_DIR = BASE_DIR / "backend" / "locales"
TEMPLATES_DIR = BASE_DIR / "backend" / "templates"

TRANSLATIONS = {
    "brand.description": (
        "Professional Football Analytics",
        "Professionele voetbalanalyse",
    ),
    "country.Netherlands": ("Netherlands", "Nederland"),
    "country.upper": ("NETHERLANDS", "NEDERLAND"),
    "overview.eyebrow": (
        "PROFESSIONAL FOOTBALL ANALYTICS",
        "PROFESSIONELE VOETBALANALYSE",
    ),
    "overview.workspaces": ("WORKSPACES", "WERKOMGEVINGEN"),
    "overview.desktop": ("Desktop Analysis", "Desktopanalyse"),
    "overview.pitchside": ("Pitchside", "Langs het veld"),
    "overview.training": ("Training Ground", "Trainingsveld"),
    "overview.presentation": ("Presentation", "Presentatie"),
    "overview.description": (
        "Data-driven decision support for coaches, "
        "analysts, scouts and sporting directors.",
        "Datagedreven beslissingsondersteuning voor trainers, "
        "analisten, scouts en technisch directeuren.",
    ),
    "overview.competition_description": (
        "Live standings, league performance, "
        "recent form and competition analytics.",
        "Actuele standen, competitieprestaties, "
        "recente vorm en competitieanalyses.",
    ),
    "overview.open_competition": (
        "Open Competition",
        "Open competitie",
    ),
    "overview.open_fixtures": (
        "Open Fixtures",
        "Open wedstrijdprogramma",
    ),
    "overview.fixtures_description": (
        "Match schedules and results",
        "Wedstrijdprogramma en uitslagen",
    ),
    "overview.club_description": (
        "Club performance profiles",
        "Prestatieprofielen van clubs",
    ),
    "overview.match_description": (
        "Match performance",
        "Wedstrijdprestaties",
    ),
    "overview.player_description": (
        "Player profiles",
        "Spelersprofielen",
    ),
    "overview.scouting_description": (
        "Recruitment and comparison",
        "Spelerswerving en vergelijking",
    ),
    "overview.opposition_description": (
        "Opponent preparation",
        "Voorbereiding op tegenstanders",
    ),
    "overview.training_description": (
        "Team and player development",
        "Team- en spelersontwikkeling",
    ),
    "overview.predictive_description": (
        "Forecasting and models",
        "Voorspellingen en modellen",
    ),
    "overview.visual_description": (
        "Video and tracking",
        "Videoanalyse en tracking",
    ),
    "overview.reporting_description": (
        "Professional presentations",
        "Professionele presentaties",
    ),
    "overview.operational": (
        "Application operational",
        "Applicatie operationeel",
    ),
    "overview.available": (
        "Competition and Fixture Intelligence are available.",
        "Competitieanalyse en wedstrijdprogramma zijn beschikbaar.",
    ),
    "competition.eyebrow": (
        "COMPETITION INTELLIGENCE",
        "COMPETITIEANALYSE",
    ),
    "competition.title": (
        "Competition Overview",
        "Competitieoverzicht",
    ),
    "competition.subtitle": (
        "Professional league performance analysis",
        "Professionele analyse van competitieprestaties",
    ),
    "competition.season_period": (
        "Season period",
        "Seizoensperiode",
    ),
    "competition.clubs": ("Clubs", "Clubs"),
    "competition.participants": (
        "Competition participants",
        "Deelnemende clubs",
    ),
    "competition.leader": ("League leader", "Koploper"),
    "competition.points": ("points", "punten"),
    "competition.played": ("Matches played", "Gespeeld"),
    "competition.completed": (
        "Completed league matches",
        "Afgeronde competitiewedstrijden",
    ),
    "competition.goals_description": (
        "Goals scored this season",
        "Gescoorde doelpunten dit seizoen",
    ),
    "competition.average": (
        "Competition scoring average",
        "Gemiddeld aantal doelpunten",
    ),
    "competition.standings": (
        "League Standings",
        "Competitiestand",
    ),
    "competition.standings_description": (
        "Competition performance and recent form",
        "Competitieprestaties en recente vorm",
    ),
    "competition.no_standings": (
        "No standings available.",
        "Geen competitiestand beschikbaar.",
    ),
    "competition.distribution": (
        "Points Distribution",
        "Puntenverdeling",
    ),
    "competition.distribution_description": (
        "Relative competition performance",
        "Onderlinge competitieprestaties",
    ),
    "table.position": ("POS", "POS"),
    "table.club": ("CLUB", "CLUB"),
    "table.played": ("P", "GS"),
    "table.won": ("W", "W"),
    "table.drawn": ("D", "G"),
    "table.lost": ("L", "V"),
    "table.goals_for": ("GF", "DV"),
    "table.goals_against": ("GA", "DT"),
    "table.goal_difference": ("GD", "DS"),
    "table.points": ("PTS", "PTN"),
    "table.points_per_game": ("PPG", "PPW"),
    "table.form": ("FORM", "VORM"),
    "legend.played": ("P: Played", "GS: Gespeeld"),
    "legend.won": ("W: Won", "W: Gewonnen"),
    "legend.drawn": ("D: Drawn", "G: Gelijkgespeeld"),
    "legend.lost": ("L: Lost", "V: Verloren"),
    "legend.goals_for": ("GF: Goals for", "DV: Doelpunten voor"),
    "legend.goals_against": (
        "GA: Goals against",
        "DT: Doelpunten tegen",
    ),
    "legend.goal_difference": ("GD: Goal difference", "DS: Doelsaldo"),
    "legend.points": ("PTS: Points", "PTN: Punten"),
    "legend.points_per_game": (
        "PPG: Points per game",
        "PPW: Punten per wedstrijd",
    ),
    "provider.title": ("Data Provider Monitoring", "Databronmonitoring"),
    "provider.subtitle": (
        "API-Football subscription and usage",
        "API-Football-abonnement en verbruik",
    ),
    "provider.active": ("Active", "Actief"),
    "provider.inactive": ("Inactive", "Inactief"),
    "provider.limit": ("Daily limit", "Daglimiet"),
    "provider.used": ("Requests used", "Gebruikte API-aanroepen"),
    "provider.remaining": ("Remaining", "Resterend"),
    "provider.capacity": ("Available capacity", "Beschikbare capaciteit"),
    "provider.expiration": (
        "Subscription expiration",
        "Vervaldatum abonnement",
    ),
    "provider.checked": ("Status checked (UTC)", "Statuscontrole (UTC)"),
    "provider.cache": ("Dashboard cache", "Dashboardcache"),
    "provider.cache_duration": ("300 seconds", "300 seconden"),
    "provider.unavailable": (
        "Provider usage is currently unavailable.",
        "API-verbruiksgegevens zijn momenteel niet beschikbaar.",
    ),
    "fixtures.banner": (
        "Eredivisie Match Centre",
        "Eredivisie Wedstrijdcentrum",
    ),
    "fixtures.total": ("Total fixtures", "Totaal wedstrijden"),
    "fixtures.regular_season": (
        "Regular-season matches",
        "Reguliere competitiewedstrijden",
    ),
    "fixtures.finished": ("Finished matches", "Afgeronde wedstrijden"),
    "fixtures.not_started": ("Not started", "Nog niet begonnen"),
    "fixtures.rescheduling": (
        "Awaiting rescheduling",
        "In afwachting van een nieuwe datum",
    ),
    "fixtures.known_scores": (
        "Known completed scores",
        "Bekende eindstanden",
    ),
    "fixtures.scored_matches": (
        "Completed matches with scores",
        "Afgeronde wedstrijden met uitslag",
    ),
    "fixtures.timezone": ("Timezone", "Tijdzone"),
    "fixtures.no_matchweek": (
        "No matchweek available",
        "Geen speelronde beschikbaar",
    ),
    "fixtures.no_fixtures": (
        "No fixtures available for this matchweek.",
        "Geen wedstrijden beschikbaar voor deze speelronde.",
    ),
    "common.na": ("N/A", "N.v.t."),
    "error.title": ("Data unavailable", "Gegevens niet beschikbaar"),
    "error.competition": (
        "Competition data is temporarily unavailable. "
        "Check the provider connection and try again.",
        "Competitiegegevens zijn tijdelijk niet beschikbaar. "
        "Controleer de verbinding en probeer het opnieuw.",
    ),
    "error.fixtures": (
        "Fixture data is temporarily unavailable. "
        "Check the provider connection and try again.",
        "Wedstrijdgegevens zijn tijdelijk niet beschikbaar. "
        "Controleer de verbinding en probeer het opnieuw.",
    ),
    "error.matchweek": (
        "The selected matchweek is unavailable.",
        "De geselecteerde speelronde is niet beschikbaar.",
    ),
}


def update_locales() -> None:
    """Extend the existing translation dictionaries."""
    for language, index in (("en", 0), ("nl", 1)):
        path = LOCALES_DIR / f"{language}.json"

        with path.open(encoding="utf-8") as file:
            translations = json.load(file)

        for key, values in TRANSLATIONS.items():
            translations[key] = values[index]

        content = json.dumps(
            translations,
            ensure_ascii=False,
            indent=4,
        )

        path.write_text(
            content + "\n",
            encoding="utf-8",
            newline="\n",
        )

        print(f"Updated: {path.name}")


def main() -> None:
    """Update application translation resources."""
    update_locales()


if __name__ == "__main__":
    main()
