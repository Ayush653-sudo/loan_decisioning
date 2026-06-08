import os
from functools import lru_cache
from fastapi import Header, HTTPException, status
from app.repositories.application_repository import ApplicationRepository
from app.services.llm_service import LLMService
from app.services.extraction_service import ExtractionService
from app.services.underwriting_service import UnderwritingService
from app.constants import LLM_API_TOKEN_ENV_VAR, ERR_USER_ID_MISSING

_repository = ApplicationRepository()
_underwriting_service = UnderwritingService()


@lru_cache(maxsize=1)
def _build_llm_service() -> LLMService:
    return LLMService(api_token=os.getenv(LLM_API_TOKEN_ENV_VAR, ""))


@lru_cache(maxsize=1)
def _build_extraction_service() -> ExtractionService:
    return ExtractionService(llm_service=_build_llm_service())


def get_current_user_id(x_user_id: str = Header(..., alias="X-User-ID")) -> str:
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ERR_USER_ID_MISSING,
        )
    return x_user_id.strip()


def get_application_repository() -> ApplicationRepository:
    return _repository


def get_llm_service() -> LLMService:
    return _build_llm_service()


def get_extraction_service() -> ExtractionService:
    return _build_extraction_service()


def get_underwriting_service() -> UnderwritingService:
    return _underwriting_service
