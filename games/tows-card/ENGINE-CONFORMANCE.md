# TOWS engine conformance record

*The One Who Stayed card game · product serial 0002 (see [SERIALS.md](SERIALS.md)) · Docket engine version 0002.20261205T1900Z · Bellweather Basin lore version 0002.20261205T0126Z*

**Serial.** The TOWS card rules (`playtest/rulebook.md` with `rulings.md`, `lookup.md`, `directory.md`, `decks.md`, `prelude.md` and `programmes.md`) conform to [card engine rules serial 0002](../../engines/card/rules/card-engine-rules.md), version 0002.20261205T1900Z. Serial 0001 was formalised from these rules and reconciled with them rule for rule, and serial 0002 promotes the 0001 text as revised since; the register is [SERIALS.md](../../engines/card/rules/SERIALS.md).

**Authority.** Duplication is permitted, but authority is never in doubt. This game book is never authoritative on its own, only through its two parents: the engine rules at version 0002.20261205T1900Z for mechanics (below the formal specification of serial 0002, which does not exist yet), and the [setting bible](../../settings/bellweather-basin/setting-bible.md) at lore version 0002.20261205T0126Z for setting. Within this pairing, the game's card data is authoritative for what each card says. Where the Rulebook's wording and the engine rules differ on a mechanic, the engine rules decide and the Rulebook is corrected at its next revision.

**Parents.** Engine: Docket card engine rules serial 0002, version 0002.20261205T1900Z. Setting: Bellweather Basin lore serial 0002, version 0002.20261205T0126Z ([register](../../settings/bellweather-basin/SERIALS.md)). Product serial 0001 was built on engine version 0001.20261128T1215Z (reconciled against 0001.20261128T1103Z) and lore version 0001.20261128T1120Z.

**Working copy.** The files in this folder are product serial 0002 at version 0002.20261205T1900Z, built as `tows-card-0002-20261205T1900Z`. They include the live count and difficulty modes, and a break's retreat waiting until the attempt closes ([FLOW-BACK E](../../engines/card/rules/FLOW-BACK.md)), and the 0002 engine changes ([FLOW-BACK F](../../engines/card/rules/FLOW-BACK.md)): income paid in full, a Ratings flag (the engine's hold flag) in place of point tokens, Seal without a bonus, a revealed Plan staying revealed, and three live programs as the teaching game. TOWS calls the live count by the same name.

**Points the Rulebook should state at its next revision.** Serial 0001 spells out some things the Rulebook leaves implicit; they are listed in [FLOW-BACK.md](../../engines/card/rules/FLOW-BACK.md) sections B and C (for example C9 to C11). None changes a printed result.

**Layers and invariants (Docket 0002.20261205T0415Z).** Docket now opens with four layers (LY-01): invariants no card may break (LY-02), fixed values a card may bend for itself only (LY-03, LY-05; every number in Docket Appendix B), card data (GD-03) and presentation (LY-07). The Rulebook says the same in TOWS words under *Cards and the rules*, and *Choose a difficulty* says the live count is always the table's choice (LY-08). Every TOWS card was checked against the invariants list before the change: the 63 deck card designs (C01 to C29 and W01 to W34), the 30 programs with their panels, arrivals and rewards, the 13 fixtures, 16 specialists and 28 holdings (including the starting holding, H14) and the four prelude cards. No card breaks an invariant, so no card data changes. Every route has one to three requirements at levels 1 to 3. The cards that came closest are recorded here:

| Card | Invariant it touches | Result |
|---|---|---|
| W15 We'll Keep the Room Open, W32 Booked Through to Friday | No forced advance (MV-04) | The crew chooses the advance before its Reply; W32 raises instead if no F2 program can advance. Passes |
| W29 Send the Van Around | Public and private (OB-09); owner and controller (OB-08) | It reveals a placed Plan and moves it, keeping owner, marker, identity and prepayment. A card may reveal; nothing is hidden again. Passes |
| W33 Please Stand By | Step order (CH-02); scoring (ST-02) | It ends the Night as a Withdraw does and records crew points at once, as a card's own points (ST-03). No step is reordered or repeated. Passes |
| C13, S04, W34 and the other "At a Familiar program" cards | No counting of tags (PR-14) | Each reads only its own program. Passes |
| W10 Dead Carrier | Fixed value: three prepared Plans (PP-05) | Not an invariant. Its Rerun returns it even when the World already has three; the World then cannot prepare another until it has fewer than three (LY-05) |
| W06 Priority Circuit (grants Insistent 2); H12, H13 (Insistent 2); X04, S13 (say what Insistent 2 does to them) | Levels 1 to 3 (RQ-01) | Capped at 3 (PK-05). Passes |
| H20 The Unlisted Stop (Last Passenger records 1 World point, once a game) | Scoring (ST-02) | A card's own point, recorded at once (ST-03); never spent or lost. Passes |
| Head starts O1 to O3 (an extra Day action, an extra card, 7 Supplies) | Fixed values only | Prologue data (PL-01). Passes |
| P19, P27 panel text | Presentation | Story only; gives no rule (LY-07) |

