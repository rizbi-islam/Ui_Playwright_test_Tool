"""
ui/app.py  –  Flask backend for the Excel-Driven Framework Dashboard
──────────────────────────────────────────────────────────────────────
Start:  python run.py --ui   OR   python ui/app.py
"""
import glob
import json
import os
import queue
import subprocess
import sys
import threading
import time
from datetime import datetime

from flask import Flask, Response, jsonify, render_template_string, request, send_file

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from utils.excel_reader import (
    _load_wb, _sheet_to_dicts, get_suite_tests, list_sheet_names,
)

app = Flask(__name__)

# ── Global run state ──────────────────────────────────────────────────────────
_run_queue: queue.Queue = queue.Queue()
_run_lock   = threading.Lock()
_running    = False


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def _all_test_suite_rows() -> list[dict]:
    try:
        wb = _load_wb()
        ws = wb["TestSuite"]
        rows = _sheet_to_dicts(ws)
        wb.close()
        return rows
    except Exception as e:
        return []


def _get_reports() -> list[dict]:
    pattern = os.path.join(ROOT, "reports", "report_*.html")
    files = sorted(glob.glob(pattern), reverse=True)
    result = []
    for f in files[:20]:
        name = os.path.basename(f)
        ts_str = name.replace("report_", "").replace(".html", "")
        try:
            ts = datetime.strptime(ts_str, "%Y%m%d_%H%M%S")
            label = ts.strftime("%b %d %Y, %H:%M:%S")
        except Exception:
            label = ts_str
        result.append({"name": name, "label": label, "path": f})
    return result


def _build_pytest_cmd(payload: dict) -> list:
    run_type = payload.get("run_type", "suite")
    headed   = payload.get("headed", False)

    base = [sys.executable, "-m", "pytest",
            "--suite=all", "-v", "--tb=short",
            "--ignore=tests/generated"]

    if run_type == "suite":
        suite = payload.get("suite", "all")
        base[base.index("--suite=all")] = f"--suite={suite}"

    elif run_type == "tc":
        tc_ids = payload.get("tc_ids", "")
        k_expr = " or ".join([t.strip() for t in tc_ids.split(",") if t.strip()])
        base += ["-k", k_expr]

    elif run_type == "module":
        module = payload.get("module", "")
        module_map = {
            "login":           "tests/test_login.py",
            "signup":          "tests/test_signup.py",
            "productcategory": "tests/test_product_category.py",
            "productdetails":  "tests/test_product_details.py",
            "checkout":        "tests/test_checkout.py",
            "contactus":       "tests/test_contact_us.py",
            "e2e":             "tests/test_e2e_regression.py",
        }
        key = module.lower().replace(" ", "").replace("_", "")
        file_path = module_map.get(key)
        if file_path:
            base += [file_path]

    elif run_type == "file":
        filename = payload.get("filename", "")
        if not filename.startswith("tests/"):
            filename = f"tests/{filename}"
        base += [filename]

    return base


# ─────────────────────────────────────────────────────────────────────────────
# API ROUTES
# ─────────────────────────────────────────────────────────────────────────────
@app.route("/api/tests")
def api_tests():
    rows = _all_test_suite_rows()
    return jsonify(rows)


@app.route("/api/sheets")
def api_sheets():
    try:
        names = list_sheet_names()
        return jsonify(names)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/sheet/<name>")
def api_sheet(name):
    try:
        wb = _load_wb()
        if name not in wb.sheetnames:
            wb.close()
            return jsonify({"error": "Sheet not found"}), 404
        ws = wb[name]
        rows = _sheet_to_dicts(ws)
        wb.close()
        return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stats")
