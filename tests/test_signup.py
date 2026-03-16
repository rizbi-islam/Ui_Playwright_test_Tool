"""
tests/test_signup.py
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pages.login_page import LoginPage
from pages.signup_page import SignupPage
from utils.excel_reader import get_data_rows


def _signup_cases():
    return get_data_rows("SignupData")


@pytest.mark.tc_id("TC_004")
@pytest.mark.parametrize("data", [d for d in _signup_cases()
                                   if d.get("RowID") == "SD_001"] or [{}],
                         ids=["SD_001"])
def test_new_user_signup(app_page, data):
    if not data:
        pytest.skip("SD_001 disabled in Excel")

    lp = LoginPage(app_page)
    sp = SignupPage(app_page)

    lp.click_login_signup_icon()
    lp.fill_signup_form(data["Name"], data["Email"])
    sp.fill_account_info(data)
    sp.submit()
    sp.assert_created()
