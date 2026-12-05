# Shuffled two-seat deal

**Historical deal, before r5.** The C29 upgrade on Day 2 and the improved Indexer on Night 4 belonged to the previous rules. Days 1 and 4 also use the original 2-Supply prices for C28 and C27. This record preserves the actual plays and score. It also predates the 27 November engine update: friends here have 2 printed effort, the crew holds a signal reserve, and Regroup is still a Night action. None of those exist now.

This rules desk test uses the 24 November 2026 baseline and the Bellweather IDs. One reviewer chose actions for both seats with access to the full state. The draw and reveal log identifies the information each seat would have in a live game. Crew and Channel drew through the same ordinary setup and played to a 10–10 draw at the sixth Sign-Off. This checks specific rule interactions and scoring, with human play experience still to be observed.

## Reproduce the setup

Use Python 3's `random.Random(25112026)` once. In this order, call `shuffle` on the minor programs in ascending P order, deal five, then shuffle the other 25 programs in ascending P order, then shuffle the 40 Crew cards and then the 40 Channel cards. Build each 40-card list in ascending reference ID with copies initially adjacent. The leftmost entry is first to deal or draw.

- **Table** — P04 at I, P18 at II, P08 at III, P25 at I, P13 at II.
- **Visible listings** — P19 P09 P07 P01 P26 P30 P02 P14 P17 P06 P23 P10 P15.
- **Out of play** — P22 P21 P27 P29 P12 P24 P11 P05 P03 P16 P20 P28.
- **Crew** — C14 C28 C29 C07 C27 C19 C15 C20 C25 C12 C06 C13 C16 C03 C11 C24 C05 C22 C21 C23 C02 C04 C18 C28 C26 C15 C09 C10 C08 C17 C09 C01 C10 C05 C07 C21 C26 C17 C27 C29.
- **Channel** — W19 W02 W12 W29 W06 W05 W10 W08 W31 W25 W27 W13 W10 W17 W04 W09 W13 W16 W26 W11 W15 W01 W20 W24 W15 W03 W23 W11 W30 W20 W22 W21 W28 W18 W15 W10 W17 W07 W12 W14.

Seed X00 is face up at P18. Opening arrivals in order give P04 one F2 helper, P18 S03, P08 temporary H01, and P13 temporary H04 and one F5 helper. P25 is quiet. Crew starts with H14. Before hands are drawn, Channel puts a face-down S14 at P25, a face-up S02 at P08 and a face-up S05 at P13. P25 and P08 offer accessible opening routes. S05 adds a second source of resistance at P13. Each seat starts with 5 Supplies. Crew starts with a signal reserve of 2. Effort, points and Notes start at zero. Each seat draws its first five cards.

The Day tables interleave the columns in initiative order, one row at a time. Each seat spends four actions, then both pass. Costs in parentheses are Supplies unless labeled effort. A dash between scores gives Crew first and Channel second, and an unlisted Reply or intervention was passed. Starting effort is 2 for each friend unless stated. Each named leader and assistant pays 1 effort per attempt, even when the leader contributes nothing. Capabilities listed with an allocation are the values counted at the check. Unlisted items stay in their current zones and unused.

## Cycle 1

First Dawn gives 8 Supplies each, 2 effort per friend, C19 and W05. The opening board stays in place.

| Channel first | Crew |
|---|---|
| Deploy W05 face up at P25 (2). | Clear Out the hidden specialist at P25 with Nadia (3 and 1 effort), revealing and removing S14. |
| Prepare W12 at P25 (2). | Deploy C19 (1). |
| Prepare W19 at P25 (1). | Play C28 (2), make H16. |
| Introduce P09 over P19 (1). P09 enters at I and gains temporary H05. | Draw C15. |

At Dusk both seats have 2 Supplies. No hand trim. Crew takes Heather, Devon and Sam to P25 I with C19. Channel gets three responses.

| Cue | Attempt and outcome |
|---|---|
| 1 | Approach A, Devon leads. Channel invokes prepaid W12 because the route includes Wiring. Devon pays effort and commits no contribution. Cut Off ends the attempt. |
| 2 | Retry Approach A with Heather leading. Prepaid W19 stops the ready Devon from assisting. Crew replies C14 (1), now eligible after Cut Off. Heather contributes Wiring 2 and C14 Memory 2. Clear. |
| 3 | Undertaking A. Channel Overdrives W05 (1 Supply, to Strain 1), raising Voice 1 to 2. Devon supplies Memory 2, Sam Voice 2. Clear. |
| 4 | Securing B. Sam supplies Voice 2, Heather Wiring 2. Clear and Secure for 1. |

