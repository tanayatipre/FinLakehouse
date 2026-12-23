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

    categories = Counter(
        risk["risk_category"].strip()
        for risk in risks
    )

    print(f"Unique categories: {len(categories)}")
    print("\nAll categories (alphabetical):")

    for category in sorted(categories):
        print(f"{categories[category]:3} | {category}")

if __name__ == "__main__":
    main()