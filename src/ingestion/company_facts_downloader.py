import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

CIK = "0000320193"
URL = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{CIK}.json"

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data/raw/company_facts"
    / CIK
)


def main():
    user_agent = os.getenv("SEC_USER_AGENT")

    if not user_agent:
        raise ValueError("SEC_USER_AGENT is missing from .env")

    headers = {
        "User-Agent": user_agent,
        "Accept-Encoding": "gzip, deflate",
        "Host": "data.sec.gov",
    }

    print(f"Downloading Company Facts for CIK {CIK}...")

    response = requests.get(
        URL,
        headers=headers,
        timeout=60,
    )

    response.raise_for_status()

    data = response.json()

    if data.get("cik") != int(CIK):
        raise ValueError("Downloaded CIK does not match requested CIK.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "companyfacts.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    facts = data.get("facts", {})

    metadata = {
        "cik": CIK,
        "entity_name": data.get("entityName"),
        "source": "SEC Company Facts API",
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "taxonomy_count": len(facts),
        "concept_count": sum(
            len(taxonomy_data.get("facts", {}))
            for taxonomy_data in facts.values()
        ),
        "raw_file": str(output_file),
    }

    metadata_file = OUTPUT_DIR / "metadata.json"

    with open(metadata_file, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("\nDownload validation")
    print("-" * 40)
    print(f"Company: {metadata['entity_name']}")
    print(f"CIK: {CIK}")
    print(f"Taxonomies: {metadata['taxonomy_count']}")
    print(f"Financial concepts: {metadata['concept_count']}")
    print(f"Raw JSON size: {output_file.stat().st_size:,} bytes")
    print(f"Saved: {output_file}")


if __name__ == "__main__":
    main()