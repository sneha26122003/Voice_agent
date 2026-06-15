import asyncio
from app.browser.playwright_controller import PlaywrightController
from app.browser.page_interaction import PageInteraction
from app.browser.data_extractor import DataExtractor
from app.browser.routing_engine import RoutingEngine, BrowserRoute
from app.browser.gemini_fallback import GeminiFallback

class BrowserAgent:

    def __init__(self):
        self.controller = PlaywrightController()
        self.router = RoutingEngine()
        self.fallback = GeminiFallback()
        self.history: list[dict] = []
        self._started = False

    async def start(self, headless: bool = False):
        await self.controller.start(headless=headless)
        self._started = True
        print("[BrowserAgent] Ready")

    async def stop(self):
        await self.controller.stop()

    async def handle_command(self, command: str) -> dict:
        if not self._started:
            await self.start()

        print(f"[BrowserAgent] Command: {command}")
        route: BrowserRoute = self.router.route(command)
        result = await self._execute_route(route, command)

        self.history.append({
            "command": command,
            "action": route.action,
            "result": result,
        })
        return result

    async def _execute_route(self, route: BrowserRoute, command: str) -> dict:
        page = self.controller.page
        interaction = PageInteraction(page)
        extractor = DataExtractor(page)

        try:
            if route.action == "navigate":
                info = await self.controller.navigate(route.url)
                return {"success": True, "action": "navigate", **info}

            elif route.action == "search":
                info = await self.controller.search_google(route.query)
                await asyncio.sleep(1)
                results = await extractor.get_search_results()
                return {"success": True, "action": "search",
                        "query": route.query, "results": results[:5]}

            elif route.action == "click":
                ok = await interaction.wait_and_click(route.selector)
                return {"success": ok, "action": "click", "selector": route.selector}

            elif route.action == "type":
                # Find first visible input and type
                selector = 'input:visible, textarea:visible'
                ok = await self.controller.type_text(selector, route.text)
                return {"success": ok, "action": "type", "text": route.text}

            elif route.action == "scroll":
                await self.controller.scroll(route.direction or "down")
                return {"success": True, "action": "scroll",
                        "direction": route.direction}

            elif route.action == "scrape":
                text = await extractor.get_visible_text_chunks()
                title = await extractor.get_title()
                headings = await extractor.extract_headings()
                return {"success": True, "action": "scrape",
                        "title": title, "headings": headings, "text": text}

            elif route.action == "screenshot":
                b64 = await extractor.screenshot_base64()
                return {"success": True, "action": "screenshot", "image": b64}

            elif route.action == "back":
                await self.controller.go_back()
                return {"success": True, "action": "back"}

            elif route.action == "forward":
                await self.controller.go_forward()
                return {"success": True, "action": "forward"}

            elif route.action == "refresh":
                await self.controller.refresh()
                return {"success": True, "action": "refresh"}

            elif route.action == "new_tab":
                await self.controller.new_tab()
                return {"success": True, "action": "new_tab"}

            elif route.action == "fallback":
                print("[BrowserAgent] Routing to Gemini vision fallback")
                screenshot = await self.controller.get_screenshot()
                suggestion = await self.fallback.analyze_and_act(screenshot, command)
                # Execute Gemini's suggestion
                if suggestion["action"] == "click" and suggestion.get("selector"):
                    await interaction.wait_and_click(suggestion["selector"])
                elif suggestion["action"] == "type" and suggestion.get("text"):
                    await self.controller.type_text("input:visible", suggestion["text"])
                elif suggestion["action"] == "navigate" and suggestion.get("url"):
                    await self.controller.navigate(suggestion["url"])
                return {"success": True, "action": "fallback", "gemini": suggestion}

        except Exception as e:
            return {"success": False, "action": route.action, "error": str(e)}

    def get_history(self) -> list[dict]:
        return self.history