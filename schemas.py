from typing import Literal, Optional
from pydantic import BaseModel, Field

class CheckRequest(BaseModel):
  raw_text:str=Field(...,description="Multiline or comma-seperated list of CINs and LLPINs",examples=["L17110MH1973PLC019786\nAAA-1234"])

class ParsedIdentifier(BaseModel):
    input: str
    normalized: str
    is_valid: bool
    entity_category: Literal["Company", "LLP"]
    listing_status: Optional[str] = None
    industry_code: Optional[str] = None
    state: Optional[str] = None
    state_code: Optional[str] = None
    incorporation_year: Optional[int] = None
    company_type: Optional[str] = None
    company_type_code: Optional[str] = None
    registration_number: Optional[str] = None
    errors: list[str] = Field(default_factory=list)


class SummaryCounts(BaseModel):
    total: int
    valid: int
    invalid: int
    companies: int
    llps: int


class CheckResponse(BaseModel):
    summary: SummaryCounts
    results: list[ParsedIdentifier]
