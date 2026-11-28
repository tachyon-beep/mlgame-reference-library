# engines

One folder per engine: `engines/<engine>/`. An engine is rules and the code that runs them. It contains no setting text: no place names, characters or lore.

Each engine folder:

- has a `library.yaml` with `kind: engine` (schema: [tools/library_schema.md](../tools/library_schema.md));
- tests from its own folder, through an executable `test.sh` there if it has tests;
- may have its own path-filtered workflow in `.github/workflows/`.

To add an engine, add its folder and manifest. Nothing else changes.

Present:

- `skirmish/`: the necro tree, imported whole with its history and internally unchanged. Its own docs say "from the repository root"; in this library that means `engines/skirmish/`. Run every command from there (`./test.sh`, `python3 -m unittest discover -q`, `python3 demo.py`), because its modules are imported as bare top-level names. Its book workflow is `.github/workflows/skirmish-reference.yml`. `ml_clean: true` (it is outside the setting wall), with a `restricted:` note: it holds the copyrighted source rulebook PDF, which keeps the repository private.

- `card/`: working name until the engine gets its real name. The neutral base-Netrunner v26.03 specification and formal proofs (`spec/`), and `ENGINE-TERMS.md`, the shared engine references the constructed games use. Imported from ml_card_game with its history. Paths in its `spec/` documents are relative to `engines/card/`; run commands from there. See [card/README.md](card/README.md).
