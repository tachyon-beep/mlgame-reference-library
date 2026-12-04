#!/usr/bin/env bash
# The One Who Stayed (card game) checks. Runs from games/tows-card/.
#   1. web table: npm ci (needs network on a fresh checkout), card data build, tests
#   2. Basin town census check
# The book builds (edition/master-manual `npm run release`) need xelatex, PyMuPDF
# and Playwright Chromium and are not run here.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

echo "-- web table"
(
  cd web-table
  npm ci --no-audit --no-fund
  npm run build
  npm test
)
# The data build writes only ignored output (public/data/); it must not change tracked files.
git diff --exit-code -- web-table/public

echo "-- town census"
python3 -I studies/narrative-review-2026-11-25/check_census.py
