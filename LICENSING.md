# Licensing

This file sets the rules for what may live where in the library. It is a policy for this repository, not a release licence. Each published release lists its own files and terms.

None of this is legal advice. Have it checked by someone qualified before the first release aimed at research labs.

## The repository is private

`engines/skirmish/` carries the copyrighted Necromunda source rulebook (`rules/necromunda_Official-Rules.pdf`). Its own checks read and hash that PDF, so it stays in the tree and in history. While it is here, the whole repository stays private. Nothing from this repository goes public as a whole. Public material leaves only as a separate release that has been built and checked for that purpose.

## Licence by folder

Every folder directly under `engines/`, `settings/`, `games/` and `impaired/` states its licence and whether it is ML-clean in its `library.yaml` (`licence:` and `ml_clean:`). That manifest is the record for its folder. Where a folder holds its own `LICENSE` or `LICENSING.md`, the manifest points to it. The schema is in [tools/library_schema.md](tools/library_schema.md).

The project's own original work uses these terms unless a manifest says otherwise:

| Component | Licence |
|---|---|
| Neutral rules, specification prose, analysis, design wiki, annotated games | CC BY 4.0 |
| Reference card data, neutral fixtures, replays, conformance cases, clause tables | CC0 1.0 |
| Rules code, referees, formal specifications, check scripts, ML code, renderers | MIT |
| Settings and the games built on them | Each setting's own terms, stated in its manifest |

The project does not put its own original work under GPL, AGPL or share-alike terms. Those terms deter the research labs the neutral release is for.

## Settings are never part of a neutral research release

A neutral research release contains engines, neutral data and code only. A researcher must be able to install, play, evaluate and redistribute it without any setting. Settings and games ship as separate releases with their own terms, never bundled with the neutral data.

Known settings:

- **Bellweather Basin** (The One Who Stayed) is original to the project. Its setting text, art, rules prose, themed card text and print layouts are CC BY 4.0 from illustrated edition r3 onward. Earlier CC0 1.0 dedications still cover the material they covered, including the four concept paintings and the quoted cover invitation.
- **Hromada-1** (The Inquiry) is original to the project and uses CC BY 4.0 on the same terms.
- **Sentence First** (Alice) draws on Carroll's 1865 text and Tenniel's illustrations as printed in the documented 1885 edition, which are public domain. Later adaptations, including Disney's, stay out. The project's own additions use the terms above.
- Other candidate settings follow their publishers' terms. Check each asset before assigning a licence.

## The wall: impaired/

`impaired/` holds material whose licence would encumber anything it touched. Today that is **Night Over Wernford**. It derives from Ars Magica and is under CC BY-SA 4.0, as the Ars Magica Open License requires. Its code has no stated licence yet, so all rights are reserved until the owner picks one.

Share-alike terms spread to derived work. So the rule is:

- Night Over Wernford's names, text, card data and art live **only** in `impaired/`.
- Nothing outside `impaired/` may contain its names, text or art. That covers engines, settings, games, specifications, fixtures, conformance cases, baselines, replays, tutorials and docs.
- Nothing outside `impaired/` may import, include or read files from inside it.
- Mechanics can be studied freely across the wall. Wording cannot. Neutral rules are written in original words, never by editing text from inside the wall.
- Every manifest under `impaired/` says `ml_clean: false`.
- Releases from `impaired/` ship on their own, with their own credits, and never in the same bundle as neutral data.

The only files outside `impaired/` that may name the wall are this file, the READMEs that explain it, and the wall check's own tooling in `tools/`. That list is in `tools/wall_allow.txt`.

`tools/wall_check.py` enforces this mechanically. It fails if any file outside `impaired/` contains a term from `tools/wall_terms.txt`, and it fails if any manifest is missing or invalid. CI runs it on every push and pull request.

## Contributions

Contributors must hold the rights to what they submit and agree to its release under the terms for its folder, including the CC0 waiver for data. Write rules and analysis in original words. Do not adapt a third party's text.

## Affiliation

This independent research project has no affiliation with Wizards of the Coast, Fantasy Flight Games, Null Signal Games, Games Workshop or Atlas Games. Citations identify the rules under study. Third-party text quoted for citation remains under its owners' terms.
