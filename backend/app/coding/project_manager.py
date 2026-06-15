import os
import json
from app.coding.terminal_executor import TerminalExecutor
from app.coding.code_generator import CodeGenerator

class ProjectManager:

    def __init__(self):
        self.terminal = TerminalExecutor()
        self.generator = CodeGenerator()

    async def create_python_project(self, name: str,
                                     path: str = None) -> dict:
        base = path or os.path.join(os.path.expanduser("~"), "Desktop")
        project_path = os.path.join(base, name)

        try:
            folders = [
                project_path,
                os.path.join(project_path, "src"),
                os.path.join(project_path, "tests"),
                os.path.join(project_path, "docs"),
            ]
            for folder in folders:
                os.makedirs(folder, exist_ok=True)

            files = {
                os.path.join(project_path, "README.md"):
                    f"# {name}\n\nProject created by Voice Agent.\n",
                os.path.join(project_path, "requirements.txt"):
                    "# Add your dependencies here\n",
                os.path.join(project_path, "src", "__init__.py"): "",
                os.path.join(project_path, "src", "main.py"):
                    f'"""Main module for {name}."""\n\n\ndef main():\n    print("Hello from {name}!")\n\n\nif __name__ == "__main__":\n    main()\n',
                os.path.join(project_path, "tests", "__init__.py"): "",
                os.path.join(project_path, ".gitignore"):
                    "__pycache__/\n*.pyc\n*.pyo\n.env\nvenv/\n.venv/\n",
            }
            for filepath, content in files.items():
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(content)

            self.terminal.set_working_dir(project_path)
            await self.terminal.run("git init", cwd=project_path)

            return {
                "success": True,
                "project_path": project_path,
                "message": f"Project '{name}' created at {project_path}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def generate_and_save(self, prompt: str,
                                 filename: str,
                                 project_path: str = None) -> dict:
        lang = self.generator.detect_language(filename)
        result = await self.generator.generate(prompt, language=lang)
        if not result["success"]:
            return result

        save_path = os.path.join(
            project_path or os.path.expanduser("~"), filename
        )
        try:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(result["code"])
            return {
                "success": True,
                "file": save_path,
                "lines": result["lines"],
                "language": lang,
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def generate_readme(self, project_path: str) -> dict:
        project_name = os.path.basename(project_path)
        py_files = []
        for root, _, files in os.walk(project_path):
            for f in files:
                if f.endswith(".py") and not f.startswith("_"):
                    py_files.append(os.path.join(root, f))

        code_summary = ""
        for fp in py_files[:5]:
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    code_summary += f"\n# {fp}\n{f.read()[:500]}\n"
            except:
                pass

        prompt = (
            f"Generate a professional README.md for project '{project_name}'.\n"
            f"Code files:\n{code_summary}\n"
            f"Include: description, installation, usage, features."
        )
        result = await self.generator.generate(prompt, language="markdown")
        if result["success"]:
            readme_path = os.path.join(project_path, "README.md")
            with open(readme_path, "w", encoding="utf-8") as f:
                f.write(result["code"])
            return {"success": True, "file": readme_path}
        return result

    async def run_project(self, project_path: str) -> dict:
        main_candidates = [
            os.path.join(project_path, "src", "main.py"),
            os.path.join(project_path, "main.py"),
            os.path.join(project_path, "app.py"),
        ]
        for main_file in main_candidates:
            if os.path.exists(main_file):
                return await self.terminal.run(
                    f"python {main_file}", cwd=project_path
                )
        return {"success": False, "error": "No main file found"}