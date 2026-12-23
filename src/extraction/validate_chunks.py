
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNKS_FILE = (
    PROJECT_ROOT
    / "data/processed/sec_filings/0000320193/chunks.jsonl"
)

records = []

with CHUNKS_FILE.open("r", encoding="utf-8") as file:
    for line_number, line in enumerate(file, start=1):
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON at line {line_number}: {error}"
            )

print(f"Valid JSON records: {len(records)}")

# Check required fields
required_fields = {
    "chunk_id",
    "ticker",
    "cik",
    "filing_date",
    "form_type",
    "section",
    "chunk_index",
    "source_file",
    "char_count",
    "word_count",
    "text",
}

for index, record in enumerate(records):
    missing = required_fields - record.keys()

    if missing:
        raise ValueError(
            f"Record {index} missing fields: {missing}"
        )

    if len(record["text"]) != record["char_count"]:
        raise ValueError(
            f"Character count mismatch: {record['chunk_id']}"
        )

# Check duplicate IDs
ids = [record["chunk_id"] for record in records]

if len(ids) != len(set(ids)):
    raise ValueError("Duplicate chunk IDs found")

# Check table content
for record in records:
    if "Investment portfolio" in record["text"]:
        print("\nFinancial table found:")
        print(record["text"])

print("\nSection distribution:")

for section in sorted(set(r["section"] for r in records)):
    count = sum(1 for r in records if r["section"] == section)
    print(f"{section}: {count} chunks")

print("\nValidation completed successfully.")
