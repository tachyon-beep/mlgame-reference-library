# Which Alice cards can the web referee actually play?

All **80 deck copies** in the Alice `0001.20261130T0820Z` candidate have a working play or Set Out action. All **52 public profiles** have a working Objection, contribution or Call On action. The `0001.20261130T0444Z` control passes the same checks. New candidate matches support the printed amount choice on *Consider, My Dear*. Matches on the historical referee continue to apply its automatic reduction. [Dispatch audit](study/stock_dispatch_audit.py) · [Candidate stock](data/stock-0001.20261130T0820Z.json) · [Control stock](data/stock.json)

## What the counts establish

The audit uses the published stock, Docket `0001.20261128T1215Z` and the referee chosen for newly created matches on each table. The output identifies the exact stock digest and referee build. For each copy it constructs a position with a suitable target, obtains an action ID from the acting seat’s legal choices and submits it through that referee. Copies that share a name still need their own valid card IDs. The control has 54 distinct deck names and the candidate has 56. Both have 40 copies per role. [Match referee selection](referees.py) · [Audit positions and actions](study/stock_dispatch_audit.py)

| Deck kind | Control copies exercised | Candidate copies exercised | Evidence required for each counted copy |
|---|---:|---:|---|
| Pocket thing | 15 | 14 | Set Out, then in a visit position pay and allocate that named source in the pocket. |
| Retort | 17 | 17 | Voice the copy and apply its cancellation, allocate its contribution, or name the requirement its satisfaction meets. |
| Daytime Notion | 16 | 16 | Play and discard it. Check the actual Place or Personage destination, both Hints, or the Comfit gain as applicable. |
| Objection Notion | 22 | 22 | Offer the copy from hand, pay and voice it, resolve any offered bargain, then pass the Retort window and apply the surviving effect. |
| Personage card | 8 | 8 | Set Out the named card, then exercise that Personage’s own Objection in a suitable visit position. |
| Trimming | 2 | 3 | Set Out the face-up copy on a legal host. Separate tests check the Slate’s preparation price and the Ribbon’s wearer, travel and Retort price. |
| **Deck total** | **80** | **80** | **No deck copy lacked a legal activation in the positions tested.** |

The public-profile check independently exercised 10 Personage and 10 Figure Objections, 16 Places calling their named Companion, 10 Alice Companions contributing in the pocket and six Wonderland Companions objecting at their Door. The eight deck Personage names also occur among the ten Personage profiles. Adding 80 and 52 would count some named effects twice. The six Alices are a separate roster with printed capability pairs used for leadership, seconding and boosting. [Public-profile audit](study/stock_dispatch_audit.py#L195) · [Contributions](attempts.py#L390) · [Public profiles and compatibility of the three edits](../alice/experiments/README.md)

These counts measure working entry points. A copy that offers one working target can still omit a second target, an amount, a timing restriction or a result after retreat. The historical audit found one confirmed partial effect among the 80 copies. The new candidate passes the distinguishing test for that effect. A complete-effect percentage would require broader interaction coverage. [Docket enforcement inventory](rule-enforcement.md) · [Rule correction tests](../tests/test_rule_corrections.py)

## Two card-by-card findings

**“Consider, My Dear” · `c07-3`.** The card requires a Personage with positive Temper at another Door. Wonderland names it at invocation. If the Objection survives the Retort and that target still qualifies, Wonderland chooses how much Temper to remove. The candidate reads “up to 2” as including zero and caps the amount at the target’s current Temper. Against the White Rabbit at Temper 2 on D05, while Alice visits Painting the Roses Red, the observed remaining values are 2, 1 and 0. Only the last makes him eligible for *Excuse*. Cancellation or a lost target skips the choice and preserves the cost. On the historical referee the Rabbit always falls to 0. The hand display explains the behaviour of the selected match. [Candidate cut sheets, illustrated p. 74](../playtest-packs/sentence-first-card-0001-20261130T0820Z-playtest-pack.zip) · [Choice and resolution](attempts.py) · [Historical resolution](legacy/attempts.py) · [Tests](../tests/test_rule_corrections.py) · [Hand display](static/app.js)

**“Take Some More Tea” · `c07-1`, `c07-2` · catalogue text loss.** Both physical copies on illustrated p. 74, sheet 7, print the raise option, the lower-and-advance option, naming a Door below Sentence, resolving its arrivals, and the instruction to recheck Manners on a later row change without repeating the advance. Both pinned JSON records end after Alice is told to choose one offer. Their extractor keeps the initial Rules block in preference to the separately labelled Raise and Lower blocks. The public `/api/catalog` response supplies the complete printed text for both IDs. The browser renders those paragraphs directly. Saved matches and replay continue to use the originally issued stock digests. [Cut-sheet extractor](build_stock.py#L57) · [Pinned records](data/stock-0001.20261130T0820Z.json#L446) · [Hand display](static/app.js#L907)

The second issue concerns information available before playing the card. The choices themselves work. With Manners 2 at D17 and D05 at row I, the raise branch produced Manners 3 and left D05 at I. The lower branch produced Manners 1 and advanced D05 to II. Alice chose before her Retort. Existing timing tests cover the bargain and cancellation. [Executable witness](study/stock_dispatch_audit.py#L218) · [Bargain choices](attempts.py#L463) · [Conditional advance and arrivals](attempts.py#L672) · [Attempt tests](../tests/test_attempts.py)

## Doors and the three edited effects

The two stocks have identical requirement vectors on all **33 Door cards**. The 27 ordinary Doors contain 648 printed stage–route–row vectors, the three Trials contain 27, and the three openers contain 36, for **711** in total. This counts printed alternatives, including routes closed on tight rows. With no invented rule, the printed tight patterns admit 483 of the 648 ordinary vectors. A vector count says nothing by itself about checking a legal route after an Objection, paying a concession, summoning an arrival, or awarding a Place. The referee reads the printed requirements after fixing the route. The Pool of Tears’ pocket restriction and It’s Always Six O’Clock’s rewind restriction have dedicated code. [Packed Door reader](build_stock.py#L117) · [Route selection and current requirements](attempts.py#L123) · [Pool of Tears](attempts.py#L167) · [Clock restriction](preparation.py#L244) · [Printed-vector comparison](README.md)

The candidate replaces one Witness copy with *Overruled!*, one Clean Pocket with *A Ribbon for the Visit*, and changes D09’s Sentence reward. These three have stronger evidence than a single working activation. Two deliberately selected SQL games produced one surviving Negate, one cancellation, four discounted Retorts and two permanent Kitchens. Both completed archives replayed under the candidate and were rejected under the other edition. The focused tests additionally cover loss of the active heart before Negate, the Ribbon with a noncontributing visitor and a prepaid sleeve, and a Kitchen award even when the Sentence scores no points. These are selected positions. Their frequency in ordinary human play remains unmeasured. [Combined replay receipts](study/combined-replay-receipt.json) · [Overruled tests](../tests/test_overruled.py) · [Ribbon tests](../tests/test_ribbon.py) · [Sentence reward tests](../tests/test_sentence_reward.py)

## Reproduce the counts

From the repository root, run each edition in a fresh Python process. Each command prints the actual stock digest, the counts by kind, any copy or profile it could not exercise, and the observed Temper and Tea outcomes. The fixtures use the local referee without a network service or a database. [Audit script](study/stock_dispatch_audit.py)

```sh
SENTENCE_FIRST_EDITION=0001.20261130T0444Z python3 -m webgame.study.stock_dispatch_audit
SENTENCE_FIRST_EDITION=0001.20261130T0820Z python3 -m webgame.study.stock_dispatch_audit
```
