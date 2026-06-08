# Loan Decision Automation API

An AI-assisted document intelligence system that extracts financial information from loan documents and applies underwriting rules to generate approval recommendations.

---

## Architecture

```
loan_decisioning/
├── app/
│   ├── main.py                          # FastAPI app, middleware, lifespan
│   ├── constants.py                     # All constants and prompt templates
│   ├── exceptions.py                    # Domain-specific exceptions
│   ├── dependencies.py                  # FastAPI dependency injection
│   ├── mock_documents.py                # Simulated OCR text for testing
│   ├── models/
│   │   ├── document.py                  # DocumentType, ExtractionResult
│   │   ├── application.py               # LoanRequest, ApplicantProfile, Application
│   │   └── decision.py                  # UnderwritingDecision, RuleResult
│   ├── repositories/
│   │   └── application_repository.py    # Singleton in-memory store (Repository Pattern)
│   ├── rules/
│   │   ├── base.py                      # Abstract UnderwritingRule (Strategy Pattern)
│   │   └── underwriting_rules.py        # 5 concrete rule implementations
│   ├── services/
│   │   ├── llm_service.py               # LLM wrapper HTTP client
│   │   ├── extraction_service.py        # Document → structured fields via LLM
│   │   └── underwriting_service.py      # Applies rules, produces decision
│   └── routers/
│       └── applications.py              # All API endpoints
├── requirements.txt
└── .env.example
```

### Design Patterns

| Pattern | Where Used | Purpose |
|---|---|---|
| **Strategy** | `app/rules/` | Each underwriting rule is an interchangeable strategy implementing `UnderwritingRule` |
| **Repository** | `ApplicationRepository` | Singleton in-memory store; user-scoped data isolation |
| **Service Layer** | `app/services/` | Business logic decoupled from HTTP concerns |
| **Dependency Injection** | `app/dependencies.py` | FastAPI DI for services and auth |

---

## Setup

```bash
cd loan_decisioning
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Interactive docs available at `http://localhost:8000/docs`.

---

## API Endpoints

### `POST /applications`
Create a new loan application.

```json
{
  "loan_request": {
    "loan_amount": 500000,
    "loan_tenure_months": 60,
    "proposed_emi": 10500
  }
}
```

**Header required:** `X-User-ID: user123`

---

### `POST /applications/{id}/documents`
Upload a document (PDF, image, or mock) to extract financial data.

**Real PDF:**
```json
{
  "document_type": "salary_slip",
  "pdf_base64": "<base64_encoded_pdf>"
}
```

**Mock (for testing):**
```json
{
  "document_type": "salary_slip",
  "use_mock": true,
  "mock_document_key": "salary_slip_sample"
}
```

Available mock keys: `salary_slip_sample`, `bank_statement_sample`, `bank_statement_risky`, `business_income_sample`, `salary_slip_low_income`

---

### `POST /applications/{id}/decision`
Run underwriting rules and generate a decision.

Returns `APPROVE`, `REJECT`, or `MANUAL_REVIEW` with per-rule explanations.

---

### `POST /applications/{id}/query`
Ask a grounded question about the application.

```json
{ "question": "What income was extracted and which rule caused manual review?" }
```

---

### `GET /applications/{id}`
Retrieve full application including profile and decision.

### `GET /applications`
List all applications for the authenticated user.

---

## Extraction Schema

| Field | Type | Source Document |
|---|---|---|
| `applicant_name` | string | Any |
| `employer` | string | Salary slip / business doc |
| `monthly_income` | float (INR) | Salary slip |
| `deductions` | float (INR) | Salary slip |
| `net_income` | float (INR) | Salary slip |
| `average_bank_balance` | float (INR) | Bank statement |
| `existing_emi` | float (INR) | Bank statement |
| `bounced_transactions_count` | int | Bank statement |
| `account_holder_name` | string | Bank statement |

Each field includes a `confidence_score` (0.0–1.0). A score of `0.0` means the field was not found.

Multiple documents can be uploaded per application. Fields are merged — later uploads overwrite earlier values for the same field.

---

## Underwriting Rules

| Rule | Threshold | Severity | Decision on Failure |
|---|---|---|---|
| Minimum Monthly Income | Net income ≥ ₹25,000 | CRITICAL | REJECT |
| FOIR | (Existing EMI + Proposed EMI) / Net Income ≤ 50% | CRITICAL | REJECT |
| Repayment Capacity | Residual income after all EMIs ≥ 20% of net income | CRITICAL | REJECT |
| Average Bank Balance | Balance ≥ 3× proposed EMI | WARNING | MANUAL_REVIEW |
| Bounced Transactions | ≤ 2 bounces (> 4 escalates to CRITICAL) | WARNING / CRITICAL | MANUAL_REVIEW / REJECT |

**Decision logic:**
- Any CRITICAL failure → `REJECT`
- Only WARNING failures or missing data → `MANUAL_REVIEW`
- All rules pass → `APPROVE`

---

## Security & Access Control

All endpoints require `X-User-ID` header. Data is stored and retrieved strictly per `user_id` — one user cannot access another user's applications.

The LLM API token (`LLM_API_TOKEN`) is a server-side secret loaded from environment variables and never returned to clients. Documents uploaded by clients are forwarded to the LLM as base64 payloads; raw document data is not persisted beyond the in-memory extraction result.

**In a production system:**
- Replace the `X-User-ID` header with JWT/OAuth2 token validation
- Store documents in encrypted object storage (e.g., S3 with SSE) scoped to application IDs
- Use a proper database with row-level security instead of in-memory storage
- Implement rate limiting and audit logging per user

---

## Assumptions & Limitations

- **Storage is in-memory**: All data is lost on server restart. Replace `ApplicationRepository` with a database-backed implementation for production.
- **OCR is delegated to the LLM**: The LLM wrapper is expected to handle raw text extraction from PDFs and images. No separate OCR step is performed.
- **Numeric extraction accuracy**: LLM extraction can misparse formatting (e.g., `1,00,000` vs `100000`). Confidence scores signal uncertainty.
- **FOIR uses net income**: Some lenders use gross income for FOIR; this implementation uses net take-home.
- **No forgery detection**: Document authenticity and tampering are not verified.
- **Proposed EMI must be supplied**: The system does not calculate EMI from loan amount and rate; it is caller-provided.
- **Thread safety**: The repository uses threading locks suitable for a single-process deployment. For multi-worker setups, move to a shared store.
