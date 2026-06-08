from abc import ABC, abstractmethod
from app.models.application import ApplicantProfile, LoanRequest
from app.models.decision import RuleResult


class UnderwritingRule(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def evaluate(self, profile: ApplicantProfile, loan_request: LoanRequest) -> RuleResult:
        pass
