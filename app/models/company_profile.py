from pydantic import BaseModel, Field, field_validator
from typing import Optional
from enum import Enum


class EnrichmentStatus(str, Enum):
    OK = "OK"
    LOW_SIGNAL_SCRAPE = "Low_Signal_Scrape"
    LOW_CONFIDENCE = "Low_Confidence"
    FAILED = "Failed"


class CompanyProfile(BaseModel):
    # ── Factual fields ──────────────────────────────────────────────
    company_legal_name: Optional[str] = Field(
        default=None,
        description="The company's actual legal or operating name as it appears on their website."
    )

    website_url: str = Field(
        description="The source URL that was scraped to produce this profile."
    )

    primary_industry: Optional[str] = Field(
        default=None,
        description="Broad sector classification — e.g. B2B SaaS, Professional Services, Logistics, Industrial IoT."
    )

    # ── Differentiating fields (placeholders) ───────────────────────
    business_model: Optional[str] = Field(
        default=None,
        description="How the company creates and delivers value. To be replaced with Literal enum."
    )

    delivery_model: Optional[str] = Field(
        default=None,
        description="How the company delivers to clients. To be replaced with Literal enum."
    )

    target_customer_profile: Optional[str] = Field(
        default=None,
        description="Who the company sells to — segment, size, vertical. To be replaced with Literal enum."
    )

    core_value_proposition: Optional[str] = Field(
        default=None,
        description="A synthesized 1-2 sentence statement of the problem they solve and for whom, written by the LLM from source material."
    )

    # ── Quality control fields ──────────────────────────────────────
    extraction_confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Confidence score between 0 and 1. Records below 0.85 route to review queue."
    )

    enrichment_status: EnrichmentStatus = Field(
        default=EnrichmentStatus.OK,
        description="Pipeline status for this record."
    )

    extraction_notes: Optional[str] = Field(
        default=None,
        description="Any flags or observations from the extraction process — low signal indicators, ambiguous categorisations, etc."
    )

    class Config:
        use_enum_values = True