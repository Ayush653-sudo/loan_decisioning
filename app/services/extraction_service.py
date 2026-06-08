import json
import uuid
from datetime import datetime, timezone
from app.constants import (
    EXTRACTION_FIELDS_SCHEMA,
    EXTRACTION_PROMPT_TEMPLATE,
    DEFAULT_MOCK_DOCUMENT_KEY,
    ERR_LLM_NO_JSON,
    ERR_LLM_PARSE_FAILED,
    ERR_NO_DOCUMENT,
)
from app.exceptions import ExtractionError, MockDocumentNotFoundError
from app.models.document import DocumentUploadRequest, ExtractionResult
from app.mock_documents import MOCK_DOCUMENTS
from app.services.llm_service import LLMService


def _build_fields_description() -> str:
    return "\n".join(
        f"- {field}: {description}"
        for field, description in EXTRACTION_FIELDS_SCHEMA.items()
    )


def _parse_llm_response(raw: str) -> tuple[dict, dict]:
    raw = raw.strip()
    start = raw.find("{")
    end = raw.rfind("}") + 1
    if start == -1 or end == 0:
        raise ExtractionError(ERR_LLM_NO_JSON)
    try:
        parsed = json.loads(raw[start:end])
    except json.JSONDecodeError as exc:
        raise ExtractionError(ERR_LLM_PARSE_FAILED.format(error=exc))
    return parsed.get("fields", {}), parsed.get("confidence_scores", {})


class ExtractionService:
    def __init__(self, llm_service: LLMService):
        self._llm = llm_service

    def extract(self, request: DocumentUploadRequest) -> ExtractionResult:
        base_prompt = EXTRACTION_PROMPT_TEMPLATE.format(
            fields_description=_build_fields_description()
        )

        if request.use_mock:
            key = request.mock_document_key or DEFAULT_MOCK_DOCUMENT_KEY
            mock_text = MOCK_DOCUMENTS.get(key)
            if mock_text is None:
                raise MockDocumentNotFoundError(key)
            raw_response = self._llm.query(f"{base_prompt}\n\nDocument Content:\n{mock_text}")

        elif request.pdf_base64:
            raw_response = self._llm.query_with_pdf(base_prompt, request.pdf_base64)

        elif request.image_base64 and request.image_media_type:
            raw_response = self._llm.query_with_image(
                base_prompt, request.image_base64, request.image_media_type
            )
        else:
            raise ExtractionError(ERR_NO_DOCUMENT)

        fields, confidence_scores = _parse_llm_response(raw_response)

        return ExtractionResult(
            document_id=str(uuid.uuid4()),
            document_type=request.document_type,
            extracted_at=datetime.now(timezone.utc),
            fields=fields,
            confidence_scores=confidence_scores,
            raw_llm_response=raw_response,
        )
