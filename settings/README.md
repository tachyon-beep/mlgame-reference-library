# settings

One folder per setting: `settings/<setting>/`. A setting is a world: its bible, places, people, history and tone. It contains no rules. The rules a game plays by come from its engine.

The library says "setting", never "theme", in folder names, file names and manifests.

Each setting folder has a `library.yaml` with `kind: setting` that states its licence and whether it is ML-clean (schema: [tools/library_schema.md](../tools/library_schema.md)). Settings are never part of a neutral research release (see [LICENSING.md](../LICENSING.md)).

To add a setting, add its folder and manifest. Nothing else changes. A setting under share-alike or other encumbering terms goes under `impaired/` instead.

Present:

- [bellweather-basin/](bellweather-basin/README.md): the setting of *The One Who Stayed*. Its manuscript is [setting-bible.md](bellweather-basin/setting-bible.md), typeset as the [World Guide](bellweather-basin/bellweather-basin-0002-20261205T0126Z-world-guide.pdf). The [Card Game Setting Guide](../games/tows-card/print-and-play/tows-card-0002-20261205T0415Z-setting-guide.pdf) applies it to the card game.
- `hromada-1/`: Громада-1: The Inquiry. `setting-bible.md` is the setting half of John's original `world-bible.pdf`, which is kept byte-identical.
- `sentence-first/`: Sentence First (Alice). No mechanics-free setting text exists yet, so only its manifest.
