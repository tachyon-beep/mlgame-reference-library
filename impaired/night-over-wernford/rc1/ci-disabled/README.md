# ci-disabled

`ci.yml` is the RC1.0 repository's own GitHub Actions workflow, moved here from
`.github/workflows/ci.yml` when the repository was imported into the library
(segment S5). GitHub only runs workflows from the repository root, so it does not
run from here, and it is not meant to.

It is kept rather than ported because it is heavyweight: a 45-minute job that
builds the web client, downloads Playwright Chromium and runs the desktop, tablet
and phone e2e projects, plus a separate job that builds the Docker image and
probes `/health`. It also needs Node 24.

What the library runs instead is `../../test.sh` (from the root workflow
`.github/workflows/impaired.yml` and from `tools/test-all`): `npm ci`,
`sync-data --check`, `validate:data`, `validate.py` when jsonschema is installed,
`typecheck`, vitest and `vectors:coverage --check`.

The file is still read: `scripts/vector-coverage.mjs` takes the list of Playwright
projects that CI runs from it, and `review2/repros/data-vector-coverage-gate.mjs`
copies it. Both now point here. Mentions of `.github/workflows/ci.yml` in
`CLAUDE.md`, `systems/architecture.md` and `systems/decisions.md` are left as
written; read them as meaning this file.

To run the e2e suite by hand, from `rc1/`:

```
npm ci && npm run build:web
PLAYWRIGHT_BROWSERS_PATH=.playwright-browsers npx playwright install --with-deps chromium
CI=1 E2E_PREBUILT=1 npm run test:e2e
```
