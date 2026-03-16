"""
tests/conftest.py
─────────────────
Central pytest configuration.
• --suite  flag  → smoke | regression | sanity | all  (default: all)
• browser / headless from config.yaml
• auto-screenshot on failure
"""
import os
import sys
import pytest
import yaml

# Make the project root importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.excel_reader import get_suite_tests, get_single_row
from utils.reporter import ReportPlugin


def pytest_configure(config):
    suite = config.getoption("--suite", default="all")
    config.pluginmanager.register(ReportPlugin(suite), "html_reporter")


# ── Load YAML config ──────────────────────────────────────────────────────────
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "config.yaml")

with open(os.path.normpath(CONFIG_PATH)) as f:
    CFG = yaml.safe_load(f)


# ── CLI option ────────────────────────────────────────────────────────────────
def pytest_addoption(parser):
    parser.addoption(
        "--suite",
        action="store",
        default="all",
        help="Test suite to run: smoke | regression | sanity | all (default: all)",
    )


# ── Session-level browser fixture ────────────────────────────────────────────
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "base_url": CFG["base_url"]}


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "headless": CFG.get("headless", True),
        "slow_mo":  CFG.get("slow_mo", 0),
    }


# ── Per-test page fixture ─────────────────────────────────────────────────────
@pytest.fixture()
def app_page(page):
    """Navigate to base URL before each test."""
    page.goto(CFG["base_url"])
    yield page
    # Screenshot on failure
    if CFG.get("screenshot_on_failure"):
        os.makedirs("reports/screenshots", exist_ok=True)


# ── Suite resolver fixture ────────────────────────────────────────────────────
@pytest.fixture(scope="session")
def suite(request) -> str:
    return request.config.getoption("--suite")


# ── Excel test-control helpers (used in test files) ───────────────────────────
@pytest.fixture(scope="session")
def suite_tests(request) -> list[dict]:
    """All enabled TestSuite rows for the requested suite."""
    s = request.config.getoption("--suite")
    return get_suite_tests(s)


def resolve_data(sheet: str, row_id: str):
    """
    Return data row dict.
    If Run=NO or row not found → returns None → test is skipped via pytest.mark.skipif.
    """
    return get_single_row(sheet, row_id)


# ── Auto-skip logic ───────────────────────────────────────────────────────────
def pytest_collection_modifyitems(config, items):
    """
    After collection, skip tests whose TestSuite Run=NO or suite doesn't match.
    Each test must have a `tc_id` marker: @pytest.mark.tc_id("TC_001")
    """
    suite_arg = config.getoption("--suite", default="all")
    enabled_tests = get_suite_tests(suite_arg)
    enabled_ids   = {t["TestID"] for t in enabled_tests}

    for item in items:
        marker = item.get_closest_marker("tc_id")
        if marker:
            tc_id = marker.args[0]
            if tc_id not in enabled_ids:
                item.add_marker(
                    pytest.mark.skip(
                        reason=f"{tc_id} is disabled (Run=NO) or not in suite '{suite_arg}'"
                    )
                )
