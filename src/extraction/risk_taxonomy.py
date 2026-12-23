
from typing import Literal

from pydantic import BaseModel, Field


RiskDomain = Literal[
    "Regulatory & Legal",
    "Cybersecurity & Data Privacy",
    "Technology & AI",
    "Supply Chain & Third-Party",
    "Financial & Liquidity",
    "Market & Competition",
    "Macroeconomic & Geopolitical",
    "Operational & Business Continuity",
    "Intellectual Property & Content",
    "Product Quality & Safety",
    "Human Capital",
    "Environmental & Public Health",
    "Strategic & Investment",
]


RISK_DOMAINS = [
    "Regulatory & Legal",
    "Cybersecurity & Data Privacy",
    "Technology & AI",
    "Supply Chain & Third-Party",
    "Financial & Liquidity",
    "Market & Competition",
    "Macroeconomic & Geopolitical",
    "Operational & Business Continuity",
    "Intellectual Property & Content",
    "Product Quality & Safety",
    "Human Capital",
    "Environmental & Public Health",
    "Strategic & Investment",
]


class RiskClassification(BaseModel):
    risk_domain: RiskDomain
    reasoning: str = Field(min_length=10)
