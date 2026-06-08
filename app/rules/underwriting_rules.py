from app.rules.base import UnderwritingRule
from app.models.application import ApplicantProfile, LoanRequest
from app.models.decision import RuleResult, RuleSeverity
from app.constants import (
    MINIMUM_MONTHLY_INCOME,
    MAXIMUM_FOIR,
    MINIMUM_BANK_BALANCE_MULTIPLIER,
    MAXIMUM_BOUNCED_TRANSACTIONS,
    MINIMUM_REPAYMENT_BUFFER_RATIO,
    CRITICAL_BOUNCED_TRANSACTIONS_MULTIPLIER,
    RULE_NAME_MINIMUM_INCOME,
    RULE_NAME_FOIR,
    RULE_NAME_BANK_BALANCE,
    RULE_NAME_BOUNCED_TRANSACTIONS,
    RULE_NAME_REPAYMENT_CAPACITY,
    MSG_INCOME_UNAVAILABLE_INCOME_CHECK,
    MSG_INCOME_UNAVAILABLE_FOIR,
    MSG_BANK_BALANCE_UNAVAILABLE,
    MSG_BOUNCED_UNAVAILABLE,
    MSG_INCOME_UNAVAILABLE_REPAYMENT,
    REASON_INCOME_PASS,
    REASON_INCOME_FAIL,
    REASON_FOIR_PASS,
    REASON_FOIR_FAIL,
    REASON_BALANCE_PASS,
    REASON_BALANCE_FAIL,
    REASON_BOUNCED_PASS,
    REASON_BOUNCED_FAIL,
    REASON_REPAYMENT_PASS,
    REASON_REPAYMENT_FAIL,
)


class MinimumIncomeRule(UnderwritingRule):

    @property
    def name(self) -> str:
        return RULE_NAME_MINIMUM_INCOME

    def evaluate(self, profile: ApplicantProfile, loan_request: LoanRequest) -> RuleResult:
        if profile.net_income is None:
            return RuleResult(
                rule_name=self.name,
                passed=False,
                severity=RuleSeverity.WARNING,
                reason=MSG_INCOME_UNAVAILABLE_INCOME_CHECK,
            )
        passed = profile.net_income >= MINIMUM_MONTHLY_INCOME
        reason_template = REASON_INCOME_PASS if passed else REASON_INCOME_FAIL
        return RuleResult(
            rule_name=self.name,
            passed=passed,
            severity=RuleSeverity.CRITICAL,
            reason=reason_template.format(
                income=profile.net_income,
                threshold=MINIMUM_MONTHLY_INCOME,
            ),
            actual_value=profile.net_income,
            threshold_value=MINIMUM_MONTHLY_INCOME,
        )


class FOIRRule(UnderwritingRule):

    @property
    def name(self) -> str:
        return RULE_NAME_FOIR

    def evaluate(self, profile: ApplicantProfile, loan_request: LoanRequest) -> RuleResult:
        if profile.net_income is None:
            return RuleResult(
                rule_name=self.name,
                passed=False,
                severity=RuleSeverity.WARNING,
                reason=MSG_INCOME_UNAVAILABLE_FOIR,
            )
        existing_emi = profile.existing_emi or 0.0
        total_obligations = existing_emi + loan_request.proposed_emi
        foir = total_obligations / profile.net_income if profile.net_income > 0 else float("inf")
        passed = foir <= MAXIMUM_FOIR
        reason_template = REASON_FOIR_PASS if passed else REASON_FOIR_FAIL
        return RuleResult(
            rule_name=self.name,
            passed=passed,
            severity=RuleSeverity.CRITICAL,
            reason=reason_template.format(
                foir=foir,
                limit=MAXIMUM_FOIR,
                obligations=total_obligations,
                income=profile.net_income,
            ),
            actual_value=round(foir, 4),
            threshold_value=MAXIMUM_FOIR,
        )


class BankBalanceRule(UnderwritingRule):

    @property
    def name(self) -> str:
        return RULE_NAME_BANK_BALANCE

    def evaluate(self, profile: ApplicantProfile, loan_request: LoanRequest) -> RuleResult:
        if profile.average_bank_balance is None:
            return RuleResult(
                rule_name=self.name,
                passed=False,
                severity=RuleSeverity.WARNING,
                reason=MSG_BANK_BALANCE_UNAVAILABLE,
            )
        required_balance = loan_request.proposed_emi * MINIMUM_BANK_BALANCE_MULTIPLIER
        passed = profile.average_bank_balance >= required_balance
        reason_template = REASON_BALANCE_PASS if passed else REASON_BALANCE_FAIL
        return RuleResult(
            rule_name=self.name,
            passed=passed,
            severity=RuleSeverity.WARNING,
            reason=reason_template.format(
                balance=profile.average_bank_balance,
                multiplier=MINIMUM_BANK_BALANCE_MULTIPLIER,
                required=required_balance,
            ),
            actual_value=profile.average_bank_balance,
            threshold_value=required_balance,
        )


class BouncedTransactionRule(UnderwritingRule):

    @property
    def name(self) -> str:
        return RULE_NAME_BOUNCED_TRANSACTIONS

    def evaluate(self, profile: ApplicantProfile, loan_request: LoanRequest) -> RuleResult:
        if profile.bounced_transactions_count is None:
            return RuleResult(
                rule_name=self.name,
                passed=False,
                severity=RuleSeverity.WARNING,
                reason=MSG_BOUNCED_UNAVAILABLE,
            )
        count = profile.bounced_transactions_count
        passed = count <= MAXIMUM_BOUNCED_TRANSACTIONS
        severity = (
            RuleSeverity.CRITICAL
            if count > MAXIMUM_BOUNCED_TRANSACTIONS * CRITICAL_BOUNCED_TRANSACTIONS_MULTIPLIER
            else RuleSeverity.WARNING
        )
        reason_template = REASON_BOUNCED_PASS if passed else REASON_BOUNCED_FAIL
        return RuleResult(
            rule_name=self.name,
            passed=passed,
            severity=severity,
            reason=reason_template.format(count=count, limit=MAXIMUM_BOUNCED_TRANSACTIONS),
            actual_value=float(count),
            threshold_value=float(MAXIMUM_BOUNCED_TRANSACTIONS),
        )


class RepaymentCapacityRule(UnderwritingRule):

    @property
    def name(self) -> str:
        return RULE_NAME_REPAYMENT_CAPACITY

    def evaluate(self, profile: ApplicantProfile, loan_request: LoanRequest) -> RuleResult:
        if profile.net_income is None:
            return RuleResult(
                rule_name=self.name,
                passed=False,
                severity=RuleSeverity.WARNING,
                reason=MSG_INCOME_UNAVAILABLE_REPAYMENT,
            )
        existing_emi = profile.existing_emi or 0.0
        disposable = profile.net_income - existing_emi - loan_request.proposed_emi
        required_buffer = profile.net_income * MINIMUM_REPAYMENT_BUFFER_RATIO
        passed = disposable >= required_buffer
        reason_template = REASON_REPAYMENT_PASS if passed else REASON_REPAYMENT_FAIL
        return RuleResult(
            rule_name=self.name,
            passed=passed,
            severity=RuleSeverity.CRITICAL,
            reason=reason_template.format(
                disposable=disposable,
                ratio=MINIMUM_REPAYMENT_BUFFER_RATIO,
                required=required_buffer,
            ),
            actual_value=round(disposable, 2),
            threshold_value=round(required_buffer, 2),
        )
