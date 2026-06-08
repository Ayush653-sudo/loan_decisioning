from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel


class LoanRequest(BaseModel):
    loan_amount: float
    loan_tenure_months: int
    proposed_emi: float


class ApplicantProfile(BaseModel):
    applicant_name: Optional[str] = None
    employer: Optional[str] = None
    monthly_income: Optional[float] = None
    deductions: Optional[float] = None
    net_income: Optional[float] = None
    average_bank_balance: Optional[float] = None
    existing_emi: Optional[float] = None
    bounced_transactions_count: Optional[int] = None
    account_holder_name: Optional[str] = None
    extraction_confidence: Dict[str, float] = {}
    documents_processed: List[str] = []


class ApplicationCreateRequest(BaseModel):
    loan_request: LoanRequest


class Application(BaseModel):
    application_id: str
    user_id: str
    loan_request: LoanRequest
    profile: ApplicantProfile = ApplicantProfile()
    decision: Optional[Any] = None
    created_at: datetime
    updated_at: datetime
