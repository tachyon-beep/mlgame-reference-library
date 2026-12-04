# Main Street on paper: two evenings played with dice

**28 November to 4 December 2026. Working note, not a rules text.** Call C6 asked for a paper game of The Meeting About Saturday with three starter Circles, and a recruitment contest. Both were played with the two issued starter teams, renamed and with no number changed.

**Parents.** Setting: Bellweather Basin setting bible, lore serial 0001. Engine: the Skirmish text edition in `engines/skirmish/`, which has no serial yet.

**How it was played.** One game of each evening is written out roll by roll (`meeting-log-seed286.txt`, `recruit-log-seed2006.txt`). So that the result would not rest on one lucky game, each evening was then played 300 times for every combination of a few simple ways to play (`meeting-sweep.txt`, `recruit-sweep.txt`). The dice are seeded, so every game can be replayed. The figures are from the scripts as corrected after five rounds of review on 4 December. The second round mattered most: the starter firearms' extra hits (And Another Thing) had been left out, and putting them in made evenings shorter and harsher. The two scripts are bookkeeping for a paper game. They are not the engine and prove nothing about it.

## What was played, and what was left out

Played as printed, by rule ID: setup and deployment for each encounter, priority, alternating activations with two slots, ranged attacks with range bands, variable hits on the two starter firearms (all placed on the person spoken to), stray hits on someone In Conversation with the target, aiming, suppression on a hit (`m.shot_pin`), strength against resistance (`m.impact_wound`), protection, the wound reserve and injury die (`m.impact_damage`), the supply die and check, charges and contact attacks with replies, the finishing action, nearby-casualty panic and rally, collective morale and flight with a commander's and deputy's cover, end-of-round recovery with a helper, the meeting's alert and drift rules (`m.parley_alert`, `m.parley_reposition`), and the ask-or-turn action (`m.scenario_convert_bystander`).

Left out, so every number below is indicative only:

- No terrain, cover, facing or elevation. The street was flat and open. This matters most: half of Main Street's readings are about who can see what.
- No Tonight cards and no skills.
- Extra hits are never spread to people standing near the target, stray hits along the line of a Line are not checked, and a Rattled person who is In Conversation does not try to get away.
- A speaker always addresses the nearest person on another side. The composure test to pick someone farther was never used.
- Only two starter teams are issued, so the third Circle at the meeting (the Wednesday supper) used the library's sheet. List F has no starter team yet.
- Each Lead followed one of three plain habits. That is a search over a handful of lines, not over all play.
- Four readings of mine where the text is silent or could go either way: a person who has been alerted at the meeting is readied every round after; the paper game stops after twelve rounds; in the recruitment contest the morale test is taken against the starting four, with neighbors who joined counted among those down; and someone who goes home after a failed flight check does not make the people beside them test for being Rattled, because `m.flight_checks` counts them as casualties "for scenario purposes" and I read that as the scenario's count, not the battle procedure.

## The Meeting About Saturday

Three Leads sit within 6 inches of the center. Everyone else is at least 12 inches from every Lead and has no idea anything is happening. Each Lead either waits until someone else starts, speaks up from where they sit, or walks over for a word.

**What the played game looked like (seed 286).** The supper's Lead speaks up first, to the library's Lead. The Crew's Lead answers the supper's Lead, the Line comes with And Another Thing, and the supper's Lead is at the Window before the first round is over. In round 2 the Crew's Lead and the library's Lead go at each other. The Crew's Lead is Talked Around with nobody near enough to stand at their elbow, and drifts to the Window. Two Circles have now lost their Lead, both fail their Calling It a Night test, and their people start going home, most of them without ever learning there had been words. The street only wakes in round 3, when the library's Lead steps toward the people who are left. The library has Saturday after round 5 with all six still out. The Crew has three at the Window and three gone home. The supper has one and five. The Circle that was spoken to first, and had not said a word until then, is the one that stayed.

**What 300 games of each line showed.**

| Finding | The numbers |
|---|---|
| If every Lead waits, nothing ever happens | 300 of 300 games still going at round twelve, with nobody spoken to. The encounter prints no clock. |
| The one who speaks first does worst | A Lead who alone speaks up wins 8 to 18 games in 300. Each Lead who waited wins 36 to 65. |
| Walking over is worse than speaking up | A Lead who alone walks over wins 2 to 7 in 300. They are In Conversation with one Lead while the third speaks to them freely. |
| Waiting is the best reply once somebody else is loud | Against at least one loud Lead, waiting beats speaking up in all 15 rows. When nobody else is loud it depends on the Circle, and if both others wait, waiting wins nothing at all. No single line is best against everything. |
| Most often nobody gets Saturday | Between four and five games in ten end with the street empty or the last Lead gone. One or two in ten were still going at round twelve. |
| People leave by going home more than by the Window | Per Circle of six: about two at the Window and two or three gone home. Every Circle has people at the Window in the average game. |
| Once a voice is raised, nearly everyone ends up in it | About thirteen of the fifteen who start unaware are drawn in. If all three Leads only walk over, about five are. |

**What that says about the design.**

