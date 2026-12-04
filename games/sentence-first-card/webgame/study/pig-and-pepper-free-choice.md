# Would Alice choose Pig and Pepper?

The printed Door keeps route A open when it tightens at row III. The proposed card keeps B open at *Have the Last Word*, which asks for Tall 2 + Nerve 1 in place of Small 3. Both versions offer A and B at rows I and II. The opening, both decks, the first two stages and both seat policies were the same in every pair.

## 32 freely played deals

Starting at seed 25, we took the first 32 deals with *Pig and Pepper* among the first two cards in the Hall. This gave Wonderland an early opportunity to open it. Both seats played normally from the opening to the end of the game. Alice could pick any offered Door, bring any legal party and kit, or decline. Each deal counted once for the question of whether Alice ever went there.

| D10 row at Door choice | Times offered, each version | Visits, printed | Visits, changed |
| --- | ---: | ---: | ---: |
| I | 32 | 24 | 24 |
| II | 8 | 2 | 2 |
| III | 6 | 0 | 0 |
| IV | 5 | 0 | 0 |

**Alice visited on the same 26 of 32 deals (81%).** All 26 visits reached the final stage. The choices, payments and outcomes matched in every visit, with 16 clean finishes and 10 muddles per version. In 17 visits, Ten Inches High spent the final stage’s Composure alone. In one more, she and Curious Alice both spent. Every visitor who spent Composure on the last stage had already spent some earlier in that visit. On the six deals where the Door survived to row III, the two versions also gave identical Door choices when replayed directly from the first late offer. Five of those deals offered it again at IV.

## Eight fresh row-III offers

After seeing that none of the first 32 deals produced a voluntary tight visit, we set a separate stopping rule. Starting at seed 438 with any Hall order, take the first eight deals where ordinary printed play naturally offered *Pig and Pepper* at row III or IV. The eighth was seed 604. All eight first offers happened at III. For each one we copied the state after Wandering, immediately before Alice chose a Door, and played out her freely chosen visit with each ending. This asks what changes during Door choice and the visit with the same preparation. It does not estimate the chance that a shuffled game will reach this position.

| Seed | Chapter | Alice chooses with printed A | Alice chooses with changed B |
| ---: | ---: | --- | --- |
| 467 | 7 | A Mad Tea-Party | A Mad Tea-Party |
| 474 | 5 | Alice’s Evidence | Alice’s Evidence |
| 486 | 5 | The Little Door | **Pig and Pepper**, muddled |
| 553 | 6 | The Mock Turtle’s Story | The Mock Turtle’s Story |
| 558 | 6 | The Lobster Quadrille | The Lobster Quadrille |
| 560 | 7 | Painting the Roses Red | **Pig and Pepper**, clean |
| 573 | 7 | A Mad Tea-Party | A Mad Tea-Party |
| 604 | 6 | **Pig and Pepper**, muddled | **Pig and Pepper**, clean |

The change attracted Alice on two deals. Neither version attracted her on five. Seed 604 was the one direct comparison of her finishing party at a tight Door she chose both ways.

- **604, printed.** Ten Inches High waited through the first two stages with all 3 Composure. On Beat 3 she led and supplied Small 2. *Both Sides of It* supplied another Small 2 against Small 3. The earlier concession of Manners made the visit a muddle.
- **604, changed.** Alice brought Out of Patience in place of Ten Inches High and left the kit at home. Out of Patience supplied Manners against the March Hare on Beat 1, with *Her Own Two Feet* helping to cover Nerve. On Beat 3, Nine Feet High spent her last Composure for Tall 2 and Out of Patience supplied Nerve 2. Alice kept her head. In this play she reused two visitors at the end instead of holding one fresh.
- **486.** The new route attracted Alice, but the White Rabbit and *Speak Roughly to Your Little Boy* disrupted the entrance. By the last stage Nine Feet High had spent all her Composure and Out of Patience was Shushed. Curious Alice led, and neither final requirement was met.
- **560.** Alice chose the changed Door at III. A tantrum on commitment sent it back to II before the first Try. She finished clean on B, a route already open at II on the printed Door. The changed ending affected where she went. This finish gives no evidence that the tight restriction itself was needed during play.

These synthetic seats use a greedy planner. When choosing a Door, Alice looks at the current row, party and kit. She does not forecast a future tight row, Retort or Objection. Keeping that timing in mind matters when interpreting the early visits. One matched late visit shows how the finishing party can change. It cannot establish a typical party or a change in win rate.

## Reproducing the comparison

The [runner](pig_and_pepper_free_choice.py) uses the December 2 stock and applies the candidate in memory. The [replay results](pig-and-pepper-free-choice.zip) include all seeds, Door choices, final-state hashes for the complete games, checkpoint hashes for the matched offers, and the contributions and Composure before each Try at *Pig and Pepper*. During the study we corrected the synthetic Alice’s kit lookup to skip a Once Only item after it leaves play. Both versions used the corrected lookup.

From the repository root, run the following. The result file’s SHA-256 is `ee6ee8d3a6bea005b2c813fcf35ae6a20003a98a244c5bec512bc4ff4a4dd5d6`.

```sh
SENTENCE_FIRST_EDITION=0001.20261202T1153Z python3 -m webgame.study.pig_and_pepper_free_choice > /tmp/pig-and-pepper-free-choice.json
sha256sum /tmp/pig-and-pepper-free-choice.json
```
