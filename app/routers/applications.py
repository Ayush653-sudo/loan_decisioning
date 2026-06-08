import json
import uuid
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.dependencies import (
    get_application_repository,
    get_current_user_id,
    get_extraction_service,
    get_llm_service,
    get_underwriting_service,
)
from app.exceptions import ExtractionError, LLMServiceError, MockDocumentNotFoundError
from app.models.application import Application, ApplicationCreateRequest, ApplicantProfile
from app.models.decision import UnderwritingDecision
from app.models.document import DocumentUploadRequest, ExtractionResult
from app.repositories.application_repository import ApplicationRepository
from app.services.extraction_service import ExtractionService
from app.services.llm_service import LLMService
from app.services.underwriting_service import UnderwritingService
from app.constants import (
    PROFILE_NUMERIC_FIELDS,
    PROFILE_INTEGER_FIELDS,
    QA_PROMPT_TEMPLATE,
    ERR_APPLICATION_NOT_FOUND,
    ERR_NO_DECISION_YET,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    application_id: str
    question: str
    answer: str


def _require_application(
    application_id: str,
    user_id: str,
    repo: ApplicationRepository,
) -> Application:
    application = repo.get(user_id, application_id)
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ERR_APPLICATION_NOT_FOUND.format(application_id=application_id),
        )
    return application


def _merge_profile_fields(
    existing: ApplicantProfile,
    extracted_fields: dict,
    confidence_scores: dict,
    document_id: str,
) -> ApplicantProfile:
    data = existing.model_dump()

    for field, value in extracted_fields.items():
        if value is None:
            continue
        try:
            if field in PROFILE_NUMERIC_FIELDS:
                data[field] = float(value)
            elif field in PROFILE_INTEGER_FIELDS:
                data[field] = int(float(value))
            else:
                data[field] = value
        except (TypeError, ValueError):
            pass

    data["extraction_confidence"] = {
        **existing.extraction_confidence,
        **{k: float(v) for k, v in confidence_scores.items() if v is not None},
    }
    data["documents_processed"] = existing.documents_processed + [document_id]

    return ApplicantProfile(**data)


@router.post("", response_model=Application, status_code=status.HTTP_201_CREATED)
def create_application(
    body: ApplicationCreateRequest,
    user_id: str = Depends(get_current_user_id),
    repo: ApplicationRepository = Depends(get_application_repository),
) -> Application:
    now = datetime.now(timezone.utc)
    application = Application(
        application_id=str(uuid.uuid4()),
        user_id=user_id,
        loan_request=body.loan_request,
        created_at=now,
        updated_at=now,
    )
    return repo.create(user_id, application)


@router.get("", response_model=List[Application])
def list_applications(
    user_id: str = Depends(get_current_user_id),
    repo: ApplicationRepository = Depends(get_application_repository),
) -> List[Application]:
    return repo.list_by_user(user_id)


@router.get("/{application_id}", response_model=Application)
def get_application(
    application_id: str,
    user_id: str = Depends(get_current_user_id),
    repo: ApplicationRepository = Depends(get_application_repository),
) -> Application:
    return _require_application(application_id, user_id, repo)


@router.post("/{application_id}/documents", response_model=ExtractionResult)
def upload_document(
    application_id: str,
    body: DocumentUploadRequest,
    user_id: str = Depends(get_current_user_id),
    repo: ApplicationRepository = Depends(get_application_repository),
    extraction_svc: ExtractionService = Depends(get_extraction_service),
) -> ExtractionResult:
    application = _require_application(application_id, user_id, repo)

    try:
        result = extraction_svc.extract(body)
    except MockDocumentNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except ExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    except LLMServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

    updated_profile = _merge_profile_fields(
        application.profile,
        result.fields,
        result.confidence_scores,
        result.document_id,
    )

    updated_application = application.model_copy(
        update={"profile": updated_profile, "updated_at": datetime.now(timezone.utc), "decision": None}
    )
    repo.update(user_id, updated_application)

    return result


@router.post("/{application_id}/decision", response_model=UnderwritingDecision)
def run_underwriting(
    application_id: str,
    user_id: str = Depends(get_current_user_id),
    repo: ApplicationRepository = Depends(get_application_repository),
    underwriting_svc: UnderwritingService = Depends(get_underwriting_service),
) -> UnderwritingDecision:
    application = _require_application(application_id, user_id, repo)

    decision = underwriting_svc.evaluate(
        application_id=application_id,
        profile=application.profile,
        loan_request=application.loan_request,
    )

    updated_application = application.model_copy(
        update={"decision": decision, "updated_at": datetime.now(timezone.utc)}
    )
    repo.update(user_id, updated_application)

    return decision


@router.post("/{application_id}/query", response_model=QueryResponse)
def query_application(
    application_id: str,
    body: QueryRequest,
    user_id: str = Depends(get_current_user_id),
    repo: ApplicationRepository = Depends(get_application_repository),
    llm: LLMService = Depends(get_llm_service),
) -> QueryResponse:
    application = _require_application(application_id, user_id, repo)

    decision_json = (
        json.dumps(application.decision.model_dump(), indent=2, default=str)
        if application.decision
        else ERR_NO_DECISION_YET.format(application_id=application_id)
    )

    prompt = QA_PROMPT_TEMPLATE.format(
        profile_json=json.dumps(application.profile.model_dump(), indent=2, default=str),
        loan_request_json=json.dumps(application.loan_request.model_dump(), indent=2),
        decision_json=decision_json,
        question=body.question,
    )

    try:
        answer = llm.query(prompt)
    except LLMServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))

    return QueryResponse(
        application_id=application_id,
        question=body.question,
        answer=answer,
    )
