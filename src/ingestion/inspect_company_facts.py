import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data/raw/company_facts/0000320193/companyfacts.json"
)

with open(INPUT_FILE, encoding="utf-8") as file:
    data = json.load(file)

facts = data["facts"]

print(f"Company: {data['entityName']}")
print(f"Total concepts: {sum(len(v) for v in facts.values())}")

# Concepts we want to understand first.
targets = [
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "NetIncomeLoss",
    "Assets",
    "Liabilities",
    "OperatingIncomeLoss",
    "NetCashProvidedByUsedInOperatingActivities",
]

for concept_name in targets:
    concept = facts["us-gaap"].get(concept_name)

    print("\n" + "=" * 70)
    print(f"CONCEPT: {concept_name}")

    if not concept:
        print("Not available under this exact name.")
        continue

    print(f"Label: {concept.get('label')}")
    print(f"Description: {concept.get('description')}")

    for unit, observations in concept["units"].items():
        print(f"\nUnit: {unit}")
        print(f"Observation count: {len(observations)}")

        print("Sample observations:")
        for observation in observations[:3]:
            print(observation)

# Count all observations across the downloaded concepts.
total_observations = 0

for taxonomy in facts.values():
    for concept in taxonomy.values():
        for observations in concept.get("units", {}).values():
            total_observations += len(observations)

print("\n" + "=" * 70)
print(f"TOTAL OBSERVATIONS: {total_observations:,}")