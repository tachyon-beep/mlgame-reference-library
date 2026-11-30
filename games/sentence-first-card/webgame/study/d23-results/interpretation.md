# Decision on The Lobster Quadrille

**Hold D23 row I at the experimental rung.** Both model readers understood the extra Lessons payment when they reached “Slide into line” in a prepared position. Across 16 ordinary games neither reader chose this Door at row I. The playtest therefore leaves open whether the edit makes cooperation more interesting in a full game.

### The seven opportunities

| Stock | Alice player | Game, Chapter, revision offered | Chosen Door | Result at that Door |
|---|---|---|---|---|
| Candidate | Terra | 03, 8, 278 | D10 I | Clean |
| Candidate | Terra | 05, 2, 61 | D04 III | Muddled |
| Candidate | Sol | 06, 1, 31 | D24 III | Clean |
| Control | Sol | 08, 1, 35 | D26 II | Clean |
| Candidate | Sol | 13, 1, 31 | D20 III | Clean |
| Control | Sol | 14, 1, 33 | D01 II | Clean |
| Candidate | Terra | 15, 1, 31 | D20 III | Clean |

Each offered Door had alternatives. In six cases the selected visit finished clean. In one case it finished muddled. We recorded decisions without asking the models to explain their motives. Only two deal–Chapter–seat comparisons offered D23 in both stocks. Sol played Alice in both matched Chapters and chose another Door under each stock. The observed indispensable-pair numerator was zero on five candidate offers and two control offers. The per-visit rate has no denominator.

Alice won seven of eight games under each stock. The winner stayed the same within every stock pair. Sol won all eight games as Alice, Terra won six of eight as Alice. Four independent deals and seven bypasses leave both overall game balance and target-specific avoidance uncertain. The avoidance and model-side collapse thresholds did not fire. Neither observation supports advancing to the next rung.

### What the prepared decisions add

Ten Inches High led “Slide into line” with Curious Alice alongside her. The control asks for Small 2 and the candidate adds Lessons 1. Sol and Terra both used one Composure in the control and two in the candidate. In the candidate each gave Ten Inches High the Small payment and Curious Alice the Lessons payment. No boost or card was used. The four separate model receipts replay through the referee. A funded *Begin at the Beginning* provides a second line, while a Shushed or spent Curious Alice cannot pay in the same composed position. The full-party census also identifies two different kinds of loss. Ten Inches High with Nine Feet High loses a bare clean line but retains a funded line; Ten Inches High with Alice Out of Patience loses a previously funded-only line. [Prepared receipts](prepared-models) · [Per-party census](paired-party-census.csv) · [Prepared timing witnesses](../d23-pilot.md)

The next discriminating test would give both seats the same reachable D23 offer and credible alternatives in a short, explicitly targeted decision exercise. The study could then observe whether either model chooses the Door or changes party before the payment. Keep any such exercise separate from a natural-deal estimate and keep the current published stock available as the control.

### Audit and resources

All 16 matches finished through the SQL-backed game referee. All four seat/stock games on each deal had the same main-deal digest. Each completed replay accepted its own stock and rejected the other stock. The audit reproduced every model packet, including its projected state, visible events and offered legal actions. Seven re-prompts occurred across 3,795 model calls, resulting in 3,788 accepted game commands. All 32 game-seat contexts were distinct. The four prepared decisions used four further fresh contexts.

The full games consumed 917,224,467 input tokens, including 883,354,368 cached, and 144,634 output tokens. Waiting time summed across concurrent model calls was 15,281.1 seconds. Those are runtime counters rather than an invoice. The per-game archive and resource tables are available in the [pilot register](README.md).
