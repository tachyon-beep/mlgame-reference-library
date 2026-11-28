# tools

Library-wide tooling. Python tools use the standard library only.

| File | What it does |
|---|---|
| `library_schema.md` | The `library.yaml` manifest schema, including `ml_clean` (the setting wall) and the optional `restricted` note (copyrighted reference sources) |
| `wall_check.py` | Validates every manifest, scans every file outside `impaired/` for encumbered terms, and fails on any symlink or relative link/path from outside `impaired/` into it. Exits non-zero on any failure |
| `wall_terms.txt` | The denylist of encumbered terms, one per line |
| `wall_allow.txt` | The explicit list of files that may name the wall in plain text: the root `LICENSING.md` and `README.md`, this README and the `wall_*` files |
| `wall_binary_exceptions.txt` | Binaries outside `impaired/` known to contain wall terms and accepted, each with its reason. Read by `--scan-binaries` |
| `test-all` | Runs the wall check, then each engine, game and impaired folder's `test.sh` from its own folder |

```
python3 tools/wall_check.py                   # manifests, wall terms, links into impaired/
python3 tools/wall_check.py --scan-binaries   # also PDFs (pdftotext) and zip members; slow
python3 tools/wall_check.py --help            # options
tools/test-all                                # everything
```

This folder's README and `wall_*` files are on the wall allowlist because `wall_terms.txt` has to name the terms it bans. Nothing else here may use them; `library_schema.md` and `test-all` are scanned like any other file.

## What the wall check covers, and its known limits

Checked:

- every manifest, against `library_schema.md`;
- every tracked or untracked (not ignored) text file outside `impaired/`, in its path and its text, for the denylisted terms, except the allowlisted files;
- every file outside `impaired/`, allowlisted or not, for a symlink into `impaired/`, and every text file for a markdown link, reference definition, `href`/`src` attribute or literal `../…/impaired/…` path that resolves into `impaired/`. Plain-text mentions such as "see impaired/README.md" are allowed.

Known limits, accepted (S0 verification F2 and F3):

- **Word boundaries.** Terms match whole words in plain text, with flexible whitespace inside a line. A camelCase join (`nightOverWernford`-style), a URL-encoded term (`%20` for spaces) and a term split across a line break are not detected.
- **Binaries and non-UTF-8 text.** By default any file with a NUL byte in its first 8 KiB is skipped, which includes PDFs, images, zips and UTF-16 text. `--scan-binaries` adds PDF text (needs `pdftotext`) and zip members (text members, member names and PDFs inside); it does not read images or other binary formats, and it is not run in CI because it is slow and needs poppler. Run it by hand when PDFs or zips are added outside `impaired/`.
- **Code that builds paths.** A path assembled in code (for example `parents[2] / "impaired"`) is not traced. Only literal relative paths are.
