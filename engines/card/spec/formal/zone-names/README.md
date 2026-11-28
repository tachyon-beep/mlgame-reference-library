# The six names for decks, hands and discard piles

In §4 the publisher introduces each of these zones with a heading and a fictional explanation. The mechanical definitions follow in lettered clauses. The neutral rulebook expresses each name as a role and a zone. Changing the fictional explanation while preserving that mapping leaves the available actions, observations and outcomes the same.

| Source heading | Role and zone | Clause that assigns the name | Further rule attached to that zone |
|---|---|---|---|
| 4.2.7 R&D | Defender deck | 4.2.7a | A required draw with insufficient cards is covered in the draw and victory procedures. |
| 4.2.8 Stack | Attacker deck | 4.2.8a | The common deck-order rules apply. |
| 4.3.8 HQ | Defender hand | 4.3.8a | 4.3.8b assigns the identity card its physical role in marking this server. |
| 4.3.9 Grip | Attacker hand | 4.3.9a | The common hand rules apply. |
| 4.4.6 Archives | Defender discard | 4.4.6a | 4.4.6b–c govern face and visibility. |
| 4.4.7 Heap | Attacker discard | 4.4.7a | 4.4.7b grants both players inspection. |

The defender's three zones also give their names to central servers. A server root is a different location. A breach can access the root as well as cards in the corresponding zone. Each lettered clause retains its own evidence entry, including each server, draw and visibility obligation. This review discharges the static vocabulary mapping for the six parent entries. [Pinned chapter 4 review](../../coverage/ZONES.md) · [Clean zone procedure](../../rules/ZONES.md)

## Played cards and table orientation

The [presentation configuration](ZonePresentationMC.cfg) checks two actual start-play transitions, one from each hand. Both new objects occupy the play area faceup without an installed location, host or server. The chapter 8 bookkeeping label for a played card resolves to the whole play zone in the chapter 4 location projection. Giving it a root changes the public location and violates PlayedAtZone. A separate assertion checks the remote-root and ice orientation metadata. It covers the specified table arrangement; a visual renderer would need a separate check.

Copy the [module](ZonePresentationMC.tla), configuration and pinned Section1Static, Section1Setup and Section2 through Section8 modules into a scratch directory. Run TLC 1.8.0 build bc1b506 with one worker, seed 1, fingerprint polynomial 0 and configuration ZonePresentationMC.cfg. The baseline passed with two distinct initial states. Changing Mutation to "GivePlayedCardRoot" made PlayedAtZone fail at the first state. [Baseline receipt](None.log.gz) · [Changed placement](GivePlayedCardRoot.log.gz)
