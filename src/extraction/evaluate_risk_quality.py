
import csv
from pathlib import Path
from statistics import mean

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/risk_extractions/"
    / "AAPL_2026-11-03_human_review_updated.csv"
)

YES_NO_FIELDS = {
    "Extraction correctness": "human_extraction_correct",
    "Description accuracy": "human_description_accurate",
    "Evidence support": "human_evidence_supported",
}

VALID_DOMAINS = {
    "Regulatory & Legal",
    "Cybersecurity & Data Privacy",
    "Technology & AI",
    "Supply Chain & Third-Party",
    "Financial & Liquidity",
    "Market & Competition",
    "Macroeconomic & Geopolitical",
    "Operational & Business Continuity",
    "Intellectual Property & Content",
    "Product Quality & Safety",
    "Human Capital",
    "Environmental & Public Health",
    "Strategic & Investment",
}


def normalize_yes_no(value):
    value = value.strip().lower()

    if value in ("yes", "true"):
        return "yes"

    if value in ("no", "false"):
        return "no"

    raise ValueError(f"Invalid review value: {value}")


def calculate_accuracy(values):
    if not values:
        return None

    normalized = [normalize_yes_no(value) for value in values]

    return (
        sum(value == "yes" for value in normalized)
        / len(normalized)
        * 100
    )


def main():


    with INPUT_FILE.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:
        records = list(csv.DictReader(file))

    if not records:
        raise ValueError("Review CSV is empty.")

    print(f"Total reviewed records: {len(records)}")
    print("Reading file:", INPUT_FILE.resolve())
    print("CSV columns:", list(records[0].keys()))
    print("First record human review:", {
        key: value
        for key, value in records[0].items()
        if key.startswith("human_")
    })

    # 1. Extraction quality
    print("\n1. EXTRACTION QUALITY")

    for label, field in YES_NO_FIELDS.items():
        values = [
            row[field].strip()
            for row in records
            if row[field].strip()
        ]

        if values:
            normalized = [
                normalize_yes_no(value)
                for value in values
            ]

            correct = sum(
                value == "yes"
                for value in normalized
            )

            accuracy = correct / len(values) * 100

            print(
                f"{label}: {correct}/{len(values)} "
                f"({accuracy:.2f}%)"
            )
        else:
            print(f"{label}: No reviewed values")

    # 2. Severity agreement
    print("\n2. SEVERITY AGREEMENT")

    severity_pairs = []

    for row in records:
        human = row["human_severity"].strip()

        if not human:
            continue

        model = int(row["severity"])
        human = int(float(human))

        if not 1 <= human <= 5:
            raise ValueError(
                f"Invalid human severity: {human}"
            )

        severity_pairs.append((model, human))

    if severity_pairs:
        exact = sum(
            model == human
            for model, human in severity_pairs
        )

        within_one = sum(
            abs(model - human) <= 1
            for model, human in severity_pairs
        )

        mae = mean(
            abs(model - human)
            for model, human in severity_pairs
        )

        total = len(severity_pairs)

        print(f"Reviewed: {total}")
        print(
            f"Exact agreement: {exact}/{total} "
            f"({exact / total * 100:.2f}%)"
        )
        print(
            f"Within one level: {within_one}/{total} "
            f"({within_one / total * 100:.2f}%)"
        )
        print(f"Mean absolute error: {mae:.2f}")
    else:
        print("No severity reviews found.")

    # 3. Risk-domain classification
    print("\n3. RISK-DOMAIN CLASSIFICATION")

    domain_pairs = []

    for row in records:
        human = row["human_risk_domain"].strip()
        model = row["risk_domain"].strip()

        if human:
            if human not in VALID_DOMAINS:
                raise ValueError(
                    f"Invalid human domain: {human}"
                )

            domain_pairs.append((model, human))

    if domain_pairs:
        correct = sum(
            model == human
            for model, human in domain_pairs
        )

        total = len(domain_pairs)

        print(f"Reviewed: {total}")
        print(
            f"Domain accuracy: {correct}/{total} "
            f"({correct / total * 100:.2f}%)"
        )

        disagreements = [
            (model, human)
            for model, human in domain_pairs
            if model != human
        ]

        print("\nDomain disagreements:")

        if disagreements:
            for model, human in disagreements:
                print(
                    f"Model: {model} | Human: {human}"
                )
        else:
            print("None")
    else:
        print("No domain reviews found.")

    # 4. Review completeness
    print("\n4. REVIEW COMPLETENESS")

    review_fields = [
        *YES_NO_FIELDS.values(),
        "human_severity",
        "human_risk_domain",
    ]

    for field in review_fields:
        completed = sum(
            bool(row[field].strip())
            for row in records
        )

        print(
            f"{field}: {completed}/{len(records)}"
        )


if __name__ == "__main__":
    main()
