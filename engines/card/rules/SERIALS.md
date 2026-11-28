# Card engine rules: serial register

Each tracked version of the [card engine rules](card-engine-rules.md) gets a serial. A serial is issued only when the text has been reconciled rule for rule with the game it was formalised from, and contains nothing of that game's setting. A ruleset that has not been reconciled with a tracked version has no serial.

| Serial | Date | Formalised from | Reconciliation | Status |
|---|---|---|---|---|
| 0001 | 28 November 2026 | The One Who Stayed card rules, RC2 (`rc2` at 87344ea, `games/tows-card/playtest/`) | Independent two-way review and a confirmation pass on the fixes, both 28 November 2026: 1:1 with the source, allowing only the differences recorded in FLOW-BACK B and C, and free of the source game's setting | ISSUED |

## Authority order

1. The formal specification of a serial (TLA+ or similar), where one exists.
2. The engine rules at that serial.
3. A game book, only for its own pairing of one engine serial and one setting serial, and only through those two parents. It is never authoritative on its own.

| Serial | Formal specification |
|---|---|
| 0001 | None yet. `engines/card/constructed-formal/` is reserved for it. The TLA+ in `engines/card/spec/formal/` models base Netrunner only, not this engine, so these rules are 0001's highest authority until a model exists |

## Conforming rulesets

| Ruleset | Engine serial | Setting serial | Record |
|---|---|---|---|
| The One Who Stayed card game (RC2) | 0001 | Not yet issued (Bellweather Basin setting bible) | [games/tows-card/ENGINE-CONFORMANCE.md](../../../games/tows-card/ENGINE-CONFORMANCE.md) |

Other rulesets on this engine have no serial until they conform to a tracked version. [FLOW-BACK.md](FLOW-BACK.md) lists what an older ruleset must change to reach serial 0001.

## Issuing a new serial

A change to the engine rules that changes a mechanic gets the next serial (0002, and so on). Wording that changes no mechanic keeps the serial. Each conforming ruleset is reconciled again before it moves to the new serial; until then it stays on the old one.