The three responses were used. P25 departs, W05 goes to standby and recovery is due. No Ratings pays. P08 uses its funding marker and gives Channel 2 Supplies. Score **1–0**. Effort in friend-sheet order Heather, Devon, Nadia, Sam, Travis, Mara ends at **0, 0, 1, 0, 2, 2**. Supplies end at **1 / 3**. Crew holds C29 C07 C27 C15, Channel W02 W29 W06. Discards so far are C28 C14 and W12 W19 respectively.

## Cycle 2

Dawn drifts to P04 II, P18 III, P08 IV, P13 III and P09 II. Five are live, so nothing refills. P04 gains a second F2 helper. W05 recovers to P13 at Strain 1. Reset uses and restore effort. C20 and W10 are drawn. Supplies **4 / 6**.

| Crew first | Channel |
|---|---|
| Play C29 (1), raise H16's fixed Memory from 1 to 2. | Draw W08. |
| Ask at H16 (1). | Prepare W10 at P09 (2). |
| Ask at H14 (1). | Prepare W08 at P09 (2). |
| Draw C25. | Ask for an F3 helper at P09 from H05 (1). |

At Dusk Supplies are **1 / 1**. No trim. Crew takes Heather, Mara and Devon to P09 II, with C19 and the H14 helper. The H16 helper waits. Channel threatens alternate routes by raising one of their clauses or adding a new one.

| Cue | Attempt and outcome |
|---|---|
| 1 | Approach B. Channel spends 1 Supply and one response on the F3 helper, raising Privacy 1 to 2. Crew has 1 Supply, so C07 costs too much. C19 and the affordable C25 each provide only Privacy 1 and compete for the external slot. Heather pays effort, allocates no sources and fails. |
| 2 | Retry Approach B. Heather supplies Wiring 2, C19 Privacy 1. Clear. |
| 3 | Undertaking A. Prepaid W10 records a Channel transmission and talks over any Signal contribution at the transmission step. Mara pays effort and allocates no sources. Fail. |
| 4 | Retry Undertaking A. Mara spends 1 from the signal reserve to provide Signal 3. Devon provides Memory 2. The base transmission occurs. Clear. |
| 5 | Securing A. Prepaid W08 adds Voice 1. Only Devon has effort. C25 could cover Voice, but it competes with the H14 helper for the one external slot. Either way a clause would remain uncovered. A retry would require both Regroup and another Take. Devon contributes Memory 2 and the H14 helper Hands 1. Crew concedes Voice, recording 1 Channel point, and Salvages P09. |

P09 departs, its temporary H05 and F3 helper are removed, and the H14 helper returns home. P08 airs for 0 and loses its temporary H01. S02 enters standby. The permanent H01 reward goes to P18. P18 and P13 each pay a Ratings payment. Channel gains 2 program income plus the conceded point. Score **1–3**. Effort **0, 0, 2, 2, 2, 0**. Supplies **1 / 0**, signal reserve 1. Crew holds C07 C27 C15 C20 C25, Channel W02 W29 W06. New discards are C29 and W10 W08.

## Cycle 3

Dawn drifts to P04 III, P18 IV and P13 IV. Channel refills P19 I then P07 I. P19 gains an F3 helper and P07 temporary H01. After arrivals, S02 recovers to P07. Draws C12 and W31. Supplies **4 / 3**.

| Channel first | Crew |
|---|---|
| Introduce P01 (1); it enters I and gains temporary H02. | Deploy C20 (2). |
| Prepare W31 at P07 (1). | Nadia Looks In at P07 for 1 Note (1 effort). |
| Draw W25. | Spend that Note at the start of the turn to reveal W31, then Draw C06. |
| Gain 2 Supplies. | Gain 2 Supplies. |

At Dusk Supplies are **4 / 3**. No trim. Crew takes Heather, Devon and Sam to P07 I with both hired helpers.

| Cue | Attempt and outcome |
|---|---|
| 1 | Approach A. Heather supplies Wiring 2; C07 replies with Privacy 2 (2 Supplies). Clear. |
| 2 | Undertaking A. S02 raises Memory 2 to 3 (1 Supply, one response). Devon pushes for Memory 3, taking Fatigue, and Sam assists for Voice 2. Clear. |
| 3 | Securing B. Prepaid W31 names Voice. Crew chooses to give Channel 1 Supply at resolution. Sam Voice 2 and Devon Memory 2 clear it. Secure for 2. |

