# CI workflows (parked)

These are the library's GitHub Actions workflows. They belong in `.github/workflows/`,
but the tool that pushed the library could not write that folder (GitHub requires a
token with the `workflow` scope). To switch CI on, move them with one commit:

```
git mv tools/ci/workflows/*.yml .github/workflows/
git commit -m "Enable CI workflows"
```

Their path filters already name `.github/workflows/...` for self-triggering, so no edits are needed.

- `wall-check.yml` - fails if encumbered (impaired) material appears outside `impaired/`.
- `skirmish-reference.yml` - builds and proofs the skirmish engine's books.
- `card-engine.yml`, `tows-card.yml` - card engine proof map; TOWS web table tests.
- `impaired.yml` - tests for the walled material in `impaired/`.
