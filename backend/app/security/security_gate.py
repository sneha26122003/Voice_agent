from app.security.risk_classifier import RiskClassifier, RiskLevel
from app.security.approval_handler import ApprovalHandler
from app.security.audit_logger import AuditLogger
from typing import Callable, Optional

class SecurityGate:
    """
    Main security interface — every command goes through this
    before being executed by any agent.
    """

    def __init__(self):
        self.classifier = RiskClassifier()
        self.approval = ApprovalHandler()
        self.logger = AuditLogger()

    async def check(
        self,
        command: str,
        send_fn: Callable = None,
        session_id: str = "default"
    ) -> dict:
        """
        Full security check pipeline.
        Returns dict with: allowed, risk_level, reason, assessment
        """
        assessment = await self.classifier.classify(command)
        print(f"[Security] '{command[:50]}' → {assessment.level.value} "
              f"(score: {assessment.score})")

        # Low risk — auto execute, no user interaction
        if assessment.level == RiskLevel.LOW:
            self.logger.log(command, assessment,
                           approved=True, executed=True,
                           session_id=session_id)
            return {
                "allowed": True,
                "risk_level": assessment.level.value,
                "risk_score": assessment.score,
                "reason": assessment.reason,
                "auto_executed": True,
            }

        # Medium/High/Critical — need approval
        if send_fn is None:
            # No WebSocket available — allow medium, block high+
            allowed = assessment.level == RiskLevel.MEDIUM
            self.logger.log(command, assessment,
                           approved=allowed, executed=allowed,
                           session_id=session_id)
            return {
                "allowed": allowed,
                "risk_level": assessment.level.value,
                "risk_score": assessment.score,
                "reason": assessment.reason,
                "auto_executed": False,
            }

        approved = await self.approval.request_approval(
            command, assessment, send_fn
        )

        self.logger.log(command, assessment,
                       approved=approved, executed=approved,
                       session_id=session_id)

        return {
            "allowed": approved,
            "risk_level": assessment.level.value,
            "risk_score": assessment.score,
            "reason": assessment.reason,
            "auto_executed": False,
        }

    def handle_approval_response(self, approval_id: str,
                                  response: str,
                                  confirm_phrase: str = None) -> bool:
        """Process user's approval response."""
        response = response.strip().lower()

        if confirm_phrase:
            approved = response.upper() == confirm_phrase.upper()
        else:
            approved = response in ["yes", "y", "approve",
                                    "ok", "confirm", "allow"]

        self.approval.resolve(approval_id, approved)
        return approved

    def get_audit_log(self, limit: int = 50) -> list[dict]:
        return self.logger.get_recent(limit)

    def get_stats(self) -> dict:
        return self.logger.get_stats()

security_gate = SecurityGate()