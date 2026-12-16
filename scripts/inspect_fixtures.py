"""Inspect API-Football fixture response structures."""

import json

from backend.core.config import load_settings
from backend.providers.api_football import APIFootballClient


def main() -> None:
    """Inspect fixtures for the selected competition and season."""
    settings = load_settings()
    client = APIFootballClient(settings)

    try:
        payload = client.get(
            "/fixtures",
            params={
                "league": 88,
                "season": 2026,
            },
        )

        fixtures = payload.get("response")

        if not isinstance(fixtures, list):
            raise RuntimeError("Unexpected fixture response structure.")

        print("=" * 65)
        print("AEGIS FOOTBALL INTELLIGENCE")
        print("FIXTURE DATA DISCOVERY")
        print("=" * 65)

        print(f"\nFixtures retrieved: {len(fixtures)}")

        if not fixtures:
            print("No fixtures available.")
            return

        print("\nFIRST FIXTURE")
        print("-" * 65)

        print(
            json.dumps(
                fixtures[0],
                indent=4,
                ensure_ascii=False,
            )
        )

        print("\nLAST FIXTURE")
        print("-" * 65)

        print(
            json.dumps(
                fixtures[-1],
                indent=4,
                ensure_ascii=False,
            )
        )

    finally:
        client.close()


if __name__ == "__main__":
    main()
