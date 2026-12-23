
import json
import time
from pathlib import Path

from pydantic import ValidationError

from src.extraction.gemini_client import client, MODEL_NAME
from src.extraction.risk_taxonomy import (
    RISK_DOMAINS,
    RiskClassification,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/risk_extractions/"
    / "AAPL_2026-11-03_item_1a_risks.jsonl"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/risk_extractions/"
    / "AAPL_2026-11-03_item_1a_classified.jsonl"
)

BATCH_SIZE = 5

SYSTEM_PROMPT = f"""
You are a financial risk classification specialist.

Classify each provided risk into exactly ONE of these approved domains:

{json.dumps(RISK_DOMAINS, ensure_ascii=False)}

Classification guidelines:
1. Use the risk description as the primary basis for classification.
2. Use the risk category and evidence quote as supporting context.
3. Choose the most relevant domain, not multiple domains.
4. Do not create new domain names.
5. Do not change or rewrite the original risk.
6. Give a concise explanation for each classification.
7. Return one classification for every input risk.
8. Preserve the supplied risk_index exactly.

Return valid JSON in this format:

{{
    "classifications": [
        {{
            "risk_index": 0,
            "risk_domain": "Technology & AI",
            "reasoning": "The risk concerns..."
        }}
    ]
}}
"""


def classify_batch(batch):
    input_risks = []

    for index, risk in batch:
        input_risks.append({
            "risk_index": index,
            "risk_category": risk["risk_category"],
            "risk_description": risk["risk_description"],
            "evidence_quote": risk["evidence_quote"],
        })

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": json.dumps(input_risks, ensure_ascii=False),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    response_text = response.choices[0].message.content

    if not response_text:
        raise RuntimeError("Groq returned an empty response.")

    result = json.loads(response_text)
    classifications = result["classifications"]

    expected_indices = {index for index, _ in batch}
    received_indices = [
        item["risk_index"] for item in classifications
    ]

    if (
        len(received_indices) != len(expected_indices)
        or set(received_indices) != expected_indices
    ):
        raise ValueError(
            f"Incorrect classification indices. "
            f"Expected {expected_indices}, received {received_indices}"
        )

    validated = {}

    for item in classifications:
        classification = RiskClassification.model_validate(item)
        validated[item["risk_index"]] = classification.model_dump()

    return validated


def main():
    with INPUT_FILE.open(encoding="utf-8") as file:
        risks = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    print(f"Loaded risks: {len(risks)}")

    classified_records = []

    batches = [
        list(enumerate(risks))[i:i + BATCH_SIZE]
        for i in range(0, len(risks), BATCH_SIZE)
    ]

    for batch_number, batch in enumerate(batches, start=1):
        print(
            f"\nBatch {batch_number}/{len(batches)} "
            f"({len(batch)} risks)"
        )

        for attempt in range(3):
            try:
                classifications = classify_batch(batch)
                break

            except Exception as exc:
                if attempt == 2:
                    raise RuntimeError(
                        f"Batch {batch_number} failed: {exc}"
                    ) from exc

                wait_time = 15 * (attempt + 1)
                print(f"Error: {exc}")
                print(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)

        for index, risk in batch:
            record = risk.copy()
            classification = classifications[index]

            record["risk_domain"] = classification["risk_domain"]
            record["risk_domain_reasoning"] = classification["reasoning"]

            classified_records.append(record)

        print(f"Classified: {len(classified_records)}/{len(risks)}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for record in classified_records:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print("\nClassification completed.")
    print(f"Total classified: {len(classified_records)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
