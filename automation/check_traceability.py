#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
srs_text = (ROOT / "docs" / "SRS.md").read_text(encoding="utf-8")
req_ids = sorted(set(re.findall(r"REQ-BMS-\d{3}", srs_text)))

matrix = json.loads((ROOT / "tests" / "cases" / "matrix.json").read_text(encoding="utf-8"))
cases = matrix.get("cases", [])

mapped_reqs = set()
seen_tc_ids = set()
errors = []

for case in cases:
    tc_id = case.get("id", "<missing>")
    req_id = case.get("req_id", "")
    if tc_id in seen_tc_ids:
        errors.append(f"Duplicate test case ID: {tc_id}")
    seen_tc_ids.add(tc_id)
    if req_id not in req_ids:
        errors.append(f"Test case {tc_id} references unknown requirement: {req_id}")
    else:
        mapped_reqs.add(req_id)

for req_id in req_ids:
    if req_id not in mapped_reqs:
        errors.append(f"Orphan requirement with no test cases: {req_id}")

if errors:
    print("TRACEABILITY CHECK FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)

print(f"TRACEABILITY OK: {len(req_ids)} requirements covered by {len(cases)} test cases.")
