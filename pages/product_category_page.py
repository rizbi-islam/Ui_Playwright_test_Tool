"""pages/product_category_page.py"""
from pages.base_page import BasePage
from playwright.sync_api import Page


class ProductCategoryPage(BasePage):
    PRODUCTS_LINK    = "a[href='/products']"
    PRODUCT_HEADER   = ".features_items h2.title"

    def __init__(self, page: Page):
        super().__init__(page)

    def go_to_products(self):
        self.page.locator(self.PRODUCTS_LINK).first.click()

    def navigate_to_category(self, category_name: str):
        self.page.locator(f"a:has-text('{category_name}')").first.click()

    def select_sub_category(self, sub_index: str):
        """sub_index is the nth sub-category link (1-based) from the sidebar."""
        idx = int(sub_index) - 1
        self.page.locator(".panel-body a").nth(idx).click()

    def assert_category_header(self, expected: str):
        self.assert_contains(self.PRODUCT_HEADER, expected)
