
import re
import unicodedata

from src.extraction.risk_schema import RiskExtraction


def normalize_text(text: str) -> str:
    # Normalize curly quotation marks.
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')

    # Normalize Unicode dash characters to ordinary hyphens.
    normalized_chars = []

    for char in text:
        if unicodedata.category(char) == "Pd":
            normalized_chars.append("-")
        elif char == "\u00ad":
            # Remove soft hyphens.
            continue
        else:
            normalized_chars.append(char)

    text = "".join(normalized_chars)

    # Normalize whitespace.
    return re.sub(r"\s+", " ", text).strip()



def validate_risk_extraction(
    risk_data: dict,
    original_text: str
) -> RiskExtraction:

    validated = RiskExtraction.model_validate(risk_data)

    quote = normalize_text(validated.evidence_quote)
    source = normalize_text(original_text)

    if quote not in source:
        print("\n--- EVIDENCE VALIDATION FAILED ---")
        print("\nNormalized model quote:")
        print(repr(quote))

        print("\nNormalized source text:")
        print(repr(source))

        raise ValueError(
            "Evidence quote does not exist in the original filing chunk."
        )

    return validated
