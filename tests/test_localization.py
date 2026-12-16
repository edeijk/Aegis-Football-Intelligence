"""Tests for application localization utilities."""

import json
from collections.abc import Iterator
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from backend.core import localization
from backend.core.localization import (
    format_date,
    format_number,
    load_translations,
    normalize_language,
    translate,
    translate_country,
    translate_form,
    translate_status,
)


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("nl", "nl"),
        ("en", "en"),
        ("NL", "nl"),
        ("EN", "en"),
        (" en ", "en"),
        ("de", "nl"),
        ("", "nl"),
    ],
)
def test_normalize_language(
    language: str,
    expected: str,
) -> None:
    """Verify supported languages and default fallback."""
    assert normalize_language(language) == expected


def test_translation_key_consistency() -> None:
    """Verify both languages contain identical keys."""
    dutch = load_translations("nl")
    english = load_translations("en")

    assert dutch
    assert english
    assert dutch.keys() == english.keys()

    assert all(value.strip() for value in dutch.values())
    assert all(value.strip() for value in english.values())


def test_translation_cache() -> None:
    """Verify translation dictionaries are cached."""
    first = load_translations("nl")
    second = load_translations("nl")

    assert first is second


def test_unsupported_translation_dictionary() -> None:
    """Reject unsupported translation dictionary names."""
    with pytest.raises(
        ValueError,
        match="Unsupported language",
    ):
        load_translations("de")


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("nl", "Wedstrijdcentrum"),
        ("en", "Match Centre"),
    ],
)
def test_translate(
    language: str,
    expected: str,
) -> None:
    """Verify standard interface translations."""
    assert (
        translate(
            "fixtures.title",
            language,
        )
        == expected
    )


def test_unknown_translation_key() -> None:
    """Return the original key when no translation exists."""
    assert translate("unknown.translation") == ("unknown.translation")


def test_translation_fallback() -> None:
    """Verify explicit fallback text."""
    assert (
        translate(
            "unknown.translation",
            fallback="Fallback text",
        )
        == "Fallback text"
    )


def test_football_table_abbreviations() -> None:
    """Verify approved football statistics abbreviations."""
    assert translate("table.points", "nl") == "PTN"
    assert translate("table.points_per_game", "nl") == "PPW"

    assert translate("table.points", "en") == "PTS"
    assert translate("table.points_per_game", "en") == "PPG"


@pytest.mark.parametrize(
    ("value", "decimals", "language", "expected"),
    [
        (7500, 0, "nl", "7.500"),
        (7500, 0, "en", "7,500"),
        (1234.56, 2, "nl", "1.234,56"),
        (1234.56, 2, "en", "1,234.56"),
        (-12.5, 2, "nl", "-12,50"),
        (0, 2, "nl", "0,00"),
        (3.125, 3, "en", "3.125"),
    ],
)
def test_number_formatting(
    value: int | float,
    decimals: int,
    language: str,
    expected: str,
) -> None:
    """Verify localized number formatting."""
    assert (
        format_number(
            value,
            decimals,
            language,
        )
        == expected
    )


def test_invalid_decimal_count() -> None:
    """Reject negative decimal precision."""
    with pytest.raises(
        ValueError,
        match="Decimals cannot be negative",
    ):
        format_number(10, -1)


@pytest.mark.parametrize(
    ("language", "include_weekday", "expected"),
    [
        ("nl", False, "07 aug 2026"),
        ("nl", True, "vr, 07 aug 2026"),
        ("en", False, "07 Aug 2026"),
        ("en", True, "Fri, 07 Aug 2026"),
    ],
)
def test_date_formatting(
    language: str,
    include_weekday: bool,
    expected: str,
) -> None:
    """Verify localized date and weekday formatting."""
    value = date(2026, 8, 7)

    assert (
        format_date(
            value,
            language,
            include_weekday,
        )
        == expected
    )


def test_datetime_formatting() -> None:
    """Verify datetime objects can also be formatted."""
    value = datetime(
        2026,
        12,
        16,
        12,
        0,
        tzinfo=UTC,
    )

    assert format_date(value) == "16 dec 2026"


@pytest.mark.parametrize(
    ("status", "language", "expected"),
    [
        ("FT", "nl", "Afgelopen"),
        ("FT", "en", "Match Finished"),
        ("NS", "nl", "Gepland"),
        ("NS", "en", "Scheduled"),
        ("PST", "nl", "Uitgesteld"),
        ("PST", "en", "Postponed"),
    ],
)
def test_status_translation(
    status: str,
    language: str,
    expected: str,
) -> None:
    """Verify football match status translations."""
    assert (
        translate_status(
            status,
            status,
            language,
        )
        == expected
    )


def test_unknown_status() -> None:
    """Preserve provider descriptions for unknown statuses."""
    assert (
        translate_status(
            "UNKNOWN",
            "Unknown provider status",
        )
        == "Unknown provider status"
    )


@pytest.mark.parametrize(
    ("result", "language", "expected"),
    [
        ("W", "nl", "W"),
        ("D", "nl", "G"),
        ("L", "nl", "V"),
        ("W", "en", "W"),
        ("D", "en", "D"),
        ("L", "en", "L"),
        ("X", "nl", "X"),
    ],
)
def test_form_translation(
    result: str,
    language: str,
    expected: str,
) -> None:
    """Verify recent football form translations."""
    assert translate_form(result, language) == expected


def test_country_translation() -> None:
    """Verify localized country names."""
    assert translate_country("Netherlands", "nl") == "Nederland"
    assert translate_country("Netherlands", "en") == "Netherlands"


def test_unknown_country() -> None:
    """Preserve country names without a translation."""
    assert translate_country("Belgium") == "Belgium"


@pytest.fixture
def temporary_locales(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> Iterator[Path]:
    """Isolate translation dictionary validation tests."""
    load_translations.cache_clear()

    monkeypatch.setattr(
        localization,
        "LOCALES_DIR",
        tmp_path,
    )

    try:
        yield tmp_path

    finally:
        load_translations.cache_clear()


def test_invalid_translation_dictionary(
    temporary_locales: Path,
) -> None:
    """Reject translation files without a JSON dictionary."""
    path = temporary_locales / "nl.json"

    path.write_text(
        json.dumps(["invalid"]),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Invalid translation dictionary",
    ):
        load_translations("nl")


def test_invalid_translation_entry(
    temporary_locales: Path,
) -> None:
    """Reject non-string translation values."""
    path = temporary_locales / "nl.json"

    path.write_text(
        json.dumps({"invalid": 123}),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Invalid translation entry",
    ):
        load_translations("nl")


def test_default_language_fallback(
    temporary_locales: Path,
) -> None:
    """Use Dutch when an English translation is missing."""
    dutch = temporary_locales / "nl.json"
    english = temporary_locales / "en.json"

    dutch.write_text(
        json.dumps({"example": "Nederlandse tekst"}),
        encoding="utf-8",
    )

    english.write_text(
        json.dumps({}),
        encoding="utf-8",
    )

    assert (
        translate(
            "example",
            "en",
        )
        == "Nederlandse tekst"
    )
