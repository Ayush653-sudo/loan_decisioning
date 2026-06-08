import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv(override=True)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.constants import LLM_API_TOKEN_ENV_VAR
from app.exceptions import ApplicationNotFoundError, LLMServiceError
from app.routers.applications import router as applications_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    token = os.getenv(LLM_API_TOKEN_ENV_VAR)
    if not token:
        raise RuntimeError(
            f"Required environment variable '{LLM_API_TOKEN_ENV_VAR}' is not set. "
            "Copy .env.example to .env and provide your API token."
        )
    yield


app = FastAPI(
    title="Loan Decision Automation API",
    description=(
        "AI-powered document intelligence and underwriting decision system. "
        "Extracts financial data from loan documents and applies rule-based underwriting logic."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ApplicationNotFoundError)
async def application_not_found_handler(request: Request, exc: ApplicationNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(LLMServiceError)
async def llm_service_error_handler(request: Request, exc: LLMServiceError):
    return JSONResponse(status_code=502, content={"detail": f"LLM service error: {exc}"})


app.include_router(applications_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "loan-decision-api", "version": "1.0.0"}
