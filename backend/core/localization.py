"""Localization utilities for AEGIS Football Intelligence."""

import json
from collections.abc import Mapping
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType

LOCALES_DIR = Path(__file__).resolve().parents[1] / "locales"

DEFAULT_LANGUAGE = "nl"

SUPPORTED_LANGUAGES = ("nl", "en")

DUTCH_MONTHS = (
    "jan",
    "feb",
    "mrt",
    "apr",
    "mei",
    "jun",
    "jul",
    "aug",
    "sep",
    "okt",
    "nov",
    "dec",
)

DUTCH_WEEKDAYS = (
    "ma",
    "di",
    "wo",
    "do",
    "vr",
    "za",
    "zo",
)

ENGLISH_MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)

ENGLISH_WEEKDAYS = (
    "Mon",
    "Tue",
    "Wed",
    "Thu",
    "Fri",
    "Sat",
    "Sun",
)


def normalize_language(language: str) -> str:
    """Return a supported language or the default language."""
    normalized = language.strip().lower()

    if normalized in SUPPORTED_LANGUAGES:
        return normalized

    return DEFAULT_LANGUAGE


@lru_cache(maxsize=2)
def load_translations(language: str) -> Mapping[str, str]:
    """Load and validate a supported translation dictionary."""
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language.")

    path = LOCALES_DIR / f"{language}.json"

    with path.open(encoding="utf-8") as file:
        translations = json.load(file)

    if not isinstance(translations, dict):
        raise ValueError("Invalid translation dictionary.")

    validated: dict[str, str] = {}

    for key, value in translations.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError("Invalid translation entry.")

        validated[key] = value

    return MappingProxyType(validated)


def translate(
    key: str,
    language: str = DEFAULT_LANGUAGE,
    fallback: str | None = None,
) -> str:
    """Translate a key using the selected language."""
    selected = normalize_language(language)

    translations = load_translations(selected)

    if key in translations:
        return translations[key]

    default_translations = load_translations(DEFAULT_LANGUAGE)

    if key in default_translations:
        return default_translations[key]

    return fallback if fallback is not None else key


def format_number(
    value: int | float,
    decimals: int = 0,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Format a number using the selected language."""
    if decimals < 0:
        raise ValueError("Decimals cannot be negative.")

    formatted = f"{value:,.{decimals}f}"

    if normalize_language(language) == "nl":
        return formatted.translate(str.maketrans(",.", ".,"))

    return formatted


def format_date(
    value: date | datetime,
    language: str = DEFAULT_LANGUAGE,
    include_weekday: bool = False,
) -> str:
    """Format a date according to the selected language."""
    if normalize_language(language) == "nl":
        months = DUTCH_MONTHS
        weekdays = DUTCH_WEEKDAYS
    else:
        months = ENGLISH_MONTHS
        weekdays = ENGLISH_WEEKDAYS

    month = months[value.month - 1]
    formatted = f"{value.day:02d} {month} {value.year}"

    if include_weekday:
        weekday = weekdays[value.weekday()]
        return f"{weekday}, {formatted}"

    return formatted


def translate_status(
    status: str,
    description: str,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Translate a provider status while preserving unknown values."""
    return translate(
        key=f"status.{status}",
        language=language,
        fallback=description,
    )


def translate_form(
    result: str,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Translate a football form result."""
    if normalize_language(language) == "nl":
        return {
            "W": "W",
            "D": "G",
            "L": "V",
        }.get(result, result)

    return result


def translate_country(
    country: str,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Translate a country name when a translation is available."""
    return translate(
        key=f"country.{country}",
        language=language,
        fallback=country,
    )
