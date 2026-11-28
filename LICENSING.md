# Licensing

The licensor is the **Machine Learning - Game Reference Library** project (short title *MLGame Reference Library*; repository `mlgame-reference-library`). Its settings, games and engines are credited to the Library as the project. *The One Who Stayed* (TOWS) is one setting within the Library: credits name the Library as the project and TOWS as one of its settings.

The project has no commercial activity: no sales, sponsorships or print-shop arrangements. Anyone may use its work for any purpose, including commercial research and products. Faithful mirrors are welcome. The terms below are meant to keep two things true: a lab can adopt the neutral release without legal review, and an edited copy cannot pass itself off as the original.

This file is two things: the policy for what may live where in this repository, and the intended terms for the project's releases. Each published release lists the files it covers, their terms and any independently licensed dependencies.

None of this is legal advice. Have it checked once by someone qualified before the first release aimed at research labs.

## The repository is private

Some folders hold copyrighted third-party reference material, recorded in their manifests under `restricted:`. Today that is `engines/skirmish/`, which carries the Necromunda source rulebook (`rules/necromunda_Official-Rules.pdf`); its own checks read and hash that PDF, so it stays in the tree and in history. While any such material is here, the whole repository stays private. Nothing from this repository goes public as a whole. Public material leaves only as a separate release that has been built and checked for that purpose, and nothing from a folder with a `restricted:` note ships unless that file has been cleared on its own.

## Licence by folder

Every folder directly under `engines/`, `settings/`, `games/` and `impaired/` records its terms in its `library.yaml`. That manifest is the record for its folder. Where a folder holds its own `LICENSE` or `LICENSING.md`, the manifest points to it. The schema is in [tools/library_schema.md](tools/library_schema.md).

- `licence:` the folder's terms.
- `ml_clean:` the setting-encumbrance wall only. `true` means the folder is outside the wall described below and holds nothing whose terms would spread to work it touches. Every folder under `impaired/` says `false`.
- `restricted:` (optional) copyrighted reference source material the folder holds, which keeps the repository private and must never ship in a release. It is independent of `ml_clean`: `engines/skirmish/` is `ml_clean: true` with a `restricted:` note.

## Terms by component

The project's own original work uses these terms unless a manifest says otherwise:

