# Channel 47 · ordinary two-seat agent deal

Terra played Crew and Sol played World. The moderator used fresh model contexts, supplied the ordinary rules, card text and public queue, and kept separate private hands and hidden identity records. The players issued conditional orders, alternating Day actions in initiative order and pausing for new decisions. Each subsequent decision packet carried the same running public payments and revealed moves. Future draws, the other seat’s unplayed cards, the previous annotated match and the Aurora feedback stayed outside the packets. This tests the rules with agent players and a moderator, rather than physical handling.

**Reproduce the draw.** Python 3 Random seed 2599449964. Shuffle the minor IDs in ascending order, take five, shuffle all other IDs in ascending order and take thirteen for the public queue. Then shuffle each forty-card deck in Crew–World order, starting with copies adjacent in ID order. Deal or draw from the front. Opening creation order was P02 I, P06 II, P24 III, P13 I, P04 II. The visible queue was P12 P08 P09 P30 P19 P23 P16 P28 P10 P15 P17 P26 P07. World placed three numbered specialists before seeing its hand.

## Decisions and rules checks

**Night 1, The Summer Special.** Crew targeted the two-point P24 before its Hold could pay. World revealed S07 to add Wiring on Approach. Crew spent 2 on C09 to cancel it. World paid its last 3 to invoke W10 from hand on Undertaking and suppress Signal. Crew let that attempt fail, regrouped Mara, retried, regrouped Sam and finished on beat six. The moderator stopped the retry before payment because Crew’s revised orders claimed success at Signal 2 and Voice 2 against printed requirements of 3. Crew reinstated its signal-reserve spend and Sam’s push, both present in its original plan. The corrected line earns 2 and H20. World had already spent the funds needed for a third intervention.

**Night 2, Water in the Edit Suite.** Crew chose P06 before its Hold. The Archivist added Privacy on Approach, paying 1 Supply and taking 1 Strain. Nadia’s Hands contribution gave it a second Strain even though the attempt failed. On the retry, Heather and the improved Van Driver covered the route. On Undertaking, Crew predicted Nadia committing Hands would break the Archivist and retreat the dial. Its Drive had already fired this cycle. At Securing the World played W08 from hand for 3, and Crew let another attempt fail. The F1 helper raised Memory on the last beat; Devon pushed to 3. Crew earned 2 and H17, and P04 paid the first World Hold. When soliciting conditional orders, the moderator mentioned an extra Voice clause as a hypothetical before W08 was played. No private card ID was shared, but this was a cue about a possible effect. Later prompts ask for generic contingencies.

**Night 3, Invoices at Midnight.** World bypassed P08 twice, paying to introduce P30 and P19. Crew immediately targeted the three points at P30. W11 Prevent cost World 3 and Crew one beat, releasing Sam’s effort. Devon started tired with one effort. After the moderator restated that public value, Crew scheduled two Regroups around three successful Challenges. The Collector raised Wiring on the last beat and Heather pushed. P04 concluded for zero after its paid Hold. P02 and P13 each paid a Hold. Score 7–3. This illustrates the queue readers’ point about timing: bringing in the high-value panel also gave the other seat first access to its easier position I.

**Night 4, The Last Clean Copy.** The four-holding limit interrupted Crew’s first Day order. Terra replaced the starting H14 with H16 before hiring its Indexer. At the library S06 added Voice, then the World’s prepaid W17 added Memory on the retry. The public ledger showed **zero** paid to invoke W17 on Night 4 because its 2 Supplies had been paid on Day 2. Terra declined both concessions and withdrew on beat four. The crew’s own unused preparation kept its prepayment into recovery. P02 and P13 concluded for 1 and 0 after their earlier Holds, and P12 paid its first Hold.

