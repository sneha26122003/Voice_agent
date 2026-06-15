import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class BrowserRoute:
    action: str          # navigate | search | click | type | scroll | scrape | form | fallback
    url: Optional[str] = None
    query: Optional[str] = None
    selector: Optional[str] = None
    text: Optional[str] = None
    direction: Optional[str] = None
    confidence: float = 1.0

class RoutingEngine:

    SITE_SHORTCUTS = {
        "youtube": "https://youtube.com",
        "google": "https://google.com",
        "gmail": "https://mail.google.com",
        "github": "https://github.com",
        "twitter": "https://twitter.com",
        "x": "https://twitter.com",
        "reddit": "https://reddit.com",
        "linkedin": "https://linkedin.com",
        "amazon": "https://amazon.com",
        "wikipedia": "https://wikipedia.org",
        "chatgpt": "https://chat.openai.com",
        "stackoverflow": "https://stackoverflow.com",
    }

    def route(self, command: str) -> BrowserRoute:
        cmd = command.lower().strip()

        # --- Navigation ---
        if any(w in cmd for w in ["go to", "open", "navigate to", "visit"]):
            return self._route_navigation(cmd)

        # --- Search ---
        elif any(w in cmd for w in ["search for", "search", "look up", "google", "find"]):
            return self._route_search(cmd)

        # --- Scrolling ---
        elif "scroll" in cmd:
            return self._route_scroll(cmd)

        # --- Clicking ---
        elif any(w in cmd for w in ["click", "press", "tap", "select"]):
            return self._route_click(cmd)

        # --- Typing ---
        elif any(w in cmd for w in ["type", "enter", "write", "fill in"]):
            return self._route_type(cmd)

        # --- Scraping ---
        elif any(w in cmd for w in ["get", "extract", "read", "copy text",
                                     "what does", "show me", "scrape"]):
            return BrowserRoute(action="scrape")

        # --- Go back/forward ---
        elif "go back" in cmd:
            return BrowserRoute(action="back")
        elif "go forward" in cmd:
            return BrowserRoute(action="forward")
        elif "refresh" in cmd or "reload" in cmd:
            return BrowserRoute(action="refresh")

        # --- Screenshot ---
        elif "screenshot" in cmd or "capture" in cmd:
            return BrowserRoute(action="screenshot")

        # --- New tab ---
        elif "new tab" in cmd:
            return BrowserRoute(action="new_tab")

        # --- Fallback to Gemini vision ---
        else:
            return BrowserRoute(action="fallback", confidence=0.5)

    def _route_navigation(self, cmd: str) -> BrowserRoute:
        # Check known site shortcuts
        for name, url in self.SITE_SHORTCUTS.items():
            if name in cmd:
                return BrowserRoute(action="navigate", url=url)

        # Extract URL pattern
        url_match = re.search(r'(https?://\S+|www\.\S+|\S+\.(com|org|net|io|co)\S*)', cmd)
        if url_match:
            url = url_match.group(1)
            if not url.startswith("http"):
                url = "https://" + url
            return BrowserRoute(action="navigate", url=url)

        # Extract site name after trigger word
        match = re.search(r'(?:go to|open|navigate to|visit)\s+(.+)', cmd)
        if match:
            site = match.group(1).strip()
            if site in self.SITE_SHORTCUTS:
                return BrowserRoute(action="navigate", url=self.SITE_SHORTCUTS[site])
            return BrowserRoute(action="navigate", url=f"https://{site}")

        return BrowserRoute(action="fallback", confidence=0.4)

    def _route_search(self, cmd: str) -> BrowserRoute:
        patterns = [
            r'search (?:for\s+)?(.+)',
            r'look up (.+)',
            r'google (.+)',
            r'find (.+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, cmd)
            if match:
                query = match.group(1).strip()
                return BrowserRoute(action="search", query=query)
        return BrowserRoute(action="search", query=cmd)

    def _route_scroll(self, cmd: str) -> BrowserRoute:
        if "up" in cmd:
            return BrowserRoute(action="scroll", direction="up")
        elif "down" in cmd:
            return BrowserRoute(action="scroll", direction="down")
        elif "top" in cmd:
            return BrowserRoute(action="scroll", direction="top")
        elif "bottom" in cmd:
            return BrowserRoute(action="scroll", direction="bottom")
        return BrowserRoute(action="scroll", direction="down")

    def _route_click(self, cmd: str) -> BrowserRoute:
        match = re.search(r'(?:click|press|tap|select)\s+(?:on\s+)?(?:the\s+)?(.+)', cmd)
        if match:
            target = match.group(1).strip()
            selector = self._text_to_selector(target)
            return BrowserRoute(action="click", selector=selector, text=target)
        return BrowserRoute(action="fallback", confidence=0.5)

    def _route_type(self, cmd: str) -> BrowserRoute:
        match = re.search(r'(?:type|enter|write|fill in)\s+(.+)', cmd)
        if match:
            text = match.group(1).strip()
            return BrowserRoute(action="type", text=text)
        return BrowserRoute(action="fallback", confidence=0.4)

    def _text_to_selector(self, text: str) -> str:
        """Convert a natural-language element description to a CSS/text selector."""
        common = {
            "search bar": 'input[type="search"], input[name="q"], textarea[name="q"]',
            "search box": 'input[type="search"], input[name="q"]',
            "login button": 'button[type="submit"], button:has-text("Login"), button:has-text("Sign in")',
            "submit button": 'button[type="submit"]',
            "email field": 'input[type="email"], input[name="email"]',
            "password field": 'input[type="password"]',
            "username field": 'input[name="username"], input[name="user"]',
            "first result": "div.g:first-child a",
        }
        for key, sel in common.items():
            if key in text:
                return sel
        # Playwright text selector fallback
        return f'text="{text}"'