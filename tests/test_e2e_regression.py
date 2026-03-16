"""
tests/test_e2e_regression.py
─────────────────────────────
TC_012 – Full end-to-end regression flow.
Login → Category → Add to Cart → Checkout → Logout → Contact Us
All data pulled from Excel.
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pages.login_page          import LoginPage
from pages.product_category_page import ProductCategoryPage
from pages.product_details_page  import ProductDetailsPage
from pages.checkout_page          import CheckoutPage
from pages.contact_us_page        import ContactUsPage
from utils.excel_reader           import get_single_row


@pytest.mark.tc_id("TC_012")
def test_full_regression_workflow(app_page):
    # ── Load all data rows from Excel ─────────────────────────────────────
    login    = get_single_row("LoginData",    "LD_001")
    category = get_single_row("CategoryData", "CD_001")
    product  = get_single_row("ProductData",  "PD_001")
    checkout = get_single_row("CheckoutData", "CK_001")
    contact  = get_single_row("ContactData",  "CT_001")

    # Skip entire test if any required row is disabled in Excel
    for name, row in [("LD_001", login), ("CD_001", category),
                      ("PD_001", product), ("CK_001", checkout),
                      ("CT_001", contact)]:
        if not row:
            pytest.skip(f"Required data row {name} is disabled (Run=NO) in Excel")

    lp  = LoginPage(app_page)
    pcp = ProductCategoryPage(app_page)
    pdp = ProductDetailsPage(app_page)
    cp  = CheckoutPage(app_page)
    cup = ContactUsPage(app_page)

    # ── Step 1: Login ─────────────────────────────────────────────────────
    lp.click_login_signup_icon()
    lp.login(login["Email"], login["Password"])
    lp.assert_login_success()

    # ── Step 2: Browse Category ───────────────────────────────────────────
    pcp.go_to_products()
    pcp.navigate_to_category(category["CategoryName"])
    pcp.select_sub_category(category["SubCategoryIndex"])
    pcp.assert_category_header(category["ExpectedHeader"])

    # ── Step 3: Add product to cart ───────────────────────────────────────
    pcp.go_to_products()
    pdp.select_random_product()
    pdp.change_quantity(product["Quantity"])
    pdp.add_to_cart()
    pdp.assert_added_to_cart(product["ExpectedSuccessMsg"])

    # ── Step 4: Complete checkout ─────────────────────────────────────────
    cp.go_to_cart()
    cp.proceed_to_checkout()
    cp.place_order()
    cp.fill_payment(checkout)
    cp.confirm_payment()
    cp.assert_order_placed(checkout["ExpectedResult"])
    cp.click_continue()

    # ── Step 5: Logout ────────────────────────────────────────────────────
    lp.logout()

    # ── Step 6: Contact Us ────────────────────────────────────────────────
    cup.navigate()
    cup.fill_form(contact)
    if contact.get("AttachFile", "NO").upper() == "YES":
        cup.attach_file()
    cup.submit()
    cup.assert_success(contact["ExpectedResult"])
