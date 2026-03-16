"""
utils/excel_reader.py
─────────────────────
Core Excel engine.  Reads test_data.xlsx and provides:
  • get_suite_tests(suite)         → list[dict] – filtered by Suite + Run=YES
  • get_data_rows(sheet, row_id)   → dict       – single data row by RowID
  • get_all_enabled_rows(sheet)    → list[dict] – all Run=YES rows for a sheet
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import Optional

import openpyxl


EXCEL_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "test_data.xlsx")


def _load_wb() -> openpyxl.Workbook:
    path = os.path.normpath(EXCEL_PATH)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"test_data.xlsx not found at '{path}'.\n"
            "Run:  python scripts/generate_excel.py"
        )
    return openpyxl.load_workbook(path, read_only=True, data_only=True)


def _sheet_to_dicts(ws) -> list[dict]:
    """Convert a worksheet to a list of dicts using the header row as keys."""
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h).strip() if h is not None else f"col_{i}"
               for i, h in enumerate(rows[0])]
    result = []
    for row in rows[1:]:
        if all(v is None for v in row):   # skip blank rows
            continue
        result.append({headers[i]: (str(v).strip() if v is not None else "")
                       for i, v in enumerate(row)})
    return result


# ─────────────────────────────────────────────────────────────────────────────
def get_suite_tests(suite: str) -> list[dict]:
    """
    Return TestSuite rows where:
      • Run == YES  (case-insensitive)
      • suite name appears in the Suite column  (comma-separated tags)

    suite examples: "smoke", "regression", "sanity"
    Use suite="all" to return every Run=YES row regardless of suite tag.
    """
    wb = _load_wb()
    ws = wb["TestSuite"]
    all_rows = _sheet_to_dicts(ws)
    wb.close()

    suite_lower = suite.strip().lower()
    filtered = []
    for row in all_rows:
        run_flag = row.get("Run", "").upper()
        if run_flag not in ("YES", "TRUE", "Y"):
            continue
        if suite_lower == "all":
            filtered.append(row)
        else:
            suites_in_row = [s.strip().lower() for s in row.get("Suite", "").split(",")]
            if suite_lower in suites_in_row:
                filtered.append(row)
    return filtered


def get_data_rows(sheet_name: str, row_id: Optional[str] = None) -> list[dict]:
    """
    Return rows from a data sheet.
    If row_id is given, return the single matching row (as a 1-element list).
    Always honours the Run flag on the data sheet itself.
    """
    wb = _load_wb()
    if sheet_name not in wb.sheetnames:
        wb.close()
        raise KeyError(f"Sheet '{sheet_name}' not found in test_data.xlsx")
    ws = wb[sheet_name]
    all_rows = _sheet_to_dicts(ws)
    wb.close()

    enabled = [r for r in all_rows
               if r.get("Run", "").upper() in ("YES", "TRUE", "Y")]

    if row_id:
        matched = [r for r in enabled if r.get("RowID", "") == row_id]
        return matched   # returns [] if nothing found (test will be skipped)
    return enabled


def get_single_row(sheet_name: str, row_id: str) -> Optional[dict]:
    """Convenience – return exactly one data row or None."""
    rows = get_data_rows(sheet_name, row_id)
    return rows[0] if rows else None


def list_sheet_names() -> list[str]:
    wb = _load_wb()
    names = wb.sheetnames
    wb.close()
    return names
