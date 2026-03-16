#!/usr/bin/env python3
"""
run.py  –  Excel-Driven Test Runner  (Enhanced CLI)
─────────────────────────────────────────────────────
SUITE RUNS
  python run.py                            # all Run=YES tests
  python run.py --suite smoke              # smoke suite
  python run.py --suite regression         # regression suite
  python run.py --suite sanity             # sanity suite

TARGETED RUNS
  python run.py --tc TC_001                # single test case by ID
  python run.py --tc TC_001,TC_005,TC_009  # multiple test IDs (comma-sep)
  python run.py --module Login             # all tests in a module
  python run.py --module "Login,Checkout"  # multiple modules
  python run.py --file test_login.py       # single test file

BROWSER
  python run.py --suite smoke --headed     # headed (visible) browser

CODEGEN
  python run.py --generate                 # generate test stubs from Excel
  python run.py --preview-gen              # dry-run preview

UI
  python run.py --ui                       # launch web dashboard
"""
import argparse
import os
import subprocess
import sys
import json
import datetime
import glob

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


# ─────────────────────────────────────────────────────────────────────────────
def banner(text: str):
    line = "═" * 64
    print(f"\n{line}\n  {text}\n{line}\n")


def check_excel():
    path = os.path.join(ROOT, "data", "test_data.xlsx")
    if not os.path.exists(path):
        print("⚠  test_data.xlsx not found — generating now …")
        r = subprocess.run([sys.executable,
                            os.path.join(ROOT, "scripts", "generate_excel.py")])
        if r.returncode != 0:
            print("❌  Failed to generate Excel. Aborting.")
            sys.exit(1)
    else:
        print(f"✅  Excel: {os.path.relpath(path, ROOT)}")


# ─────────────────────────────────────────────────────────────────────────────
def _base_cmd(suite: str) -> list:
    return [
        sys.executable, "-m", "pytest",
        f"--suite={suite}",
        "-v", "--tb=short",
        "--ignore=tests/generated",
    ]


def run_suite(suite: str, headed: bool) -> int:
    banner(f"Suite: {suite.upper()}")
    cmd = _base_cmd(suite)
    return _exec(cmd, headed)


def run_by_tc(tc_ids: str, headed: bool) -> int:
    """Run specific TestIDs: --tc TC_001  or  --tc TC_001,TC_005"""
    ids = [t.strip() for t in tc_ids.split(",") if t.strip()]
    banner(f"Test Case(s): {', '.join(ids)}")

    # Build a deselect-everything-else approach via -k expression
    k_expr = " or ".join(ids)
    cmd = [
        sys.executable, "-m", "pytest",
        "--suite=all",
        "-v", "--tb=short",
        "--ignore=tests/generated",
        "-k", k_expr,
    ]
    return _exec(cmd, headed)


def run_by_module(modules: str, headed: bool) -> int:
    """Run all tests for a module: --module Login  or  --module Login,Checkout"""
    mods = [m.strip().lower() for m in modules.split(",") if m.strip()]
    banner(f"Module(s): {', '.join(mods)}")

    # Map module names → test files
    module_file_map = {
        "login":           "tests/test_login.py",
        "signup":          "tests/test_signup.py",
        "productcategory": "tests/test_product_category.py",
        "productdetails":  "tests/test_product_details.py",
        "checkout":        "tests/test_checkout.py",
        "contactus":       "tests/test_contact_us.py",
        "e2e":             "tests/test_e2e_regression.py",
    }

    files = []
    for m in mods:
        key = m.replace(" ", "").replace("_", "").lower()
        if key in module_file_map:
            files.append(module_file_map[key])
        else:
            print(f"  ⚠  Unknown module '{m}' — skipping")

    if not files:
        print("❌  No valid modules found.")
        return 1

    cmd = [
        sys.executable, "-m", "pytest",
        "--suite=all", "-v", "--tb=short",
    ] + files
    return _exec(cmd, headed)


def run_by_file(filename: str, headed: bool) -> int:
    """Run a specific test file: --file test_login.py"""
    banner(f"File: {filename}")
    # Allow just filename or relative path
    if not filename.startswith("tests/") and not os.path.isabs(filename):
        filepath = os.path.join(ROOT, "tests", filename)
    else:
        filepath = os.path.join(ROOT, filename)

    if not os.path.exists(filepath):
        print(f"❌  File not found: {filepath}")
        return 1

    cmd = [
        sys.executable, "-m", "pytest",
        "--suite=all", "-v", "--tb=short",
        filepath,
    ]
    return _exec(cmd, headed)


def _exec(cmd: list, headed: bool) -> int:
    os.makedirs(os.path.join(ROOT, "reports", "screenshots"), exist_ok=True)
    env = os.environ.copy()
    if not headed:
        env["PLAYWRIGHT_HEADLESS"] = "1"
    result = subprocess.run(cmd, cwd=ROOT, env=env)
    _print_report_link()
    return result.returncode


def _print_report_link():
    """Print the path of the latest HTML report if it exists."""
    pattern = os.path.join(ROOT, "reports", "report_*.html")
    files = sorted(glob.glob(pattern))
    if files:
        print(f"\n  📊  Latest Report → {files[-1]}\n")


# ─────────────────────────────────────────────────────────────────────────────
def run_generate(preview: bool):
    banner("Generating Test Stubs from Excel")
    cmd = [sys.executable, os.path.join(ROOT, "scripts", "generate_tests.py")]
    if preview:
        cmd.append("--preview")
    subprocess.run(cmd, cwd=ROOT)


def run_ui():
    banner("Launching Web Dashboard")
    ui_path = os.path.join(ROOT, "ui", "app.py")
    if not os.path.exists(ui_path):
        print("❌  UI not found at ui/app.py")
        sys.exit(1)
    print("  🌐  Dashboard → http://127.0.0.1:5000\n")
    subprocess.run([sys.executable, ui_path], cwd=ROOT)


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    os.chdir(ROOT)

    parser = argparse.ArgumentParser(
        description="Excel-Driven Automation Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    # Target selectors (mutually exclusive)
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--suite",  default="all",
                        choices=["all", "smoke", "regression", "sanity"],
                        help="Run a named suite (default: all)")
    target.add_argument("--tc",     metavar="TC_ID",
                        help="Run specific test ID(s) e.g. TC_001 or TC_001,TC_005")
    target.add_argument("--module", metavar="MODULE",
                        help="Run all tests for a module e.g. Login or Login,Checkout")
    target.add_argument("--file",   metavar="FILE",
                        help="Run a specific test file e.g. test_login.py")

    # Browser
    parser.add_argument("--headed",      action="store_true",
                        help="Run browser in headed (visible) mode")

    # Code generation
    parser.add_argument("--generate",    action="store_true",
                        help="Generate test stubs from Excel")
    parser.add_argument("--preview-gen", action="store_true",
                        help="Preview generated stubs (dry run)")

    # UI
    parser.add_argument("--ui",          action="store_true",
                        help="Launch the web dashboard")

    args = parser.parse_args()

    banner("🧪  Excel-Driven Automation Framework")
    check_excel()

    if args.ui:
        run_ui()
        sys.exit(0)

    if args.generate or args.preview_gen:
        run_generate(preview=args.preview_gen)
        sys.exit(0)

    if args.tc:
        code = run_by_tc(args.tc, args.headed)
    elif args.module:
        code = run_by_module(args.module, args.headed)
    elif args.file:
        code = run_by_file(args.file, args.headed)
    else:
        code = run_suite(args.suite, args.headed)

    sys.exit(code)

