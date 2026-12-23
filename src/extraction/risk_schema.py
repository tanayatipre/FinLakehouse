
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from src.extraction.risk_taxonomy import RiskDomain

class ExtractedRisk(BaseModel):
    risk_category: str = Field(min_length=1)

    severity: int = Field(
        ge=1,
        le=5,
    )

    risk_description: str = Field(min_length=20)

    evidence_quote: str = Field(min_length=20)

    @field_validator(
        "risk_category",
        "risk_description",
        "evidence_quote",
    )
    @classmethod
    def reject_empty_strings(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot be empty")
        return value.strip()


class RiskExtraction(BaseModel):
    ticker: str
    cik: str
    filing_date: str
    form_type: Literal["10-K", "10-Q"]
    section: Literal["item_1a", "item_1c", "item_7", "item_7a"]
    risk_domain: RiskDomain | None = None
    risk_category: str
    severity: int = Field(ge=1, le=5)
    risk_description: str = Field(min_length=20)
    evidence_quote: str = Field(min_length=20)


class RiskExtractionBatch(BaseModel):
    risks: list[ExtractedRisk] = Field(default_factory=list)
