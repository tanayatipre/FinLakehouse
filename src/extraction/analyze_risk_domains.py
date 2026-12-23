
import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/risk_extractions/"
    / "AAPL_2026-11-03_item_1a_classified.jsonl"
)


def main():
    with INPUT_FILE.open(encoding="utf-8") as file:
        risks = [json.loads(line) for line in file if line.strip()]

    domain_counts = Counter(
        risk["risk_domain"] for risk in risks
    )

    print(f"Total risks: {len(risks)}")
    print(f"Unique domains: {len(domain_counts)}")

    print("\nRisk domain distribution:")

    for domain, count in domain_counts.most_common():
        percentage = count / len(risks) * 100
        print(f"{count:3} ({percentage:5.1f}%) | {domain}")

    print("\nClassification validation:")

    missing = [
        risk for risk in risks
        if not risk.get("risk_domain")
    ]

    print(f"Missing domains: {len(missing)}")

    print(
        "Invalid domains:",
        sum(
            risk["risk_domain"] not in {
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
            for risk in risks
        ),
    )


if __name__ == "__main__":
    main()
