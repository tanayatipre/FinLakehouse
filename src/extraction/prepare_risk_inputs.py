import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "sec_filings"
    / "0000320193"
    / "chunks.jsonl"
)


def load_chunks():
    chunks = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            chunk = json.loads(line)

            required_fields = [
                "chunk_id",
                "ticker",
                "cik",
                "filing_date",
                "form_type",
                "section",
                "text",
            ]

            missing = [
                field for field in required_fields
                if not chunk.get(field)
            ]

            if missing:
                raise ValueError(
                    f"Line {line_number}: missing fields {missing}"
                )

            chunks.append(chunk)

    return chunks


if __name__ == "__main__":
    chunks = load_chunks()

    print(f"Total chunks: {len(chunks)}")

    for section in sorted({chunk["section"] for chunk in chunks}):
        section_chunks = [
            chunk for chunk in chunks
            if chunk["section"] == section
        ]
        print(f"{section}: {len(section_chunks)}")

    print("\nFirst chunk preview:")
    first = chunks[0]

    print(f"ID: {first['chunk_id']}")
    print(f"Section: {first['section']}")
    print(f"Characters: {len(first['text'])}")
    print(f"Text preview:\n{first['text'][:500]}")