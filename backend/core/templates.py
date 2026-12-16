"""Shared template configuration and localization context."""

from functools import partial
from pathlib import Path
from typing import Any

from fastapi import Request
from fastapi.templating import Jinja2Templates

from backend.core.localization import (
    DEFAULT_LANGUAGE,
    format_date,
    format_number,
    normalize_language,
    translate,
    translate_country,
    translate_form,
    translate_status,
)

BASE_DIR = Path(__file__).resolve().parents[1]

LANGUAGE_COOKIE = "aegis_language"


def localization_context(request: Request) -> dict[str, Any]:
    """Provide localized functions to application templates."""
    language = normalize_language(
        request.cookies.get(
            LANGUAGE_COOKIE,
            DEFAULT_LANGUAGE,
        )
    )

    return {
        "language": language,
        "t": partial(translate, language=language),
        "number": partial(format_number, language=language),
        "date": partial(format_date, language=language),
        "status_text": partial(
            translate_status,
            language=language,
        ),
        "form_text": partial(
            translate_form,
            language=language,
        ),
        "country_text": partial(
            translate_country,
            language=language,
        ),
    }


templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates"),
    context_processors=[localization_context],
)