**Night 5, The Endless Playout.** World spent two Day actions recruiting hidden specialists at P23 after Crew placed its recovered preparation there. Crew went to P19. Its first draft allocation tried to use a Reply and C01 for two external contributions. Terra caught this before committing, kept the Reply, and used Devon for Memory and C01 for Wiring. Two Riggers raised Voice on successive stages. C25 and C11 answered in their respective windows for 1 Supply each. Crew Secured for 2, P12 concluded for 1 and P09 paid 1 Hold. The two seats entered cycle six at 9–7.

**Night 6, The Missing Master.** At 9–7, Crew tried to Secure P23 for 2 while denying its first Hold. The improved Indexer provided Memory 2. The F8 helper raised Memory to 3. The crew allocated the Indexer, failed, and later tried to allocate the same Indexer on the retry. The moderator kept the first use and reopened only the current allocation. Terra paid 1 for C13 to clear Approach. On Undertaking, #10 revealed S14 and replaced Privacy 1 with Signal 2. Travis and the crew could not cover the new check; C01 was committed on the failed attempt. Regroup took the fifth beat. On the sixth the crew stayed on Undertaking, failed without conceding and overran. Even clearing Undertaking on that final beat would have left Securing unfinished.

| Aftermath | Crew award | World award | Cumulative Crew–World | Supplies Crew/World |
|---|---:|---|---|---|
| 1 | 2 | 0 | 2–0 | 2/0 |
| 2 | 2 | 1 Hold | 4–1 | 6/0 |
| 3 | 3 | 2 Holds | 7–3 | 7/1 |
| 4 | 0 | 1 conclusion, 1 Hold | 7–5 | 7/4 |
| 5 | 2 | 1 conclusion, 1 Hold | 9–7 | 8/1 |
| 6 | 0 | 1 conclusion, 2 Holds, 1 overrun | **9–11** | **9/4** |

Both seats returned 9–11 and Supplies 9/4 in their separate final reckonings. Sol identified the interaction between the overrun point and the unfinished program’s Hold as its most consequential lookup. Three of the last four World points were program income. P09’s printed 2 paid 1 after its previous Hold. P23 and P16 paid one Hold each. The overrun scored separately. Both scores were checked at Aftermath step 7. Play stopped there.

## What to test next

On each attempt, keep the required clauses, remaining effort and spent external sources visible until both seats agree on the result. The useful question before a retry is “Which pieces are still available?” Track a power’s Drive separately from Strain and its intervention use. On this deal those three records changed at different times. The shared payment ledger handled hand surcharges, prepayments and a combined Cheap/Costly deployment without changing a score after the fact.

Some windows were played using conditional orders. On Night 3 the moderator relayed World’s standing passes through Undertaking in advance. On Dawn 5 Crew initially chose its recovery placement in the same packet as the next draw; a separate decision from the pre-draw hand confirmed the same placement and supplied the binding order. These are limits of the moderation procedure. No unrevealed opposing hand card was supplied to either player. This single match establishes a legal scored path with the recorded interventions; it cannot estimate balance or how long two people will take at a physical table.

[Shared public ledger](ordinary-agent-ledger.md). Annotated play and analysis, CC BY 4.0, The One Who Stayed project. Produced with AI assistance.

## Replay with the crew kit mat

Fresh Terra and Sol sessions received separate seat packets and an image of the actual A4 mat, with C01 and the Indexer in Ready. To test the original mistake directly, the first beat was fixed through allocation and failure. The moderator left the physical moves to the players and named no item to move. Both independently moved the Indexer to Used this Night and left C01 in Ready. On beat two Terra immediately retried with Travis and paid 1 for C13, satisfying Memory with the Reply. The Indexer stayed parked. The moderator updated the displayed mat from those declarations.

On beat three Terra regrouped Travis. On beat four Sol revealed S14 and paid 2 to replace Privacy with Signal. Travis committed no tool on the failed attempt, so C01 remained Ready. On beat five Crew withdrew and gave Nadia new Fatigue. P09 concluded for 1, and P23 and P16 each paid 1 Hold. World won 10–9 with Supplies 9/4, independently confirmed by Sol. This was a digital replay with one fixed opening allocation. It tests recognition on the retry; physical use by a human pair remains unobserved.
