import json
import os
from datetime import datetime
from app.security.risk_classifier import RiskAssessment

AUDIT_FILE = os.path.join(
    os.path.dirname(__file__), "../../../data/audit_log.jsonl"
)

class AuditLogger:
    """
    Logs every command — approved and blocked.
    Uses JSONL format (one JSON per line) for easy parsing.
    """

    def __init__(self):
        os.makedirs(os.path.dirname(AUDIT_FILE), exist_ok=True)

    def log(self, command: str, assessment: RiskAssessment,
            approved: bool, executed: bool,
            result: dict = None, session_id: str = "default"):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "command": command,
            "risk_level": assessment.level.value,
            "risk_score": assessment.score,
            "risk_reason": assessment.reason,
            "approved": approved,
            "executed": executed,
            "result_success": result.get("success") if result else None,
        }
        try:
            with open(AUDIT_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            print(f"[AuditLogger] Write error: {e}")

    def get_recent(self, limit: int = 50) -> list[dict]:
        entries = []
        try:
            with open(AUDIT_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
            for line in reversed(lines[-limit:]):
                try:
                    entries.append(json.loads(line.strip()))
                except:
                    pass
        except FileNotFoundError:
            pass
        return entries

    def get_stats(self) -> dict:
        entries = self.get_recent(limit=1000)
        if not entries:
            return {"total": 0}
        total = len(entries)
        approved = sum(1 for e in entries if e.get("approved"))
        blocked = total - approved
        by_risk = {}
        for e in entries:
            level = e.get("risk_level", "unknown")
            by_risk[level] = by_risk.get(level, 0) + 1
        return {
            "total": total,
            "approved": approved,
            "blocked": blocked,
            "approval_rate": round(approved / total * 100, 1),
            "by_risk_level": by_risk,
        }