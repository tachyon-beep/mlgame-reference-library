# Instructions for agents

## Licensing

[LICENSING.md](LICENSING.md) is the source of truth. Follow these rules when you write or move files.

- **Licence by component.** Neutral rules, specification prose, analysis, the wiki and annotated games use CC BY 4.0. Card data, fixtures, replays, conformance cases and clause tables use CC0 1.0. Code and TLA+ use MIT. Never propose GPL, AGPL or share-alike terms for the project's own work.
- **Keep share-alike material out of the neutral release.** The material in `impaired/` is Ars Magica–derived and uses CC BY-SA 4.0. Its card names, text, fiction and art must not appear in `engines/card/spec/`, fixtures, conformance cases, baselines, replays, tutorials or ML examples. Refer to mechanics by neutral IDs.
- **Write neutral text from scratch.** Do not produce neutral rules by editing or paraphrasing a theme pack's text, Null Signal Games' rules text or any other third-party text. Study the procedure and express it in original words. Quote third-party text only for citation, with its source.
- **Check before releasing theme material.** Before an asset goes into a theme pack or print file, record its source and licence. Public-domain sources such as Carroll and Tenniel's 1885 *Alice* are fine. Later adaptations, including Disney's, are not.
- **Describe evidence accurately.** Public documents must not claim specifications, proofs or tests that do not exist. The impaired/ game has no TLA+ model yet.
- **Use neutral wording in public documents.** Do not claim the project's games are better than Netrunner or any other game, and do not use upstream bug reports as evidence for the project's own designs.

## Files and versions

- **One copy per product.** Each engine, setting and game keeps its current files in its own folder on `main`. Do not add archive, backup, `old-versions/` or release folders: git history is the archive. When a new build replaces an old one, delete the old files.
- **Name built files name-serial-time.** For example `docket-0002-20261205T0415Z.pdf` or `tows-card-0002-20261205T0415Z-rulebook.pdf`: the UTC time stands in for a version, and a part name follows where a set has several files. Editable sources keep plain names and carry their serial and time in their header line. Only John cuts a serial.
- **Work on short branches.** Open a pull request onto `main` for each change. Do not keep long-lived lane branches.
