import re
from dataclasses import dataclass
from typing import Optional
from app.desktop.mouse_keyboard import MouseController, KeyboardController
from app.desktop.window_manager import WindowManager
from app.desktop.file_ops import FileOps
from app.desktop.screenshot import ScreenshotCapture

@dataclass
class ActionResult:
    success: bool
    action: str
    message: str
    screenshot_b64: Optional[str] = None

class ActionEngine:

    def __init__(self):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.window = WindowManager()
        self.files = FileOps()
        self.screen = ScreenshotCapture()

    def execute(self, command: str) -> ActionResult:
        """Parse a voice command and execute the appropriate desktop action."""
        cmd = command.lower().strip()

        try:
            # --- App launching ---
            if any(w in cmd for w in ["open", "launch", "start"]):
                return self._handle_open(cmd)

            # --- Typing ---
            elif any(w in cmd for w in ["type", "write", "input"]):
                return self._handle_type(cmd)

            # --- Keyboard shortcuts ---
            elif "copy" in cmd:
                self.keyboard.copy()
                return ActionResult(True, "copy", "Copied to clipboard")

            elif "paste" in cmd:
                self.keyboard.paste()
                return ActionResult(True, "paste", "Pasted from clipboard")

            elif "save" in cmd:
                self.keyboard.save()
                return ActionResult(True, "save", "Saved file")

            elif "undo" in cmd:
                self.keyboard.undo()
                return ActionResult(True, "undo", "Undo performed")

            elif "select all" in cmd:
                self.keyboard.select_all()
                return ActionResult(True, "select_all", "Selected all")

            elif "close" in cmd and "window" in cmd:
                self.keyboard.close_window()
                return ActionResult(True, "close_window", "Window closed")

            elif "minimize" in cmd:
                self.window.minimize_active()
                return ActionResult(True, "minimize", "Window minimized")

            elif "maximize" in cmd:
                self.window.maximize_active()
                return ActionResult(True, "maximize", "Window maximized")

            elif "switch" in cmd and "window" in cmd:
                self.keyboard.switch_window()
                return ActionResult(True, "switch_window", "Switched window")

            elif "task manager" in cmd:
                self.window.open_task_manager()
                return ActionResult(True, "task_manager", "Task manager opened")

            elif "desktop" in cmd:
                self.window.take_to_desktop()
                return ActionResult(True, "show_desktop", "Showing desktop")

            # --- File explorer ---
            elif "open" in cmd and ("folder" in cmd or "explorer" in cmd or "files" in cmd):
                path = self._extract_path(cmd)
                self.window.open_explorer(path)
                return ActionResult(True, "open_explorer", f"Explorer opened at {path or 'default'}")

            # --- Screenshot ---
            elif "screenshot" in cmd or "take screen" in cmd:
                img = self.screen.capture_full()
                b64 = self.screen.to_base64(img)
                return ActionResult(True, "screenshot", "Screenshot captured", screenshot_b64=b64)

            # --- Press key ---
            elif cmd.startswith("press "):
                key = cmd.replace("press ", "").strip()
                self.keyboard.press(key)
                return ActionResult(True, "press_key", f"Pressed {key}")

            else:
                return ActionResult(False, "unknown", f"Could not map command: '{command}'")

        except Exception as e:
            return ActionResult(False, "error", str(e))

    def _handle_open(self, cmd: str) -> ActionResult:
        apps = {
            "notepad": "notepad",
            "calculator": "calc",
            "browser": "chrome",
            "chrome": "chrome",
            "firefox": "firefox",
            "file explorer": "explorer",
            "vs code": "code",
            "terminal": "cmd",
            "powershell": "powershell",
            "word": "winword",
            "excel": "excel",
        }
        for keyword, app_cmd in apps.items():
            if keyword in cmd:
                self.window.open_run_dialog(app_cmd)
                return ActionResult(True, "open_app", f"Opened {keyword}")

        # Generic: extract app name after "open"
        match = re.search(r"(?:open|launch|start)\s+(.+)", cmd)
        if match:
            app_name = match.group(1).strip()
            self.window.open_app(app_name)
            return ActionResult(True, "open_app", f"Searching for {app_name}")

        return ActionResult(False, "open", "Could not determine app to open")

    def _handle_type(self, cmd: str) -> ActionResult:
        match = re.search(r"(?:type|write|input)\s+(.+)", cmd)
        if match:
            text = match.group(1).strip()
            self.keyboard.type_text(text)
            return ActionResult(True, "type", f"Typed: {text}")
        return ActionResult(False, "type", "No text found to type")

    def _extract_path(self, cmd: str) -> Optional[str]:
        # Look for a path pattern like C:\... or ~/...
        match = re.search(r"([A-Za-z]:\\[^\s]+|~\/[^\s]+|\/[^\s]+)", cmd)
        if match:
            return match.group(1)
        if "desktop" in cmd:
            return self.files.get_desktop_path()
        if "downloads" in cmd:
            return self.files.get_downloads_path()
        return None