**Errata (Docket 0002.20261205T0830Z).** A mechanical review of the Rulebook against Docket 0002 found the rules text matching every Appendix B value, step order, invariant and variant, and the card data within GD-03. Worked examples that came from a desk game played under earlier rules are restaged as arranged positions legal under 0002, the sample opening is named as a five-program game, and the Rulebook states no mulligan and the copy limit (at most two copies of a card in a 40-card deck). See [CHANGES.md](CHANGES.md). No change to play and no card data changes.

**Erratum (Docket 0002.20261205T1900Z).** Docket removes the unreachable face-down-target sentence from Disperse (PP-12). Clear Out already names the legal targets and needs no rules edit. The document set is rebuilt with the new engine pin. No card data or gameplay changes; lore remains 0002.20261205T0126Z. The [Carbon review](../../docs/reviews/docket-0002-20261205T0830Z-carbon-verdict.md) includes a reproducible round-one Secure strategy and a separate lore/gameplay assessment; it is not a full referee or balance proof.

## TOWS words for each engine reference

| Engine reference | Engine rules | TOWS |
|---|---|---|
| `ROLE_SOLVER` | Solver | Crew |
| `ROLE_SETTER` | Setter | World |
| `PROBLEM` | problem | program |
| `QUEUE` | queue | Listings |
| `LIVE_COUNT` | live count, difficulty modes | live count; standard, teaching (easier), harder (rulebook, *Choose a difficulty*) |
| `PHASE_REFRESH` | Refresh | Dawn |
| `PHASE_PREPARATION` | Preparation | Day |
| `PHASE_COMMITMENT` | Commitment | Dusk |
| `PHASE_OPERATION` | Operation | Night |
| `PHASE_AFTERMATH` | Settlement | Sign-Off |
| `PLAN_IMMEDIATE` | immediate Plan | Day Plan |
| `TICK` | tick | cue |
| `MEMBER` | member | friend |
| `BASE` | base | home |
| `RESERVE` | reserve | standby |
| `INTEL` | intel | Notes |
| `SCOUT` | Scout | Look In |
| `CHALLENGE` | Challenge | Take |
| `SUPPRESS` | suppress | Talk over (Talked over) |
| `DISPERSE` | Disperse | Clear Out |
| `CONCLUDE` | conclude | Airs (airing) |
| `HOLD` | hold | Ratings |
| `ADVANCE` | Advance | Advance |
| `REWIND` | Rewind | Rewind |
| `NO_FORCED_ADVANCE` | no forced advance (MV-04) | Rulebook, Advance and Rewind |
| `HOME` | Home | Home |
| `RERUN` | Rerun | Rerun |
| `SIGNATURE_TAG` | signature tag | Familiar |
| `KEYED` | keyed capability, key event, Keyed Plan | Signal, transmission, Broadcast |
| `FINALE` | finale | Finale |
| `PROLOGUE` | prologue, opener, head start, residue | Before the Schedule, opener, Head start, residue |
| `STUN` | Stun | Called Away |
| `NEGATE` | Negate | Cut Off |
| `PREVENT` | Prevent | Prevent |
| `POTENT` | potent | Insistent |
| `FLEETING` | fleeting | Once Only |
| `HIRE` | Hire | Ask |
| `RECRUIT` | Recruit | Call In |
| `POWER` | power | Fixture |
| `DEMOBILIZE` | Demobilize | Stand Down |
| `RELOCATE` | Relocate | Reroute |
| `BUMP` | bump | bump |
| `NARROWED` | narrowed | tight |
| `SEED_POWER` | seed power | starting fixture (X00 The Archivist) |
| `POWER_SLOT` | power slot | fixture slot |
| `ACTION_GAIN` | Gain or draw | Take Supplies / Draw |
| `REPLY_SATISFACTION` | satisfaction Reply | no general word; C17 One More Clean Take |
| `FINALE_ROW` | finale row | beside the listings |
| `FRESH` | unfatigued | fresh |

TOWS also uses unchanged every word the engine lists as shared (Approach, Secure, Seal, Steer, Supplies, Drive, Strain and the rest; see the engine rules, Appendix A).

## TOWS data under serial 0002

| Game data (section 16, GD-03) | TOWS |
|---|---|
| Six capabilities; keyed capability | Wiring, Privacy, Voice, Hands, Memory, Signal; Signal is keyed |
| Factions | F1 to F8, with base holdings H01 to H08 |
| Problem pool | 30 programs: 27 in the shuffle, finales P10, P28 and P30; final positions III or IV |
| Members | Six (at least two): Heather, Devon, Nadia, Sam, Travis, Mara; effort 3, two capabilities each |
| Decks | Crew and World, exactly 40 cards each. Copy limit: at most 2 copies of a card, as the × column of `decks.md` lists |
| Profiles | 16 specialists (S01 to S16), 28 holdings (H01 to H28), token powers X01 to X04 |
| Seed power | X00 The Archivist |
| Solver's starting holding | H14 Loading-Door Roster |
| Signature tag | Familiar; marked in the shuffle: P02, P03, P05, P24, P12, P16, P19, P27 |
| Prologue | Before the Schedule: three openers, O1 to O3 (two to four allowed), read-aloud card O0 |
| Own keywords (LY-06) | None beyond the engine's. Familiar is the signature tag word, Broadcast the Keyed mark, Insistent, Once Only and Rerun the engine keywords under TOWS names. *Funding* on P08 is that panel's own text |

Licensed CC BY 4.0.
