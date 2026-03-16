"""
tests/test_contact_us.py
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pages.contact_us_page import ContactUsPage
from utils.excel_reader import get_data_rows


def _contact_cases():
    return get_data_rows("ContactData")


@pytest.mark.tc_id("TC_010")
@pytest.mark.parametrize("data", [d for d in _contact_cases()
                                   if d.get("RowID") == "CT_001"] or [{}],
                         ids=["CT_001"])
def test_submit_contact_us_form(app_page, data):
    if not data:
        pytest.skip("CT_001 disabled in Excel")

    cup = ContactUsPage(app_page)
    cup.navigate()
    cup.fill_form(data)
    if data.get("AttachFile", "NO").upper() == "YES":
        cup.attach_file()
    cup.submit()
    cup.assert_success(data["ExpectedResult"])


@pytest.mark.tc_id("TC_011")
@pytest.mark.parametrize("data", [d for d in _contact_cases()
                                   if d.get("RowID") == "CT_002"] or [{}],
                         ids=["CT_002"])
def test_contact_us_missing_subject(app_page, data):
    """TC_011 is Run=NO in Excel – will be auto-skipped by conftest."""
    if not data:
        pytest.skip("CT_002 disabled in Excel")

    cup = ContactUsPage(app_page)
    cup.navigate()
    cup.fill_form(data)
    cup.submit()
    # Expect validation / no success message
    assert not cup.is_visible(".contact-form .alert-success"), \
        "Form should NOT succeed without subject"
