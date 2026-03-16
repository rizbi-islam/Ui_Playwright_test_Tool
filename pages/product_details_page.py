"""pages/product_details_page.py"""
import random
from pages.base_page import BasePage
from playwright.sync_api import Page


class ProductDetailsPage(BasePage):
    VIEW_PRODUCT_LINKS = ".choose a"
    QTY_INPUT          = "input#quantity"
    ADD_TO_CART_BTN    = "button.cart"
    SUCCESS_MSG        = ".modal-body p"
    CONTINUE_MODAL_BTN = "button.close-modal"

    def __init__(self, page: Page):
        super().__init__(page)

    def select_random_product(self):
        links = self.page.locator(self.VIEW_PRODUCT_LINKS).all()
        assert len(links) > 0, "No products found on page"
        choice = random.choice(links)
        choice.click()

    def change_quantity(self, qty: str):
        self.clear_fill(self.QTY_INPUT, qty)

    def add_to_cart(self):
        self.click(self.ADD_TO_CART_BTN)

    def assert_added_to_cart(self, expected_msg: str):
        self.assert_contains(self.SUCCESS_MSG, expected_msg)
        self.click(self.CONTINUE_MODAL_BTN)
