import asyncio
import subprocess
import os
import sys
from typing import Optional

BLOCKED_COMMANDS = [
    "rm -rf /", "del /f /s /q c:\\",
    "format c:", "shutdown", "mkfs",
    ":(){:|:&};:", "dd if=/dev/zero",
]

class TerminalExecutor:

    def __init__(self, working_dir: str = None):
        self.working_dir = working_dir or os.path.expanduser("~")
        self.history: list[dict] = []

    def _is_safe(self, command: str) -> bool:
        cmd_lower = command.lower().strip()
        for blocked in BLOCKED_COMMANDS:
            if blocked in cmd_lower:
                return False
        return True

    async def run(self, command: str,
                  cwd: str = None,
                  timeout: int = 30) -> dict:
        if not self._is_safe(command):
            return {
                "success": False,
                "stdout": "",
                "stderr": "Command blocked for safety",
                "returncode": -1,
                "command": command
            }

        work_dir = cwd or self.working_dir
        print(f"[Terminal] Running: {command} in {work_dir}")

        try:
            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=work_dir,
                shell=True
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=timeout
                )
            except asyncio.TimeoutError:
                proc.kill()
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f"Command timed out after {timeout}s",
                    "returncode": -1,
                    "command": command
                }

            result = {
                "success": proc.returncode == 0,
                "stdout": stdout.decode("utf-8", errors="replace").strip(),
                "stderr": stderr.decode("utf-8", errors="replace").strip(),
                "returncode": proc.returncode,
                "command": command
            }
            self.history.append(result)
            return result

        except Exception as e:
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "returncode": -1,
                "command": command
            }

    async def run_python(self, code: str,
                         cwd: str = None) -> dict:
        tmp_file = os.path.join(
            cwd or self.working_dir, "_temp_script.py"
        )
        try:
            with open(tmp_file, "w", encoding="utf-8") as f:
                f.write(code)
            result = await self.run(
                f"{sys.executable} _temp_script.py",
                cwd=cwd or self.working_dir
            )
        finally:
            if os.path.exists(tmp_file):
                os.remove(tmp_file)
        return result

    async def install_package(self, package: str) -> dict:
        return await self.run(
            f"{sys.executable} -m pip install {package}"
        )

    def set_working_dir(self, path: str):
        if os.path.exists(path):
            self.working_dir = path
            return True
        return False

    def get_history(self) -> list[dict]:
        return self.history