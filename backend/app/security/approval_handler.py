import asyncio
from typing import Optional, Callable
from app.security.risk_classifier import RiskAssessment, RiskLevel

class ApprovalHandler:
    """
    Manages the approval flow for medium/high/critical commands.
    Integrates with WebSocket to ask user for permission.
    """

    def __init__(self):
        self._pending: dict[str, asyncio.Future] = {}

    async def request_approval(
        self,
        command: str,
        assessment: RiskAssessment,
        send_fn: Callable,       # WebSocket send function
        timeout: int = 30
    ) -> bool:
        """
        Send approval request to user and wait for response.
        Returns True if approved, False if denied or timed out.
        """
        approval_id = f"approval_{id(command)}"

        if assessment.level == RiskLevel.MEDIUM:
            await send_fn({
                "type": "security_notify",
                "approval_id": approval_id,
                "command": command,
                "risk_level": "medium",
                "risk_score": assessment.score,
                "reason": assessment.reason,
                "message": f"Executing in 5 seconds — send 'cancel' to stop",
                "auto_execute_in": 5
            })
            try:
                future = asyncio.get_event_loop().create_future()
                self._pending[approval_id] = future
                result = await asyncio.wait_for(future, timeout=5)
                return result
            except asyncio.TimeoutError:
                self._pending.pop(approval_id, None)
                return True  # Auto-execute after timeout

        elif assessment.level == RiskLevel.HIGH:
            await send_fn({
                "type": "security_approval_required",
                "approval_id": approval_id,
                "command": command,
                "risk_level": "high",
                "risk_score": assessment.score,
                "reason": assessment.reason,
                "message": "This action requires your approval. Reply 'yes' or 'no'.",
            })
            try:
                future = asyncio.get_event_loop().create_future()
                self._pending[approval_id] = future
                result = await asyncio.wait_for(future, timeout=timeout)
                return result
            except asyncio.TimeoutError:
                self._pending.pop(approval_id, None)
                return False  # Deny if no response

        elif assessment.level == RiskLevel.CRITICAL:
            await send_fn({
                "type": "security_critical",
                "approval_id": approval_id,
                "command": command,
                "risk_level": "critical",
                "risk_score": assessment.score,
                "reason": assessment.reason,
                "message": f"CRITICAL ACTION. Type exactly: 'CONFIRM {command[:20].upper()}' to proceed.",
                "confirm_phrase": f"CONFIRM {command[:20].upper()}"
            })
            try:
                future = asyncio.get_event_loop().create_future()
                self._pending[approval_id] = future
                result = await asyncio.wait_for(future, timeout=timeout)
                return result
            except asyncio.TimeoutError:
                self._pending.pop(approval_id, None)
                return False

        return True

    def resolve(self, approval_id: str, approved: bool):
        """Called when user responds to an approval request."""
        future = self._pending.pop(approval_id, None)
        if future and not future.done():
            future.set_result(approved)

    def cancel_all(self):
        for future in self._pending.values():
            if not future.done():
                future.set_result(False)
        self._pending.clear()