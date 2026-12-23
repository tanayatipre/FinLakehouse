
from src.extraction.risk_schema import RiskExtractionBatch


def attach_metadata(
    batch: RiskExtractionBatch,
    chunk: dict,
) -> list[dict]:
    results = []

    for risk in batch.risks:
        record = risk.model_dump()

        record.update({
            "chunk_id": chunk["chunk_id"],
            "ticker": chunk["ticker"],
            "cik": chunk["cik"],
            "filing_date": chunk["filing_date"],
            "form_type": chunk["form_type"],
            "section": chunk["section"],
        })

        results.append(record)

    return results
