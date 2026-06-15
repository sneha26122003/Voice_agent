from google import genai
from google.genai import types
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../"))
from config.settings import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

class Debugger:

    async def analyze_error(self, code: str,
                             error: str,
                             language: str = "python") -> dict:
        print(f"[Debugger] Analyzing error: {error[:80]}...")
        try:
            prompt = f"""You are a debugging expert.

Language: {language}

Code:
{code}

Error:
{error}

Respond with JSON only:
{{
  "root_cause": "one sentence explanation",
  "fix": "the corrected code only",
  "explanation": "what was wrong and why the fix works"
}}"""
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[types.Part.from_text(prompt)]
            )
            import json
            text = response.text.strip()
            if "```" in text:
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            result = json.loads(text.strip())
            return {"success": True, **result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def review_code(self, code: str,
                           language: str = "python") -> dict:
        try:
            prompt = f"""Review this {language} code for:
1. Bugs and potential errors
2. Security issues
3. Performance problems
4. Code quality improvements

Code:
{code}

Give a concise review with specific line-level suggestions."""
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[types.Part.from_text(prompt)]
            )
            return {"success": True, "review": response.text.strip()}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def fix_and_run(self, code: str,
                           error: str,
                           language: str = "python") -> dict:
        analysis = await self.analyze_error(code, error, language)
        if not analysis.get("success"):
            return analysis
        fixed_code = analysis.get("fix", code)
        return {
            "success": True,
            "original_code": code,
            "fixed_code": fixed_code,
            "root_cause": analysis.get("root_cause"),
            "explanation": analysis.get("explanation"),
        }