# Two independent readings and four ordinary synthetic games

The paper proof was **0001-20261130T1249Z**, Alice stock **0001.20261130T1200Z** and Docket **0001.20261128T1215Z**. John requested synthetic examples because no independent paper/access cohort or completed observer sheets were available. Two agents received only player-facing materials for the first reading. Each worked independently, including the opposing responses needed to test a ruling. Their cases below were composed. Neither reader received the observer notes. Human unaided completions, facilitator interventions at physical tables, touch use and screen-reader sessions remain unmeasured.

## What happened on paper

| Task | Alice reader | Wonderland reader |
|---|---|---|
| Opener and transfer | Chose Fan and Gloves, O3. On B/A/B, Alice, Ten Inches High supplied Small 2 after the opening raise. On the middle stage she put her foot down for Curiosity while Polite Alice supplied Manners. Read both unvisited endings and cleared prologue marks. Morning 1 began with six cards and eight Comfits per side. The Fan gave Alice a fifth Turn. | On O1, Alice at Her Lessons and Alice, Ten Inches High chose B/A/A. A raised Lessons requirement on the middle stage took a foot-down contribution and a helper giving Curiosity. The Bottle carried into main setup. The reader checked pp. 4 and 63 because bold A in the opener grid looked like the compulsory route convention on ordinary Doors. |
| Door choice before commitment | At D09 II the reader correctly identified a permanent Kitchen on Sentence, independently of points, and that it brings no immediate Footman. Compared D12, looked up the Frog-Footman, chose D09, carried Dinah to answer the Frog, used B/B/B and finished cleanly. D04 paid its Notice, producing 1–1 after Prize-Giving. A clean printed-heart finish booked a Trial. | Engineered a later decision at D17 with the King at Temper 2. With Minute 6, the heart active at III and Overruled! voiced, Alice passed the Retort. Two different sources could supply the same Manners 2. |
| Payment-triggered retreat | In a separate D09 III case an invented rule left B open. Paying to commit Dinah triggered the King before Overruled! resolved. The Door fell to II, its heart became dormant and the paid Nerve 2 met the new requirement with the original route and sources. | Polite Alice supplying Manners left the heart active and Overruled! ended the Try before the check. Alice was Late. Paying for the Box of Comfits instead triggered the King, moved D17 to II and switched off the heart. Manners 2 and Nerve 2 then cleared A. After Prize-Giving, the branches scored Alice/Wonderland **0–5** and **2–3** respectively. |
| Income and rewards | In a separate crowded settlement, two older Sentences used the four-point cap. D09's last token went unpaid. Wonderland placed its Kitchen on surviving D04, whose unpaid Notice remained marked. | D01's Notice had already paid once, leaving one token for its Sentence. The reader paid that Sentence before the surviving Notices even though one surviving Door was older. Consulted the settlement order on pp. 12–13. |
| Ribbon decision | The ordinary starting hand had no Ribbon. In a separately composed hand the reader kept the Ribbon and used a Turn to hire Dinah for the visible Frog. The expected final-stage Nerve 2 already looked covered. | Read the Overruled! response and payment windows from the card, pp. 10–15 and the attempt strip. Both payment branches above use the same uncancelled Objection. |

**A disclosure to add to the observer record:** leaf vi teaches D09's reward. For every answer, record whether the player already read that example, noticed the card header independently, or needed a pointer. The first reader correctly named the Kitchen, but this session cannot attribute that knowledge to the header alone. For Overruled!, record who first noticed the Retort window and whether either player checked the heart again after payment. If the card never appeared, or no eligible window arose, record that too.

**Accessibility leads.** The Wonderland reader found the route requirements legible in a nominal 96-dpi render, with a lookup needed to interpret the opener’s bold A. Raw PyMuPDF extraction on p. 51 put the Tight instruction after the footer. On p. 62 the final-stage column headers extracted after the footer. The PDF has semantic table tags. An assistive-reader session should check the announced row/column associations directly. Neither extraction order nor a desktop viewport measures that experience.

## Ordinary digital games

Each reader next wrote a deterministic seat policy after gaining access to the public catalogue and legal action formats. Each policy received only its seat projection and offered actions. The controller derived four consecutive deal seeds from a fixed label before inspecting draws, used the standard SQL create/join/submit paths, retained every game and verified its complete export. These are automated executions of independently authored policies. No model deliberated on each move in these four games. The separate Sol/Terra campaign uses live model seats.

| Deal | Final score, Alice–Wonderland | Ribbon, D09 and Overruled! observations |
|---|---|---|
| [1](ordinary-1.zip) | 3–10 | Neither experimental card observed in hand. D09 never offered for a visit. |
| [2](ordinary-2.zip) | 3–10 | Alice chose D09 at row I and finished clean. Wonderland had Overruled! by Chapter 4 and never received a legal choice to voice it. |
| [3](ordinary-3.zip) | 11–12 | Neither card observed in hand. No D09 visit offer. |
| [4](ordinary-4.zip) | 9–11 | The Ribbon was in Alice’s hand in Chapter 1. She drew, took Comfits and passed before spending a Turn and 1 Comfit on Curious Alice in Chapter 3. The Ribbon saved 1 Comfit on *A Little Courage* at revision 135. No D09 visit offer. |

Four Wonderland wins and one Ribbon saving describe these policies and deals. Alice's planner values points, includes printed rewards and estimates resources against an opponent who passes. Wonderland's policy compares public pressures and simplifies future spending. Those assumptions can drive results. Code cannot tell us whether a person noticed a cue or understood the reason for a payment.

[Per-decision observations](observations.json) · [Alice policy](../synthetic_alice.py) · [Wonderland policy](../synthetic_wonderland.py) · [Runner](../ordinary_stock_games.py) · [Browser screenshots](../screenshots/index.html)

To reproduce the four deals in a fresh directory, run `SENTENCE_FIRST_EDITION=0001.20261130T1200Z python3 -m webgame.study.ordinary_stock_games /tmp/sf-ordinary`. Every archive includes its seed, both seats’ actions, events, final state hash and stock pin.
