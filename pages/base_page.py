"""pages/base_page.py"""
from playwright.sync_api import Page, expect


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    # ── Navigation ─────────────────────────────────────────────────────────
    def goto(self, url: str):
        self.page.goto(url)

    def get_title(self) -> str:
        return self.page.title()

    # ── Element helpers ────────────────────────────────────────────────────
    def click(self, selector: str):
        self.page.locator(selector).click()

    def fill(self, selector: str, value: str):
        self.page.locator(selector).fill(str(value))

    def select(self, selector: str, value: str):
        self.page.locator(selector).select_option(value)

    def clear_fill(self, selector: str, value: str):
        loc = self.page.locator(selector)
        loc.clear()
        loc.fill(str(value))

    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).is_visible()

    def get_text(self, selector: str) -> str:
        return self.page.locator(selector).text_content() or ""

    def assert_visible(self, selector: str):
        expect(self.page.locator(selector)).to_be_visible()

    def assert_contains(self, selector: str, text: str):
        expect(self.page.locator(selector)).to_contain_text(text)

    def take_screenshot(self, name: str):
        self.page.screenshot(path=f"reports/screenshots/{name}.png")
