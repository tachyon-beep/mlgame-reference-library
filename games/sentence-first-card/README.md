# Sentence First

**Current files.** [print-and-play/](print-and-play/) holds the current build: the [manual](print-and-play/sentence-first-card-0002-20261205T0204Z-manual.pdf) and [cards and tracker](print-and-play/sentence-first-card-0002-20261205T0204Z-cards.pdf), typeset from the [manuscript](alice/manual/manual.md) as Sentence First serial 0002 (open), version 0002.20261205T0204Z, on Docket 0002.20261205T0204Z (four live Doors in the ordinary game, three for a teaching game or five for a harder one; Sentences and Notices paid in full; no bonus for an invented rule). Built files are named `sentence-first-card-<serial>-<UTC time>-<part>`. [playtest-packs/](playtest-packs/) keeps the six playtest packs under the same naming, because the web table serves the rules of each study edition (the 0444Z control and four experiments) from them. Older manuals and manuscripts named below are in git history, and their links open them there; the read-aloud build reads its parent book from git history too. Docket is in [engines/card/rules/](../../engines/card/rules/README.md).

> **In the library:** this folder was the root of the former `sentence-first` repository. Wherever these documents say "the repository root", run the command from `games/sentence-first-card/` (for example `cd games/sentence-first-card && python3 -m webgame.server`).

The **frozen control** is the [Alice 0001.20261130T0444Z playtest pack](playtest-packs/sentence-first-card-0001-20261130T0444Z-playtest-pack.zip), paired with the [issued Docket 0001.20261128T1215Z](https://github.com/tachyon-beep/mlgame-reference-library/blob/bf159b8c1784bc17570b20295870e858a287cc26/engines/card/rules/docket-0001-20261128T1215Z.pdf). Start with the [changes and table instructions](alice/CHANGES.md). The independent table walkthrough and playtest-readiness decision are outstanding.

The [0001.20261130T0820Z stock experiment](playtest-packs/sentence-first-card-0001-20261130T0820Z-playtest-pack.zip) uses the same Docket. It substitutes one Objection and one trimming, and adds a Sentence reward to D09. The [experiment record](alice/experiments/evidence.md) identifies the rulings, isolated tests and combined replays. The [two-player instructions](webgame/README.md) cover running both editions side by side.

Use the [Beat playtest pack](playtest-packs/sentence-first-card-0001-20261130T2250Z-playtest-pack.zip) or [illustrated manual](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/games/sentence-first-card/releases/Sentence-First-Manual-0001.20261130T2250Z.pdf) for Alice **0001.20261130T2250Z**. Each visit gives Alice up to six moves, called **Beats**. Players take as long as they like to choose. The new edition also uses Beat on the cards, table tracker, large-type aids and web table. It uses the same costs, rulings and Docket as the 1249Z pack.

The [0001-20261130T1249Z playtest pack](playtest-packs/sentence-first-card-0001-20261130T1249Z-playtest-pack.zip) contains the 1200Z cards, [proofed player’s manual](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/games/sentence-first-card/releases/Sentence-First-Manual-0001-20261130T1249Z.pdf), printable ledger and [observer’s notes](alice/experiments/playtest-notes.md). Both the pack and the standalone manual start with the seven-page First Game guide. Printed page numbers 1–94 follow. This edition brings the card wording and layout into line with the manual. It uses the costs and mechanics of the 0820Z experiment. [Manual sources and build instructions](alice/manual/README.md)

The [original Alice pack](baseline/alice/Sentence-First-Playtest-Pack.zip) and issued Docket are preserved in commit `9b9bf1f`. Their [digests](baseline/SHA256SUMS) identify the exact inputs. The [conformance record](alice/conformance.md) gives rule references and positions that distinguish the competing readings. The [implementation plan](Sentence-First-Remediation-and-Implementation-Plan.md) covers the remaining paper acceptance, deterministic referee, multiplayer client, study and gold decision. The [two-player web table](webgame/README.md) supports complete games, saved seats and analysis exports on this rules pair. Run `python3 -m webgame.server` from the repository root.

## Rebuild and verify Alice

From the repository root, use Python 3.12 and the two pinned PDF packages.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r alice/requirements.txt
.venv/bin/python alice/build.py
.venv/bin/python alice/verify.py
(cd baseline && sha256sum -c SHA256SUMS)
```

Git is the archive, so the builder and verifier read the issued Docket 0001.20261128T1215Z PDF and the control pack's table aids from history (`alice/packs.py`); `alice/aids/` is the working copy the web table serves. The builder uses the source PDFs in the baseline ZIP, the [text edits](alice/book-edits.json), the tagged-PDF edits in the builder and the three offline HTML aids. The owning editable layout and lore sources were unavailable. The versioned ZIP includes a manifest with both rules pins and a digest for each payload. Pass another output path to either script to rebuild or verify a second copy. The verifier checks the render and text of each cut sheet, the printed changes and margins, tagged Trial cells, art descriptions, link destinations and a form save/reopen.

## Report dispositions for this revision

| Older register item | Current result | Remaining evidence |
|---|---|---|
| 1 · Trial headings | The supplied book had correct visual columns. This revision repairs the fourth semantic heading and its three cells in each Trial. | Blind read across the table and with an assistive reader. |
| 2, 4, 6 · Objection pass, D25 ending, known sleeves | The supplied pack already has the pass, revised endings and six public-name markers. The new reference preserves these rulings. | Check transfer, both D25 final routes and known-card movement in play. |
| 3 · Payment-triggered retreat | Optional seven-step attempt strip records the locked choices and row change. | Compare errors and time with and without the aid. |
| 7, 8, 11 · Entry, access, unused rule | Revised entry and stock notes, four image descriptions, corrected Trial tags, reflowable large type and printable aids. | Physical print, human access and encounter-reading sessions. |
| 5, 9, 10 · Opener, Trial and Figure choices, D03 | Retain starting stock and costs. The [study plan](Sentence-First-Remediation-and-Implementation-Plan.md) specifies the relevant comparisons. | Record actual pair and seat choices before judging balance. |
| 12, 13 · Publication and expansion | Credits retained. Commercial production and new game content are outside this playtest revision. | Revisit at a separately agreed stage. |

Use `0001.<UTC timestamp>` per serial while testing. An accepted pair can be designated **0001 final** when it is ready for playtest. Both serials advance to **0002** only for the tested gold candidate.
