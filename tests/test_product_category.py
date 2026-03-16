"""
tests/test_product_category.py
"""
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pages.product_category_page import ProductCategoryPage
from utils.excel_reader import get_data_rows


def _category_cases():
    return get_data_rows("CategoryData")


@pytest.mark.tc_id("TC_005")
@pytest.mark.parametrize("data", [d for d in _category_cases()
                                   if d.get("RowID") == "CD_001"] or [{}],
                         ids=["CD_001"])
def test_browse_men_category(app_page, data):
    if not data:
        pytest.skip("CD_001 disabled in Excel")
    pcp = ProductCategoryPage(app_page)
    pcp.go_to_products()
    pcp.navigate_to_category(data["CategoryName"])
    pcp.select_sub_category(data["SubCategoryIndex"])
    pcp.assert_category_header(data["ExpectedHeader"])


@pytest.mark.tc_id("TC_006")
@pytest.mark.parametrize("data", [d for d in _category_cases()
                                   if d.get("RowID") == "CD_002"] or [{}],
                         ids=["CD_002"])
def test_browse_women_category(app_page, data):
    if not data:
        pytest.skip("CD_002 disabled in Excel")
    pcp = ProductCategoryPage(app_page)
    pcp.go_to_products()
    pcp.navigate_to_category(data["CategoryName"])
    pcp.select_sub_category(data["SubCategoryIndex"])
    pcp.assert_category_header(data["ExpectedHeader"])
