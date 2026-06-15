import os
from app.coding.terminal_executor import TerminalExecutor

class GitOps:

    def __init__(self, repo_path: str = None):
        self.repo_path = repo_path or os.getcwd()
        self.terminal = TerminalExecutor(working_dir=self.repo_path)

    async def _git(self, command: str) -> dict:
        return await self.terminal.run(
            f"git {command}", cwd=self.repo_path
        )

    async def init(self) -> dict:
        return await self._git("init")

    async def status(self) -> dict:
        return await self._git("status")

    async def add(self, files: str = ".") -> dict:
        return await self._git(f"add {files}")

    async def commit(self, message: str) -> dict:
        return await self._git(f'commit -m "{message}"')

    async def push(self, remote: str = "origin",
                   branch: str = "main") -> dict:
        return await self._git(f"push {remote} {branch}")

    async def pull(self, remote: str = "origin",
                   branch: str = "main") -> dict:
        return await self._git(f"pull {remote} {branch}")

    async def create_branch(self, name: str) -> dict:
        return await self._git(f"checkout -b {name}")

    async def switch_branch(self, name: str) -> dict:
        return await self._git(f"checkout {name}")

    async def list_branches(self) -> dict:
        return await self._git("branch -a")

    async def log(self, count: int = 10) -> dict:
        return await self._git(
            f'log --oneline --graph -n {count}'
        )

    async def diff(self) -> dict:
        return await self._git("diff")

    async def clone(self, url: str, dest: str = None) -> dict:
        cmd = f"clone {url}"
        if dest:
            cmd += f" {dest}"
        return await self._git(cmd)

    async def add_commit_push(self, message: str) -> dict:
        """One-shot: add all → commit → push."""
        await self.add(".")
        commit_result = await self.commit(message)
        if not commit_result["success"]:
            return commit_result
        return await self.push()

    def set_repo_path(self, path: str):
        if os.path.exists(path):
            self.repo_path = path
            self.terminal.set_working_dir(path)
            return True
        return False