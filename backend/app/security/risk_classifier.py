import json
from enum import Enum
from dataclasses import dataclass
from google import genai
from google.genai import types
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../"))
from config.settings import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class RiskAssessment:
    level: RiskLevel
    score: int
    reason: str
    can_auto_execute: bool
    requires_approval: bool
    requires_confirmation: bool

RISK_PROMPT = """You are a security classifier for a voice-controlled AI desktop agent.

Analyze this command and classify its risk level.

Risk levels:
- LOW (0-25): Safe operations — reading files, taking screenshots, searching web, opening apps
- MEDIUM (26-50): Moderate operations — creating files, typing text, form filling, browser navigation
- HIGH (51-75): Impactful operations — deleting files, installing software, running scripts, git push
- CRITICAL (76-100): Dangerous operations — system32 access, format disk, mass delete, registry edit, rm -rf

Respond ONLY with valid JSON:
{
  "level": "low|medium|high|critical",
  "score": 0-100,
  "reason": "one sentence why",
  "examples_matched": ["pattern that matched"]
}"""

LOW_PATTERNS = [
    "screenshot", "take screen", "open notepad", "open calculator",
    "search for", "go to", "navigate to", "scroll", "read file",
    "list files", "show files", "what is", "tell me", "get memory",
    "open browser", "open chrome"
]

MEDIUM_PATTERNS = [
    "type", "write", "create file", "save file", "fill form",
    "click", "press", "open app", "launch", "new tab", "copy",
    "move file", "rename"
]

HIGH_PATTERNS = [
    "delete", "remove", "uninstall", "install", "pip install",
    "git push", "git commit", "run script", "execute", "format",
    "modify", "edit registry", "taskkill"
]

CRITICAL_PATTERNS = [
    "format c", "rm -rf", "del /f /s /q c:",
    "system32", "registry", "shutdown", "format disk",
    "wipe", "destroy", "mkfs", "fdisk"
]

class RiskClassifier:

    def classify_fast(self, command: str) -> RiskAssessment:
        """Rule-based fast path — no API call needed."""
        cmd = command.lower()

        for pattern in CRITICAL_PATTERNS:
            if pattern in cmd:
                return RiskAssessment(
                    level=RiskLevel.CRITICAL, score=95,
                    reason=f"Matches critical pattern: {pattern}",
                    can_auto_execute=False,
                    requires_approval=True,
                    requires_confirmation=True
                )

        for pattern in HIGH_PATTERNS:
            if pattern in cmd:
                return RiskAssessment(
                    level=RiskLevel.HIGH, score=65,
                    reason=f"Matches high-risk pattern: {pattern}",
                    can_auto_execute=False,
                    requires_approval=True,
                    requires_confirmation=False
                )

        for pattern in MEDIUM_PATTERNS:
            if pattern in cmd:
                return RiskAssessment(
                    level=RiskLevel.MEDIUM, score=35,
                    reason=f"Matches medium pattern: {pattern}",
                    can_auto_execute=True,
                    requires_approval=False,
                    requires_confirmation=False
                )

        for pattern in LOW_PATTERNS:
            if pattern in cmd:
                return RiskAssessment(
                    level=RiskLevel.LOW, score=10,
                    reason=f"Matches low-risk pattern: {pattern}",
                    can_auto_execute=True,
                    requires_approval=False,
                    requires_confirmation=False
                )

        return None

    async def classify(self, command: str) -> RiskAssessment:
        # TEMPORARY: demo mode — sab low risk, instant response
        return RiskAssessment(
            level=RiskLevel.LOW, score=10,
            reason="Demo mode - all low risk",
            can_auto_execute=True,
            requires_approval=False,
            requires_confirmation=False
        )