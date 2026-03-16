"""
tests/test_product_details.py
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pages.login_page import LoginPage
from pages.product_category_page import ProductCategoryPage
from pages.product_details_page import ProductDetailsPage
from utils.excel_reader import get_data_rows


def _product_cases():
    return get_data_rows("ProductData")


@pytest.mark.tc_id("TC_007")
@pytest.mark.parametrize("data", [d for d in _product_cases()
                                   if d.get("RowID") == "PD_001"] or [{}],
                         ids=["PD_001"])
def test_add_random_product_to_cart(app_page, data):
    if not data:
        pytest.skip("PD_001 disabled in Excel")

    lp  = LoginPage(app_page)
    pcp = ProductCategoryPage(app_page)
    pdp = ProductDetailsPage(app_page)

    pcp.go_to_products()
    pdp.select_random_product()
    pdp.change_quantity(data["Quantity"])
    pdp.add_to_cart()
    pdp.assert_added_to_cart(data["ExpectedSuccessMsg"])


@pytest.mark.tc_id("TC_008")
@pytest.mark.parametrize("data", [d for d in _product_cases()
                                   if d.get("RowID") == "PD_002"] or [{}],
                         ids=["PD_002"])
def test_verify_quantity_change(app_page, data):
    if not data:
        pytest.skip("PD_002 disabled in Excel")

    pcp = ProductCategoryPage(app_page)
    pdp = ProductDetailsPage(app_page)

    pcp.go_to_products()
    pdp.select_random_product()
    pdp.change_quantity(data["Quantity"])
    pdp.add_to_cart()
    pdp.assert_added_to_cart(data["ExpectedSuccessMsg"])
