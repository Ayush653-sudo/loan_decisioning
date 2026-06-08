LLM_API_BASE_URL = "https://llm-wrapper-741152993481.asia-south1.run.app"
LLM_QUERY_ENDPOINT = "/llm/query"
LLM_API_TOKEN_ENV_VAR = "LLM_API_TOKEN"
LLM_REQUEST_TIMEOUT_SECONDS = 60.0

MINIMUM_MONTHLY_INCOME = 25_000.0
MAXIMUM_FOIR = 0.50
MINIMUM_BANK_BALANCE_MULTIPLIER = 3
MAXIMUM_BOUNCED_TRANSACTIONS = 2
MINIMUM_REPAYMENT_BUFFER_RATIO = 0.20
CRITICAL_BOUNCED_TRANSACTIONS_MULTIPLIER = 2

X_USER_ID_HEADER = "X-User-ID"
DEFAULT_MOCK_DOCUMENT_KEY = "salary_slip_sample"

PROFILE_NUMERIC_FIELDS = {
    "monthly_income",
    "deductions",
    "net_income",
    "average_bank_balance",
    "existing_emi",
}

PROFILE_INTEGER_FIELDS = {
    "bounced_transactions_count",
}

PROFILE_TEXT_FIELDS = {
    "applicant_name",
    "employer",
    "account_holder_name",
}

PROFILE_ALL_FIELDS = [
    "applicant_name",
    "employer",
    "monthly_income",
    "deductions",
    "net_income",
    "average_bank_balance",
    "existing_emi",
    "bounced_transactions_count",
    "account_holder_name",
]

# ── Rule names ─────────────────────────────────────────────────────────────────

RULE_NAME_MINIMUM_INCOME = "Minimum Monthly Income"
RULE_NAME_FOIR = "Fixed Obligation to Income Ratio (FOIR)"
RULE_NAME_BANK_BALANCE = "Minimum Average Bank Balance"
RULE_NAME_BOUNCED_TRANSACTIONS = "Bounced Transaction Check"
RULE_NAME_REPAYMENT_CAPACITY = "Repayment Capacity"

# ── Rule missing-data messages ─────────────────────────────────────────────────

MSG_INCOME_UNAVAILABLE_INCOME_CHECK = (
    "Net income data unavailable; minimum income check deferred to manual review."
)
MSG_INCOME_UNAVAILABLE_FOIR = "Net income unavailable; FOIR cannot be computed."
MSG_BANK_BALANCE_UNAVAILABLE = (
    "Average bank balance data unavailable; manual verification recommended."
)
MSG_BOUNCED_UNAVAILABLE = "Bounced transaction data unavailable; manual review required."
MSG_INCOME_UNAVAILABLE_REPAYMENT = (
    "Net income unavailable; repayment capacity cannot be assessed."
)

# ── Rule reason templates ──────────────────────────────────────────────────────

REASON_INCOME_PASS = (
    "Net income \u20b9{income:,.0f} meets the minimum threshold of \u20b9{threshold:,.0f}."
)
REASON_INCOME_FAIL = (
    "Net income \u20b9{income:,.0f} is below the minimum threshold of \u20b9{threshold:,.0f}."
)

REASON_FOIR_PASS = "FOIR {foir:.1%} is within the permissible limit of {limit:.0%}."
REASON_FOIR_FAIL = (
    "FOIR {foir:.1%} exceeds the permissible limit of {limit:.0%}. "
    "Total monthly obligations: \u20b9{obligations:,.0f} against net income \u20b9{income:,.0f}."
)

REASON_BALANCE_PASS = (
    "Average balance \u20b9{balance:,.0f} satisfies the {multiplier}x EMI requirement "
    "of \u20b9{required:,.0f}."
)
REASON_BALANCE_FAIL = (
    "Average balance \u20b9{balance:,.0f} is below the {multiplier}x EMI requirement "
    "of \u20b9{required:,.0f}."
)

REASON_BOUNCED_PASS = (
    "{count} bounced transaction(s) found, within the acceptable limit of {limit}."
)
REASON_BOUNCED_FAIL = (
    "{count} bounced transaction(s) found, exceeding the acceptable limit of {limit}."
)

