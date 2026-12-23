
import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/risk_extractions/"
    / "AAPL_2026-11-03_item_1a_risks.jsonl"
)


def main():
    with INPUT_FILE.open(encoding="utf-8") as file:
        risks = [json.loads(line) for line in file if line.strip()]

    severity_counts = Counter(
        risk["severity"] for risk in risks
    )

    category_counts = Counter(
        risk["risk_category"] for risk in risks
    )

    print(f"Total risks: {len(risks)}")

    print("\nSeverity distribution:")
    for severity in range(1, 6):
        count = severity_counts[severity]
        percentage = count / len(risks) * 100
        print(
            f"Severity {severity}: {count:3} "
            f"({percentage:.1f}%)"
        )

    print("\nTop 15 risk categories:")
    for category, count in category_counts.most_common(15):
        print(f"{category}: {count}")


if __name__ == "__main__":
    main()
