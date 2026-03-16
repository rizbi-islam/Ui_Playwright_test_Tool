"""
tests/test_checkout.py
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pages.login_page import LoginPage
from pages.product_category_page import ProductCategoryPage
from pages.product_details_page import ProductDetailsPage
from pages.checkout_page import CheckoutPage
from utils.excel_reader import get_data_rows, get_single_row


def _checkout_cases():
    return get_data_rows("CheckoutData")


@pytest.mark.tc_id("TC_009")
@pytest.mark.parametrize("data", [d for d in _checkout_cases()
                                   if d.get("RowID") == "CK_001"] or [{}],
                         ids=["CK_001"])
def test_end_to_end_checkout(app_page, data):
    if not data:
        pytest.skip("CK_001 disabled in Excel")

    # Pull login data too (always use LD_001 for checkout flow)
    login = get_single_row("LoginData", "LD_001")
    if not login:
        pytest.skip("LD_001 (login) disabled in Excel – checkout requires it")

    product = get_single_row("ProductData", "PD_001")
    if not product:
        pytest.skip("PD_001 (product) disabled in Excel – checkout requires it")

    lp  = LoginPage(app_page)
    pcp = ProductCategoryPage(app_page)
    pdp = ProductDetailsPage(app_page)
    cp  = CheckoutPage(app_page)

    # Step 1 – Login
    lp.click_login_signup_icon()
    lp.login(login["Email"], login["Password"])
    lp.assert_login_success()

    # Step 2 – Add product to cart
    pcp.go_to_products()
    pdp.select_random_product()
    pdp.change_quantity(product["Quantity"])
    pdp.add_to_cart()
    pdp.assert_added_to_cart(product["ExpectedSuccessMsg"])

    # Step 3 – Checkout
    cp.go_to_cart()
    cp.proceed_to_checkout()
    cp.place_order()
    cp.fill_payment(data)
    cp.confirm_payment()
    cp.assert_order_placed(data["ExpectedResult"])
    cp.click_continue()
