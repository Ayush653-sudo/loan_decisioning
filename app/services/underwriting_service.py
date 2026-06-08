from datetime import datetime, timezone
from typing import List
from app.models.application import ApplicantProfile, LoanRequest
from app.models.decision import DecisionOutcome, RuleSeverity, UnderwritingDecision
from app.rules.base import UnderwritingRule
from app.rules.underwriting_rules import (
    BouncedTransactionRule,
    FOIRRule,
    BankBalanceRule,
    MinimumIncomeRule,
    RepaymentCapacityRule,
)
from app.constants import (
    PROFILE_ALL_FIELDS,
    DECISION_SUMMARY_APPROVE,
    DECISION_SUMMARY_REJECT,
    DECISION_SUMMARY_MANUAL_REVIEW,
    DECISION_MISSING_DATA_LABEL,
)


class UnderwritingService:
    def __init__(self):
        self._rules: List[UnderwritingRule] = [
            MinimumIncomeRule(),
            FOIRRule(),
            BankBalanceRule(),
            BouncedTransactionRule(),
            RepaymentCapacityRule(),
        ]

    def evaluate(
        self,
        application_id: str,
        profile: ApplicantProfile,
        loan_request: LoanRequest,
    ) -> UnderwritingDecision:
        missing_fields = [
            field for field in PROFILE_ALL_FIELDS if getattr(profile, field, None) is None
        ]

        rule_results = [rule.evaluate(profile, loan_request) for rule in self._rules]

        critical_failures = [
            r for r in rule_results if not r.passed and r.severity == RuleSeverity.CRITICAL
        ]
        warning_failures = [
            r for r in rule_results if not r.passed and r.severity == RuleSeverity.WARNING
        ]

        if critical_failures:
            outcome = DecisionOutcome.REJECT
            summary = DECISION_SUMMARY_REJECT.format(
                failed_rules=", ".join(r.rule_name for r in critical_failures)
            )
        elif warning_failures or missing_fields:
            outcome = DecisionOutcome.MANUAL_REVIEW
            flagged = [r.rule_name for r in warning_failures]
            if missing_fields:
                flagged.append(
                    DECISION_MISSING_DATA_LABEL.format(fields=", ".join(missing_fields))
                )
            summary = DECISION_SUMMARY_MANUAL_REVIEW.format(flagged_items="; ".join(flagged))
        else:
            outcome = DecisionOutcome.APPROVE
            summary = DECISION_SUMMARY_APPROVE

        return UnderwritingDecision(
            application_id=application_id,
            outcome=outcome,
            rule_results=rule_results,
            summary=summary,
            decided_at=datetime.now(timezone.utc),
            missing_data_fields=missing_fields,
        )
