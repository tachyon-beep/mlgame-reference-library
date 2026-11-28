# Additional rules in v26.03

Chapter 10 covers board state, information rights, contests and card keywords. Each row records a consequence that a referee or seat observation can distinguish. The 18 checkpoint clauses have their existing evidence under §10.3 below. [Publisher PDF, pp. 88–96](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Worked checks

- **Trace and psi expose different decisions.** With base trace 2 and link 1, a Corp spend of 1 is public before the Runner acts. If the Runner spends 2, the 3–3 tie is unsuccessful. In a psi game, each side with two unrestricted credits can commit 2, but neither sees the opposing amount before committing. A 2–2 reveal meets the matching-bids condition. An interface that sends the first commitment to the opponent changes the game (§§10.8.2–5, 10.14.4c, 10.14.6).
- **Sabotage can empty R&D without ending play.** With two cards in HQ and one in R&D, sabotage 4 trashes all three simultaneously into Archives facedown. The Corp has no allocation choice and gains no preview of the deck card. Play continues until some independent terminal condition, such as a later required draw from the empty deck (§§10.12.2–3, 1.7.2c).
- **Dividends reads the state before scoring.** Start with three advancement counters and an effective requirement of two because of a server modifier. Dividends 1 awards one agenda counter even though the modifier ceases to apply in the score area. With the same three counters and an effective requirement of three, the award is zero (§10.13.1–2). Assume scoring leaves the Corp below seven points so the trigger resolves.

## 10.1 General

| Clause | Consequence for the referee |
|---|---|
| 10.1.1 | At the next checkpoint enforce one active copy per unique name. Trashing the older active copy cannot be prevented. See F-007 for the scope of the summary sentence. |
| 10.1.2 | A Corp purge returns every virus counter hosted on a card to the bank. The basic action and card effects can both initiate a purge. |
| 10.1.3 | For conversion to an agenda, retain only properties granted by the effect. Preserve the conversion across transfers between score areas. On leaving both score areas restore the printed card and immediately trash it unless forfeited. |
| 10.1.4 | A card converted to a counter has only the assigned counter properties. Moving that counter to another zone restores the printed card and trashes it. |
| 10.1.5 | Resolve a reference to the card’s own name as this object. Wording about a copy can refer to a different physical card of the same name. |
| 10.1.6 | Classify an infinite loop by whether a player can choose to stop it. |
| 10.1.6a | For a compulsory loop the resolving player chooses the repetition count. Apply that many iterations instantaneously and exit. |
| 10.1.6b | For an optional infinite loop during a run, require the Runner to jack out if permitted. If an ability forbids that exit, the Corp must let the run proceed. |

## 10.2 Information

| Clause | Consequence for the referee |
|---|---|
| 10.2.1 | Classify facts according to who can learn them under the rules. |
| 10.2.2 | Track hidden facts separately for each seat. |
| 10.2.2a | A fact unavailable to either seat is hidden, even if the other seat knows it. This includes private hands and concealed card identities. |
| 10.2.2b | Release hidden facts only through authorised rules, effects or another player’s voluntary statement. A player can bluff about information they know. |
| 10.2.3 | Make open facts available throughout play. |
| 10.2.3a | Include publicly visible cards and counts, including private hand sizes, deck sizes and credit pools. |
| 10.2.3b | Provide access to open facts on request, including previously declared choices with continuing relevance. |

## 10.3 Checkpoints

The [timing and checkpoint review](TIMING-CHECKPOINTS.md) supplies the ordered procedure and a finding for each of these 18 clauses. The score check retains both SCORE and TIMING evidence. Read the uniqueness step with F-007 and agenda-host cleanup with F-005 in the [feedback register](UPSTREAM-FEEDBACK.md).

## 10.4 Damage

| Clause | Consequence for the referee |
|---|---|
| 10.4.1 | Record damage type, amount and responsibility. Corp damage is attributable to the Corp and source. An instruction for the Runner to suffer damage assigns responsibility to the Runner and source. |
| 10.4.2 | Distinguish the three damage types even where their immediate card movement agrees. |
| 10.4.2a | For meat or net damage the responsible player trashes one random grip card per point suffered. |
| 10.4.2b | Apply the same random loss for core damage and record one permanent point of maximum hand-size reduction per point suffered, tracked with core damage counters. |
| 10.4.2c | Interpret legacy brain damage as core damage. |
| 10.4.3 | Commit the grip trash from a multi-point damage instance as a single simultaneous batch. |
| 10.4.3a | If an effect requires sequential selection, select in the required order and still move all selected cards together. |
| 10.4.4 | Compare damage actually suffered with grip size before the loss. An excess flatlines the Runner immediately under §1.7.2b. Equality empties the grip and the Runner survives that damage. |

## 10.5 Tags

| Clause | Consequence for the referee |
|---|---|
| 10.5.1 | Track tag counters on the Runner for effects and basic actions. |
| 10.5.2 | One or more such tags satisfies the tagged condition. Other effects may independently treat the Runner as tagged. |
| 10.5.3 | While the Runner is tagged, offer the Corp the basic action to spend one click and two credits to trash a Runner resource. |
| 10.5.4 | While tagged, the Runner can spend one click and two credits as an action to return one tag to the bank, subject to the payment and resolution rules. |

## 10.6 Bad publicity

| Clause | Consequence for the referee |
|---|---|
| 10.6.1 | Track bad publicity on the Corp for run funding and relevant abilities. |
| 10.6.2 | Keep the Runner-controlled bad publicity fund distinct from the Runner’s credit pool. Those credits are spendable during runs. |
| 10.6.3 | Fund and clear the separate balance at its specified steps each run. |
| 10.6.3a | At §6.9.1b transfer one bank credit per Corp bad publicity to the fund. |
| 10.6.3b | At §6.9.6b return the unused balance to the bank. |
| 10.6.3c | A change to bad publicity after the funding step leaves this run’s balance unaffected. |

## 10.7 Link

| Clause | Consequence for the referee |
|---|---|
| 10.7.1 | Derive link value from the Runner identity’s base plus link supplied by installed cards. |
| 10.7.2 | Expose link value to traces and other effects that read it. |

## 10.8 Traces

| Clause | Consequence for the referee |
|---|---|
| 10.8.1 | Start a trace at the indicated base strength. Compare the two sides’ strengths after their permitted spending. |
| 10.8.2 | By default the Corp commits openly first. Its strength equals base trace plus its spend. |
| 10.8.3 | The Runner sees the Corp’s spend before choosing their own. Add Runner spend to link value for this trace. |
| 10.8.4 | Corp strength must strictly exceed Runner strength. A tie produces an unsuccessful trace. Recognise the appropriate result trigger. |
| 10.8.5 | Check success- and failure-specific abilities against their respective outcomes. Unqualified instructions in the trace body trigger on determination of either result and still evaluate any conditions of their own. |
| 10.8.6 | Use the following sequence for the trace. |
| 10.8.6a | Recognise trace initiation and its triggers. |
| 10.8.6b | Process the checkpoint before strength purchases. |
| 10.8.6c | Offer the Corp its strength increase. |
| 10.8.6d | Offer the Runner its link-strength increase. |
| 10.8.6e | Determine the result from the two strengths. |
| 10.8.6f | Finish the trace. |

## 10.9 Load and empty

| Clause | Consequence for the referee |
|---|---|
| 10.9.1 | Loading places counters on a card. Track the previously loaded counter type when checking whether that card is empty. |
| 10.9.2 | Link the empty condition to the preceding load ability on the same card. Initial zero before loading is insufficient. |
| 10.9.3 | Removing unrelated counters of another type that were never loaded cannot satisfy the linked empty condition. |
| 10.9.4 | Allow later effects to add or remove counters of the loaded type. Count those counters when testing for depletion. |

## 10.10 Charge

| Clause | Consequence for the referee |
|---|---|
| 10.10.1 | Charging adds one power counter to a card already hosting at least one. |
| 10.10.2 | When choosing cards from a set, select targets under §1.15. Require each target to be in the set and already powered. |
| 10.10.3 | When a particular card is specified, check for existing power when the instruction becomes imminent to determine whether the charge part can resolve. |

## 10.11 Mark

| Clause | Consequence for the referee |
|---|---|
| 10.11.1 | A server can carry the mark designation for abilities to consult. The designation alone grants no reward. |
| 10.11.1a | All mark references share at most one designated server. |
| 10.11.2 | On identification with no existing mark, designate a random central for the rest of the turn. |
| 10.11.2a | Give HQ, R&D and Archives probability one third each. |
| 10.11.3 | Repeated identification during that turn preserves the original choice without drawing again. |
| 10.11.4 | Track designation as a lingering effect. Expiry at turn end leaves the mark unset until a fresh identification. |
| 10.11.5 | Count mark-related history from designation onwards. An earlier successful run on the same server cannot consume a first successful run on the mark. |

## 10.12 Sabotage

| Clause | Consequence for the referee |
|---|---|
| 10.12.1 | Sabotage N requires the Corp to trash N cards in total from HQ and the top of R&D, subject to availability. |
| 10.12.2 | The Corp chooses the cards from HQ, fills the remaining count from the top of R&D, then trashes the whole selection together. |
| 10.12.2a | Put the trashed cards into Archives facedown. |
| 10.12.2b | Withhold inspection of R&D losses by the Corp until it has made every decision for the sabotage. |
| 10.12.3 | Enforce the available supply across the two zones. |
| 10.12.3a | If the combined supply suffices, require enough contributions from HQ for R&D to cover the rest. |
| 10.12.3b | If the combined supply falls short, trash everything in both zones. |

## 10.13 Dividends

| Clause | Consequence for the referee |
|---|---|
| 10.13.1 | On scoring an agenda with dividends N, the conditional ability places N agenda counters per advancement counter above its requirement. |
| 10.13.2 | Capture both the advancement requirement and hosted advancement count at the start of scoring. Use that pair after the move to the score area, even when a server modifier has ceased applying. |

## 10.14 Bidding

| Clause | Consequence for the referee |
|---|---|
| 10.14.1 | A bid commits a secret number of credits. The calling ability specifies a single bidder or simultaneous bidders. |
| 10.14.2 | Keep a selected bid unambiguous and private until the required reveal. |
| 10.14.3 | Limit bids to payable amounts. Zero is always available. Include eligible hosted credit sources when testing affordability. |
| 10.14.4 | Continue the calling ability after commitment and spend the committed amount immediately on reveal. |
| 10.14.4a | Reveal payment needs no intervening checkpoint or reaction trigger. |
| 10.14.4b | Treat this expenditure as a nested cost. |
| 10.14.4c | In a two-player bid, choose payment sources after seeing both amounts. If both have choices, the active side chooses sources first, then the other side. Apply both expenditures together. |
| 10.14.5 | Apply bidding procedure to older secret-spend text. Recognise its spend or reveal triggers at the next checkpoint after revelation and payment. |
| 10.14.6 | Use the psi procedure for a contest based on bid equality. |
| 10.14.6a | Both sides bid and reveal within the instruction. |
| 10.14.6b | Limit each side to zero, one or two payable credits. |
| 10.14.6c | Proceed immediately from both commitments through reveal and payment in one instruction. The next checkpoint comes after both payments. |
| 10.14.6d | Use equality or inequality of the committed amounts to select subsequent effects. |
