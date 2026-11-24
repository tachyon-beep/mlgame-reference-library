# Night Over Wernford print releases

The current rules edition is **24 November 2026**. For a first game, send the [A4 kit](Night-Over-Wernford-2026-11-24-A4.zip). Open 00-Start-here for printing and 00a-Learn-to-Play for the guided deal. Players who already know the game can go straight to ordinary setup.

| Release | Files | Status |
| --- | --- | --- |
| A4 r3 | [Illustrated comprehensive rules](Night-Over-Wernford-Comprehensive-Rules-2026-11-24-A4.pdf) and [Learn to Play](Night-Over-Wernford-Learn-to-Play-2026-11-24-A4.pdf) | Both included in the A4 kit. References use printed page labels. |
| US Letter r2 | [Kit](Night-Over-Wernford-2026-11-24-Letter.zip) and [comprehensive rules](Night-Over-Wernford-Comprehensive-Rules-2026-11-24-Letter.pdf) | Letter layout with revised manual and quick reference. The standalone A4 teaching guide assumes A4 manual pagination. |

## Revision record

- **r1 · Git 6ea8077.** Original print kits, standalone manuals, builders, [rules manuscript](../variants/night-over-wernford-playtest-2026-11-24.md) and [quick-reference manuscript](../variants/wernford-quick-reference-2026-11-24.md).
- **Import · Git 134f340.** Exact copies of all three supplied documents, before editorial correction. The supplied PDFs are finished layouts. The editable layout files for their new material were not supplied.
- **A4 r2 · 24 November 2026.** Adopted the illustrated manual. Its 94 PDF pages retain all 88 numbered rules pages and add six plates. The numbered pages and navigation still support existing citations. Added the nine-page guided deal and corrected its page 7 replay summary. The original line spends three beats and ends at 3–10. The replay spends five and continues at 5–9. The failed Challenge spends Tomas’s effort and exhausts the Fey’s intervention. Regroup restores the effort needed to assist at Securing. The two lines expose a real choice about spending the Letters. These are scripted outcomes with the stated World choices. No card or scoring rule changed.
- **A4 r3 and US Letter r2 · 24 November 2026.** Editorial revision of A4 r2 (Git 9458426) and Letter r1. Dusk distinguishes the 1–3 people sent from the two tools or grogs they can carry. The Night overview and quick reference explain how to check a Reply’s printed window and conditions. Both references state that conclusions pay before Holds, oldest first within each group. The A4 teaching guide uses Regroup to illustrate Reply eligibility.
- The [style guide](source/editorial/Night_Over_Wernford_Style_Guide.md) is an editorial proposal. Its description of an unillustrated 88-page manual documents the input to the redesign. Its proposed fiction, illustrations and diagrams require individual editorial review before adoption.

## Publishing the next revision

Use the dated manuscript for rules decisions. For a change to an existing playtest edition, increment the affected paper size’s revision here and record the changed rule, example or layout and its source. Give a new rules cut its own edition date. Render proofs to a temporary directory using the [build instructions](source/README.md). Reconcile the illustrated plates and tutorial against changed rules and printed references before promoting a new PDF.

Package the approved A4 manual as 07-Rulebook.pdf and the tutorial as 00a-Learn-to-Play.pdf. Compare the archived copies byte for byte with the standalone files, and test the ZIP. Commit the changed sources, affected outputs and this record together, using the edition and revision in the commit subject. The previous release remains recoverable by commit ID.

For a human-readable PDF revision diff, install Poppler and compare the text of the earlier Git copy with the release candidate. For example, from the repository root:

```sh
guide=print-and-play/Night-Over-Wernford-Learn-to-Play-2026-11-24-A4.pdf
git show "134f340:$guide" | pdftotext -layout - /tmp/wernford-guide-import.txt
pdftotext -layout "$guide" /tmp/wernford-guide-current.txt
diff -u /tmp/wernford-guide-import.txt /tmp/wernford-guide-current.txt
```
