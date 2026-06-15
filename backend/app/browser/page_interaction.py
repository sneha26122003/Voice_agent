from playwright.async_api import Page
from typing import Optional

class PageInteraction:

    def __init__(self, page: Page):
        self.page = page

    async def fill_form_field(self, selector: str, value: str) -> bool:
        try:
            await self.page.fill(selector, value)
            return True
        except Exception as e:
            print(f"[Browser] Fill failed: {e}")
            return False

    async def select_option(self, selector: str, value: str) -> bool:
        try:
            await self.page.select_option(selector, value=value)
            return True
        except Exception as e:
            print(f"[Browser] Select failed: {e}")
            return False

    async def check_checkbox(self, selector: str) -> bool:
        try:
            await self.page.check(selector)
            return True
        except Exception as e:
            return False

    async def uncheck_checkbox(self, selector: str) -> bool:
        try:
            await self.page.uncheck(selector)
            return True
        except Exception as e:
            return False

    async def hover(self, selector: str):
        await self.page.hover(selector)

    async def upload_file(self, selector: str, file_path: str) -> bool:
        try:
            await self.page.set_input_files(selector, file_path)
            return True
        except Exception as e:
            return False

    async def get_element_text(self, selector: str) -> Optional[str]:
        try:
            return await self.page.inner_text(selector)
        except:
            return None

    async def get_input_value(self, selector: str) -> Optional[str]:
        try:
            return await self.page.input_value(selector)
        except:
            return None

    async def is_visible(self, selector: str) -> bool:
        try:
            return await self.page.is_visible(selector)
        except:
            return False

    async def wait_and_click(self, selector: str, timeout: int = 10000) -> bool:
        try:
            await self.page.wait_for_selector(selector, timeout=timeout)
            await self.page.click(selector)
            return True
        except Exception as e:
            print(f"[Browser] Wait+click failed: {e}")
            return False

    async def submit_form(self, form_selector: str = "form") -> bool:
        try:
            await self.page.evaluate(
                f'document.querySelector("{form_selector}").submit()'
            )
            return True
        except Exception as e:
            return False

    async def get_all_links(self) -> list[dict]:
        links = await self.page.evaluate("""
            () => Array.from(document.querySelectorAll('a[href]')).map(a => ({
                text: a.innerText.trim(),
                href: a.href
            })).filter(l => l.text && l.href)
        """)
        return links

    async def get_all_inputs(self) -> list[dict]:
        inputs = await self.page.evaluate("""
            () => Array.from(document.querySelectorAll('input, textarea, select')).map(el => ({
                type: el.type || el.tagName.toLowerCase(),
                name: el.name,
                id: el.id,
                placeholder: el.placeholder || ''
            }))
        """)
        return inputs