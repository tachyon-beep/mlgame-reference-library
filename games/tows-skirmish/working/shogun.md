# How much would Main Street actually resemble *Shogun*?

**Short answer: partly, and not for the reason the mock-up gives.** The mock-up says the *Shogun* feel comes from the patrol procedure (Usual Rounds). That covers the wandering. The engine also prints two encounters that sit much closer to what *Shogun* was about, and the mock-up does not mention either. The heart of *Shogun*, a world of dozens of people who run themselves, is not something this engine gives.

*Shogun* is someone else's game. It is used here as a touchstone for feel only. Nothing of its names, map, characters or rules is to be copied.

## 1. What *Shogun* was

I had web access. Most review pages returned empty, so the facts rest on three sources that did load: a Gamebase 64 feature that quotes the ZZAP!64 review, the MobyGames entry with two player reviews, and a 2024 PC Gamer retrospective.

| Fact | Status | Source |
|---|---|---|
| 1986, 8-bit home computers and DOS, based on the Clavell novel | Verified | GB64, MobyGames |
| You pick one of about forty characters and play only that one. Classes include nobles, samurai, peasants and servants, bandits, priests. Each has its own ambition, intelligence, strength and attitude | Verified | GB64 |
| You walk a flick-screen world with a joystick. An icon bar gives Take, Give, Examine, Order, Befriend, Attack, Yield, Pause, Save/Load | Verified | GB64 |
| The other characters act on their own. They roam, pick up and drop things, fight, ally and change loyalty. A scrolling message strip reports who attacked or joined whom | Verified, in outline | MobyGames reviews, PC Gamer, GB64 |
| Followers are won by fighting someone until they yield, by gifts or money, or by friendliness | Verified | GB64 |
| A follower takes up to two orders at a time (guard, protect, scout, attack) and often wants paying. Followers can leave you for someone else | Verified | GB64, MobyGames, PC Gamer |
| Objects: food raises strength, money buys cooperation, a few special items are needed for the ending | Verified, thinly | GB64, MobyGames |
| Win: gather a set number of followers, then complete a final quest. A rival can get there first; you may pledge to them or carry on | Verified, number disputed | GB64 says 20; PC Gamer reports about 30, second-hand |
| Feel: atmospheric, aimless, hard to read. ZZAP!64 gave 71% and called it monotonous. PC Gamer: like sitting in on "an intense discussion in a language you don't fully understand" | Verified | GB64, PC Gamer |
| Publisher: Virgin Games on C64 and Amstrad; MobyGames and Home of the Underdogs credit Mastertronic | Conflicting | Probably the later budget and DOS release |
| How the other characters decide what to do | Unverified | No source describes it |

So *Shogun* was a one-avatar game in a self-running crowd. You gathered people one at a time, they could drift off again, and most of what happened was reported to you rather than done by you.

## 2. Feature by feature against the engine

