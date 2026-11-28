#!/usr/bin/env bash
# Skirmish engine checks. tools/test-all runs this from engines/skirmish/.
# Everything must run with cwd = engines/skirmish: the engine's modules
# (engine, policy, demo, rules, experiments, scripts) are imported as bare
# top-level names, and two tests spawn subprocesses that inherit the cwd.
#
# PYTHON overrides the interpreter (for example a venv with NumPy and
# Gymnasium, which turns the 19 optional skips into real runs).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
py="${PYTHON:-python3}"

echo "-- unit tests (python -m unittest discover -q)"
"$py" -m unittest discover -q

echo "-- team catalogue test (the CI step)"
"$py" -m unittest discover -q -s rules/neutral/reference-library -p test_team_catalogue.py

echo "-- corpus validator"
"$py" rules/neutral/validate.py

echo "-- rulebook Markdown matches a clean corpus build"
"$py" rules/neutral/build_rulebook.py --check
