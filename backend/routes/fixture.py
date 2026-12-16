"""Football fixture intelligence web routes."""

from zoneinfo import ZoneInfo

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse

from backend.core.templates import templates
from backend.core.version import APP_VERSION
from backend.providers.api_football import FootballAPIError
from backend.services.fixture_dashboard import (
    FixtureDashboardService,
)

router = APIRouter()

dashboard_service = FixtureDashboardService()


@router.get("/fixtures", response_class=HTMLResponse)
def fixture_page(
    request: Request,
    matchweek: int | None = Query(default=None, ge=1),
    refresh: bool = False,
) -> HTMLResponse:
    """Render the football match centre."""
    try:
        dashboard = dashboard_service.get_dashboard(
            force_refresh=refresh,
        )

    except (FootballAPIError, RuntimeError):
        return templates.TemplateResponse(
            request=request,
            name="fixtures.html",
            context={
                "dashboard": None,
                "app_version": APP_VERSION,
                "error": "error.fixtures",
            },
            status_code=503,
        )

    matchweeks = dashboard.snapshot.matchweeks

    if matchweek is not None and matchweek not in matchweeks:
        return templates.TemplateResponse(
            request=request,
            name="fixtures.html",
            context={
                "dashboard": None,
                "app_version": APP_VERSION,
                "error": "error.matchweek",
            },
            status_code=404,
        )

    if matchweek is None:
        upcoming_weeks = [
            week
            for fixture in dashboard.snapshot.upcoming_fixtures
            if (week := fixture.matchweek) is not None
        ]

        if upcoming_weeks:
            matchweek = min(upcoming_weeks)

        elif matchweeks:
            matchweek = matchweeks[-1]

    fixtures = (
        dashboard.get_matchweek(matchweek) if matchweek is not None else ()
    )

    previous_week = None
    next_week = None

    if matchweek is not None:
        index = matchweeks.index(matchweek)

        if index > 0:
            previous_week = matchweeks[index - 1]

        if index < len(matchweeks) - 1:
            next_week = matchweeks[index + 1]

    return templates.TemplateResponse(
        request=request,
        name="fixtures.html",
        context={
            "dashboard": dashboard,
            "app_version": APP_VERSION,
            "matchweeks": matchweeks,
            "selected_week": matchweek,
            "previous_week": previous_week,
            "next_week": next_week,
            "fixtures": fixtures,
            "local_timezone": ZoneInfo("Europe/Amsterdam"),
            "error": None,
        },
    )
