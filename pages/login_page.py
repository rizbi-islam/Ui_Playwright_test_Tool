"""pages/login_page.py"""
from pages.base_page import BasePage
from playwright.sync_api import Page


class LoginPage(BasePage):
    # ── Locators ───────────────────────────────────────────────────────────
    LOGIN_SIGNUP_ICON  = "li > a[href='/login']"
    EMAIL_INPUT        = "input[data-qa='login-email']"
    PASSWORD_INPUT     = "input[data-qa='login-password']"
    LOGIN_BTN          = "button[data-qa='login-button']"
    LOGOUT_BTN         = "a[href='/logout']"
    LOGIN_ERROR_MSG    = "p:has-text('Your email or password is incorrect!')"

    SIGNUP_NAME_INPUT  = "input[data-qa='signup-name']"
    SIGNUP_EMAIL_INPUT = "input[data-qa='signup-email']"
    SIGNUP_BTN         = "button[data-qa='signup-button']"

    def __init__(self, page: Page):
        super().__init__(page)

    # ── Actions ────────────────────────────────────────────────────────────
    def click_login_signup_icon(self):
        self.click(self.LOGIN_SIGNUP_ICON)

    def login(self, email: str, password: str):
        self.fill(self.EMAIL_INPUT, email)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BTN)

    def assert_login_success(self):
        self.assert_visible(self.LOGOUT_BTN)

    def assert_login_failed(self):
        self.assert_visible(self.LOGIN_ERROR_MSG)

    def logout(self):
        self.click(self.LOGOUT_BTN)

    def fill_signup_form(self, name: str, email: str):
        self.fill(self.SIGNUP_NAME_INPUT, name)
        self.fill(self.SIGNUP_EMAIL_INPUT, email)
        self.click(self.SIGNUP_BTN)
