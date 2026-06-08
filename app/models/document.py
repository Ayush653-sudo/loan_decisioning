from enum import Enum
from typing import Any, Dict, Optional
from datetime import datetime
from pydantic import BaseModel


class DocumentType(str, Enum):
    SALARY_SLIP = "salary_slip"
    BANK_STATEMENT = "bank_statement"
    BUSINESS_INCOME = "business_income"
    TAX_RETURN = "tax_return"
    IDENTITY = "identity"


class DocumentUploadRequest(BaseModel):
    document_type: DocumentType
    pdf_base64: Optional[str] = None
    image_base64: Optional[str] = None
    image_media_type: Optional[str] = None
    use_mock: bool = False
    mock_document_key: Optional[str] = None


class ExtractionResult(BaseModel):
    document_id: str
    document_type: DocumentType
    extracted_at: datetime
    fields: Dict[str, Optional[Any]]
    confidence_scores: Dict[str, float]
    raw_llm_response: str
