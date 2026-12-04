# Office politics on the skirmish engine: fit sprint

**Brainstorm, 4 December 2026 · working title *Floor Twelve* · not a game yet.** A short fit check of John's second skirmish idea, run with the setting-onto-engine method. Nothing here changes a rule, a number or a table of the engine, and nothing here proposes a change to Main Street or any other game.

## Verdict

**It fits, cleanly, and with fewer strains than Main Street.** The skirmish engine is adversarial and so is this setting, so almost nothing needs squinting. The engine already has a cheap way to say "you can't do your own work right now" (the incapacitated state), and two of its printed encounters score exactly the thing John wants to deny the other side: getting your own stuff done.

**The real risk runs the other way.** Because the fit is so easy, the game can slide into "a gang fight in an office" with the nouns swapped. The way out is to lead with the encounters where work is the score (container collection and the defended marker), not the open fight. Details are under *The reskin test*.

**No engine blockers found.** Two open questions are listed at the end; neither needs a rule change.

## What engine text this was fitted against

The skirmish engine has no serialised clean rulebook yet (no engine serial, unlike Docket 0001). This sprint used:

- the clean Skirmish book in the library, `engines/skirmish/rules/neutral/reference-library/skirmish/`, which follows source compilation revision 7.03;
- the mechanic register `engines/skirmish/rules/neutral/mechanics.json` (2,388 entries), cited below by `m.` ID;
- the sample-faction catalogue, `sample-factions/team-catalogue.json`, Skirmish text edition `SK-0556f6c1a0a2`.

All at library `main` commit `ec1eecc`. When the engine gets a serial, the IDs below should be re-checked against it.

## The brief and the invariants

- **Goal:** don't remove the other side. Tie their staff up in distractions until they can't work on their own stuff.
- **Tone:** more openly adversarial than TOWS (setting off the fire alarm near their desk), but still petty. Nobody is hurt. The harm ceiling is a bad week, a transfer, or quitting.
- **Invariants:** every rule maps, including combat; numbers, tables and endings are fixed; names and presentation are free.

## First half: bending the concept

**Gained**

- **Departments as sides.** Sales against Marketing, or three or four departments on one floor for the multiplayer encounters. Every side has the same tools.
- **A floor plan.** Cubicle rows, the kitchenette, the copy room, the glass conference room, a stairwell, the corner offices one level up.
- **A season.** A quarter of working days, with budgets, reviews and headcount, to carry the campaign rules.

**Gave up**

- **A single villain.** There is no evil boss side. Upper management is weather, not a player (see *Who the sides are*).
- **Anything that really hurts someone.** The fire alarm is a nuisance, not arson.
- **Era detail.** "Corporate America" is enough for a sprint. Whether it's 1999 cubicles or 2020s open plan changes the names of the ranged channels, not the rules. That's John's call.

**Did the native subject have to be added?** No. Every combat rule reads as an interruption, a request or a stunt. The setting is adversarial enough that the reading is barely a stretch.

## Working back from the ending

| Encounter | Fixed rule | What it means here |
|---|---|---|
| Open presence | Side with any unit on the board wins; an incapacitated unit counts as present (`m.presence_end`, `m.presence_result`). | **Face time.** The last department with anyone visibly at a desk wins, even if that person is buried and hasn't done real work in an hour. The game rewards being seen at your desk, not working. That's the satire, and it's printed. |
| Container collection | More secured containers wins (`m.container_victory`). | **Deliverables.** Each box is a piece of finished work carried to your side. This is the encounter John's goal describes: you win by stopping them shipping. |
| Defended marker | Incapacitated units count for ending but not for winning; the marker's state decides (`m.relic_end`). | **The launch.** A desk full of swamped people can't defend the deck going out on Friday. |
| Commander meeting | Last side wins only if its commander is on the board and not incapacitated (`m.conference_result`). | **The budget meeting.** If your manager has been dragged into something else, nobody gets the money. |

So the game is about **who can still get their own work done**. Three fixed rules carry it:

