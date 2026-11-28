# settings

One folder per setting: `settings/<setting>/`. A setting is a world: its bible, places, people, history and tone. It contains no rules. The rules a game plays by come from its engine.

The library says "setting", never "theme", in folder names, file names and manifests.

Each setting folder has a `library.yaml` with `kind: setting` that states its licence and whether it is ML-clean (schema: [tools/library_schema.md](../tools/library_schema.md)). Settings are never part of a neutral research release (see [LICENSING.md](../LICENSING.md)).

To add a setting, add its folder and manifest. Nothing else changes. A setting under share-alike or other encumbering terms goes under `impaired/` instead.

Planned: `bellweather-basin/`, `hromada-1/` and `sentence-first/`.