def api_stats():
    rows = _all_test_suite_rows()
    total   = len(rows)
    enabled = sum(1 for r in rows if r.get("Run","").upper() in ("YES","Y","TRUE"))
    disabled= total - enabled
    by_suite = {}
    for r in rows:
        if r.get("Run","").upper() not in ("YES","Y","TRUE"):
            continue
        for s in r.get("Suite","").split(","):
            s = s.strip().lower()
            if s:
                by_suite[s] = by_suite.get(s, 0) + 1
    by_module = {}
    for r in rows:
        m = r.get("Module","")
        by_module[m] = by_module.get(m, 0) + 1

    reports = _get_reports()
    return jsonify({
        "total": total, "enabled": enabled, "disabled": disabled,
        "by_suite": by_suite, "by_module": by_module,
        "report_count": len(reports),
    })


@app.route("/api/reports")
def api_reports():
    return jsonify(_get_reports())


@app.route("/api/reports/<name>")
def api_report_file(name):
    path = os.path.join(ROOT, "reports", name)
    if os.path.exists(path):
        return send_file(path)
    return "Not found", 404


@app.route("/api/test-files")
def api_test_files():
    pattern = os.path.join(ROOT, "tests", "test_*.py")
    files = [os.path.basename(f) for f in sorted(glob.glob(pattern))]
    return jsonify(files)


@app.route("/api/toggle-run", methods=["POST"])
def api_toggle_run():
    """Toggle Run flag for a TestSuite row in-memory (regenerate Excel)."""
    data = request.json
    tc_id    = data.get("tc_id")
    new_run  = data.get("run")   # "YES" or "NO"
    if not tc_id or not new_run:
        return jsonify({"error": "Missing tc_id or run"}), 400
    try:
        import openpyxl
        xl_path = os.path.join(ROOT, "data", "test_data.xlsx")
        wb = openpyxl.load_workbook(xl_path)
        ws = wb["TestSuite"]
        headers = [cell.value for cell in ws[1]]
        tc_col  = headers.index("TestID") + 1
        run_col = headers.index("Run") + 1
        for row in ws.iter_rows(min_row=2):
            if str(row[tc_col-1].value).strip() == tc_id:
                row[run_col-1].value = new_run
                break
        wb.save(xl_path)
        return jsonify({"success": True, "tc_id": tc_id, "run": new_run})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/run", methods=["POST"])
def api_run():
    global _running
    with _run_lock:
        if _running:
            return jsonify({"error": "A test run is already in progress"}), 409
        _running = True

    payload = request.json or {}

    def do_run():
        global _running
        try:
            while not _run_queue.empty():
                _run_queue.get_nowait()

            cmd = _build_pytest_cmd(payload)
            _run_queue.put(f"$ {' '.join(cmd)}\n\n")

            env = os.environ.copy()
            if not payload.get("headed", False):
                env["PLAYWRIGHT_HEADLESS"] = "1"

            proc = subprocess.Popen(
                cmd, cwd=ROOT, env=env,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1
            )
            for line in proc.stdout:
                _run_queue.put(line)
            proc.wait()
            _run_queue.put(f"\n__EXIT__{proc.returncode}__")
        except Exception as ex:
            _run_queue.put(f"\n❌ Error: {ex}\n__EXIT__1__")
        finally:
            _running = False

    t = threading.Thread(target=do_run, daemon=True)
    t.start()
    return jsonify({"started": True})


@app.route("/api/run/stream")
def api_run_stream():
    """SSE endpoint – streams live pytest output to the browser."""
    def generate():
        while True:
            try:
                line = _run_queue.get(timeout=30)
                yield f"data: {json.dumps(line)}\n\n"
                if "__EXIT__" in line:
                    break
            except queue.Empty:
                yield "data: \"\"\n\n"   # heartbeat
    return Response(generate(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache",
                             "X-Accel-Buffering": "no"})


@app.route("/api/run/status")
def api_run_status():
    return jsonify({"running": _running})


# ─────────────────────────────────────────────────────────────────────────────
# MAIN PAGE  (serves the React-like SPA HTML)
# ─────────────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    html_path = os.path.join(os.path.dirname(__file__), "dashboard.html")
    with open(html_path, encoding="utf-8") as f:
        return f.read()


if __name__ == "__main__":
    print("\n  🌐  Dashboard → http://127.0.0.1:5000\n")
    app.run(debug=False, port=5000, threaded=True)
