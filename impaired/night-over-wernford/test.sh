#!/usr/bin/env bash
# Night Over Wernford checks. Runs from impaired/night-over-wernford/; the work
# happens in rc1/ (the RC1.0 npm-workspaces app, imported from night-over-wernford).
#   npm ci (needs the registry on a fresh checkout), typecheck (4 projects),
#   vitest (1028 tests at import), validate:data (64 checks), plus the two cheap
#   offline gates from the RC1.0 CI: sync-data --check and vectors:coverage --check.
# With python3 + jsonschema (rc1/systems/data/tools/requirements.txt) present, the
# python data validator runs too, and vitest's data mutation corpus checks both
# validators; without them the python half is skipped with a warning.
# Not run: npm audit (network), the Playwright e2e and the docker job; see
# rc1/ci-disabled/README.md. ml_card_game/ (the r6 material) has no test suite.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/rc1"
# None of the steps below may change tracked files or leave unignored output.
before="$(git status --porcelain -- .)"

echo "-- npm ci"
npm ci --no-audit --no-fund
echo "-- sync-data --check"
node scripts/sync-data.mjs --check
echo "-- validate:data"
npm run validate:data
if python3 -c 'import jsonschema' 2>/dev/null; then
  echo "-- validate.py"
  python3 -I systems/data/tools/validate.py
else
  echo "-- validate.py SKIPPED (python3 jsonschema not installed)"
fi
echo "-- typecheck"
npm run typecheck
echo "-- vitest"
npm test
echo "-- vectors:coverage --check"
npm run vectors:coverage -- --check
echo "-- working tree unchanged"
after="$(git status --porcelain -- .)"
if [ "$before" != "$after" ]; then
  echo "the checks changed files under rc1/:"; diff <(echo "$before") <(echo "$after") || true
  exit 1
fi
