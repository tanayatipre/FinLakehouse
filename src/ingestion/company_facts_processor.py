
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CIK = "0000320193"

INPUT_FILE = (
    PROJECT_ROOT
    / "data/raw/company_facts"
    / CIK
    / "companyfacts.json"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data/processed/company_facts"
    / CIK
)


def main():
    print("Processing SEC Company Facts...")

    with open(INPUT_FILE, encoding="utf-8") as file:
        data = json.load(file)

    records = []
    ingestion_time = datetime.now(timezone.utc).isoformat()

    # Traverse all taxonomies, concepts and units.
    for taxonomy, concepts in data["facts"].items():

        for concept_name, concept_data in concepts.items():

            for unit, observations in concept_data.get("units", {}).items():

                for observation in observations:

                    records.append({
                        "cik": CIK,
                        "entity_name": data["entityName"],
                        "taxonomy": taxonomy,
                        "concept": concept_name,
                        "label": concept_data.get("label"),
                        "description": concept_data.get("description"),
                        "unit": unit,
                        "value": observation.get("val"),
                        "start_date": observation.get("start"),
                        "end_date": observation.get("end"),
                        "accession_number": observation.get("accn"),
                        "fiscal_year": observation.get("fy"),
                        "fiscal_period": observation.get("fp"),
                        "form": observation.get("form"),
                        "filed_date": observation.get("filed"),
                        "frame": observation.get("frame"),
                        "source": "SEC Company Facts API",
                        "ingested_at_utc": ingestion_time,
                    })

    if not records:
        raise ValueError("No observations found.")

    df = pd.DataFrame(records)

    # Basic schema validation.
    required_columns = [
        "cik", "taxonomy", "concept", "unit",
        "value", "end_date", "accession_number",
        "form", "filed_date"
    ]

    for column in required_columns:
        if df[column].isnull().any():
            raise ValueError(
                f"Required column contains missing values: {column}"
            )

    # Preserve dates as ISO date strings for now.
    # We can convert them to date types in the Iceberg schema later.

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "company_facts.parquet"

    df.to_parquet(output_file, index=False)

    # Read back and verify.
    verified = pd.read_parquet(output_file)

    print("\nSilver layer validation")
    print("-" * 45)
    print(f"Company: {data['entityName']}")
    print(f"Concepts: {df['concept'].nunique():,}")
    print(f"Observations: {len(df):,}")
    print(f"Parquet rows: {len(verified):,}")
    print(f"Taxonomies: {df['taxonomy'].nunique()}")
    print(f"Duplicate rows: {df.duplicated().sum()}")

    print("\nObservations by taxonomy:")
    print(df.groupby("taxonomy").size().to_string())

    print("\nMissing optional fields:")
    optional_columns = [
        "start_date", "fiscal_year",
        "fiscal_period", "frame"
    ]
    print(df[optional_columns].isnull().sum().to_string())

    print(f"\nFile size: {output_file.stat().st_size:,} bytes")
    print(f"Saved: {output_file}")

    print("\nSample records:")
    print(
        verified[
            ["taxonomy", "concept", "value", "unit",
             "start_date", "end_date", "form", "filed_date"]
        ].head(5).to_string(index=False)
    )


if __name__ == "__main__":
    main()
