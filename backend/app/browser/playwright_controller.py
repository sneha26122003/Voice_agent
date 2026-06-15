import asyncio
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from typing import Optional

class PlaywrightController:

    def __init__(self):
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    async def start(self, headless: bool = False):
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=headless,
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        self._context = await self._browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        self.page = await self._context.new_page()
        print("[Browser] Playwright started")

    async def stop(self):
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        print("[Browser] Playwright stopped")

    async def navigate(self, url: str, wait_until: str = "domcontentloaded") -> dict:
        if not url.startswith("http"):
            url = "https://" + url
        await self.page.goto(url, wait_until=wait_until, timeout=30000)
        title = await self.page.title()
        return {"url": self.page.url, "title": title}

    async def click(self, selector: str) -> bool:
        try:
            await self.page.click(selector, timeout=10000)
            return True
        except Exception as e:
            print(f"[Browser] Click failed: {e}")
            return False

    async def type_text(self, selector: str, text: str, clear_first: bool = True) -> bool:
        try:
            if clear_first:
                await self.page.fill(selector, "")
            await self.page.type(selector, text, delay=30)
            return True
        except Exception as e:
            print(f"[Browser] Type failed: {e}")
            return False

    async def press_key(self, key: str):
        await self.page.keyboard.press(key)

    async def scroll(self, direction: str = "down", amount: int = 300):
        if direction == "down":
            await self.page.evaluate(f"window.scrollBy(0, {amount})")
        elif direction == "up":
            await self.page.evaluate(f"window.scrollBy(0, -{amount})")
        elif direction == "top":
            await self.page.evaluate("window.scrollTo(0, 0)")
        elif direction == "bottom":
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

    async def get_screenshot(self) -> bytes:
        return await self.page.screenshot(type="png")

    async def get_current_url(self) -> str:
        return self.page.url

    async def get_title(self) -> str:
        return await self.page.title()

    async def wait_for_selector(self, selector: str, timeout: int = 10000):
        await self.page.wait_for_selector(selector, timeout=timeout)

    async def go_back(self):
        await self.page.go_back()

    async def go_forward(self):
        await self.page.go_forward()

    async def refresh(self):
        await self.page.reload()

    async def search_google(self, query: str) -> dict:
        await self.navigate("https://www.google.com")
        await self.type_text('textarea[name="q"]', query)
        await self.press_key("Enter")
        await self.page.wait_for_load_state("domcontentloaded")
        return {"url": self.page.url, "query": query}

    async def new_tab(self, url: str = None) -> Page:
        page = await self._context.new_page()
        if url:
            await page.goto(url)
        self.page = page
        return page