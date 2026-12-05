#!/usr/bin/env bash
# Card engine checks. Runs from engines/card/ (tools/test-all cds here first).
# The TLC/TLAPS replays under spec/formal/ need the recovered spec and a TLC jar or
# tlapm, so they are not run here; the checks here need only Python 3.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

echo "-- clause proof map"
python3 -I spec/formal/check_proof_map.py

echo "-- paid-interrupt witness states"
python3 -I spec/formal/paid-interrupt/check_witnesses.py spec/formal/paid-interrupt/None-states.dump.gz >/dev/null
echo "paid-interrupt witnesses: OK"

echo "-- Docket draft contract inventory and route cases"
python3 -I constructed-formal/docket/check_contract.py