- **Wound reserve is Bandwidth.** Every hit spends some.
- **Incapacitated is Swamped.** At their desk, still counting as present, unable to do anything of their own. A teammate within 1 inch can cover for them and add a die to their recovery (`m.recovery_assist`).
- **The finishing action is "Got a Minute?"** (`m.finish_injured`). Adjacent, one slot, no roll: you walk a swamped colleague into the glass conference room and they're out of the evening. It is the only way to take someone off the floor on purpose.

## Second half: the carrying idea

**An attack is something put on someone's plate that they now have to deal with before their own work.**

| Step in the rules | Reading |
|---|---|
| Ranged attack | **Send It Over.** An email, a call, a shout across the cubicles. |
| Suppression on any ranged hit (`m.shot_pin`) | **Pinged.** You stopped to look, whatever it was. |
| Strength against resistance | **Urgency against Focus.** |
| Protection check | **A Reason to Say No.** "I'm heads-down on the Henderson account." |
| Damage against reserve | **Bandwidth** drops. |
| Injury die: minor / severe / removal (`m.recovery_outcome`) | **Quick Favor** / **Swamped** / **Pulled Into a Meeting** |

Rules that land almost too well:

- **A minor injury lowers resistance by one; zero resistance removes the unit** (`m.recovery_outcome`). "Since you already helped with the last one..." Each small favor makes the next ask easier, and enough of them and you're gone.
- **You can't move within 1 inch of an enemy unless you end in contact.** You can't walk past someone's desk without getting stopped.
- **Engagement.** **Cornered at the Water Cooler.** Neither of you can deal with anyone else until it ends, and **I Have a Hard Stop** (withdrawal) gives them a parting shot.
- **Nobody Around** (`m.isolation_event`): a unit with no one of either side within 8 inches rolls; on a 1 a heavy hit that can remove it, on 2–3 nothing, on 4–5 one action. **The empty pod.** Sit alone and anything can land on you. This is in the container encounter, the one that scores work.

### The fire alarm

John's example has a printed home, more than one:

| Rule | What it does | Reading |
|---|---|---|
| A profile that swaps injury for panic (`m.property_panic_instead_of_injury`) | No injury roll; a panic test at −2, and on failure an immediate compulsory move to cover | **Pull the Fire Alarm.** Nobody is hurt, everyone near it files out to the stairwell. |
| Area panic ability (`m.ability_area_panic`) | Every enemy within 3 inches tests panic at −1; failures move to shelter at once | **Near Their Desk.** The 3-inch radius is the "near their desk" part. |
| Patrol alarm (`m.alarm_noise`) | After a ranged attack in a patrol encounter, 2D6 + strength (+2 for an area profile), 10 or more raises the general alarm | **Facilities Notices.** Loud stunts bring building management. A quiet profile skips the roll. |
| Smoke fixture (`m.terrain_smoke_vent`) | Sight blocked within 6 inches of an active vent until the next round's final phase | **Burnt Popcorn** in the kitchenette microwave. |
| Burning condition (`m.burn_condition_*`) | Small hit each activation, then a random 2D6-inch move; friends within 1 inch help clear it | **It's on Fire.** An escalation: they run around the floor putting it out, and teammates at their elbow help. |

Panic is **Flustered** (off to the restroom to regroup); rally is **Back at It**.

### Other families

| Rule family | Reading |
|---|---|
| Facing and vision arc | **Attention.** You can only hand something to someone you're looking at. |
| Cover · take cover | **Cubicle walls** · **Headphones On** |
| Elevation | **The mezzanine / the corner offices.** Being seen from above. |
| Charge (two slots, extra D3 inches, free fight) | **Swing By Their Desk** |
| Aim · reload · supply check | **Draft It Carefully** · **Find a New Excuse** · **Excuse Wears Thin** |
| Stand from suppression | **Get Back to It** |
| Collective morale and flight (`m.side_morale_test`, `m.flight_checks`) | **The team packs it in.** Once failed, everyone tests each round or **Logs Off Early.** |
| Command group activation | **"Can you two grab this?"** |
| Displacement · radial push | **Can You Swing By?** · **Pushing the Mail Cart Through** |
| Binding | **Looped In.** You've been cc'd. |
| Gas | **The Fish in the Microwave.** |
| Darkness · power control | **The motion-sensor lights** · **IT outage** |
| Silent attack | **A Quiet Word With Their Boss.** No alarm roll. |
| Falls | **Tripped on a Cable in Front of the VP.** |
| Doors, locks | **Badge access.** |

