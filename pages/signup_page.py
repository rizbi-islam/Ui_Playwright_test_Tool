"""pages/signup_page.py"""
from pages.base_page import BasePage
from playwright.sync_api import Page


class SignupPage(BasePage):
    PASSWORD_INPUT   = "input[data-qa='password']"
    DAYS_DROPDOWN    = "select[data-qa='days']"
    MONTHS_DROPDOWN  = "select[data-qa='months']"
    YEARS_DROPDOWN   = "select[data-qa='years']"
    FIRST_NAME       = "input[data-qa='first_name']"
    LAST_NAME        = "input[data-qa='last_name']"
    COMPANY          = "input[data-qa='company']"
    ADDRESS          = "input[data-qa='address']"
    ADDRESS2         = "input[data-qa='address2']"
    COUNTRY          = "select[data-qa='country']"
    STATE            = "input[data-qa='state']"
    CITY             = "input[data-qa='city']"
    ZIPCODE          = "input[data-qa='zipcode']"
    MOBILE           = "input[data-qa='mobile_number']"
    CREATE_ACCOUNT   = "button[data-qa='create-account']"
    CONTINUE_BTN     = "a[data-qa='continue-button']"
    SUCCESS_MSG      = "h2[data-qa='account-created']"

    def __init__(self, page: Page):
        super().__init__(page)

    def fill_account_info(self, data: dict):
        self.fill(self.PASSWORD_INPUT,  data["Password"])
        self.select(self.DAYS_DROPDOWN, data["DOB_Day"])
        self.select(self.MONTHS_DROPDOWN, data["DOB_Month"])
        self.select(self.YEARS_DROPDOWN, data["DOB_Year"])
        self.fill(self.FIRST_NAME, data["FirstName"])
        self.fill(self.LAST_NAME,  data["LastName"])
        self.fill(self.COMPANY,    data["Company"])
        self.fill(self.ADDRESS,    data["Address"])
        self.fill(self.ADDRESS2,   data["Address2"])
        self.select(self.COUNTRY,  data["Country"])
        self.fill(self.STATE,      data["State"])
        self.fill(self.CITY,       data["City"])
        self.fill(self.ZIPCODE,    data["Zipcode"])
        self.fill(self.MOBILE,     data["Mobile"])

    def submit(self):
        self.click(self.CREATE_ACCOUNT)

    def assert_created(self):
        self.assert_contains(self.SUCCESS_MSG, "Account Created!")
        self.click(self.CONTINUE_BTN)
