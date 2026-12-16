"""Competition intelligence web routes."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from backend.core.templates import templates
from backend.core.version import APP_VERSION
from backend.providers.api_football import FootballAPIError
from backend.services.competition_dashboard import (
    CompetitionDashboardService,
)

router = APIRouter()

dashboard_service = CompetitionDashboardService()


@router.get("/competition", response_class=HTMLResponse)
def competition_page(
    request: Request,
    refresh: bool = False,
) -> HTMLResponse:
    """Render the competition intelligence dashboard."""
    try:
        dashboard = dashboard_service.get_dashboard(
            force_refresh=refresh,
        )

    except (FootballAPIError, RuntimeError):
        return templates.TemplateResponse(
            request=request,
            name="competition.html",
            context={
                "dashboard": None,
                "app_version": APP_VERSION,
                "show_football_logos": False,
                "error": "error.competition",
            },
            status_code=503,
        )

    return templates.TemplateResponse(
        request=request,
        name="competition.html",
        context={
            "dashboard": dashboard,
            "app_version": APP_VERSION,
            "show_football_logos": False,
            "error": None,
        },
    )
