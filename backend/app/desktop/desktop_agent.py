import asyncio
from app.desktop.action_engine import ActionEngine, ActionResult
from app.desktop.screenshot import ScreenshotCapture

class DesktopAgent:
    """
    High-level agent that receives a transcript from the voice layer
    and executes desktop actions. Plugs into the Master Agent in Phase 4.
    """

    def __init__(self):
        self.engine = ActionEngine()
        self.screen = ScreenshotCapture()
        self.history: list[dict] = []

    async def handle_command(self, transcript: str) -> dict:
        print(f"[DesktopAgent] Received: {transcript}")

        # Capture before state
        before = self.screen.capture_full()

        # Execute
        loop = asyncio.get_event_loop()
        result: ActionResult = await loop.run_in_executor(
            None, self.engine.execute, transcript
        )

        # Log
        entry = {
            "command": transcript,
            "action": result.action,
            "success": result.success,
            "message": result.message,
        }
        self.history.append(entry)
        print(f"[DesktopAgent] Result: {result.action} — {result.message}")

        return {
            "success": result.success,
            "action": result.action,
            "message": result.message,
            "screenshot": result.screenshot_b64,
        }

    def get_history(self) -> list[dict]:
        return self.history