"""pages/contact_us_page.py"""
import os
from pages.base_page import BasePage
from playwright.sync_api import Page


class ContactUsPage(BasePage):
    CONTACT_LINK  = "a[href='/contact_us']"
    NAME_INPUT    = "input[data-qa='name']"
    EMAIL_INPUT   = "input[data-qa='email']"
    SUBJECT_INPUT = "input[data-qa='subject']"
    MESSAGE_INPUT = "textarea[data-qa='message']"
    FILE_INPUT    = "input[name='upload_file']"
    SUBMIT_BTN    = "input[data-qa='submit-button']"
    SUCCESS_MSG   = ".contact-form .alert-success"

    def __init__(self, page: Page):
        super().__init__(page)

    def navigate(self):
        self.click(self.CONTACT_LINK)

    def fill_form(self, data: dict):
        self.fill(self.NAME_INPUT,    data["Name"])
        self.fill(self.EMAIL_INPUT,   data["Email"])
        self.fill(self.SUBJECT_INPUT, data["Subject"])
        self.fill(self.MESSAGE_INPUT, data["Message"])

    def attach_file(self):
        """Attach the example.txt fixture from the project root."""
        file_path = os.path.join(os.path.dirname(__file__), "..", "data", "example.txt")
        file_path = os.path.normpath(file_path)
        if os.path.exists(file_path):
            self.page.locator(self.FILE_INPUT).set_input_files(file_path)

    def submit(self):
        self.page.on("dialog", lambda dialog: dialog.accept())
        self.click(self.SUBMIT_BTN)

    def assert_success(self, expected: str):
        self.assert_contains(self.SUCCESS_MSG, expected)
