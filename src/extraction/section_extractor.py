
from pathlib import Path
import re
import unicodedata
from bs4 import BeautifulSoup, Tag

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILING_PATH = (
    PROJECT_ROOT
    / "data/raw/sec_filings/0000320193/2026-11-03_10-K.html"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data/processed/sec_filings/0000320193"
)

SECTIONS = {
    "item_1a": ("Item 1A.", "Item 1B."),
    "item_1c": ("Item 1C.", "Item 2."),
    "item_7": ("Item 7.", "Item 7A."),
    "item_7a": ("Item 7A.", "Item 8."),
}


def normalize_text(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def is_heading(element, heading):
    if not isinstance(element, Tag):
        return False

    text = normalize_text(element.get_text(" ", strip=True))

    pattern = (
        r"^" + re.escape(heading) +
        r"\s*"
    )

    return bool(re.match(pattern, text, re.IGNORECASE))


def find_heading_index(elements, heading):
    matches = [
        index
        for index, element in enumerate(elements)
        if is_heading(element, heading)
    ]

    if not matches:
        raise ValueError(f"Heading not found: {heading}")

    # Last occurrence is the actual section, not the TOC.
    return matches[-1]


def serialize_table(table):
    output = []

    for row in table.find_all("tr"):
        cells = row.find_all(["th", "td"], recursive=False)

        values = [
            normalize_text(cell.get_text(" ", strip=True))
            for cell in cells
        ]

        if values:
            output.append("| " + " | ".join(values) + " |")

    return "\n".join(output)


from bs4 import NavigableString

def serialize_table(table):
    rows = []

    for tr in table.find_all("tr"):
        cells = tr.find_all(["th", "td"], recursive=False)

        values = [
            normalize_text(cell.get_text(" ", strip=True))
            for cell in cells
        ]

        # Remove empty layout cells inserted by SEC HTML.
        values = [value for value in values if value]

        if values:
            rows.append("| " + " | ".join(values) + " |")

    return "\n".join(rows)


def serialize_children(element):
    blocks = []
    inline_buffer = []

    block_tags = {
        "div", "p", "h1", "h2", "h3",
        "h4", "h5", "h6", "br"
    }

    def flush_buffer():
        text = normalize_text(" ".join(inline_buffer))
        if text:
            blocks.append(text)
        inline_buffer.clear()

    def walk(node):
        if isinstance(node, NavigableString):
            value = normalize_text(str(node))
            if value:
                inline_buffer.append(value)
            return

        if not isinstance(node, Tag):
            return

        if node.name in ["script", "style"]:
            return

        if node.name == "table":
            flush_buffer()
            table_text = serialize_table(node)

            if table_text:
                blocks.append(table_text)

            return

        if node.name in block_tags:
            flush_buffer()

            if node.name != "br":
                for child in node.children:
                    walk(child)

            flush_buffer()
            return

        for child in node.children:
            walk(child)

    for child in element.children:
        walk(child)

    flush_buffer()

    return "\n\n".join(blocks)


def serialize_element(element):
    return serialize_children(element)


def extract_section(elements, start_index, end_index):
    blocks = []

    for element in elements[start_index:end_index]:
        if not isinstance(element, Tag):
            continue

        # Tables are kept inline in their original position.
        if element.name == "table":
            content = serialize_table(element)
        else:
            content = serialize_element(element)

        if content:
            blocks.append(content)

    return "\n\n".join(blocks)


def main():
    if not FILING_PATH.exists():
        raise FileNotFoundError(FILING_PATH)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with FILING_PATH.open(
        "r", encoding="utf-8", errors="replace"
    ) as file:
        soup = BeautifulSoup(file, "lxml")

    elements = [
        element
        for element in soup.body.find_all(recursive=False)
        if isinstance(element, Tag)
    ]

    print(f"Top-level body elements: {len(elements)}")

    for section_name, (start_heading, end_heading) in SECTIONS.items():
        start_index = find_heading_index(elements, start_heading)
        end_index = find_heading_index(elements, end_heading)

        if end_index <= start_index:
            raise ValueError(
                f"Invalid section boundaries: {section_name}"
            )

        content = extract_section(
            elements,
            start_index,
            end_index
        )

        if not content:
            raise ValueError(f"No content extracted: {section_name}")

        output_file = OUTPUT_DIR / f"{section_name}.txt"
        output_file.write_text(content, encoding="utf-8")

        table_count = content.count("| ")

        print(f"\nExtracted: {section_name}")
        print(f"Characters: {len(content):,}")
        print(f"Tables/row markers: {table_count}")
        print(f"Output: {output_file}")


if __name__ == "__main__":
    main()