### Traits

Movement **Pace** · Contact accuracy **In Person** · Ranged accuracy **Reach** · Strength **Urgency** · Resistance **Focus** · Wound reserve **Bandwidth** · Reflex **Reflexes** · Attack count **Asks** · Command **Seniority** · Composure **Cool** · Resolve **Conviction** · Reasoning **Savvy**

Roles: **Manager** (commander), **Team Lead** (deputy), **Staff** (line member), **Intern** (trainee).

## Presentation

- **The conference room is the board edge.** Removed staff go to a glass-walled room drawn at the edge of the floor, visible, in a meeting, out for the evening. That's the equivalent of Main Street's Window and it works for the same reason: nobody vanishes, they're just not available.
- **Fled is different.** A piece that failed a flight check **logged off early** and leaves the board.
- **Swamped pieces stay at their desk**, drawn with a stack of paper or a red phone light.

| Engine state | Counts as present | Shown as |
|---|---|---|
| Suppressed | Yes | **Pinged** |
| Incapacitated | Yes | **Swamped** |
| Removed as casualty | No | **In the conference room** |
| Fled | No | **Logged off** |

## Who the sides are

**Recommended: departments against departments, symmetric.** It's what John described and it uses every encounter as printed, including three- and four-way meetings.

**Considered:**

- **Management as an antagonist side.** Rejected. The engine is symmetric, and a boss side would just be the old game's monsters.
- **The reorg as the quiet beneficiary.** Kept as presentation only, like Main Street's station. Every person stuck in the conference room is billable to nobody. A campaign sheet could keep a running "meetings attended" count with no effect. Optional.
- **Teams inside one department.** Plays the same; changes only the names.

## Zero-change starter set

The two issued sample teams, renamed. Traits, items, skills and the 460-credit totals are untouched (checked against `team-catalogue.json`).

**Sales** (Sample Faction 1)

| Role | Traits | Has |
|---|---|---|
| Manager | 5″ 3+ 4+ 3 3 2 4+ 2 4+ 6+ 5+ 6+ | "Quick Question" (long burst item), "Got a Sec?" (sidearm), knows who stays late (low-light goggles), a Reason · command skill |
| Team Lead | 5″ 4+ 3+ 3 3 2 4+ 2 5+ 6+ 7+ 7+ | "Quick Question", "Got a Sec?", a Reason · contact skill |
| Staff ×3 | 5″ 4+ 4+ 3 3 1 4+ 1 7+ 7+ 7+ 7+ | "Quick Question", a Reason (one also has "Got a Sec?") |
| Intern | 6″ 5+ 5+ 3 3 1 3+ 1 8+ 8+ 8+ 9+ | "Got a Sec?" |

**Marketing** (Sample Faction 2)

| Role | Traits | Has |
|---|---|---|
| Manager | 5″ 3+ 3+ 3 3 2 3+ 2 6+ 6+ 5+ 6+ | "Per My Last Email" (long burst options), a Reason · mobility skill |
| Team Lead | 5″ 3+ 3+ 3 3 2 4+ 2 7+ 6+ 6+ 6+ | "Per My Last Email", a Reason · ranged skill |
| Staff ×3 | 5″ 4+ 4+ 3 3 1 4+ 1 7+ 6+ 7+ 7+ | "Per My Last Email", a Reason |
| Intern | 6″ 5+ 5+ 3 3 1 3+ 1 9+ 7+ 8+ 8+ | "Got a Sec?" |

Trait order is the table above: Pace, In Person, Reach, Urgency, Focus, Bandwidth, Reflexes, Asks, Seniority, Cool, Conviction, Savvy. A Reason is the light area armour item.

## One round, real dice

