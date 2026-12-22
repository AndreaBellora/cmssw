#!/bin/bash

source /cvmfs/cms.cern.ch/rucio/setup-py3.sh
export RUCIO_ACCOUNT=$USER

FILES="${1:-das_files.txt}"
INTERVAL="${2:-60}"
RSE="T2_PL_Cyfronet"

if ! command -v rucio &>/dev/null; then
    echo "ERROR: rucio not found"
    exit 1
fi

if [[ -z "$RUCIO_ACCOUNT" ]]; then
    echo "ERROR: RUCIO_ACCOUNT is not set"
    exit 1
fi

if [[ ! -f "$FILES" ]]; then
    echo "ERROR: Cannot find $FILES"
    exit 1
fi

TMPFILE=$(mktemp)
trap 'rm -f "$TMPFILE"' EXIT

while true; do

    # Retrieve all rules belonging to your account
    if ! rucio rule list --account "$RUCIO_ACCOUNT" \
        > "$TMPFILE" 2>&1; then
        clear
        echo "ERROR retrieving Rucio rules:"
        cat "$TMPFILE"
        sleep "$INTERVAL"
        continue
    fi

    clear

    echo "=============================================="
    echo "       RUCIO TRANSFER MONITOR"
    echo "=============================================="
    echo "Date:      $(date)"
    echo "Account:   $RUCIO_ACCOUNT"
    echo "RSE:       $RSE"
    echo "File list: $FILES"
    echo "----------------------------------------------"

    python3 - "$FILES" "$TMPFILE" "$RSE" <<'PY'
import sys
import re
import os
from collections import Counter

file_list, rules_file, target_rse = sys.argv[1:]

# Read requested LFNs
with open(file_list) as f:
    dids = [
        "cms:" + line.strip()
        for line in f
        if line.strip()
    ]

# Parse Rucio rule table
rules = {}

with open(rules_file) as f:
    for line in f:
        cols = line.split()

        # Expected columns:
        # ID ACCOUNT SCOPE:NAME STATE RSE_EXPRESSION ...
        if len(cols) < 5:
            continue

        did = cols[2]
        state_field = cols[3]
        rse = cols[4]

        if rse != target_rse:
            continue

        match = re.match(r'^([A-Z_]+)', state_field)
        if not match:
            continue

        state = match.group(1)
        rules.setdefault(did, []).append(state)

# Summarize
counts = Counter()
pending = []

priority = {
    "OK": 0,
    "REPLICATING": 1,
    "WAITING": 2,
    "WAITING_APPROVAL": 2,
    "STUCK": 3,
}

print(f"\n{'STATE':<20} FILE")
print("-" * 85)

for did in dids:
    states = rules.get(did, [])

    if not states:
        state = "NO RULE"
    elif "OK" in states:
        state = "OK"
    else:
        state = max(states, key=lambda x: priority.get(x, 4))

    counts[state] += 1

    filename = did.split("/")[-1]

    if state != "OK":
        pending.append((state, filename))

    print(f"{state:<20} {filename}")

total = len(dids)
completed = counts["OK"]
percentage = 100 * completed / total if total else 0

print("\n" + "=" * 45)
print("TRANSFER SUMMARY")
print("=" * 45)

for state in [
    "OK",
    "REPLICATING",
    "WAITING",
    "WAITING_APPROVAL",
    "STUCK",
    "NO RULE",
]:
    print(f"{state:<22} {counts[state]:>5}")

print("-" * 45)
print(f"TOTAL FILES:          {total:>5}")
print(f"COMPLETED:            {completed:>5}/{total}")
print(f"PROGRESS:             {percentage:>5.1f}%")

# print("\nFILES NOT COMPLETED:")

if not pending:
    print("All files successfully replicated!")
# else:
    # for state, filename in pending:
        # print(f"  {state:<18} {filename}")

print()
PY

    echo "=============================================="
    echo "Refreshing in $INTERVAL seconds (Ctrl+C to stop)"

    sleep "$INTERVAL"

done