One unused response expires. On P07's departure, its H01 is destroyed and S02 goes to standby. P18 and P13 air and go to the resolved pile. P18 yields 1 after deducting its paid Ratings. Its X00, S03 and permanent H01 go to standby. P13 yields 0 after deducting its paid Ratings. Its temporary H04 and F5 helper disappear, and W05 and S05 go to standby. P04 pays its Ratings mark. Two program-income points are within the cap. Score **3–5**. Effort **1, 0, 1, 0, 2, 2**. Devon has Fatigue. Supplies **2 / 3**. Crew holds C27 C15 C25 C12 C06, Channel W02 W29 W06 W25. New discards C07 and W31.

## Cycle 4

Dawn drifts P04 IV, P19 II, P01 II. Channel refills P26 I and P30 I, giving them S04 and an F6 helper, respectively. Recover W05 to P01, X00 to P19, and S02 and S03 to P30. H01 and S05 wait on standby. Devon is fatigued, so he gains no effort and stays at 0. Then his Fatigue clears. Draw C13 and W27. Supplies **5 / 6**.

| Crew first | Channel |
|---|---|
| Gain 2 Supplies. | Deploy W06 on P30's F6 helper (2). |
| Play C27 for H15 (2). | Deploy W25 on S03 at P30 (2). |
| Deploy C06 (0, discounted by C20). | Draw W13. |
| Draw C16. | Play W27 for 3 Supplies. |

At Dusk Supplies are **5 / 5**. No trim. Crew takes Travis, Heather and Nadia to P30 I with H16's helper and C20.

| Cue | Attempt and outcome |
|---|---|
| 1 | Approach B. Channel activates the F6 helper (1 Supply, one response). Insistent 2 raises Privacy 2 to the cap of 3. Travis pushes for Privacy 3, Heather supplies Wiring 2. Clear. |
| 2 | Undertaking B. S03 raises Hands 2 to 3 (0 Supplies with W25, one response). Nadia pushes for Hands 3, Travis provides Wiring 1. Clear. |
| 3 | Securing A. S02 raises Memory 1 to 2 (1 Supply, one response). Heather covers Wiring 2 and H16's enhanced helper provides Memory 2. Clear and Secure for 3. |

P30 departs. Discard W06 and W25, remove the F6 helper and send S02 and S03 to standby. P04 airs for 0 after its paid Ratings; W02 is still in hand, and the two F2 helpers end. All three responses were spent. Score **6–5**. Effort **0, 0, 1, 2, 0, 2**. Travis and Nadia have Fatigue. Supplies **5 / 3**. Crew holds C15 C25 C12 C13 C16, Channel W02 W29 W13. New discards C27 and W27 W06 W25.

## Cycle 5

Dawn drifts P19 and P01 to III and P26 to II. Refill P02 I and P14 I. P19 gains a second F3 helper, P01 an F1 helper, and P14 gains W01 as a fixture token. Recover S02 and S03 to P14, and H01 to P02. S05 waits. Draw C03 and W10. Travis and Nadia are fatigued and gain no effort: Travis stays at 0 and Nadia at 1. Then their Fatigue clears. Supplies **8 / 6**.

| Channel first | Crew |
|---|---|
| Draw W17. | Ask at H15 (2). |
| Prepare W13 at P02 (2). | Draw C11. |
| Deploy W02 at P02 (2). | Deploy C03 (1 after C20). |
| Gain 2 Supplies. | Rest Nadia (1), restoring her to 2 effort. |

At Dusk Supplies are **4 / 4**. No trim. Crew takes Mara, Devon and Nadia to P14 I with C19 and the H15 helper.

| Cue | Attempt and outcome |
|---|---|
| 1 | Approach A. W01 Overdrives (1 Supply, one response, Strain 1) to add Signal 1. Mara Signal 2, Devon Memory 2 and C19 Privacy 1 cover the three clauses. The base transmission fires W01's Drive, bringing it to Strain 2. Clear. |
| 2 | Undertaking A. S02 raises Memory 2 to 3 (1 Supply, one response). Devon pushes and supplies Memory 3. Clear. |
| 3 | Securing A. S03 raises Hands 2 to 3 (1 Supply, one response). Nadia pushes and supplies Hands 3. Clear and Secure for 2. |

P14 departs, W01 retains Strain 2 on standby, and S02 and S03 join it. H15's helper returns home. All three responses were used. P19 and P01 each pay Ratings income. Score **8–7**. Effort **2, 0, 1, 2, 0, 1**. Devon and Nadia have Fatigue. Supplies **4 / 1**. Crew holds C15 C25 C12 C13 C16 C11, Channel W29 W10 W17. No new discards.

## Cycle 6

