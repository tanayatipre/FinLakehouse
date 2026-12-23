
import pytest

from src.extraction.validate_risks import validate_risk_extraction


SAMPLE_CHUNK = (
    "The Company faces risks related to global supply chains. "
    "Disruptions may affect product availability and increase costs."
)

VALID_EXTRACTION = {
    "ticker": "AAPL",
    "cik": "0000320193",
    "filing_date": "2026-11-03",
    "form_type": "10-K",
    "section": "item_1a",
    "risk_category": "Supply Chain Risk",
    "severity": 4,
    "risk_description": (
        "Global supply chain disruptions may affect product availability "
        "and increase operating costs."
    ),
    "evidence_quote": (
        "Disruptions may affect product availability and increase costs."
    ),
}


def test_valid_extraction():
    result = validate_risk_extraction(
        VALID_EXTRACTION,
        SAMPLE_CHUNK,
    )

    assert result.ticker == "AAPL"
    assert result.severity == 4


def test_invalid_evidence_quote():
    invalid_data = VALID_EXTRACTION.copy()
    invalid_data["evidence_quote"] = (
        "The company has no supply chain risks."
    )

    with pytest.raises(ValueError, match="Evidence quote"):
        validate_risk_extraction(invalid_data, SAMPLE_CHUNK)


def test_invalid_severity():
    invalid_data = VALID_EXTRACTION.copy()
    invalid_data["severity"] = 7

    with pytest.raises(ValueError):
        validate_risk_extraction(invalid_data, SAMPLE_CHUNK)
