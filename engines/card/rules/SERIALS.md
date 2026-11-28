# Card engine rules: serial register

A **serial** is a formal release of the [card engine rules](card-engine-rules.md). Serials are cut deliberately, as releases, never automatically on an update. A serial is issued only when the text has been reconciled rule for rule with the game it was formalised from, and contains nothing of that game's setting. A ruleset that has not been reconciled with a tracked version has no serial.

| Serial | Date | Formalised from | Reconciliation | Status |
|---|---|---|---|---|
| 0001 | 28 November 2026 | The One Who Stayed card rules, RC2 (`rc2` at 87344ea, `games/tows-card/playtest/`) | Independent two-way review and a confirmation pass on the fixes, both 28 November 2026: 1:1 with the source, allowing only the differences recorded in FLOW-BACK B and C, and free of the source game's setting | ISSUED |

## Versions

Each published change to the rules text between releases is a version of the current serial, named `<serial>.<UTC time stamp>`. The version the text carries is in its header line.

| Version | Commit | Change |
|---|---|---|
| 0001.20261128T1103Z | 87c52ac | Serial 0001 issued after the reconciliation and confirmation passes |
| 0001.20261128T1121Z | e546a3d | Authority order stated (formal specification, engine rules, game book through its two parents). Wording only |
| 0001.20261128T1122Z | 4d3360b | Section 16 marks fixed engine versus game data, and how the engine changes. Wording only |
| 0001.20261128T1123Z | the commit carrying this row | Serials become deliberate releases; versions get time stamps; a release may leave a game pinned to an older serial. Wording only |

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
| The One Who Stayed card game (RC2) | 0001 (reconciled against 0001.20261128T1103Z) | Bellweather Basin lore serial 0001, version 0001.20261128T1120Z ([register](../../../settings/bellweather-basin/SERIALS.md)) | [games/tows-card/ENGINE-CONFORMANCE.md](../../../games/tows-card/ENGINE-CONFORMANCE.md); product serial 0001 ([register](../../../games/tows-card/SERIALS.md)) |

Other rulesets on this engine have no serial until they conform to a tracked version. [FLOW-BACK.md](FLOW-BACK.md) lists what an older ruleset must change to reach serial 0001.

## Issuing a new serial

A new serial is a formal release, cut deliberately (by John's decision), never automatically. Accepted engine changes, including mechanic changes, are made as new versions of the current serial until the next release is cut. Each release records its source and reconciliation here. A conforming ruleset is reconciled again before it moves to the new serial; until then it stays on the old one and names the version it was reconciled against. A release may deliberately leave a game behind: if a change is judged worth losing that game's support, the game stays pinned to its last serial (for example, one game on 0001 while the rest move to 0002). Released serials are never edited, so a pinned game stays playable.
