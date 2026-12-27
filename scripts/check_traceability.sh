#!/usr/bin/env bash
set -euo pipefail

SRS="docs/SRS.md"
SRC="src/bms_core.c"
TEST="tests/test_bms.c"

mapfile -t REQS < <(grep -oE 'REQ-[0-9]{3}' "$SRS" | sort -u)

if [ "${#REQS[@]}" -eq 0 ]; then
    echo "FAIL: No REQ-xxx IDs found in $SRS"
    exit 1
fi

MISSING=0
for req in "${REQS[@]}"; do
    in_src=0
    in_test=0
    grep -q "$req" "$SRC" && in_src=1
    grep -q "$req" "$TEST" && in_test=1

    if [ "$in_src" -eq 1 ] && [ "$in_test" -eq 1 ]; then
        echo "OK: $req (src + test)"
    else
        echo "FAIL: $req (src=$in_src, test=$in_test)"
        MISSING=1
    fi
done

if [ "$MISSING" -ne 0 ]; then
    exit 1
fi

echo "ALL ${#REQS[@]} REQUIREMENTS TRACED"
