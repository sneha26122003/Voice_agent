import re
import os
from app.coding.code_generator import CodeGenerator
from app.coding.terminal_executor import TerminalExecutor
from app.coding.git_ops import GitOps
from app.coding.debugger import Debugger
from app.coding.project_manager import ProjectManager

class CodingAgent:

    def __init__(self):
        self.generator = CodeGenerator()
        self.terminal = TerminalExecutor()
        self.git = GitOps()
        self.debugger = Debugger()
        self.project = ProjectManager()
        self.history: list[dict] = []

    async def handle_command(self, command: str) -> dict:
        print(f"[CodingAgent] Command: {command}")
        cmd = command.lower().strip()
        result = {}

        try:
            # --- Project creation ---
            if any(w in cmd for w in ["create project", "new project",
                                       "make project"]):
                name = self._extract_name(cmd, "project") or "my-project"
                result = await self.project.create_python_project(name)

            # --- Code generation ---
            elif any(w in cmd for w in ["write code", "generate code",
                                         "create code", "code for",
                                         "write a", "create a"]):
                lang = self._extract_language(cmd)
                filename = self._extract_filename(cmd)
                if filename:
                    result = await self.project.generate_and_save(
                        command, filename
                    )
                else:
                    result = await self.generator.generate(command, lang)

            # --- Run terminal command ---
            elif any(w in cmd for w in ["run", "execute", "terminal"]):
                extracted = self._extract_terminal_cmd(cmd)
                result = await self.terminal.run(extracted or cmd)

            # --- Install package ---
            elif "install" in cmd:
                pkg = self._extract_package(cmd)
                if pkg:
                    result = await self.terminal.install_package(pkg)
                else:
                    result = {"success": False, "error": "Package name not found"}

            # --- Git operations ---
            elif "git" in cmd or "commit" in cmd or "push" in cmd:
                result = await self._handle_git(cmd)

            # --- Debug ---
            elif any(w in cmd for w in ["debug", "fix error",
                                         "fix bug", "review code"]):
                result = {"success": True,
                          "message": "Provide code and error to debug"}

            # --- Generate README ---
            elif "readme" in cmd or "documentation" in cmd:
                path = self._extract_path(cmd) or os.getcwd()
                result = await self.project.generate_readme(path)

            # --- Run project ---
            elif "run project" in cmd:
                path = self._extract_path(cmd) or os.getcwd()
                result = await self.project.run_project(path)

            else:
                result = await self.generator.generate(command)

        except Exception as e:
            result = {"success": False, "error": str(e)}

        self.history.append({"command": command, "result": result})
        return result

    async def _handle_git(self, cmd: str) -> dict:
        if "init" in cmd:
            return await self.git.init()
        elif "status" in cmd:
            return await self.git.status()
        elif "commit" in cmd:
            msg = self._extract_quoted(cmd) or "Auto commit by voice agent"
            return await self.git.commit(msg)
        elif "push" in cmd:
            return await self.git.push()
        elif "pull" in cmd:
            return await self.git.pull()
        elif "branch" in cmd:
            name = self._extract_name(cmd, "branch")
            if name:
                return await self.git.create_branch(name)
            return await self.git.list_branches()
        elif "log" in cmd:
            return await self.git.log()
        elif "add" in cmd:
            return await self.git.add(".")
        return {"success": False, "error": "Unknown git command"}

    def _extract_language(self, cmd: str) -> str:
        langs = {
            "python": "python", "javascript": "javascript",
            "typescript": "typescript", "react": "react",
            "html": "html", "css": "css", "sql": "sql",
            "bash": "bash", "powershell": "powershell",
        }
        for lang, value in langs.items():
            if lang in cmd:
                return value
        return "python"

    def _extract_filename(self, cmd: str) -> str:
        match = re.search(r'[\w\-]+\.\w+', cmd)
        return match.group(0) if match else None

    def _extract_name(self, cmd: str, keyword: str) -> str:
        match = re.search(rf'{keyword}\s+(?:called\s+|named\s+)?(\w[\w\-]*)', cmd)
        return match.group(1) if match else None

    def _extract_package(self, cmd: str) -> str:
        match = re.search(r'install\s+([\w\-\[\]]+)', cmd)
        return match.group(1) if match else None

    def _extract_terminal_cmd(self, cmd: str) -> str:
        match = re.search(r'(?:run|execute)\s+(.+)', cmd)
        return match.group(1).strip() if match else None

    def _extract_path(self, cmd: str) -> str:
        match = re.search(r'[A-Za-z]:\\[^\s]+|~/[^\s]+', cmd)
        return match.group(0) if match else None

    def _extract_quoted(self, cmd: str) -> str:
        match = re.search(r'["\'](.+?)["\']', cmd)
        return match.group(1) if match else None

    def get_history(self) -> list[dict]:
        return self.history