Dawn drifts P19 and P01 to IV, P26 to III and P02 to II. Refill P17 I. P19's X04 arrival fails because X00 occupies its slot. P02 gains an F1 helper and P17 an F2 helper. Recover S02 and S03 to P02 and leave W01 and S05 on standby. Devon and Nadia are fatigued and gain no effort: Devon stays at 0 and Nadia at 1. Then their Fatigue clears. Draw C24 and W04. Supplies **7 / 4**.

| Crew first | Channel |
|---|---|
| Rest Devon (1), restoring effort to 1. | Prepare W17 at P02 (2). |
| Rest Devon again (1), restoring effort to 2. | Gain 2 Supplies. |
| Rest Nadia (1), restoring effort to 2. | Prepare W10 at P01 (2). |
| Draw C05. | Gain 2 Supplies. |

At Dusk Supplies are **4 / 4**. Crew discards C15, leaving seven cards. Crew takes Devon, Nadia and Heather to P02 II with H16's helper and C03. Approach B avoids W02's Privacy talking over, and the crew accepts the cost of pushing Nadia to Hands 3.

| Cue | Attempt and outcome |
|---|---|
| 1 | Approach B. Channel invokes prepaid W17, adding Memory 1 and firing W02's Drive to Strain 1. Nadia pushes for Hands 3, Devon supplies Memory 2. Clear. |
| 2 | Undertaking A. Channel invokes prepaid W13 from its original P02 placement, adding Hands 2. Devon pushes to Memory 3, Nadia assists with Hands 2. Clear. |
| 3 | Regroup Devon. C16 replies (1 Supply) and also restores Nadia. Both have 1 effort; there is no Channel intervention window. |
| 4 | Securing A. S02 raises Memory 1 to 2 (1 Supply, one response). Nadia Hands 2 and Devon Memory 2 clear it. Secure for 2, giving Crew a second H16 within the four-holding limit. |

Sign-Off captures P02's Secure, and P19 and P01 air. P02 destroys permanent H01, loses its F1 helper and sends W02, S02 and S03 to standby. P19 and P01 lose their helpers and P01 loses temporary H02. X00 and W05 go to standby, and P01's unused W10 becomes prepaid and unbound. P19 and P01 each pay 1 airing point after their paid Ratings, followed by P26's Ratings for 1. All three points are paid. Award both sides together, reaching **10–10, a draw**. Stop before cycle close or recovery. Effort **2, 0, 0, 2, 2, 2**. Devon and Nadia have Fatigue. Supplies **3 / 3**, signal reserve 1. Crew holds C25 C12 C13 C11 C24 C05, Channel W29 W04. Final new discards are C15 C16 and W17 W13. No responses remain.

## Targeted terminal and accounting checks

These checkpoints use an explicitly arranged state to isolate the listed procedures. Each starts before Sign-Off step 1 and uses the same scoring and phase order as the shuffled deal.

| Case | State and Sign-Off result |
|---|---|
| Tenth cycle, below threshold | Cycle 10 at 4–6 with a declined Night, no due program, no payable Ratings and no other points recorded. Clear all three unused Channel responses. The score remains 4–6 and Channel wins on the cycle limit. A Fatigue marker on a friend stays in place, because Fatigue clears only at a Dawn. |
| Tenth-cycle draw | Same terminal state at 6–6. Zero new points leaves a draw at cycle 10. There is no additional Dawn or tiebreak. |
| Threshold followed by the higher award | Cycle 8 at 9–8. A clean 1-point Secure and a 3-point unpaid-Ratings airing are captured. Apply both in this Sign-Off, producing 10–11 and a Channel win. |
| Full income and Ratings | At 4–2, P30 and P17 are due with Ratings unpaid, and P26 is eligible for its first Ratings. P30 has a printed airing award of 3 and P17 of 2. Pay 3, 2 and 1 in full (there is no cap since Docket 0002.20261205T0204Z) and flip P26's Ratings flag. Both due programs leave and give their printed holding rewards. Score 4–8. |
| Capacity after income | At 2–2 there are six live programs, none due. Exactly one eligible Ratings is paid. Channel bumps that program to return to the live count of five (hard mode). Its paid point stays recorded for the award, and surviving fixtures and specialists go to standby. A prepared Plan at that program becomes prepaid and unbound. Score 2–3. If the game continues, recovery follows the next Dawn's drift, refill and arrivals. |

The main deal exercises nonfinal Salvage, a paid-Ratings deduction down to zero, recovery into refilled zones, and five Nights that each use all three responses. Full income, the step-6 bump and cycle-10 results are covered by the targeted states above.
