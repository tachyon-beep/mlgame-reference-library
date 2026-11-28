# engines

One folder per engine: `engines/<engine>/`. An engine is rules and the code that runs them. It contains no setting text: no place names, characters or lore.

Each engine folder:

- has a `library.yaml` with `kind: engine` (schema: [tools/library_schema.md](../tools/library_schema.md));
- tests from its own folder, through an executable `test.sh` there if it has tests;
- may have its own path-filtered workflow in `.github/workflows/`.

To add an engine, add its folder and manifest. Nothing else changes.

Planned: `card/` (working name until the engine gets its real name) and `skirmish/`.
