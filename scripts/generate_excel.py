"""
Script to generate the master test_data.xlsx with all sheets pre-populated.
Run once to bootstrap: python scripts/generate_excel.py
"""
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import os

# ── Color palette ──────────────────────────────────────────────────────────────
HEADER_FILL   = PatternFill("solid", fgColor="1F3864")   # dark navy
YES_FILL      = PatternFill("solid", fgColor="C6EFCE")   # light green
NO_FILL       = PatternFill("solid", fgColor="FFCCCC")   # light red
ALT_ROW_FILL  = PatternFill("solid", fgColor="EEF2FF")   # subtle blue-white
WHITE_FILL    = PatternFill("solid", fgColor="FFFFFF")
HEADER_FONT   = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
DATA_FONT     = Font(name="Calibri", size=10)
THIN_BORDER   = Border(
    left=Side(style="thin", color="BBBBBB"),
    right=Side(style="thin", color="BBBBBB"),
    top=Side(style="thin", color="BBBBBB"),
    bottom=Side(style="thin", color="BBBBBB"),
)

def style_header(ws, row, col_count):
    for c in range(1, col_count + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill   = HEADER_FILL
        cell.font   = HEADER_FONT
        cell.border = THIN_BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def style_data_row(ws, row, col_count, alt=False):
    fill = ALT_ROW_FILL if alt else WHITE_FILL
    for c in range(1, col_count + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill   = fill
        cell.font   = DATA_FONT
        cell.border = THIN_BORDER
        cell.alignment = Alignment(horizontal="left", vertical="center")

def highlight_run_cell(cell, value):
    if str(value).strip().upper() in ("YES", "TRUE", "Y"):
        cell.fill = YES_FILL
        cell.font = Font(name="Calibri", bold=True, color="276221", size=10)
    else:
        cell.fill = NO_FILL
        cell.font = Font(name="Calibri", bold=True, color="9C0006", size=10)
    cell.alignment = Alignment(horizontal="center", vertical="center")

def set_col_widths(ws, widths: dict):
    for col_letter, width in widths.items():
        ws.column_dimensions[col_letter].width = width

def freeze_and_filter(ws, freeze="A2", filter_range=None):
    ws.freeze_panes = freeze
    if filter_range:
        ws.auto_filter.ref = filter_range

# ══════════════════════════════════════════════════════════════════════════════
# Sheet 1 – TestSuite  (master control sheet)
# ══════════════════════════════════════════════════════════════════════════════
def build_test_suite_sheet(wb):
    ws = wb.create_sheet("TestSuite")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 30

    headers = [
        "TestID", "TestName", "Module", "Suite",
        "Priority", "Run", "Description", "DataSheet", "DataRowID"
    ]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    rows = [
        # TestID    TestName                         Module            Suite              Priority  Run    Description                                 DataSheet      DataRowID
        ["TC_001", "Valid Login",                   "Login",          "smoke,sanity",    "P1",     "YES", "Login with valid credentials",             "LoginData",   "LD_001"],
        ["TC_002", "Invalid Login - Wrong Password","Login",          "regression",      "P2",     "YES", "Login with wrong password expects error",  "LoginData",   "LD_002"],
        ["TC_003", "Invalid Login - Wrong Email",   "Login",          "regression",      "P2",     "NO",  "Login with wrong email expects error",     "LoginData",   "LD_003"],
        ["TC_004", "New User Signup",               "Signup",         "smoke,regression","P1",     "YES", "Register a new user account",             "SignupData",  "SD_001"],
        ["TC_005", "Browse Men Category",           "ProductCategory","smoke,sanity",    "P1",     "YES", "Navigate to Men>Jeans category",          "CategoryData","CD_001"],
        ["TC_006", "Browse Women Category",         "ProductCategory","regression",      "P2",     "YES", "Navigate to Women>Dress category",        "CategoryData","CD_002"],
        ["TC_007", "Add Random Product to Cart",    "ProductDetails", "smoke,sanity",    "P1",     "YES", "Select random product and add to cart",   "ProductData", "PD_001"],
        ["TC_008", "Verify Product Quantity Change","ProductDetails", "regression",      "P2",     "YES", "Change product quantity before adding",   "ProductData", "PD_002"],
        ["TC_009", "End-to-End Checkout",           "Checkout",       "smoke,regression","P1",     "YES", "Complete a full purchase flow",           "CheckoutData","CK_001"],
        ["TC_010", "Submit Contact Us Form",        "ContactUs",      "smoke,regression","P1",     "YES", "Fill and submit Contact Us form",         "ContactData", "CT_001"],
        ["TC_011", "Contact Us – Missing Subject",  "ContactUs",      "regression",      "P3",     "NO",  "Submit Contact Us without subject field", "ContactData", "CT_002"],
        ["TC_012", "Full Regression Workflow",      "E2E",            "regression",      "P1",     "YES", "Full E2E: Login→Category→Cart→Checkout",  "CheckoutData","CK_001"],
    ]

    for i, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        style_data_row(ws, i, len(headers), alt=(i % 2 == 0))
        run_cell = ws.cell(row=i, column=6)  # "Run" column
        highlight_run_cell(run_cell, row_data[5])

    set_col_widths(ws, {
        "A": 10, "B": 38, "C": 18, "D": 24,
        "E": 10, "F": 8,  "G": 45, "H": 16, "I": 12
    })
    freeze_and_filter(ws, "A2", f"A1:I{len(rows)+1}")
    return ws

# ══════════════════════════════════════════════════════════════════════════════
# Sheet 2 – LoginData
# ══════════════════════════════════════════════════════════════════════════════
def build_login_sheet(wb):
    ws = wb.create_sheet("LoginData")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 28

    headers = ["RowID", "Run", "Email", "Password", "ExpectedResult", "Notes"]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    rows = [
        ["LD_001", "YES", "johndoe1256@example.com",  "Password123",    "Login Success",  "Valid registered user"],
        ["LD_002", "YES", "johndoe1256@example.com",  "WrongPass999",   "Login Failed",   "Wrong password"],
        ["LD_003", "NO",  "notexist@example.com",     "Password123",    "Login Failed",   "Non-existent email – skipped"],
    ]
    for i, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        style_data_row(ws, i, len(headers), alt=(i % 2 == 0))
        highlight_run_cell(ws.cell(row=i, column=2), row_data[1])

    set_col_widths(ws, {"A": 10, "B": 8, "C": 34, "D": 18, "E": 18, "F": 36})
    freeze_and_filter(ws, "A2", f"A1:F{len(rows)+1}")

# ══════════════════════════════════════════════════════════════════════════════
# Sheet 3 – SignupData
# ══════════════════════════════════════════════════════════════════════════════
def build_signup_sheet(wb):
    ws = wb.create_sheet("SignupData")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 28

    headers = [
        "RowID", "Run", "Name", "Email", "Password",
        "DOB_Day", "DOB_Month", "DOB_Year",
        "FirstName", "LastName", "Company",
        "Address", "Address2", "Country", "State", "City", "Zipcode", "Mobile",
        "ExpectedResult"
    ]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    rows = [
        [
            "SD_001", "YES", "Johnny Doe", "johnnydoe125555@example.com", "Password123",
            "15", "March", "1990",
            "John", "Doe", "Example Corp",
            "123 Main St", "Apt 4B", "United States", "California", "Los Angeles", "90001", "1234567890",
            "Account Created"
        ],
    ]
    for i, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        style_data_row(ws, i, len(headers), alt=(i % 2 == 0))
        highlight_run_cell(ws.cell(row=i, column=2), row_data[1])

    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 18
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 8
    freeze_and_filter(ws, "A2", f"A1:{get_column_letter(len(headers))}{len(rows)+1}")

# ══════════════════════════════════════════════════════════════════════════════
# Sheet 4 – CategoryData
# ══════════════════════════════════════════════════════════════════════════════
def build_category_sheet(wb):
    ws = wb.create_sheet("CategoryData")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 28

    headers = ["RowID", "Run", "CategoryName", "SubCategoryIndex", "ExpectedHeader", "Notes"]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    rows = [
        ["CD_001", "YES", "Men",   "6", "Men - Jeans Products",   "Men > Jeans"],
        ["CD_002", "YES", "Women", "1", "Women - Dress Products",  "Women > Dress"],
    ]
    for i, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        style_data_row(ws, i, len(headers), alt=(i % 2 == 0))
        highlight_run_cell(ws.cell(row=i, column=2), row_data[1])

    set_col_widths(ws, {"A": 10, "B": 8, "C": 18, "D": 20, "E": 30, "F": 30})
    freeze_and_filter(ws, "A2", f"A1:F{len(rows)+1}")

# ══════════════════════════════════════════════════════════════════════════════
# Sheet 5 – ProductData
# ══════════════════════════════════════════════════════════════════════════════
def build_product_sheet(wb):
    ws = wb.create_sheet("ProductData")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 28

    headers = ["RowID", "Run", "Quantity", "ExpectedSuccessMsg", "Notes"]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    rows = [
        ["PD_001", "YES", "2", "Your product has been added to cart.", "Random product, qty 2"],
        ["PD_002", "YES", "5", "Your product has been added to cart.", "Verify qty change to 5"],
    ]
    for i, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        style_data_row(ws, i, len(headers), alt=(i % 2 == 0))
        highlight_run_cell(ws.cell(row=i, column=2), row_data[1])

    set_col_widths(ws, {"A": 10, "B": 8, "C": 12, "D": 46, "E": 30})
    freeze_and_filter(ws, "A2", f"A1:E{len(rows)+1}")

# ══════════════════════════════════════════════════════════════════════════════
# Sheet 6 – CheckoutData
# ══════════════════════════════════════════════════════════════════════════════
def build_checkout_sheet(wb):
    ws = wb.create_sheet("CheckoutData")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 28

    headers = [
        "RowID", "Run", "NameOnCard", "CardNumber",
        "CVC", "ExpiryMonth", "ExpiryYear", "ExpectedResult"
    ]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    rows = [
        ["CK_001", "YES", "John Doe", "4111111111111111", "123", "12", "2025", "Order Placed!"],
    ]
    for i, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        style_data_row(ws, i, len(headers), alt=(i % 2 == 0))
        highlight_run_cell(ws.cell(row=i, column=2), row_data[1])

    set_col_widths(ws, {"A":10,"B":8,"C":18,"D":22,"E":8,"F":14,"G":14,"H":18})
    freeze_and_filter(ws, "A2", f"A1:H{len(rows)+1}")

# ══════════════════════════════════════════════════════════════════════════════
# Sheet 7 – ContactData
# ══════════════════════════════════════════════════════════════════════════════
def build_contact_sheet(wb):
    ws = wb.create_sheet("ContactData")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 28

    headers = ["RowID", "Run", "Name", "Email", "Subject", "Message", "AttachFile", "ExpectedResult"]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    rows = [
        ["CT_001", "YES", "John Doe", "johndoe@example.com", "Test Subject", "This is a test message.", "YES", "Success! Your details have been submitted successfully."],
        ["CT_002", "NO",  "John Doe", "johndoe@example.com", "",             "This is a test message.", "NO",  "Validation Error – missing subject (skipped)"],
    ]
    for i, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        style_data_row(ws, i, len(headers), alt=(i % 2 == 0))
        highlight_run_cell(ws.cell(row=i, column=2), row_data[1])

    set_col_widths(ws, {"A":10,"B":8,"C":18,"D":28,"E":22,"F":38,"G":12,"H":55})
    freeze_and_filter(ws, "A2", f"A1:H{len(rows)+1}")

# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
def generate():
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "test_data.xlsx")
    out_path = os.path.normpath(out_path)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)          # remove default sheet

    build_test_suite_sheet(wb)
    build_login_sheet(wb)
    build_signup_sheet(wb)
    build_category_sheet(wb)
    build_product_sheet(wb)
    build_checkout_sheet(wb)
    build_contact_sheet(wb)

    wb.save(out_path)
    print(f"✅  Excel generated → {out_path}")

if __name__ == "__main__":
    generate()
