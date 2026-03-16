"""
utils/reporter.py
──────────────────
Generates a self-contained HTML report after a test run.
Also provides a real-time rich console summary.

Usage (standalone):
    python utils/reporter.py reports/results.json

Called automatically by conftest after run via pytest plugin hook.
"""
from __future__ import annotations
import json
import os
import sys
import datetime
from pathlib import Path


# ── HTML template ──────────────────────────────────────────────────────────────
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Test Report – {run_date}</title>
<style>
  :root {{
    --pass:    #16a34a; --pass-bg: #dcfce7;
    --fail:    #dc2626; --fail-bg: #fee2e2;
    --skip:    #d97706; --skip-bg: #fef9c3;
    --navy:    #1e3a5f; --card:    #f8fafc;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f1f5f9; color: #1e293b; }}
  header {{
    background: var(--navy); color: #fff;
    padding: 24px 40px; display: flex; align-items: center; gap: 20px;
  }}
  header h1 {{ font-size: 22px; font-weight: 700; letter-spacing: .5px; }}
  header .meta {{ font-size: 13px; opacity: .75; margin-top: 4px; }}
  .summary {{
    display: flex; gap: 16px; padding: 24px 40px;
    flex-wrap: wrap;
  }}
  .stat-card {{
    background: #fff; border-radius: 10px; padding: 18px 28px;
    box-shadow: 0 1px 4px rgba(0,0,0,.08); min-width: 130px; text-align: center;
  }}
  .stat-card .num {{ font-size: 32px; font-weight: 800; }}
  .stat-card .lbl {{ font-size: 12px; color: #64748b; margin-top: 4px; text-transform: uppercase; }}
  .pass-num {{ color: var(--pass); }}
  .fail-num {{ color: var(--fail); }}
  .skip-num {{ color: var(--skip); }}
  .total-num{{ color: var(--navy); }}
  table {{
    width: calc(100% - 80px); margin: 0 40px 40px;
    border-collapse: collapse; background: #fff;
    border-radius: 10px; overflow: hidden;
    box-shadow: 0 1px 4px rgba(0,0,0,.08);
  }}
  th {{
    background: var(--navy); color: #fff;
    padding: 12px 16px; text-align: left; font-size: 13px;
    text-transform: uppercase; letter-spacing: .5px;
  }}
  td {{ padding: 11px 16px; font-size: 13px; border-bottom: 1px solid #e2e8f0; }}
  tr:last-child td {{ border-bottom: none; }}
  tr:hover td {{ background: #f8fafc; }}
  .badge {{
    display: inline-block; padding: 3px 10px; border-radius: 20px;
    font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .5px;
  }}
  .badge-pass {{ background: var(--pass-bg); color: var(--pass); }}
  .badge-fail {{ background: var(--fail-bg); color: var(--fail); }}
  .badge-skip {{ background: var(--skip-bg); color: var(--skip); }}
  .badge-suite {{
    background: #dbeafe; color: #1d4ed8;
    display: inline-block; padding: 2px 8px;
    border-radius: 20px; font-size: 11px; font-weight: 600;
    margin: 2px;
  }}
  .err {{ color: #7f1d1d; font-size: 11px; font-family: monospace;
          background: #fff5f5; padding: 6px 10px; border-radius: 6px;
          max-width: 480px; white-space: pre-wrap; word-break: break-all; }}
  .progress-bar-wrap {{
    width: calc(100% - 80px); margin: 0 40px 24px;
    height: 12px; background: #e2e8f0; border-radius: 99px; overflow: hidden;
    display: flex;
  }}
  .pb-pass {{ background: var(--pass); }}
  .pb-fail {{ background: var(--fail); }}
  .pb-skip {{ background: var(--skip); }}
</style>
</head>
<body>
<header>
  <div>
    <h1>🧪 Automation Test Report</h1>
    <div class="meta">Suite: <b>{suite}</b> &nbsp;|&nbsp; Run date: {run_date} &nbsp;|&nbsp; Duration: {duration}s</div>
  </div>
</header>

<div class="summary">
  <div class="stat-card"><div class="num total-num">{total}</div><div class="lbl">Total</div></div>
  <div class="stat-card"><div class="num pass-num">{passed}</div><div class="lbl">Passed</div></div>
  <div class="stat-card"><div class="num fail-num">{failed}</div><div class="lbl">Failed</div></div>
  <div class="stat-card"><div class="num skip-num">{skipped}</div><div class="lbl">Skipped</div></div>
  <div class="stat-card"><div class="num" style="color:#7c3aed">{pass_rate}%</div><div class="lbl">Pass Rate</div></div>
</div>

<div class="progress-bar-wrap">
  <div class="pb-pass" style="width:{pass_pct}%"></div>
  <div class="pb-fail" style="width:{fail_pct}%"></div>
  <div class="pb-skip" style="width:{skip_pct}%"></div>
</div>

<table>
  <thead>
    <tr>
      <th>#</th><th>Test ID</th><th>Test Name</th><th>Module</th>
      <th>Suite(s)</th><th>Status</th><th>Duration (s)</th><th>Error</th>
    </tr>
  </thead>
  <tbody>
    {rows}
  </tbody>
</table>
</body>
</html>"""

ROW_TEMPLATE = """
    <tr>
      <td>{idx}</td>
      <td><b>{tc_id}</b></td>
      <td>{name}</td>
      <td>{module}</td>
      <td>{suites}</td>
      <td><span class="badge badge-{status_cls}">{status}</span></td>
      <td>{duration}</td>
      <td>{error}</td>
    </tr>"""


def _suite_badges(suites_str: str) -> str:
    return "".join(
        f'<span class="badge-suite">{s.strip()}</span>'
        for s in suites_str.split(",") if s.strip()
    )


def generate_html_report(results: list[dict], suite: str = "all",
                         out_dir: str = "reports") -> str:
    """
    results: list of dicts with keys:
      tc_id, name, module, suites, status (PASSED/FAILED/SKIPPED),
      duration (float seconds), error (str or "")
    """
    os.makedirs(out_dir, exist_ok=True)

    total   = len(results)
    passed  = sum(1 for r in results if r["status"] == "PASSED")
    failed  = sum(1 for r in results if r["status"] == "FAILED")
    skipped = sum(1 for r in results if r["status"] == "SKIPPED")
    duration_total = sum(r.get("duration", 0) for r in results)
    pass_rate = round((passed / total * 100) if total else 0, 1)

    def pct(n):
        return round(n / total * 100, 1) if total else 0

    table_rows = ""
    for i, r in enumerate(results, 1):
        status    = r["status"]
        status_cls= status.lower()
        error_html= f'<div class="err">{r.get("error","")}</div>' if r.get("error") else ""
        table_rows += ROW_TEMPLATE.format(
            idx=i,
            tc_id=r.get("tc_id", ""),
            name=r.get("name", ""),
            module=r.get("module", ""),
            suites=_suite_badges(r.get("suites", "")),
            status_cls=status_cls,
            status=status,
            duration=round(r.get("duration", 0), 2),
            error=error_html,
        )

    html = HTML_TEMPLATE.format(
        suite=suite,
        run_date=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        duration=round(duration_total, 1),
        total=total, passed=passed, failed=failed, skipped=skipped,
        pass_rate=pass_rate,
        pass_pct=pct(passed), fail_pct=pct(failed), skip_pct=pct(skipped),
        rows=table_rows,
    )

    ts       = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(out_dir, f"report_{ts}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path


# ── pytest plugin hooks (wired via conftest) ───────────────────────────────────
class ReportPlugin:
    """Lightweight pytest plugin that collects results and writes HTML at end."""

    def __init__(self, suite: str):
        self.suite    = suite
        self.results  = []
        self._times   = {}

    def pytest_runtest_logstart(self, nodeid, location):
        import time
        self._times[nodeid] = time.time()

    def pytest_runtest_logreport(self, report):
        import time
        if report.when != "call" and not (report.when == "setup" and report.skipped):
            return

        nodeid   = report.nodeid
        duration = time.time() - self._times.get(nodeid, time.time())

        if report.passed:
            status = "PASSED"
            error  = ""
        elif report.failed:
            status = "FAILED"
            error  = str(report.longrepr)[:400] if report.longrepr else ""
        else:
            status = "SKIPPED"
            error  = str(report.longrepr)[:200] if report.longrepr else ""

        # Extract tc_id from markers
        tc_id = ""
        try:
            item = report  # marker access not available here; parse from nodeid
            parts = nodeid.split("::")
            tc_id = parts[-1] if parts else nodeid
        except Exception:
            pass

        self.results.append({
            "tc_id":    tc_id,
            "name":     nodeid.split("::")[-1],
            "module":   nodeid.split("/")[-1].replace(".py",""),
            "suites":   self.suite,
            "status":   status,
            "duration": duration,
            "error":    error,
        })

    def pytest_sessionfinish(self, session, exitstatus):
        if self.results:
            path = generate_html_report(self.results, self.suite)
            print(f"\n\n  📊  HTML Report → {os.path.abspath(path)}\n")
