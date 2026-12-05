# Three stock experiments · Alice 0001.20261130T0820Z

Play this edition against Alice 0001.20261130T0444Z as the frozen control. Both use Docket 0001.20261128T1215Z. TOWS 0001.20261128T1434Z remains the comparison game. The candidate changes two individual deck copies and one Door reward. Each deck still has 40 cards. All 711 printed stage-route vectors, point values and profiles match the control. [Candidate pack](../../playtest-packs/sentence-first-card-0001-20261130T0820Z-playtest-pack.zip) · [Exact stock edits and control hashes](stock-edits.json) · [Table instructions](README.md)

## Rulings and independent checks

| Stock change | Ruling on the pinned Docket | Discriminating checks |
|---|---|---|
| c08-7 · Overruled! | PR-14 and CH-02–05 govern the active heart, stage Try and Retort window. A surviving NEGATE takes effect at Step 5 after allocation, payment and commitment Drives. The Minute stands, and the attempt closes before the allocation key event, check or concession. PC-06/08/11 govern a payment-triggered retreat. If that retreat makes the heart dormant before resolution, the paid Objection loses its target condition and the attempt proceeds. | Active and dormant rows, eligible Trial, wrong stage, Soft Spot, hand surcharge, cancellation by *Stuff and Nonsense!*, fleeting item cleanup, Sixth Minute Late and a heart deactivated by the King. The retained Witness and *No Room! No Room!* still use their own effects. [Six isolated tests](../../tests/test_overruled.py) |
| D09 · The Fish-Footman’s Letter | PR-11 assigns the holding to the Sentence outcome. ST-01 step 3 places it after departures and before income. Wonderland chooses a surviving empty Place slot, or puts the permanent Kitchen off-stage when none survives. Hiring a Footman is a later PP-09 action. | Payment capped at zero, no points left after prior Notice, competing reward order, last slot, off-stage recovery, later bump of the host and a separately funded Call On. Secure, Salvage and bump of D09 yield no Kitchen. [Seven isolated tests](../../tests/test_sentence_reward.py) |
| c03-6 · A Ribbon for the Visit | PP-08 and PE-10 admit a face-up member attachment at the Riverbank. It follows its wearer through commitment and return, using no kit slot. PK-01/03 apply Favour 1 to the Retort payment when the wearer leads the last-stage Try with another visiting Alice. Their presence suffices. | Host selection and payment, two kit slots, return on every visit ending, wrong leader, solo and silent second visitor, Soft Spot, duplicate Favours, sleeve-only modifiers, zero-price voice and prepaid sleeve. The Court trimming still uses its Door host. [Six isolated tests](../../tests/test_ribbon.py) |

The printed phrase “Skip allocation Speaking Up” also has an implementation consequence. CH-11 grants an invocation event only to a Plan carrying the keyword. The referee reads the leading printed keyword so a reference to the event in Overruled’s instructions cannot trigger it. The heart recheck follows the existing target rule. The off-stage destination follows the specific settlement reward instruction. Neither ruling requires a Docket erratum. One independent coverage gap remains under **PK-07 Rerun**. A future fixture should observe a resolved Plan remaining face up with known identity, prohibition on reclaiming it, and discard on its second resolution or the location’s departure. No Alice card in either edition supplies Rerun.

## Replay and print evidence

Two directed games started at setup, committed both seats’ legal commands through SQLite, reached a scored ending and exported complete analysis. The verifier checked the recorded decisions, effects and final state and rejected both archives under the control edition. Seeds were selected for early availability of the pieces. [Replay fixtures](../../webgame/study/combined-replay-fixtures.json) · [Checked receipt with revision numbers and hashes](../../webgame/study/combined-replay-receipt.json)

| Seed | Decisions / events | What a reviewer can follow in the archive |
|---|---|---|
| [708](../../webgame/study/stock-experiment-replays/combined-708.zip) | 104 / 191 | Overruled survives at revision 41. Polite Alice pays 2 for *Begin* at 44. D09 places the Kitchen on D21 at 74. |
| [967](../../webgame/study/stock-experiment-replays/combined-967.zip) | 127 / 240 | At revision 40 the Ribbon reduces *Stuff and Nonsense!* to 1 and Alice cancels Overruled. Two later Retorts also receive the discount. D09 places the Kitchen on D06 at 68. |

An additional twelve control games reproduced the pre-change receipts for all 653 decisions. Twelve candidate games replayed deterministically and produced four Kitchens on four natural D09 Sentences. A final two-seat Chromium run completed a 77-decision game (78 revisions, 159 events), reached the D09 placement choice, and replayed both seats’ analysis exports. The candidate label also passed the 320-pixel viewport check at 200% text size. These runs check execution. Win rates, relative card strength, and whether players understand the three effects remain human playtest questions.

The candidate pack SHA-256 is `55eadbb01ab49c8ef98e436d12d4f1024f1d2b1b190b9bbc2b02b304e2efdb22`. Its digital stock SHA-256 is `7ed2599ce8ef2b908a10837a74c9455c64174ff7c5111dbc0478f12276ea9b6e`. The builder reads back the printed cards and Door data and compares them to the candidate catalogue. The independent PDF verifier compares all 94 pages, constrains changed ink to the intended regions and checks each of the 27 cut sheets against its book equivalent. It also checks artwork, bookmarks, links, form save/reopen and tagged text. Tagged cut sheets are in the book. Standalone sheets retain the control’s untagged format. Physical print and assistive-reader sessions remain outstanding.

Run these from the repository root, with the PDF requirements installed in the Python 3.12 virtual environment described in the repository README. Use the optional archive directory to retain inspectable analysis ZIPs.

```sh
.venv/bin/python alice/experiments/build.py
.venv/bin/python alice/experiments/verify.py
python3 -m unittest tests.test_overruled
python3 -m unittest tests.test_sentence_reward
python3 -m unittest tests.test_ribbon
python3 -m unittest discover -s tests
SENTENCE_FIRST_EDITION=0001.20261130T0820Z python3 -m unittest discover -s tests
SENTENCE_FIRST_EDITION=0001.20261130T0820Z python3 -m webgame.study.combined_replay --legacy --archives /tmp/sf-stock-replays
```