Open presence. Round two. A Marketing Staffer was Swamped last round and is at his desk. A Sales Staffer is within 1 inch of him. Marketing's Team Lead is 7 inches from that Sales Staffer. Dice were rolled for this write-up.

1. **Priority.** Sales 1, Marketing 4. Marketing goes first.
2. **Marketing Team Lead.** He wants to stop Sales walking his colleague into a meeting, so he Sends It Over to the Sales Staffer. Short range, +1: Reach 3+ becomes 2+. He rolls 6 and it lands; the Staffer is **Pinged** whatever follows. Urgency 3 against Focus 3 needs 4+; he rolls 1. No Bandwidth lost. His second slot walks him 5 inches toward his Swamped teammate, to cover for him at the end of the round.
3. **Sales Staffer.** Being Pinged costs him one slot: he **Gets Back to It** (stand, `m.suppressed_stand`). His other slot is **"Got a Minute?"**: one slot, no roll, and the Marketing Staffer is in the conference room. Pinging him only slowed him down. Marketing needed Bandwidth off him, and the 1 didn't give it.
4. **Nearby panic** (`m.panic_nearby`). The Team Lead is now 2 inches from where his teammate was taken. 2D6 against Cool 6+, with no other upright friend within 3 inches: he rolls 1 and 3, a 4. **Flustered.** He makes the compulsory move straight to cover, behind the copy room wall.
5. **End of round.** Marketing tests collective morale: D6 plus one down, against six. They roll 5: total 6, not over 6. They hold, barely. The Team Lead rallies: 6 and 3, a 9 against 6+. **Back at It.**

Every step uses a rule the Skirmish book prints. Nobody was hurt. One person is in a meeting they didn't ask for, and another spent his turn hiding by the copier.

## The reskin test

Read back, the round above is closer to the source game than Main Street's sample round is. That's the honest cost of an adversarial setting: the old game shows through. Three things keep it different:

1. **Lead with the work-scoring encounters.** Container collection (**Q4 Deliverables**) and the defended marker (**Friday's Launch**) make "can they still do their own work?" the score. Open presence is the weakest showcase because it rewards face time; that's funny once, not as the default.
2. **Nobody is removed by force.** The only deliberate removal is "Got a Minute?", and the conference room keeps them visible.
3. **The fire alarm is a panic tool, not damage.** The signature stunts move people and tie them up without spending Bandwidth. That's the opposite of what the source game's big weapons are for.

## Where it strains

- **Face time wins open presence.** It's satire if the table leans into it, a bug if it doesn't. Recommend it isn't the flagship encounter.
- **Long ranges and heavy area items.** A 48-inch item reads as a company-wide email; it works, but the biggest templates are the least natural part.
- **Campaign rewards for removals.** Points and experience for putting people in meetings. Reads as "got credit for the meeting". Keep it light.
- **The lasting-results table** needs a pass. Most rows read naturally as career notes (missed a day, lost confidence, now owes favors). Permanent removal is **Took the Package** or **Transferred to the Tulsa Office**, not anything worse. Critical care paid in currency is **HR Gets Involved**. Not yet written row by row.
- **Captives** (`m.custody_check`) read as **Poached Onto Their Project**. Fine, but it's the place the setting is most likely to tip from petty into mean.

## Not covered

- Mapped at rule-family level only, like Main Street's first pass. The 2,388 mechanics are not each named.
- Which rosters can take the area-panic ability and the panic-instead-of-injury profile was not checked. The fire alarm has homes in the rules; whether the starter departments can buy one is open.
- No campaign walk-through, holdings list or tactical-card renames yet.

## Open calls for John

1. **Toy, test or both?** This would be the grid's second setting on the skirmish engine and its first that isn't TOWS. That makes it a good real-engine test (open item (e): fit a concept to an engine it didn't write).
2. **Era.** Late-90s cubicles, or modern open plan? It only changes names and presentation.
3. **Flagship encounter.** Recommend Q4 Deliverables (container collection), not open presence.
4. **Does it need a setting bible?** It's a new setting, so under the library's model it would get a game-agnostic bible of its own before a full game.
