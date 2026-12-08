"""Main application entry point for AEGIS Football Intelligence."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

APP_NAME = "AEGIS Football Intelligence"
APP_VERSION = "0.0.4"

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "Professional Football Analytics and Decision Intelligence Platform."
    ),
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    """Render the main application workspace."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "app_name": APP_NAME,
            "app_version": APP_VERSION,
        },
    )


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    """Return the current application health status."""
    return {
        "status": "healthy",
        "application": APP_NAME,
        "version": APP_VERSION,
    }
