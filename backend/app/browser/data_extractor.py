import base64
from playwright.async_api import Page
from typing import Optional

class DataExtractor:

    def __init__(self, page: Page):
        self.page = page

    async def get_page_text(self) -> str:
        return await self.page.evaluate("() => document.body.innerText")

    async def get_page_html(self) -> str:
        return await self.page.content()

    async def get_title(self) -> str:
        return await self.page.title()

    async def get_meta_description(self) -> Optional[str]:
        return await self.page.evaluate("""
            () => {
                const m = document.querySelector('meta[name="description"]');
                return m ? m.content : null;
            }
        """)

    async def extract_table(self, table_selector: str = "table") -> list[list[str]]:
        try:
            data = await self.page.evaluate(f"""
                () => {{
                    const table = document.querySelector('{table_selector}');
                    if (!table) return [];
                    return Array.from(table.rows).map(row =>
                        Array.from(row.cells).map(cell => cell.innerText.trim())
                    );
                }}
            """)
            return data
        except:
            return []

    async def extract_all_tables(self) -> list[list[list[str]]]:
        try:
            return await self.page.evaluate("""
                () => Array.from(document.querySelectorAll('table')).map(table =>
                    Array.from(table.rows).map(row =>
                        Array.from(row.cells).map(cell => cell.innerText.trim())
                    )
                )
            """)
        except:
            return []

    async def extract_headings(self) -> dict:
        return await self.page.evaluate("""
            () => {
                const result = {};
                ['h1','h2','h3'].forEach(tag => {
                    result[tag] = Array.from(document.querySelectorAll(tag))
                        .map(h => h.innerText.trim())
                        .filter(Boolean);
                });
                return result;
            }
        """)

    async def extract_images(self) -> list[dict]:
        return await self.page.evaluate("""
            () => Array.from(document.querySelectorAll('img')).map(img => ({
                src: img.src,
                alt: img.alt,
                width: img.naturalWidth,
                height: img.naturalHeight
            })).filter(img => img.src)
        """)

    async def screenshot_base64(self) -> str:
        data = await self.page.screenshot(type="png")
        return base64.b64encode(data).decode()

    async def get_search_results(self) -> list[dict]:
        """Extract Google search results."""
        return await self.page.evaluate("""
            () => Array.from(document.querySelectorAll('div.g')).map(result => ({
                title: result.querySelector('h3')?.innerText || '',
                url: result.querySelector('a')?.href || '',
                snippet: result.querySelector('.VwiC3b')?.innerText || ''
            })).filter(r => r.title)
        """)

    async def get_visible_text_chunks(self, max_length: int = 3000) -> str:
        """Get cleaned page text, truncated for LLM consumption."""
        text = await self.get_page_text()
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        combined = "\n".join(lines)
        return combined[:max_length]