REASON_REPAYMENT_PASS = (
    "Residual disposable income \u20b9{disposable:,.0f} exceeds the "
    "{ratio:.0%} buffer of \u20b9{required:,.0f}."
)
REASON_REPAYMENT_FAIL = (
    "Residual disposable income \u20b9{disposable:,.0f} falls below the required "
    "{ratio:.0%} buffer of \u20b9{required:,.0f}."
)

# ── Decision summary templates ─────────────────────────────────────────────────

DECISION_SUMMARY_REJECT = "Application rejected. Failed critical rule(s): {failed_rules}."
DECISION_SUMMARY_MANUAL_REVIEW = "Manual review required. Flagged item(s): {flagged_items}."
DECISION_SUMMARY_APPROVE = "Application approved. All underwriting criteria satisfied."
DECISION_MISSING_DATA_LABEL = "missing data fields: {fields}"

# ── Error and validation messages ──────────────────────────────────────────────

ERR_LLM_NO_JSON = "LLM response did not contain a valid JSON object."
ERR_LLM_PARSE_FAILED = "Failed to parse extraction JSON: {error}"
ERR_NO_DOCUMENT = (
    "No document provided. Supply pdf_base64, image_base64 + image_media_type, "
    "or set use_mock=true."
)
ERR_USER_ID_MISSING = "X-User-ID header is required and cannot be empty."
ERR_APPLICATION_NOT_FOUND = "Application '{application_id}' not found."
ERR_NO_DECISION_YET = (
    "No decision available. Run POST /applications/{application_id}/decision first."
)

# ── LLM prompt templates ───────────────────────────────────────────────────────

EXTRACTION_FIELDS_SCHEMA = {
    "applicant_name": "Full name of the applicant as printed on the document",
    "employer": "Name of the employer or business entity",
    "monthly_income": "Gross monthly income in INR (numeric value only, no currency symbols or commas)",
    "deductions": "Total monthly deductions in INR (numeric value only)",
    "net_income": "Net take-home monthly income in INR (numeric value only)",
    "average_bank_balance": "Average monthly bank balance in INR (numeric value only)",
    "existing_emi": "Total existing monthly EMI obligations in INR (numeric value only)",
    "bounced_transactions_count": "Number of bounced or returned transactions (integer only)",
    "account_holder_name": "Account holder name exactly as it appears on the bank account",
}

EXTRACTION_PROMPT_TEMPLATE = """You are a financial document extraction specialist.

Extract the following fields from the provided document and return a JSON object with exactly two keys: "fields" and "confidence_scores".

Fields to extract:
{fields_description}

Rules:
- Return numeric fields as numbers (not strings).
- Return null for any field not present or inferable from the document.
- confidence_scores must be a float between 0.0 and 1.0 per field (0.0 if field is null).
- Do NOT include any text, explanation, or markdown outside the JSON object.

Return format:
{{
  "fields": {{
    "applicant_name": <string or null>,
    "employer": <string or null>,
    "monthly_income": <number or null>,
    "deductions": <number or null>,
    "net_income": <number or null>,
    "average_bank_balance": <number or null>,
    "existing_emi": <number or null>,
    "bounced_transactions_count": <integer or null>,
    "account_holder_name": <string or null>
  }},
  "confidence_scores": {{
    "applicant_name": <0.0-1.0>,
    "employer": <0.0-1.0>,
    "monthly_income": <0.0-1.0>,
    "deductions": <0.0-1.0>,
    "net_income": <0.0-1.0>,
    "average_bank_balance": <0.0-1.0>,
    "existing_emi": <0.0-1.0>,
    "bounced_transactions_count": <0.0-1.0>,
    "account_holder_name": <0.0-1.0>
  }}
}}"""

QA_PROMPT_TEMPLATE = """You are a loan underwriting assistant. Answer the question below based solely on the provided application data. Be concise, factual, and reference specific extracted values where applicable. If the information is unavailable, state that clearly.

Applicant Profile:
{profile_json}

Loan Request:
{loan_request_json}

Underwriting Decision:
{decision_json}

Question: {question}"""