| *Shogun* feature | What the engine gives | Verdict |
|---|---|---|
| People wander on their own before you meet them | Patrol units. Each is drawn at random from a shuffled pool and can act several times a round. Both players roll a D6 and the higher roller moves it; on a tie a direction die sets the facing (`m.patrol_draw`, `m.patrol_move`) | **Directly**, in patrol encounters only, and only for the defender's units |
| They notice you only when you come near | 2D6 detection distance, then a D6 per observer, harder in cover. Walking into contact is noticed at once (`m.patrol_detect`, `m.patrol_contact`) | **Directly** |
| Being noticed changes everything | Local alert, then the general alarm. Every patrol unit gets a ready marker and normal play starts (`m.patrol_mark`, `m.alarm_marker`, `m.alarm_transition`) | **Directly**, but it is one-way. In *Shogun* the world never stopped wandering |
| Unaligned people standing about | The crowd encounter: D6+6 bystanders, outside both crews. They drift by direction die in the final phase and react on a D6 to nearby actions: answer back, do nothing, or panic (`m.crowd_deploy_bystander`, `m.crowd_drift`, `m.crowd_reaction`) | **Directly**, in that one encounter. The mock-up's line that neutral townspeople are "a third party the rules don't have" is wrong |
| Winning someone over to follow you | The recruitment contest: twelve unaffiliated recruits on the board. A standing unit within 3 inches spends an action and tests command; on a pass the recruit joins its side (`m.scenario_convert_bystander`) | **Directly**, in that one encounter |
| Followers changing loyalty | Same rule. An opposing recruit that fails its resolve check switches sides and "can change sides repeatedly". A recruit that passes gets a free ranged attack on the asker | **Directly**, recruits only. Roster members never defect on the board |
| Fight until they yield, then they follow | Captives. Only a side left alone on the field checks, on 2D6 plus opposing removals, 13+ (`m.custody_check`). The captive is held, exchanged, rescued or sold; it never fights for the holder | **Campaign scale only**, and it is custody, not allegiance |
| Gifts and bribes | Currency hires a unit for one battle (`m.hire_contract_duration`). Holdings and assistance tables grant recruits. A free contractor leaves if the commander fails a command check at round end (`m.assistance_hire_flight`) | **Campaign scale only**. Nothing is handed over on the board |
| Giving a follower orders | You already control every piece on your side. Command group activation is the nearest thing | **Not given** as a distinct act |
| A piece acting outside its owner's will | Panic's compulsory cover move (`m.panic_move`). Unstable control: on a D6 of 3–4 an opponent runs the unit for one activation (`m.unstable_activation`). An ability that compels an enemy to make a ranged attack (`m.ability_compel_shot`). The optional independent unit, run by the higher roller each round and hostile to everyone (`m.complication_control`) | **Directly**, in small doses |
| Following someone around | An optional private objective: a unit spends both slots to stay within 12 inches of one opposing unit, for D6 standing if still following at the end (`m.private_follow_target`) | **Directly**, as an objective, not as allegiance |
| Many factions at once | Priority for three or more sides (`m.priority_multiple`) and the multiplayer encounters | **Directly**, a handful of sides, not forty individuals |
| One avatar, chosen from a cast | You run a whole Circle | **Not given**. Presentation can lean on the Lead; the rules cannot |
| Food and money picked up | Objective containers and supply caches | **Through presentation**, loosely |
| The message strip | Nothing in the rules. The patrol draw produces news the players did not choose | **Through presentation** |
| Win at a follower count | A side wins by being the one still on the board. The recruitment contest pays D3 × 10 currency per recruit controlled at the end, but is still won by presence (`m.recruit_result`, `m.recruit_resources`) | **Not given** as a win. Followers are a means and a payout |
| A rival wins first; pledge or carry on | Elect to fail the morale test, or withdraw the whole side | **Through presentation**, weakly |
| Dead characters return in another class | Nothing | **Not given** |

## 3. Conclusion

**Where it would feel like *Shogun*.**

- The opening of a patrol evening. People drift, neither player fully chooses where, and you slip between them. This is the mock-up's claim and it holds.
- The recruitment contest. Walk up to someone unattached, ask, and they are yours next round. Ask the other side's recruit and they may turn, or answer back. They can be turned again. This is the closest thing in the engine to *Shogun*'s follower game, and it is social already.
- The crowd encounter. A street of people who belong to nobody, wander by die, and may snap, freeze or bolt when something happens near them. A side wins only if no more than half of them were removed or panicked.
- Small losses of control: Rattled, the unstable condition, the compelled attack.
- Across a season: Helping Out (captives), Ask and Call In, and a contractor who walks off when the Lead fails a check.

**Where it would not.**

- You play a group, not a person among forty.
- The self-running world lasts only until the alarm, or exists only in two specific encounters. Everywhere else every piece has an owner.
- Nobody on a roster changes sides during a game. Befriending is not a general verb. It exists in one encounter.
- The game is won by staying, not by gathering.
- *Shogun* ran continuously, without turns, and showed the player little of its workings. This engine is turn-based, dice-driven and prints its procedures. The two differ in pacing and in how much the player can see.

**What brings the resemblance out most, inside the rules.**

1. Feature the recruitment contest and the crowd encounter alongside the patrol encounter. All three are printed encounters. The mock-up's "Trimmed" entry on neutral townspeople, and its rejected approach 3, should be corrected to say so.
2. Use multi-side games under framing 3, so several Circles are working the same street.
3. Present the patrol draw, bystander reactions and recruit switches as a running line of local news.
4. Show recruits and bystanders as plain townspeople until a side has asked them.
5. Put the Lead at the center of the telling. The rules stay symmetric.

**One caution.** In the crowd encounter a bystander's reaction on 1–2 is a ranged action at the nearest unit, and a bystander at zero reserve is removed with no injury roll. Both need a reading before that encounter is used, and that is another agent's piece.

## Unsure / could not verify

- The follower target in *Shogun*: 20 (ZZAP!64 via GB64) or about 30 (PC Gamer, second-hand).
- Virgin Games against Mastertronic as publisher, by platform.
- How *Shogun*'s characters chose their actions. No source said.
- The original manual and four magazine review pages did not load. Nothing above is from the manual.
- Whether the crowd encounter's referee-run extra side (`m.crowd_extra_side`) is usable without a referee. The text marks it optional and leaves arrival and victory undefined.
- `m.patrol_detect` carries a qualified ruling on facing that the text does not settle.
- I did not read every multiplayer encounter, so "a handful of sides" is a summary, not a count.
