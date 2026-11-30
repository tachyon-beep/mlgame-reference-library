# D23 · The Lobster Quadrille · First paired pilot

This study compares the printed 0444Z control with Alice 0001.20261130T1258Z. The latter adds Lessons 1 to Small 2 on D23, row I, stage 1, route B. All other rows, cards, prices and awards are identical. Both stocks use Docket 0001.20261128T1215Z and referee 1007Z. Run this checkout separately from the published web tables.

Four seeds are derived directly from the study name and block number, before looking at the deal. Within each seed there are four games. One assignment gives Alice to Sol and Wonderland to Terra; the other reverses both seats. Each assignment plays both stocks. The schedule randomizes the order within these four games. The controller uses the identical deal seed; a match digest compares board order, Hall, set-aside and full deck orders immediately after the opening. Players choose the opening and all subsequent actions.

Each game has two fresh ephemeral model contexts in an empty work directory. Sol is gpt-6.2-sol and Terra is gpt-6.1-terra, both at low reasoning effort. Model fallback is disabled. The controller checks the actual model at thread start, disables shell, web search, apps and memory, and rejects any tool activity or model rerouting. Each seat receives the published table rules, static card library for its stock, its projected position, its visible events, and its legal actions. The controller excludes run IDs, model assignments, seed, alternate stock and study hypothesis from the seat messages. Each decision receives one re-prompt on malformed output. Record a transport or model failure, or a game that exhausts 500 decisions, as incomplete. All sixteen assigned games remain in the report.

The study branch also carries [the rung-one kit](../../releases/Sentence-First-Playtest-Pack-0001.20261130T1258Z.zip) for an observer to inspect. The book’s D23 guide on p. 57, the D23 face on p. 91 and its separate cut sheet carry the same revised requirement. Rebuild the kit with the pinned PDF dependencies and `python -m webgame.study.d23_paper`. A locally launched rung-one server uses port 8768 and an edition-specific database.

From the branch checkout:

```sh
python3 -m webgame.study.d23_pilot
SENTENCE_FIRST_EDITION=0001.20261130T1258Z python3 -m webgame.study.d23_pilot --game 1 --output var/d23-pilot/game-01
python3 -m webgame.study.d23_report var/d23-pilot webgame/study/d23-results
```

After auditing and measuring the first four games, run the remaining registered deals with `python3 -m webgame.study.d23_blocks 2 4`. The runner keeps four games active per deal, audits all four before opening the next deal, and preserves every attempted game directory.

The schedule lists the required edition per game. Start each numbered game once with a new output directory. Use the registered edition in a separate process for each run. The local Codex installation must authenticate both models. The per-run database and receipts are in the private working directory. The report archives completed analyses and compressed model decision transcripts. For each completed game, it checks the replay against its stock, rejects it under the other stock, and matches every accepted model decision to the SQL command. It also reconstructs every seat packet, checking the exact visible events, projected state, offered actions and public references against the saved model input. Interrupted games retain their status and reason.

An exposure is an actual offer to visit D23 at row I. Reconsidering a Door counts once in that Chapter. The main outcome counts exposed offers followed by a D23 visit with a successful stage where both Alices were indispensable in the recorded allocation. Keep bypasses in that denominator. Inspect the individual choices and reports when the edited Door is rare. Decisions, tokens and elapsed model seconds measure the cost of running later blocks. The ordinary pilot is separate from the targeted D01 breakpoint already described in the alignment programme.

### Prepared visit comparison

At D23 row I, Alice, Ten Inches High leading route B could pay Small alone in the control. With the added clause, Curious Alice can spend 1 Composure for Lessons. A funded *Begin at the Beginning* from hand (3 Comfits) or its prepaid sleeve (zero at voicing) removes that need. At 2 Comfits the hand copy is unavailable. If Curious Alice is Shushed or has already spent all her Composure, the two-Alice party has no payment that meets both requirements on this route without the Retort. After a solo shortfall, keeping the stage open gives a real next-Minute legal payment with both visitors. Every payment in these composed positions was checked through the referee. They demonstrate the changed choice on this stage; the natural games measure how often players face it. [Control cases](d23-results/prepared-control.json) · [Candidate cases](d23-results/prepared-candidate.json)

Across [all 41 matched fresh parties](d23-results/paired-party-census.csv), adding the clause moves five parties from a three-spend bare finish to a four-spend finish. Ten Inches High with Nine Feet High loses its four-spend bare finish and retains a four-spend finish with a funded *Begin*. Ten Inches High with Alice Out of Patience already lacked a bare finish and loses its three-spend *Begin* finish. Those two parties distinguish the cost of losing a clean line from the cost of gaining an assistant. Empty census cells mean the party cannot finish clean in the stated conditions.

### Prepared model decision

After 12 of the 16 natural games yielded four offers and no visits, register a separate four-decision probe before observing its choices. Each model sees one payment in each stock using fresh, independent, blinded contexts and the same prompt as the natural games. Ten Inches High has declared “Slide into line”; Curious Alice is with her, both are fresh, neither seat used a card, and there is no external source. The referee presents its normal legal payments. Record exactly who pays, any boost, any unmet clause and the published seat packet. Compare whether each reader spends one Composure in the control and two in the candidate to meet the stage. This composed, route-fixed observation can establish recognition of the printed requirement at payment. It cannot measure attraction of D23, route selection or match balance.

Sol and Terra each chose the minimum successful payment on each stock. In the control Ten Inches High paid Small alone. On the candidate each model added Curious Alice’s Lessons without boosting either Alice. All four referee checks met every requirement. The [four decision receipts](d23-results/prepared-models) contain their supplied projections, legal alternatives, chosen payments and effects. They can be independently checked by passing each receipt to `python3 -m webgame.study.d23_model_position` with its edition selected.
