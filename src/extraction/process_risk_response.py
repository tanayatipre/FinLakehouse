
from src.extraction.risk_schema import (
    RiskExtraction,
    RiskExtractionBatch,
)
from src.extraction.validate_risks import validate_risk_extraction


def process_risk_response(
    response: dict,
    chunk: dict,
) -> list[dict]:

    batch = RiskExtractionBatch.model_validate(response)

    validated_records = []

    for risk in batch.risks:
        risk_data = risk.model_dump()

        risk_data.update({
            "ticker": chunk["ticker"],
            "cik": chunk["cik"],
            "filing_date": chunk["filing_date"],
            "form_type": chunk["form_type"],
            "section": chunk["section"],
        })

        validated = validate_risk_extraction(
            risk_data,
            chunk["text"],
        )

        record = validated.model_dump()
        record["chunk_id"] = chunk["chunk_id"]

        validated_records.append(record)

    return validated_records
