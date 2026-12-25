#!/usr/bin/env python3
"""Generate TEST_REPORT.md with RTM, test counts, and AI-governance metadata."""
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
srs_path = ROOT / "docs" / "SRS.md"
matrix_path = ROOT / "tests" / "cases" / "matrix.json"
junit_path = ROOT / "artifacts" / "junit.xml"
manifest_path = ROOT / "artifacts" / "ai-logs" / "manifest.json"
out_path = ROOT / "TEST_REPORT.md"

srs_text = srs_path.read_text(encoding="utf-8") if srs_path.exists() else ""
req_ids = sorted(set(re.findall(r"REQ-BMS-\d{3}", srs_text)))

matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
cases = matrix.get("cases", [])
manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

junit_cases = {}
total = failures = errors = skipped = 0
duration = 0.0

if junit_path.exists():
    root = ET.parse(junit_path).getroot()
    suite = root.find("testsuite") if root.tag == "testsuites" else root
    if suite is not None:
        total = int(suite.attrib.get("tests", 0))
        failures = int(suite.attrib.get("failures", 0))
        errors = int(suite.attrib.get("errors", 0))
        skipped = int(suite.attrib.get("skipped", 0))
        duration = float(suite.attrib.get("time", 0.0))
        for tc in suite.findall("testcase"):
            name = tc.attrib.get("name", "")
            m = re.search(r"\[(TC-[A-Z]+-\d+)\]", name)
            tc_id = m.group(1) if m else name
            if tc.find("failure") is not None:
                status = "FAIL"
            elif tc.find("error") is not None:
                status = "ERROR"
            elif tc.find("skipped") is not None:
                status = "SKIP"
            else:
                status = "PASS"
            junit_cases[tc_id] = status

passed = max(total - failures - errors - skipped, 0)
req_to_cases = {r: [] for r in req_ids}
for c in cases:
    req_to_cases.setdefault(c["req_id"], []).append(c["id"])

rtm_rows = []
for r in req_ids:
    mapped = req_to_cases.get(r, [])
    statuses = [junit_cases.get(t, "NOT_RUN") for t in mapped]
    if not mapped:
        verdict = "GAP"
    elif any(s in ("FAIL", "ERROR") for s in statuses):
        verdict = "FAIL"
    elif all(s == "PASS" for s in statuses):
        verdict = "PASS"
    else:
        verdict = "PARTIAL"
    joined = ", ".join(mapped) if mapped else "-"
    rtm_rows.append(f"| {r} | {joined} | {len(mapped)} | {verdict} |")

case_rows = [
    f"| {c['id']} | {c['req_id']} | {c['title']} | {junit_cases.get(c['id'], 'NOT_RUN')} |"
    for c in cases
]

gate = "PASS" if (total > 0 and failures == 0 and errors == 0) else "BLOCKED"
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

report = (
    f"# Final Verification Report - ev-bms-sim\n\n"
    f"- **Generated:** {now}\n"
    f"- **Release Gate:** **{gate}**\n"
    f"- **Execution Summary:** {passed}/{total} passed, {failures} failed, {errors} errors, {skipped} skipped ({duration:.2f}s)\n"
    f"- **AI Governance:** {manifest.get('stage', 'V-Model Verification')} (deterministic pytest/junit authority)\n\n"
    f"## Requirements Traceability Matrix (RTM)\n"
    f"| Requirement | Mapped Cases | Count | Gate |\n"
    f"| :--- | :--- | :---: | :---: |\n"
    + "\n".join(rtm_rows)
    + "\n\n## Test Case Results\n"
    + "| Case ID | Requirement | Scenario | Status |\n"
    + "| :--- | :--- | :--- | :---: |\n"
    + "\n".join(case_rows)
    + "\n"
)

out_path.write_text(report, encoding="utf-8")
print(f"Wrote {out_path} ({passed}/{total} passed, gate={gate})")
