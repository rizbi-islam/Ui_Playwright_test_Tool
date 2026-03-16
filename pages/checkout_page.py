"""pages/checkout_page.py"""
from pages.base_page import BasePage
from playwright.sync_api import Page


class CheckoutPage(BasePage):
    CART_BTN             = "a[href='/view_cart']"
    PROCEED_CHECKOUT_BTN = "a.check_out"
    PLACE_ORDER_BTN      = "a.check_out:has-text('Place Order')"
    NAME_ON_CARD         = "input[data-qa='name-on-card']"
    CARD_NUMBER          = "input[data-qa='card-number']"
    CVC                  = "input[data-qa='cvc']"
    EXPIRY_MONTH         = "input[data-qa='expiry-month']"
    EXPIRY_YEAR          = "input[data-qa='expiry-year']"
    PAY_CONFIRM_BTN      = "button[data-qa='pay-button']"
    ORDER_PLACED_MSG     = "h2[data-qa='order-placed']"
    CONTINUE_BTN         = "a[data-qa='continue-button']"

    def __init__(self, page: Page):
        super().__init__(page)

    def go_to_cart(self):
        self.page.locator(self.CART_BTN).first.click()

    def proceed_to_checkout(self):
        self.click(self.PROCEED_CHECKOUT_BTN)

    def place_order(self):
        self.click(self.PLACE_ORDER_BTN)

    def fill_payment(self, data: dict):
        self.fill(self.NAME_ON_CARD,  data["NameOnCard"])
        self.fill(self.CARD_NUMBER,   data["CardNumber"])
        self.fill(self.CVC,           data["CVC"])
        self.fill(self.EXPIRY_MONTH,  data["ExpiryMonth"])
        self.fill(self.EXPIRY_YEAR,   data["ExpiryYear"])

    def confirm_payment(self):
        self.click(self.PAY_CONFIRM_BTN)

    def assert_order_placed(self, expected: str = "Order Placed!"):
        self.assert_contains(self.ORDER_PLACED_MSG, expected)

    def click_continue(self):
        self.click(self.CONTINUE_BTN)
