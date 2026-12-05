# Docket 0002 research contract

**First executable draft of Step 2.** The designated input is Docket 0002.20261205T1900Z at commit `0185aef852780212f7d770fa57f9f0847eba35d1`. The manuscript SHA-256 is `6de7bbaedfb9345d2fdad3a3498b64ea35846c562fb0effec2141d75b61f766f`. The manuscript governs play under AU-01. Adoption of a serial-wide specification requires a separate decision after independent review. [Pinned rulebook](https://github.com/tachyon-beep/mlgame-reference-library/blob/0185aef852780212f7d770fa57f9f0847eba35d1/engines/card/rules/card-engine-rules.md)

## Approved readings

| Question | Ruling and evidence |
|---|---|
| How many allocations and checks occur? | CH-01, CH-02, PC-01 and B-61 allow at most one of each. Exactly one allocation is mandatory if step 5 is reached. Prevent closes before payment and check. Negate closes after payment and before the allocation key event or check. Both paths run cleanup. |
| When do both seats see a secret decision? | CM-01 and DR-03 qualify the public-choice rule in OB-09. Collect both submissions privately, then publish the joint result. At recovery disclose destinations by public marker and preserve the identity's existing visibility. |
| Which problems narrow? | PR-06 governs ordinary problems. PL-03 keeps both opener routes available. A finale has one route per stage and FN-06 protects it from sealing. The game data validator checks the normalized printed shape for these three kinds. |

The deliberate prologue outcomes in the two games remain part of the pinned baseline. A guarantee about a game-specific opener is a Step 3 conformance case. This package starts with shared engine mechanics.

## Coverage and evidence

[Inventory](inventory.csv) indexes all 167 named rules and 95 Appendix B entries with manuscript line numbers. [Obligations](obligations.tsv) decomposes the first 21 obligations and identifies their owners, guard, visibility, effects, limits and evidence. They cite 35 distinct source entries. A link means a particular obligation has been identified. Other clauses within the same source can still need work. The remaining 227 entries are marked pending. The [referee and research interface](research-interface.md) defines the decision boundary, the [effect records](effects.md) define the fragment's vocabulary, and the [game-specific regression position](../../../../games/tows-card/playtest/floor-manager-drive.md) gives the expected observations for the open TOWS referee issue.

| Evidence | Scope and result |
|---|---|
| [Attempt](Attempt.tla) | TLC explored 2,772 distinct states from 12 starting states. Checked timing, retained costs and events, item availability, Plan discards, scoring and eventual close. At Reply and allocation, compared the exact enabled decisions with a rule-derived menu in both directions for every state in the bounded scenario. |
| [Reachable cases](witnesses.json) | Eight predicates each have a TLC witness, including a contribution after a pass, a reserved but unused external slot, cancellation followed by item allocation, and a pending rewind before close. Each test expects a counterexample to the claim that its position is unreachable. |
| [Private choices](PrivateChoices.tla) | Each of the discard and recovery configurations explored 20 distinct paired states. Both allow either submission order and distinguish the published results. Before release, varying the peer's choice or submission status preserves the observing seat's view. After recovery a different unknown identity behind the same marker still gives the same view. |
| [Portable attempt](attempt-replay.json) | Nine distinct checkpoints reproduced. From two Strain, a local intervention breaks the power before Reply. The Solver cancels the independent Plan, allocates the item, clears the stage at II, and sees the rewind to I only after close. The expected record is supplied independently of the transition model. |
| [Route cases](route-cases.json) | Eleven positive and negative admission examples cover ordinary, opener and finale route counts and narrowing metadata. |

**Bounds.** One non-final stage at position II, one fixed route with one keyed level-2 clause, one eligible leader and a ready carried item each offering one unit. The leader already has Fatigue and cannot push. There is no assistant, intel, anchor, panel replacement, fleeting piece or whole-match concession in this local model. One tick is charged and one remaining response is available. Eligible Plans at the problem are prepaid, have no invocation key event, and use the effects in the table. The watcher begins unbroken at zero to two Strain, local or elsewhere, with its Drive used or unused. Public knowledge initially follows its use mark in this fixture. Each paired-choice model has two legal selections per seat and one joint release. Progress assumes a runnable transition is eventually taken. The models end at the stated procedure boundary.

## Reproduce

From the repository root, the Python-only check verifies the rule inventory and route fixtures.

```sh
python3 engines/card/constructed-formal/docket/check_contract.py
```

The executable models use Java and the TLA+ tools v1.7.4 release. The verified jar SHA-256 is `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`. The runner uses one TLC worker, seed 1 and fingerprint polynomial 0 and writes transient files to a temporary directory. [TLA+ tools release](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4)

```sh
python3 engines/card/constructed-formal/docket/check_contract.py --tlc /path/to/tla2tools.jar
```

## Next increment and acceptance

1. Compose attempt close with the six-tick operation. Record previous concessions, stage progress, Secure, Salvage, Withdraw and overrun. Resolve the same final-tick concession at Undertaking and Securing. Verify its Setter point in both positions and overrun only while stages remain.
2. Connect all eight settlement steps to departure, delayed payment, bump, victory, refill and recovery. Test a due target and same-settlement hold/bump. Verify captured amounts and distinct public and private outputs at each decision.
3. Extend the register through setup, prologue, preparation, anchors, variants and the game-data vocabulary. Add genuine shuffle domains, complete replay inputs and per-seat output comparisons. Check monotonic knowledge, whole-match concessions, progress assumptions and mechanical equivalence under presentation changes.
4. Give an independent reader the contract and positions without the expected outputs. Compare their legal menus, payment, disclosure, score and replay checkpoints. Record disagreements by source ID, minimal position, ruling and affected evidence. Step 2 can be accepted when every in-scope clause has accountable semantics, every choice has an owner and observation boundary, and every reachable ambiguity has a resolution. Full Alice/TOWS conformance and the wider verification campaign follow that review.

Specification prose is CC BY 4.0. Tables, fixtures and replays are CC0 1.0. Code, TLA+ and model configurations are MIT. [Repository licensing](../../../../LICENSING.md)
