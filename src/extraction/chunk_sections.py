
from pathlib import Path
import json
import re
import unicodedata

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CIK = "0000320193"
TICKER = "AAPL"
FILING_DATE = "2026-11-03"
FORM_TYPE = "10-K"

INPUT_DIR = (
    PROJECT_ROOT
    / "data/processed/sec_filings"
    / CIK
)

OUTPUT_FILE = INPUT_DIR / "chunks.jsonl"

SECTION_FILES = {
    "item_1a": "item_1a.txt",
    "item_1c": "item_1c.txt",
    "item_7": "item_7.txt",
    "item_7a": "item_7a.txt",
}

MAX_CHARS = 4000


def clean_text(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def is_table_line(line):
    return line.strip().startswith("|") and line.strip().endswith("|")


def is_table_separator(line):
    if not is_table_line(line):
        return False

    cells = line.strip().strip("|").split("|")

    return all(
        re.fullmatch(r"\s*:?-{1,}:?\s*", cell)
        for cell in cells
    )


def build_blocks(text):
    """
    Convert section text into logical blocks.
    Consecutive Markdown table rows remain one block.
    """

    lines = [
        clean_text(line)
        for line in text.splitlines()
        if clean_text(line)
    ]

    blocks = []
    current_paragraph = []
    current_table = []

    def flush_paragraph():
        if current_paragraph:
            blocks.append({
                "type": "paragraph",
                "text": " ".join(current_paragraph)
            })
            current_paragraph.clear()

    def flush_table():
        if current_table:
            blocks.append({
                "type": "table",
                "text": "\n".join(current_table)
            })
            current_table.clear()

    for line in lines:
        if is_table_line(line):
            flush_paragraph()
            current_table.append(line)
        else:
            flush_table()
            current_paragraph.append(line)

    flush_paragraph()
    flush_table()

    return blocks


def create_chunks(blocks):
    """
    Keep tables intact and attach their preceding paragraph
    to the table whenever possible.
    """

    chunks = []
    current_blocks = []
    current_length = 0

    for index, block in enumerate(blocks):
        block_text = block["text"]
        block_length = len(block_text)

        # Attach a table to its preceding explanatory paragraph
        # whenever they fit together.
        if block["type"] == "table" and current_blocks:
            combined_length = (
                current_length + 2 + block_length
            )

            if combined_length <= MAX_CHARS:
                current_blocks.append(block_text)
                current_length = combined_length
                continue

        if current_length + block_length + 2 > MAX_CHARS:
            if current_blocks:
                chunks.append("\n\n".join(current_blocks))
                current_blocks = []
                current_length = 0

        # A table is never split, even if it exceeds MAX_CHARS.
        current_blocks.append(block_text)
        current_length += block_length + 2

    if current_blocks:
        chunks.append("\n\n".join(current_blocks))

    return chunks


def split_long_paragraph(paragraph):
    """
    Split oversized narrative paragraphs at sentence boundaries.
    """

    sentences = re.split(r"(?<=[.!?])\s+", paragraph)

    parts = []
    current = ""

    for sentence in sentences:
        if not current:
            current = sentence
        elif len(current) + len(sentence) + 1 <= MAX_CHARS:
            current += " " + sentence
        else:
            parts.append(current)
            current = sentence

    if current:
        parts.append(current)

    return parts


def process_section(section_name, filename):
    input_file = INPUT_DIR / filename

    if not input_file.exists():
        raise FileNotFoundError(input_file)

    text = input_file.read_text(encoding="utf-8")

    blocks = build_blocks(text)

    # Split oversized narrative paragraphs, but never tables.
    expanded_blocks = []

    for block in blocks:
        if (
            block["type"] == "paragraph"
            and len(block["text"]) > MAX_CHARS
        ):
            for part in split_long_paragraph(block["text"]):
                expanded_blocks.append({
                    "type": "paragraph",
                    "text": part
                })
        else:
            expanded_blocks.append(block)

    chunk_texts = create_chunks(expanded_blocks)

    records = []

    for chunk_index, chunk_text in enumerate(chunk_texts):
        records.append({
            "chunk_id": (
                f"{TICKER}_{FILING_DATE}_"
                f"{section_name}_{chunk_index:04d}"
            ),
            "ticker": TICKER,
            "cik": CIK,
            "filing_date": FILING_DATE,
            "form_type": FORM_TYPE,
            "section": section_name,
            "chunk_index": chunk_index,
            "source_file": filename,
            "char_count": len(chunk_text),
            "word_count": len(chunk_text.split()),
            "text": chunk_text,
        })

    print(
        f"{section_name}: {len(records)} chunks "
        f"({sum(1 for b in blocks if b['type'] == 'table')} tables)"
    )

    return records


def main():
    all_records = []

    for section_name, filename in SECTION_FILES.items():
        records = process_section(section_name, filename)
        all_records.extend(records)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for record in all_records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    print("\nChunking completed.")
    print(f"Total chunks: {len(all_records)}")
    print(f"Output: {OUTPUT_FILE}")

    if all_records:
        print(
            "Largest chunk:",
            max(record["char_count"] for record in all_records)
        )
        print(
            "Smallest chunk:",
            min(record["char_count"] for record in all_records)
        )


if __name__ == "__main__":
    main()