- The evening has the shape the reading wanted. It is polite until somebody raises their voice, the person who does it pays for it, and yet if nobody does, nobody gets Saturday. That came from the printed rules with no number touched.
- "You win by staying" holds. The usual way to win is that the other Circles' people go home.
- The 12-inch deployment rule and the 12-inch hearing rule fit each other. The first words between the Leads are private. It takes a step toward someone, or a few rounds of drift, before the street hears.
- The Crew's way cost them nothing measurable here, and in the played game it never got the chance: nobody was near enough to their Lead. Standing at a friend's elbow only works for people who were already close, which the meeting's deployment forbids at the start. That needs cover and facing on the board before it means anything.
- The no-clock result is a real gap for a paper or ML game. The printed answer is the moderator, who may add a Circle or send people to break up the meeting (`m.multiplayer_moderator`). A game that wants a clock has to get it from that rule or from a campaign's reasons to act, never from a new rule.

## The recruitment contest ("Who's Coming Saturday")

Four from each Circle at opposite ends of the street, and twelve neighbors in the middle who belong to nobody. Anyone within 3 inches may Ask: a Clout test, and the neighbor comes along. Asking someone who is already with the other Circle needs the Clout test and then the neighbor fails a Will test, which friends within 3 inches make easier to pass. A neighbor who holds gets to say so on the spot.

**What the played game looked like (seed 2006).** Three rounds of walking up to people and asking, with hardly a cross word. By round 4 all twelve neighbors have come along with one Circle or the other. In the same round the library starts asking the Crew's neighbors to come across instead. One holds and says so, and the library volunteer who asked is at the Window. The same neighbor is asked again by a second volunteer and crosses the street, and that volunteer is at the Window too before the round is out. The library fails its Calling It a Night test and its people go home over rounds 5 and 6, the neighbor who crossed among them. The Crew are the ones still out after round 6, with all four of their own and three neighbors beside them. Five people are at the Window, three of them neighbors, and eight went home, six of them neighbors.

**What 300 games of each line showed.**

| Finding | The numbers |
|---|---|
| Asking while the other Circle just talks loses | If neither asks, the Crew win 127 and the library 168. A Circle that asks while the other only speaks up drops to 97 (Crew) or 125 (library) wins in 300. If both ask it is 127 against 153. |
| Trying to turn people costs the one who tries | A Circle that goes after the other's neighbors wins fewer games than the same Circle just asking, wherever the other Circle has neighbors to go after. |
| Both Circles asking fills the street | Every neighbor is asked. Each Circle ends with about two still beside it. |
| Changing sides is rare | Between zero and one neighbor per game, even when both Circles try for it. |
| The more people are brought out, the more end at the Window | With nobody asking, about two people end at the Window and three go home. With both Circles asking, five or six and nearly nine. |

**What that says about the design.**

- The opening does feel like the recruitment game the mock-up compared it to: two or three rounds of walking a street and asking people. After that it is the same evening as any other.
- Turning someone back is too hard to be a habit. The Clout test, then a Will test with friends helping, then a free reply if it fails, is three chances for it not to work. It will be a moment in a game, not a way to play.
- Bringing people out does not help a Circle stay, and the walking and asking costs rounds in which the other Circle is already talking. Under my reading of the morale test it hurts further, because every neighbor who is Talked Around counts against a starting four. If the test should be taken against the larger number, that changes this result, and it is a question for the engine's owner.
- **The mechanic lands on the neighbors.** They have the weakest numbers and no Reason, and they are asked by both Circles. With both Circles asking, about a third of the neighbors end at the Window (3.8 of 12) against about a fifth of the people who came with a Circle (1.8 of 8). The Circles' own people are likelier to go home instead. That is the setting's own point about the cost of being asked. It is also exactly where the bible's limits bite: harm spread and not concentrated, and the town never to blame. Any card text for this evening needs the tone review before it is shown.

## What goes where

| Finding | Kind | Goes to |
|---|---|---|
| The meeting has no clock if every Lead waits | Engine reading | The engine's owner, as a question: is the moderator's intervention the intended answer? No change proposed. |
| Is morale in the recruitment contest tested against the starting four or the current number? | Engine reading | The engine's owner. |
| Does an alerted unit ready every round after? | Engine reading | The engine's owner. |
| Does a unit removed by a failed flight check trigger the nearby-casualty panic test? | Engine reading | The engine's owner. |
| List F and the other lists have no starter team | Game data | This lane, after the engine says what a game may author. |
| Neighbors carry most of the cost in the recruitment contest | Tone | The setting's owner, with the card text when there is some. |
| The first to raise a voice does worst, and somebody still has to | Design | The design wiki: a three-sided start where acting first is costly and nobody acting is worst for all. |

No setting gap came up. Nothing here needs a fact the bible does not already have.

## What this does not show

It does not show the game is balanced, or fun at a table. It shows that two evenings play through on the printed rules with renamed teams, that the readings hold up when the dice are real, and that in a small search no single line of play wins everything. The next useful step is the same two evenings on the real street map, with cover and facing, since that is where the Crew's way and "who can see this" live.
