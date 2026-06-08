from enum import Enum
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel


class DecisionOutcome(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    MANUAL_REVIEW = "MANUAL_REVIEW"


class RuleSeverity(str, Enum):
    CRITICAL = "CRITICAL"
    WARNING = "WARNING"


class RuleResult(BaseModel):
    rule_name: str
    passed: bool
    severity: RuleSeverity
    reason: str
    actual_value: Optional[float] = None
    threshold_value: Optional[float] = None


class UnderwritingDecision(BaseModel):
    application_id: str
    outcome: DecisionOutcome
    rule_results: List[RuleResult]
    summary: str
    decided_at: datetime
    missing_data_fields: List[str] = []
