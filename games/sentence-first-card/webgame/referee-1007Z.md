# Corrected referee · 0001.20261130T1007Z

New matches on the candidate table use this referee with Alice **0001.20261130T0820Z** and Docket **0001.20261128T1215Z**. The paper pack, both digital stock files and the TOWS rulebook retain their issued values. Each saved table and outstanding invitation keeps its creation build. For analysis, group by the manifest’s `engine` as well as `alice`, `docket` and `stock_sha256`.

## Rules and evidence

| Rule | Behavior on the corrected table | Evidence |
|---|---|---|
| AU-06 · *Consider, My Dear* | Wonderland names a heated Personage at another Door when objecting. If the Objection survives, Wonderland chooses how much Temper to remove at resolution. At Temper 2 the choices leave 2, 1 or 0. Cancellation skips this choice and keeps the Objection payment. The reading of “up to” includes zero and still requires a legal target. | [Referee and export regressions](../tests/test_rule_corrections.py) · [Per-copy execution audit](stock-enforcement.md) |
| PR-09, ST-01 · panels | A panel declares its rows and whether it is local or global. The referee rereads active panels for the affected action, and executes a printed settlement grant after departures and before income. A once-per-problem grant uses a persistent mark. | [TOWS P05, P08, P10, P16, P17 and Alice D02/D16 fixtures](../tests/test_panel_modifiers.py) |
| PK-01, PK-05 · price and strength | Price a payment with the largest applicable Cheap and Costly once each, floored at zero. A prepaid Plan costs zero to voice. Printed and attached Potent use the highest rating for eligible additions and raises, capped at 3. | [Named payment, attachment and Potent cases](../tests/test_panel_modifiers.py) |
| PP-05, OP-02 · preparation and Scout | A Plan can prohibit preparation while remaining eligible for its hand window. A matching night Scout Reply resolves after declaration and before payment. The public availability of the window is independent of the private hand. | [Night Plan and Scout fixtures](../tests/test_docket_plans.py) |
| PK-07 · Rerun | A first resolved Rerun returns to the target as a known face-up sideways prepared Plan. It cannot be reclaimed. A second resolution or departure discards it. Alice has no printed Rerun card. | [Rerun fixtures](../tests/test_docket_plans.py) |
| OB-06, AU-02 · analysis | Only a Personage has Temper and a Pet Peeve field. Exported events with a shared Docket term include `data.docket_refs` alongside the Alice event kind. For example, a surviving Overruled is tagged `NEGATE`. Analysts can distinguish a zero from a field that does not apply and can compare events across games. | [Neutral terminology](vocabulary.py) · [SQL export and replay tests](../tests/test_rule_corrections.py) |
| VA-01 · open placement | New candidate tables can choose open placement before setup. The joining player must explicitly agree to the same setting. Personages then enter face up. Hands and sleeves use their ordinary visibility. The setting survives resume and travels with the export. | [Agreement, persistence and replay](../tests/test_referee_builds.py) · [Two-seat browser test](../tests/browser_smoke.py) |

TOWS supplied two timing cases that Alice’s own cards cannot exercise. **Dead Carrier** (W10, p. 49) suppresses the keyed contribution after the commitment Drive fires, then returns on its first resolution. **A Note in the Switchboard Book** (C15, p. 45) adds a local prepared Plan reveal to a Notes-mode Scout. The fixtures map Signal to Nerve and Notes to Hints, preserving who chooses the target, when payment happens and what the other seat can see. [Cross-game Plan cases](../tests/test_docket_plans.py)

Panel effects, payment modifiers and ratings use shared data records. In a comparison against build `da063fe`, 12 control games and 12 candidate games produced the same 1,312 commands and outcomes after allowing for the corrected event terms and Personage-only fields. [Modifier implementation](modifiers.py) · [Panel and pricing cases](../tests/test_panel_modifiers.py)

**Full-slot Rerun ruling, endorsed by John on 1 December 2026.** PP-05 caps prepared Plans at three, including loose Plans. PK-07 instructs the referee to return a resolved Plan. Neither clause gives a displacement choice when a hand-played Rerun would become the fourth. This implementation permits the legal hand invocation, resolves the effect, then discards the card if no slot is available. A cancelled first invocation discards at ordinary attempt closure. The full-slot fixture exercises this outcome. The proposed PK-07 wording and TOWS checks are on the separate `codex/docket-consumer-review` branch for upstream review. The issued Docket pin is 1215Z. [Pinned Docket](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/games/sentence-first-card/baseline/docket/source/engines/card/rules/card-engine-rules.md) · [Boundary fixture](../tests/test_docket_plans.py)

## Compatibility and reproduction

The stored match selects its referee for the deal, legal choices, commands, seat views, exports and replay. The control process defaults to its original 0541Z build. The candidate process also carries the original 0820Z referee for historical matches. SQLite migration 5 adds the setup option with a default of ordinary placement. Unknown stock/build combinations fail closed. [Build selection](referees.py) · [Historical source](legacy) · [Schema migration](schema-v5.sql)

For the upgrade check, the original checkout `da063fe` played seed 708 through revision 39 into a version-4 database. The new server opened that active match, finished at revision 105 and verified all 191 original effects. The archived 708 and 967 games also replayed under their own build. Repeating the same two full games on the corrected build gives directly comparable decisions and independent analysis exports. [Corrected receipt](study/combined-replay-1007Z-receipt.json) · [Game 708](study/stock-experiment-replays/1007Z/combined-708.zip) · [Game 967](study/stock-experiment-replays/1007Z/combined-967.zip)

```sh
export SENTENCE_FIRST_EDITION=0001.20261130T0820Z
python3 -m unittest discover -s tests
python3 -m webgame.study.stock_dispatch_audit
python3 -m webgame.study.combined_replay --legacy
python3 -m webgame.study.combined_replay
python3 -m webgame.replay webgame/study/stock-experiment-replays/combined-708.zip
python3 -m webgame.replay webgame/study/stock-experiment-replays/1007Z/combined-708.zip
```
