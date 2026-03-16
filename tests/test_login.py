"""
tests/test_login.py
────────────────────
Excel-driven login tests.
Data source: LoginData sheet in test_data.xlsx
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pages.login_page import LoginPage
from tests.conftest import resolve_data


# ── Helper: load + parametrize from Excel ────────────────────────────────────
def _login_cases():
    from utils.excel_reader import get_data_rows
    return get_data_rows("LoginData")   # only Run=YES rows


# ── TC_001: Valid Login ───────────────────────────────────────────────────────
@pytest.mark.tc_id("TC_001")
@pytest.mark.parametrize("data", [d for d in _login_cases()
                                   if d.get("RowID") == "LD_001"] or [{}],
                         ids=["LD_001"])
def test_valid_login(app_page, data):
    if not data:
        pytest.skip("LD_001 disabled in Excel")

    lp = LoginPage(app_page)
    lp.click_login_signup_icon()
    lp.login(data["Email"], data["Password"])
    lp.assert_login_success()


# ── TC_002: Invalid Login – Wrong Password ────────────────────────────────────
@pytest.mark.tc_id("TC_002")
@pytest.mark.parametrize("data", [d for d in _login_cases()
                                   if d.get("RowID") == "LD_002"] or [{}],
                         ids=["LD_002"])
def test_invalid_login_wrong_password(app_page, data):
    if not data:
        pytest.skip("LD_002 disabled in Excel")

    lp = LoginPage(app_page)
    lp.click_login_signup_icon()
    lp.login(data["Email"], data["Password"])
    lp.assert_login_failed()


# ── TC_003: Invalid Login – Wrong Email ──────────────────────────────────────
@pytest.mark.tc_id("TC_003")
@pytest.mark.parametrize("data", [d for d in _login_cases()
                                   if d.get("RowID") == "LD_003"] or [{}],
                         ids=["LD_003"])
def test_invalid_login_wrong_email(app_page, data):
    if not data:
        pytest.skip("LD_003 disabled in Excel")

    lp = LoginPage(app_page)
    lp.click_login_signup_icon()
    lp.login(data["Email"], data["Password"])
    lp.assert_login_failed()
