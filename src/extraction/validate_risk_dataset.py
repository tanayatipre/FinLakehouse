
import json
from collections import Counter
from pathlib import Path

from src.extraction.prepare_risk_inputs import load_chunks
from src.extraction.validate_risks import validate_risk_extraction


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/risk_extractions/"
    / "AAPL_2026-11-03_item_1a_risks.jsonl"
)


def main():
    chunks = {
        chunk["chunk_id"]: chunk
        for chunk in load_chunks()
        if chunk["section"] == "item_1a"
    }

    records = []
    malformed_lines = 0

    with INPUT_FILE.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                malformed_lines += 1
                print(f"Malformed JSON at line {line_number}")

    chunk_counts = Counter(
        record.get("chunk_id") for record in records
    )

    missing_chunks = set(chunks) - set(chunk_counts)
    unexpected_chunks = set(chunk_counts) - set(chunks)

    duplicate_keys = Counter(
        (
            record.get("chunk_id"),
            record.get("risk_category"),
            record.get("risk_description"),
            record.get("evidence_quote"),
        )
        for record in records
    )

    duplicate_records = sum(
        count - 1
        for count in duplicate_keys.values()
        if count > 1
    )

    evidence_passed = 0
    evidence_failed = 0

    for record in records:
        chunk = chunks.get(record.get("chunk_id"))

        if not chunk:
            evidence_failed += 1
            continue

        try:
            validate_risk_extraction(record, chunk["text"])
            evidence_passed += 1
        except Exception as exc:
            evidence_failed += 1
            print(
                f"Evidence failure: {record.get('chunk_id')} "
                f"| {exc}"
            )

    print("\n========== DATASET VALIDATION ==========")
    print(f"Total risk records:       {len(records)}")
    print(f"Expected Item 1A chunks:  {len(chunks)}")
    print(f"Chunks represented:       {len(chunk_counts)}")
    print(f"Missing chunks:           {sorted(missing_chunks)}")
    print(f"Unexpected chunks:        {sorted(unexpected_chunks)}")
    print(f"Duplicate records:        {duplicate_records}")
    print(f"Malformed JSON lines:     {malformed_lines}")
    print(f"Evidence checks passed:   {evidence_passed}")
    print(f"Evidence checks failed:   {evidence_failed}")

    print("\nRisk counts per chunk:")
    for chunk_id in sorted(chunks):
        print(f"{chunk_id}: {chunk_counts[chunk_id]}")

    if (
        missing_chunks
        or unexpected_chunks
        or duplicate_records
        or malformed_lines
        or evidence_failed
    ):
        print("\nRESULT: REVIEW REQUIRED")
    else:
        print("\nRESULT: STRUCTURAL VALIDATION PASSED")


if __name__ == "__main__":
    main()
