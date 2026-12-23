
import pytest

from src.extraction.process_risk_response import process_risk_response


SAMPLE_CHUNK = {
    "chunk_id": "AAPL_2026-11-03_item_1a_0000",
    "ticker": "AAPL",
    "cik": "0000320193",
    "filing_date": "2026-11-03",
    "form_type": "10-K",
    "section": "item_1a",
    "text": (
        "The Company faces risks related to global supply chains. "
        "Disruptions may affect product availability and increase costs."
    ),
}

VALID_RESPONSE = {
    "risks": [
        {
            "risk_category": "Supply Chain Risk",
            "severity": 4,
            "risk_description": (
                "Global supply chain disruptions may affect product "
                "availability and increase operating costs."
            ),
            "evidence_quote": (
                "Disruptions may affect product availability and increase costs."
            ),
        }
    ]
}


def test_process_valid_response():
    records = process_risk_response(VALID_RESPONSE, SAMPLE_CHUNK)

    assert len(records) == 1
    assert records[0]["ticker"] == "AAPL"
    assert records[0]["chunk_id"] == SAMPLE_CHUNK["chunk_id"]


def test_process_empty_response():
    records = process_risk_response({"risks": []}, SAMPLE_CHUNK)

    assert records == []


def test_reject_ungrounded_evidence():
    invalid_response = {
        "risks": [
            {
                **VALID_RESPONSE["risks"][0],
                "evidence_quote": "The company has no supply chain risks.",
            }
        ]
    }

    with pytest.raises(ValueError, match="Evidence quote"):
        process_risk_response(invalid_response, SAMPLE_CHUNK)