| Component | Licence | Why |
|---|---|---|
| Neutral rules, specification prose, coverage analysis, mechanics and design wiki, design and ML analysis, architecture prose, annotated games | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Copies must link back and must say when they have been changed |
| Reference card data, neutral fixtures, replays, conformance cases, clause tables | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Data gets embedded everywhere; published hashes protect its integrity |
| Rules code, referees, TLA+ and other formal specifications, check scripts, ML code, renderers | [MIT](https://opensource.org/license/mit) | Standard permissive code licence; the copyright notice acts as light attribution |
| Settings, the games built on them, and printable outputs | Each setting's own terms, stated in its manifest | Set by its sources; see below |

The project does not put its own original work under GPL, AGPL or share-alike terms. Those terms deter the research labs the neutral release is for.

## Settings

A setting maps neutral engine references to presentation and declares a licence for each asset. Settings are never part of a neutral research release: a neutral release contains engines, neutral data and code only, and a researcher must be able to install, play, evaluate and redistribute it without any setting. Settings and games ship as separate releases with their own terms, never bundled with the neutral data.

**The Library's CC BY settings may be modified and redistributed.** Anyone may adapt them and share the result, including commercially, provided they attribute the changes: say that the work was changed and what changed, credit the Machine Learning - Game Reference Library as the source, and credit John Morrissey where appropriate (for example as author of the setting or edition the work is adapted from). The details are under "Attribution and modified copies" below.

- **Bellweather Basin** (*The One Who Stayed*; `settings/bellweather-basin/`, game `games/tows-card/`) is one setting of the Library and its reference game for ML training and evaluation. Its setting, plot and characters are original to the project. Academic and commercial labs are welcome to copy and adapt its material for training, fine-tuning and benchmarking under the component licences. The project's copyrightable Bellweather setting text, art, rules prose, themed card text and print layouts use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) from illustrated edition r3 onward. Credit **the Machine Learning - Game Reference Library, setting *The One Who Stayed***, link to the Library's home page or the release the copy came from, and identify changes when sharing adaptations. Editions printed before the move into the Library credit "The One Who Stayed project" and link to `github.com/tachyon-beep/ml_card_game`; those printed credits stand for those editions and are not rewritten. Earlier CC0 1.0 dedications continue to apply to the material they covered, including the four concept paintings and the quoted cover invitation. Annotated games use CC BY 4.0. Neutral card data and fixtures use CC0, build code uses MIT, and bundled fonts retain their own notices. The release notes disclose AI assistance. Before release, check for specific expression from earlier genre works such as *Public Access*, *Candle Cove* or *Local 58*.
- **Громада-1: The Inquiry** (Hromada-1; `settings/hromada-1/`) is a setting original to the project, with its own setting, plot and characters. It uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the project's copyrightable setting text, art, rules prose, themed card text and print layouts, on the same terms as Bellweather Basin. Neutral card data and fixtures use CC0, and build code uses MIT.
- **Sentence First** (Alice; `settings/sentence-first/`, paused) draws on Carroll's 1865 text and Tenniel's illustrations as printed in the documented 1885 edition, which are in the public domain. Avoid later adaptations, including Disney's, and *Through the Looking-Glass* unless a pack chooses it deliberately. The project's own additions use the terms in the table above.
- Other candidate settings, such as Eclipse Phase and Mausritter, follow their publishers' terms. Check each asset before assigning a licence. [Posthuman Studios](https://eclipsephase.com/cclicense/) · [Mausritter third-party licence](https://mausritter.com/third-party-licence/)

## Attribution and modified copies

CC BY 4.0 requires anyone who shares the work to credit it, link to the source and indicate whether they changed it. A modified copy that keeps the original attribution and does not say it was changed breaks the licence. The project may also ask that its name be removed from a modified version (CC BY 4.0 §3(a)(3)). A breach ends the licence automatically unless it is fixed within 30 days of the sharer learning of it (§6).

Suggested attribution for an unmodified copy:

> *<Edition name and ID>*, from the Machine Learning - Game Reference Library, <home page URL>. Licensed under CC BY 4.0. The latest edition is at <home page URL>.

For a modified copy, add: "Modified from the original by <name>: <what changed>. This is not an official edition." Where the adapted work is John Morrissey's, credit him as its author as well.

Link to the specific edition as well as the home page. Published research names its edition, and earlier editions remain available so experiments can be reproduced.

## Verifying an edition

Every release publishes an edition ID and a SHA-256 hash for each file, and its conformance cases show whether a referee implements that edition. Any copy can be checked against them. A changed file has a different hash, whatever its label says.

## Mirroring request

This is a request, not a licence condition. If you host the project's files, please host unmodified copies, keep the published hashes and link to the home page.

## The wall: impaired/

`impaired/` holds material whose licence would encumber anything it touched. Today that is **Night Over Wernford** (`impaired/night-over-wernford/`). It derives from Ars Magica and is under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the [Ars Magica Open License](https://atlas-games.com/arsmagica/openars) requires. Its code has no stated licence yet, so all rights are reserved until the owner picks one.

Share-alike terms spread to derived work. So the rule is:

- Night Over Wernford's names, text, card data and art live **only** in `impaired/`.
- Nothing outside `impaired/` may contain its names, text or art. That covers engines, settings, games, specifications, fixtures, conformance cases, baselines, replays, tutorials and docs.
- Nothing outside `impaired/` may import, include, link to or read files from inside it, and no symlink outside it may point into it. Text outside may name the folder in plain words (for example "see impaired/README.md"), but not link into it.
- Mechanics can be studied freely across the wall. Wording cannot. Neutral rules are written in original words, never by editing text from inside the wall.
- Every manifest under `impaired/` says `ml_clean: false`.
- Releases from `impaired/` ship on their own, with their own credits, and never in the same bundle as neutral data.

**Provenance of The One Who Stayed.** TOWS was developed against the 24 November 2026 *Night Over Wernford* manuscript as its mechanical baseline. TOWS text, names and art were written separately and are CC BY 4.0. The baseline's names and comparison material are kept inside `impaired/`; the TOWS documents refer to it only as the dated baseline of its walled sibling game.

**The wall applies to the current tree.** History is not scrubbed. Older commits of some files outside `impaired/` (for example the pre-split engine terms table, the TOWS development plan and the Hromada-1 engine mapping, all imported from ml_card_game) still contain the walled game's names. That history is the record of how the files were split; this is one more reason the repository stays private. Anything published is built from the current tree, never from old commits.

The only files outside `impaired/` that may name the wall are listed explicitly in `tools/wall_allow.txt`: this file, the root `README.md`, and the wall tooling in `tools/` (`README.md` and the `wall_*` files). A few binaries outside `impaired/` are known to contain incidental mentions and are accepted, each with its reason, in `tools/wall_binary_exceptions.txt`.

`tools/wall_check.py` enforces this mechanically. It fails if any file outside `impaired/` contains a term from `tools/wall_terms.txt`, if any file outside links or symlinks into `impaired/`, and if any manifest is missing or invalid. CI runs it on every push and pull request. Its known limits (camelCase or URL-encoded terms, terms split across lines, and binaries, which it scans only with `--scan-binaries`) are listed in [tools/README.md](tools/README.md).

## Contributions

Contributors must hold the rights to what they submit and agree to its release under the terms for its folder, including the CC0 waiver for data. Write rules and analysis in original words. Do not adapt a third party's text, and do not produce neutral rules by editing a setting's text. Mechanics can be studied freely, but a setting's wording carries that setting's licence.

## Affiliation

This independent research project has no affiliation with Wizards of the Coast, Fantasy Flight Games, Null Signal Games, Games Workshop or Atlas Games. Citations identify the rules under study. Third-party text quoted for citation, including card text, remains under its owners' terms.
