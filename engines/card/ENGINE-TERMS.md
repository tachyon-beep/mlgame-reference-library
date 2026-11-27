# Shared engine terms

Both constructed games run on one engine. A term defined here works the same way in every game that uses it. Each game may name any term in its own words; the engine reference in the first column is the stable name, and only the meaning is fixed. A game lists a term in its rules even when no card in its current release uses it, so that future cards need no new rules.

| Engine reference | Rule | Night Over Wernford | The One Who Stayed |
|---|---|---|---|
| `QUEUE` | The face-up row of problem cards waiting to enter play. Both seats see its full order. The opposing seat refills the board from its first two entries. | Queue | Listings |
| `CHALLENGE` | One attempt at the current stage of a problem card: name a route and a leader, then intervention, Reply, allocation and check. | Challenge | Take |
| `SUPPRESS` | A committed contribution counts zero at the check. Its costs and commitment events stand. | Suppress | Talk over (Talked over) |
| `DISPERSE` | Defending-seat Day action: pay the listed price to remove an opposing specialist, helper or attachment, including from standby. | Disperse | Clear Out |
| `PHASE_AFTERMATH` | The fifth phase of a cycle: departures, scoring, income payments, Bump, then the victory check. | Aftermath | Sign-Off |
| `CONCLUDE` | A problem card due at its final position departs for the opposing seat unless the defending seat finished it, paying its printed award. | Conclude (conclusion) | Airs (airing) |
| `HOLD` | One possible opposing-seat income payment from a live problem card at or past its printed mark, paid by moving its marked point token. | Hold | Ratings |
| `ADVANCE` | Move a live problem card forward one position, with that position's arrivals, stopping at its final position. Dawn advances every survivor. | Advance (Dawn drift) | Advance (Dawn; a crew choice on a World card) |
| `REWIND` | Move a live problem card above I back one position. Nothing arrives at once. That position's arrivals come again on the next forward crossing. | Rewind (Steer; a breaking power) | Rewind (Steer; a breaking power; crew card C25) |
| `NO_FORCED_ADVANCE` (design rule) | No effect lets the opposing seat advance a problem card unless the defending seat chooses it. In a toy simulation of TOWS (scripts kept with the project, not in this repository), one free advance was worth about 6 points of win rate and a repeatable group advance pushed one seat to about 90% wins. | Stated in "How Situations move" | Rulebook, Advance and Rewind |
| `HOME` | "Home: …" applies only at a problem card of the piece's own faction. A defending-seat card names the faction it is Home at. | Home (defined, unused) | Home (S06, C19) |
| `RERUN` | After the Plan resolves, return it face up and sideways to its location as a prepared Plan with known identity. It can't be reclaimed. Discard it when it next resolves or its location departs. | Rerun (defined, unused) | Rerun (W10) |
| `SIGNATURE_TAG` | A word that marks the opposing force's own presence. The tag alone has no rule. Cards that care say "At a [tag] program". No effect counts tagged things, because the opposing seat chooses what is on the board. | Arcane (panel word) | Familiar (program headers, X01, W34) |
| `FINALE` | A small set of problem cards kept face up outside the queue. When the game's stated trigger happens, the opposing seat books one and the rest leave the game. A booked finale takes the first empty place at refill, before any queue choice, from the game's stated first Dawn; if none has entered by the game's stated last Dawn, one is booked and enters then, above five if the board is full. A finale can't be bumped and never books another. Each game supplies its finale cards, trigger and the two Dawns as data, or states that it has none. | None (defined, unused) | Finale (P10, P28, P30; the crew Secures or Salvages a Familiar-marked program; Dawn 3; Dawn 5) |
| `STUN` | Disable a matching nonleader with effort, or an unused matching carried item, until Dawn. A disabled friend can't lead, contribute, spend effort or use an ability, but can receive effort. | Stun | Called Away |
| `NEGATE` | End an attempt after allocation. Costs paid and commitment events stand. | Negate | Cut Off |
| `PREVENT` | End an attempt before allocation and release the leader's reserved effort. | Prevent | Prevent |
| `POTENT` | "N" replaces a figure's printed +1 addition or raise, using its highest rating, capped at level 3. | Potent | Insistent |
| `FLEETING` | The piece is consumed by its first paid intervention or committed contribution, even if canceled or suppressed, and is removed at attempt close. | Ethereal | Once Only |
| `HIRE` | Day action: pay a listed price at one of your active holdings to create its named helper. | Hire | Ask |
| `RECRUIT` | Opposing-seat Day action: pay 2 Supplies for a listed specialist at a problem card where that seat has a holding and a support vacancy. | Recruit | Call In |
| `POWER` | An opposing-seat figure in a problem card's one power slot. It carries Strain, one local intervention per Night, a Drive and an anchor, and breaks at Strain 3. A defending seat may also have one (its lead character). | Power | Fixture (World pieces only; the crew's, Mara, is printed simply as one of the friends) |
| `DEMOBILIZE` | Opposing-seat Day action: pay 1 Supply to remove one of your own `POWER` pieces at zero Strain. | Demobilize | Stand Down |

A game's local name is language only. Renaming never changes the rule in the second column; the web table and build tools keep the engine reference as their internal name.

Recorded 27 November 2026 from the TOWS card mechanics pass; the TOWS names for `QUEUE` through `HOLD` were added in the RC1 cleanup the same day. `FINALE` was added for the TOWS RC2 set. Licensed CC BY 4.0, like the other neutral rules text.
