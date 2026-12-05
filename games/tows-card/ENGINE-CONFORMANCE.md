# TOWS engine conformance record

*The One Who Stayed card game · product serial 0002 (see [SERIALS.md](SERIALS.md)) · Docket engine version 0002.20261205T0204Z · Bellweather Basin lore version 0002.20261205T0126Z*

**Serial.** The TOWS card rules (`playtest/rulebook.md` with `rulings.md`, `lookup.md`, `directory.md`, `decks.md`, `prelude.md` and `programmes.md`) conform to [card engine rules serial 0002](../../engines/card/rules/card-engine-rules.md), version 0002.20261205T0204Z. Serial 0001 was formalised from these rules and reconciled with them rule for rule, and serial 0002 promotes the 0001 text as revised since; the register is [SERIALS.md](../../engines/card/rules/SERIALS.md).

**Authority.** Duplication is permitted, but authority is never in doubt. This game book is never authoritative on its own, only through its two parents: the engine rules at version 0002.20261205T0204Z for mechanics (below the formal specification of serial 0002, which does not exist yet), and the [setting bible](../../settings/bellweather-basin/setting-bible.md) at lore version 0002.20261205T0126Z for setting. Within this pairing, the game's card data is authoritative for what each card says. Where the Rulebook's wording and the engine rules differ on a mechanic, the engine rules decide and the Rulebook is corrected at its next revision.

**Parents.** Engine: Docket card engine rules serial 0002, version 0002.20261205T0204Z. Setting: Bellweather Basin lore serial 0002, version 0002.20261205T0126Z ([register](../../settings/bellweather-basin/SERIALS.md)). Product serial 0001 was built on engine version 0001.20261128T1215Z (reconciled against 0001.20261128T1103Z) and lore version 0001.20261128T1120Z.

**Working copy.** The files in this folder are product serial 0002 at version 0002.20261205T0204Z, built as `tows-card-0002-20261205T0204Z`. They include the live count and difficulty modes, and a break's retreat waiting until the attempt closes ([FLOW-BACK E](../../engines/card/rules/FLOW-BACK.md)), and the 0002 engine changes ([FLOW-BACK F](../../engines/card/rules/FLOW-BACK.md)): income paid in full, a Ratings flag (the engine's hold flag) in place of point tokens, Seal without a bonus, a revealed Plan staying revealed, and three live programs as the teaching game. TOWS calls the live count by the same name.

**Points the Rulebook should state at its next revision.** Serial 0001 spells out some things the Rulebook leaves implicit; they are listed in [FLOW-BACK.md](../../engines/card/rules/FLOW-BACK.md) sections B and C (for example C9 to C11). None changes a printed result.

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
| Members | Heather, Devon, Nadia, Sam, Travis, Mara; effort 3, two capabilities each |
| Decks | Crew and World, 40 cards each |
| Profiles | 16 specialists (S01 to S16), 28 holdings (H01 to H28), token powers X01 to X04 |
| Seed power | X00 The Archivist |
| Solver's starting holding | H14 Loading-Door Roster |
| Signature tag | Familiar; marked in the shuffle: P02, P03, P05, P24, P12, P16, P19, P27 |
| Prologue | Before the Schedule: openers O1 to O3, read-aloud card O0 |

Licensed CC BY 4.0.
