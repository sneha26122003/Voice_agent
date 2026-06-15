import base64
from google import genai
from google.genai import types
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../"))
from config.settings import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

class GeminiFallback:
    """
    Uses Gemini vision to understand a page screenshot
    and suggest the best action when Playwright routing fails.
    """

    async def analyze_and_act(self, screenshot_bytes: bytes, command: str) -> dict:
        b64 = base64.b64encode(screenshot_bytes).decode()

        prompt = f"""
You are a browser automation assistant. 
The user said: "{command}"

Look at this screenshot of the current browser page.
Respond in JSON with exactly this structure:
{{
  "action": "click | type | navigate | scroll | none",
  "selector": "CSS selector or null",
  "text": "text to type or null",
  "url": "URL to navigate to or null",
  "reasoning": "brief explanation"
}}
Only return valid JSON, no markdown.
"""
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[
                types.Part.from_bytes(data=base64.b64decode(b64), mime_type="image/png"),
                types.Part.from_text(prompt),
            ]
        )

        import json
        try:
            text = response.text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text.strip())
        except Exception as e:
            return {"action": "none", "reasoning": f"Parse error: {e}"}