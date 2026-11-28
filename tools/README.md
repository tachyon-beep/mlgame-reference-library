# tools

Library-wide tooling. Python tools use the standard library only.

| File | What it does |
|---|---|
| `library_schema.md` | The `library.yaml` manifest schema |
| `wall_check.py` | Validates every manifest, then scans every file outside `impaired/` for encumbered terms. Exits non-zero on any failure |
| `wall_terms.txt` | The denylist of encumbered terms, one per line |
| `wall_allow.txt` | Path globs that may name the wall: policy text and this tooling |
| `test-all` | Runs the wall check, then each engine, game and impaired folder's `test.sh` from its own folder |

```
python3 tools/wall_check.py            # manifests and wall
python3 tools/wall_check.py --help     # options
tools/test-all                         # everything
```

This folder is on the wall allowlist because `wall_terms.txt` has to name the terms it bans. Nothing else here may use them.
