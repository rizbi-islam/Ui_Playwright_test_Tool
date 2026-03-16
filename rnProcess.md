Step-by-Step Setup & Run Guide

Step 1 — Extract the ZIP
excel_driven_framework_v2.zip
└── excel_fw/   ← your project folder
Open terminal inside the excel_fw folder:
bashcd excel_fw

Step 2 — Install Python (if not installed)
Download from python.org → version 3.10 or higher
Verify:
bashpython --version
# Should show: Python 3.10+

Step 3 — Install all dependencies
bashpip install -r requirements.txt
Then install the browser engines (one time only):
bashplaywright install

Step 4 — Generate the Excel file
bashpython scripts/generate_excel.py
This creates data/test_data.xlsx — your master control file.

Step 5 — Run Tests
Launch the Web Dashboard (easiest way):
bashpython run.py --ui
Then open your browser → http://127.0.0.1:5000

OR run directly from terminal:
bash# All enabled tests
python run.py

# By suite
python run.py --suite smoke
python run.py --suite sanity
python run.py --suite regression

# Single test case
python run.py --tc TC_001

# Multiple test cases
python run.py --tc TC_001,TC_005,TC_009

# By module
python run.py --module Login
python run.py --module Checkout

# Single file
python run.py --file test_login.py

# With visible browser (see it running)
python run.py --suite smoke --headed

Step 6 — View Reports
Reports are auto-generated in the reports/ folder after every run.

Via UI: go to the Reports tab at http://127.0.0.1:5000
Via folder: open reports/report_YYYYMMDD_HHMMSS.html in any browser


To enable/disable a test — no code needed
Just open data/test_data.xlsx → TestSuite sheet → change the Run column from YES to NO for any row → save → re-run. That test will be skipped automatically.