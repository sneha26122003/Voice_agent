import re
from google import genai
from google.genai import types
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../"))
from config.settings import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

class CodeGenerator:

    SYSTEM_PROMPT = """You are an expert coding assistant.
Generate clean, production-ready code based on the user's request.
Always include:
- Proper imports
- Error handling
- Comments for complex logic
- Type hints for Python code

Respond with ONLY the code — no markdown fences, no explanation before or after.
Just the raw code that can be directly saved to a file."""

    async def generate(self, prompt: str, language: str = "python") -> dict:
        print(f"[CodeGenerator] Generating {language} code for: {prompt[:60]}...")
        try:
            full_prompt = f"Language: {language}\n\nTask: {prompt}"
            response = client.models.generate_content(
                model="gemini-2.5-flash-preview-05-20",
                contents=[
                    types.Part.from_text(self.SYSTEM_PROMPT),
                    types.Part.from_text(full_prompt)
                ]
            )
            code = response.text.strip()
            code = self._clean_code(code)
            return {
                "success": True,
                "code": code,
                "language": language,
                "lines": len(code.splitlines())
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def generate_with_context(self, prompt: str,
                                     existing_code: str,
                                     language: str = "python") -> dict:
        try:
            full_prompt = (
                f"Language: {language}\n\n"
                f"Existing code:\n{existing_code}\n\n"
                f"Task: {prompt}"
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash-preview-05-20",
                contents=[
                    types.Part.from_text(self.SYSTEM_PROMPT),
                    types.Part.from_text(full_prompt)
                ]
            )
            code = self._clean_code(response.text.strip())
            return {"success": True, "code": code, "language": language}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def explain_code(self, code: str) -> str:
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[types.Part.from_text(
                    f"Explain this code briefly in plain English:\n\n{code}"
                )]
            )
            return response.text.strip()
        except Exception as e:
            return f"Explanation failed: {e}"

    def _clean_code(self, code: str) -> str:
        if "```" in code:
            parts = code.split("```")
            for i, part in enumerate(parts):
                if i % 2 == 1:
                    lines = part.splitlines()
                    if lines and not lines[0].strip().startswith(
                        ("import", "from", "def", "class", "#")
                    ):
                        lines = lines[1:]
                    return "\n".join(lines).strip()
        return code

    def detect_language(self, filename: str) -> str:
        ext_map = {
            ".py": "python", ".js": "javascript", ".ts": "typescript",
            ".jsx": "react", ".tsx": "react-typescript", ".html": "html",
            ".css": "css", ".json": "json", ".sql": "sql",
            ".sh": "bash", ".ps1": "powershell", ".md": "markdown",
        }
        ext = os.path.splitext(filename)[1].lower()
        return ext_map.get(ext, "python")