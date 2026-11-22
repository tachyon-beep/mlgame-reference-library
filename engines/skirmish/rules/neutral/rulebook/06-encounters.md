# Chapter VI · Battlefields and encounters

[Contents](README.md)

[Board setup and campaign reward adapters](#topic-325) · [Crew selection and tactical allocations](#topic-326) · [Deployment, reserve arrival and stealth](#topic-327) · [Alarm, home advantage, darkness and containers](#topic-328) · [Optional stationary hazard and reward adapters](#topic-329) · [Points-based walled encounter](#topic-330) · [Five more walled encounter variants](#topic-331) · [Open-board elimination encounter](#topic-337) · [Five more open-board encounter variants](#topic-338) · [Thirteen narrative encounters and moderated alternatives](#topic-344) · [Environmental encounters](#topic-365) · [Twelve campaign-linked encounters](#topic-372) · [Two multiplayer encounter formats](#topic-392) · [Six campaign-linked multiplayer encounter formats](#topic-394) · [Campaign-exit encounter](#topic-404)

For each encounter’s ordered setup, battle events, ending and awards, use [Appendix C · Encounter sequences](appendix-c-encounters.md).

<a id="topic-325"></a>

## Board setup and campaign reward adapters

Use the encounter’s terrain instructions first. For a default walled board, lay the tiles, doors, obstacles and optional passages before placing containers. On an open board, agree how terrain affects movement and sight, then place large structures, obstacles and containers in that order. Identify the campaign before settlement because its rules can replace currency or add a holding to the ordinary awards.

### Specification

<a id="m.scarcity_reward_override"></a>

#### Replace late-phase currency awards

**When** — At scenario reward resolution  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Playing a scenario in the late phase of the changing-resource campaign.

**Result** — Ignore scenario currency awards. Each side gains one ration per enemy unit it removed as casualties. The winning side gains one salvage roll. Each claimed loot marker or loot container earns its claiming side a further salvage roll.

**Exceptions and limits**

- The replacement applies to this campaign phase. The scenario’s experience and standing awards retain their ordinary treatment.

**Related rules** — [Switch to late resource rules](03-campaigns.md#m.scarcity_open_late_phase) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Salvage balance](appendix-a-glossary.md#r.salvage_balance) · [Scenario](appendix-a-glossary.md#t.scenario) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Settle earned scenario rewards for the campaign in play](03-campaigns.md#m.scenario_campaign_settlement)

`m.scarcity_reward_override` · Source pp. 325, 329

<a id="m.tile_place"></a>

#### Assemble the walled board

**When** — During default tile-based setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario calls for a walled tile board.

**Choice** — Choose a walled tile with 12-inch sides and its position on the board.

**Result** — The defender places the first tile, or the roll-off winner does if neither side defends. Alternate until the scenario’s tile maximum is reached. After the first tile, at least 6 inches of one edge must touch an existing tile.

**Exceptions and limits**

- Scenario-specific layout instructions can constrain placement further.

**Related rules** — [Tile adjacent](appendix-a-glossary.md#r.tile_adjacent) · [Scenario](appendix-a-glossary.md#t.scenario) · [Walled tile](appendix-a-glossary.md#t.board_tile)

`m.tile_place` · Source pp. 325

<a id="m.tile_place_doors"></a>

#### Place doors and controls

**When** — After laying tiles.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the default walled layout.

**Choice** — Beginning with the defender, or the roll-off winner if there is no defender, participants place doors and optional controls.

**Result** — After at least three doors are present either participant may stop. The other may then add one final door.

**Related rules** — [Assemble the walled board](06-encounters.md#m.tile_place) · [Set a passage state](01-battle.md#m.door_state)

`m.tile_place_doors` · Source pp. 325

<a id="m.tile_place_obstacles"></a>

#### Place obstacles and connecting passages

**When** — After tile doors and before containers.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the default walled layout.

**Choice** — Alternate placements, defender first or roll-off winner first. Each participant may subsequently place one connecting passage.

**Check** — The text specifies D6 obstacles and caps each participant at three.

**Result** — Place the obstacles anywhere on the board, then place any chosen passages.

**Exceptions and limits**

- The text does not expressly assign the D6 to the group or to each participant. Record the convention if this affects setup.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place doors and controls](06-encounters.md#m.tile_place_doors) · [Place default containers](06-encounters.md#m.default_containers)

`m.tile_place_obstacles` · Source pp. 325

<a id="m.default_containers"></a>

#### Place default containers

**When** — After other board terrain is set up.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario gives no special placement for containers.

**Choice** — Each participant selects a position more than 6 inches from every board edge.

**Check** — Roll off for first placement.

**Result** — Beginning with the roll-off winner, each participant places one container at its selected position.

**Exceptions and limits**

- The general description gives a minimum of two containers on a battlefield. Scenarios may specify their own placements or additional containers.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.default_containers` · Source pp. 325, 328

<a id="m.terrain_open_board"></a>

#### Set up the open board

**When** — Before deployment on the default open board.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario uses the standard open-board setup.

**Choice** — Use a roughly 48-inch square board or vary its size. Agree which features hinder movement, are hazardous or are impassable.

**Result** — Place structures anywhere on the board, then place small obstacles anywhere on it in a second pass. For each pass begin with the defender, or the roll-off winner when no side defends. Alternate placements. When one participant stops, the other may place one final piece in that pass.

**Exceptions and limits**

- Small obstacles measure at most 2 inches both vertically and across. The printed structure definition requires more than 2 inches in both dimensions and leaves mixed dimensions unspecified.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Battle](appendix-a-glossary.md#t.battle)

`m.terrain_open_board` · Source pp. 325

<a id="m.site_access_controls"></a>

#### Place paired controls for a lockable passage

**When** — When placing a passage during board setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Optionally place two associated controls, one on each side.

**Check** — Each control must touch the wall and be within 1 inch of that passage.

**Result** — The presence of a control identifies a locked passage. Its controls operate this particular passage.

**Exceptions and limits**

- In an attacker-versus-defender scenario the defending side may operate a locked passage normally. Refer to the passage procedure for opening a lock.

**Related rules** — [Access binding](appendix-a-glossary.md#r.access_binding) · [Access point](appendix-a-glossary.md#t.access_point) · [Place doors and controls](06-encounters.md#m.tile_place_doors) · [Set a passage state](01-battle.md#m.door_state) · [Access a door remotely](01-battle.md#m.door_remote)

`m.site_access_controls` · Source pp. 17, 325

**Procedures specified elsewhere**

[Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Settle earned scenario rewards for the campaign in play](03-campaigns.md#m.scenario_campaign_settlement)

<a id="topic-326"></a>

## Crew selection and tactical allocations

For a chosen crew, select eligible units and their configurations. For a random crew, include each eligible unit once and draw the specified number. The encounter sets the hand size and whether cards are chosen or drawn. Compare the starting crews’ values when an encounter grants extra draws. The separate compensation deck uses the difference between whole-roster ratings.

### Specification

<a id="m.crew_choose"></a>

#### Choose a crew

**When** — During starting crew selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario specifies chosen selection.

**Choice** — Pick available units and one configuration for each selected unit with multiple configurations.

**Result** — When a number is given, select that many. Without a number, the participant may select up to the entire eligible roster.

**Exceptions and limits**

- A scenario can supply a different selection procedure.
- If the required count exceeds the number of eligible units, the general entry gives no reduced count. Use an applicable scenario rule or have the participants resolve the shortfall.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Roster](appendix-a-glossary.md#t.roster) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Crew slots](appendix-a-glossary.md#r.crew_slots) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set) · [Roster membership](appendix-a-glossary.md#r.roster_membership)

`m.crew_choose` · Source pp. 326

<a id="m.crew_sample"></a>

#### Draw a crew

**When** — During starting crew selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario specifies random selection with a count.

**Choice** — Use a random configuration for each eligible unit with multiple configurations.

**Check** — Shuffle one card per eligible unit and deal the requested count.

**Result** — The dealt units and configurations form the starting crew.

**Exceptions and limits**

- Exclude units unable to participate before shuffling.
- If the required count exceeds the number of eligible units, the general entry gives no reduced count. Use an applicable scenario rule or have the participants resolve the shortfall.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Roster](appendix-a-glossary.md#t.roster) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Crew slots](appendix-a-glossary.md#r.crew_slots) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set)

`m.crew_sample` · Source pp. 326

<a id="m.card_hand"></a>

#### Allocate tactical cards

**When** — At scenario setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario grants a card allowance.

**Choice** — When the encounter permits a choice, select from its stated pool. A general-only allowance uses copies from the general deck.

**Check** — When instructed to draw, draw randomly.

**Result** — Allocate the number and selection method set by the scenario for this side. Remove the selected copies from the prepared deck. Cards outside a restricted choice remain available for any subsequent random draws from the eligible deck.

**Related rules** — [Build the tactical deck](06-encounters.md#m.card_deck) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Tactical allocation](appendix-a-glossary.md#r.tactical_allocation) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards)

`m.card_hand` · Source pp. 326

<a id="m.card_deck"></a>

#### Build the tactical deck

**When** — Before tactical selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario uses tactical cards.

**Result** — Include one of each general card and each applicable affiliation card, including eligible additions.

**Exceptions and limits**

- Remove cards restricted to the other board format. Compensation cards form a separate deck.

**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Tactical allocation](appendix-a-glossary.md#r.tactical_allocation) · [Deck card copy](appendix-a-glossary.md#r.deck_card_copy) · [Tactical deck](appendix-a-glossary.md#t.tactical_deck)

`m.card_deck` · Source pp. 326

<a id="m.compensation_draw"></a>

#### Exchange two regular draws

**When** — When taking regular tactical draws.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side’s roster rating is at least 400 currency units below the opposing roster rating, and it has two regular draws available.

**Choice** — Keep the regular draws or exchange two for one draw from the separate compensation deck.

**Check** — Draw the replacement card randomly.

**Result** — Reduce regular draws by two and add one compensation card when the exchange is chosen.

**Exceptions and limits**

- Use roster ratings for this threshold. Scenario bonuses can use starting crew values.

**Related rules** — [Allocate tactical cards](06-encounters.md#m.card_hand) · [Roster](appendix-a-glossary.md#t.roster) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Build the separate compensation deck](06-encounters.md#m.compensation_deck_build)

`m.compensation_draw` · Source pp. 326, 330, 425

<a id="m.compensation_deck_build"></a>

#### Build the separate compensation deck

**When** — When preparing the cards for an eligible lower-rated side.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the special compensation-card list.

**Result** — Shuffle 13 cards separately from the ordinary tactical cards. Include one of each of the first eleven listed profiles and two copies of the final temporary-hire profile. Keep both copies in the pool so each can be drawn and used.

**Exceptions and limits**

- The numbers identify list entries. A replacement draw uses the shuffled deck.

| Field | Value |
| --- | --- |
| profiles in list order | reward after casualty to opposing command unit, extra experience for causing an opposing casualty, temporary market item, temporary training, clear injury absence, start with a minor injury, income per friendly casualty, income if an ally survives, standing for an opposing command casualty, experience for surviving, waive treatment fee, free temporary hire, free temporary hire |


**card ids**

| Field | Value |
| --- | --- |
| 1 | [Reward a designated casualty removed by enemy command](08-tactical-cards.md#m.card_assignee_bounty) |
| 2 | [Increase experience for opposing casualties](08-tactical-cards.md#m.card_bonus_removal_xp) |
| 3 | [Equip a market item with a conditional permanent award](08-tactical-cards.md#m.card_market_loan) |
| 4 | [Reveal temporary skill choices at the first activation](08-tactical-cards.md#m.card_first_training) |
| 5 | [Clear a recovering unit for an optional crew swap](08-tactical-cards.md#m.card_clear_absence) |
| 6 | [Give one opposing unit an initial minor injury](08-tactical-cards.md#m.card_start_injury) |
| 7 | [Grant compensation for lost units](08-tactical-cards.md#m.card_outcome_income) |
| 8 | [Award a single payment for an unremoved survivor](08-tactical-cards.md#m.card_survivor_income) |
| 9 | [Gain standing for a designated unit removing enemy command](08-tactical-cards.md#m.card_command_credit) |
| 10 | [Reward a hidden assignee that survives](08-tactical-cards.md#m.card_survivor_xp) |
| 11 | [Waive the fee for one treatment visit](08-tactical-cards.md#m.card_medical_waiver) |
| 12 | [Add a free contract unit before deployment](08-tactical-cards.md#m.card_hire_allowance) |
| 13 | [Add a free contract unit before deployment](08-tactical-cards.md#m.card_hire_allowance) |


**Related rules** — [Exchange two regular draws](06-encounters.md#m.compensation_draw) · [Build the tactical deck](06-encounters.md#m.card_deck) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Grant compensation for lost units](08-tactical-cards.md#m.card_outcome_income) · [Reward a designated casualty removed by enemy command](08-tactical-cards.md#m.card_assignee_bounty) · [Increase experience for opposing casualties](08-tactical-cards.md#m.card_bonus_removal_xp) · [Equip a market item with a conditional permanent award](08-tactical-cards.md#m.card_market_loan) · [Reveal temporary skill choices at the first activation](08-tactical-cards.md#m.card_first_training) · [Clear a recovering unit for an optional crew swap](08-tactical-cards.md#m.card_clear_absence) · [Give one opposing unit an initial minor injury](08-tactical-cards.md#m.card_start_injury) · [Award a single payment for an unremoved survivor](08-tactical-cards.md#m.card_survivor_income) · [Gain standing for a designated unit removing enemy command](08-tactical-cards.md#m.card_command_credit) · [Reward a hidden assignee that survives](08-tactical-cards.md#m.card_survivor_xp) · [Waive the fee for one treatment visit](08-tactical-cards.md#m.card_medical_waiver) · [Add a free contract unit before deployment](08-tactical-cards.md#m.card_hire_allowance) · [Deck card copy](appendix-a-glossary.md#r.deck_card_copy) · [Tactical deck](appendix-a-glossary.md#t.tactical_deck)

`m.compensation_deck_build` · Source pp. 326, 425

**Procedures specified elsewhere**

[Add a free contract unit before deployment](08-tactical-cards.md#m.card_hire_allowance) · [Award a single payment for an unremoved survivor](08-tactical-cards.md#m.card_survivor_income) · [Clear a recovering unit for an optional crew swap](08-tactical-cards.md#m.card_clear_absence) · [Equip a market item with a conditional permanent award](08-tactical-cards.md#m.card_market_loan) · [Gain standing for a designated unit removing enemy command](08-tactical-cards.md#m.card_command_credit) · [Give one opposing unit an initial minor injury](08-tactical-cards.md#m.card_start_injury) · [Grant compensation for lost units](08-tactical-cards.md#m.card_outcome_income) · [Increase experience for opposing casualties](08-tactical-cards.md#m.card_bonus_removal_xp) · [Reveal temporary skill choices at the first activation](08-tactical-cards.md#m.card_first_training) · [Reward a designated casualty removed by enemy command](08-tactical-cards.md#m.card_assignee_bounty) · [Reward a hidden assignee that survives](08-tactical-cards.md#m.card_survivor_xp) · [Waive the fee for one treatment visit](08-tactical-cards.md#m.card_medical_waiver)

<a id="topic-327"></a>

## Deployment, reserve arrival and stealth

Use the encounter’s deployment zones or the defaults for its board format. Keep the undeployed reserve cards together for their scheduled draws. In a stealth encounter, the defender initially operates a patrol. Tracking each guard’s position, facing and ready marker determines whether an attacker has been detected and when the whole crew returns to ordinary activations.

### Specification

<a id="m.tile_deploy"></a>

#### Deploy in opposing tile zones

**When** — When a walled encounter delegates deployment to the standard procedure.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario supplies no custom zones.

**Choice** — The defender or roll-off winner chooses one whole tile or a 3-inch strip along an edge and deploys first.

**Result** — The second side deploys its entire crew either in the 2-inch strip on the opposite edge or on a tile separated from the first zone by at least one complete tile.

**Exceptions and limits**

- For both initial placement and later reserve entry, exclude areas completely enclosed by walls unless a traversable wall duct connects the area to the rest of the board.

**Related rules** — [Assemble the walled board](06-encounters.md#m.tile_place) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Measure a distance](01-battle.md#m.distance) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Site a narrow terrain connector](01-battle.md#m.site_connector)

`m.tile_deploy` · Source pp. 327

<a id="m.deploy_halves"></a>

#### Deploy on opposite halves

**When** — At deployment on the default open board.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — No scenario-specific deployment replaces the default.

**Choice** — Divide the board equally. The defender selects a half and sets up first. Use a roll-off winner when there is no defender.

**Result** — Each side places its crew in its own half, at least 12 inches from the dividing line.

**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Battle](appendix-a-glossary.md#t.battle)

`m.deploy_halves` · Source pp. 327

<a id="m.reserve_deploy"></a>

#### Bring reserves onto an edge

**When** — At the end of the final phase on rounds specified by the scenario.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario provides for arrivals from a reserve pool drawn from unit cards outside the starting crew.

**Choice** — The designated placer chooses a board edge and legal positions.

**Check** — Randomly draw the specified arrivals. Roll a D6. On 1–2 the opponent places them. On 3–6 the owner places them.

**Result** — Deploy arrivals along an edge more than 6 inches from enemies.

**Exceptions and limits**

- Use the scenario’s own placement instructions when specified. On walled boards a fully enclosed area cannot receive reserves unless a traversable wall duct connects it to the rest of the board.

**Related rules** — [Reserve arrival](appendix-a-glossary.md#r.reserve_arrival) · [Round](appendix-a-glossary.md#t.round) · [Site a narrow terrain connector](01-battle.md#m.site_connector)

`m.reserve_deploy` · Source pp. 327

<a id="m.patrol_pool"></a>

#### Form the patrol pool

**When** — At setup of a stealth encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario assigns defending units to patrol duty.

**Choice** — Follow the scenario to select and place the patrol units.

**Result** — Use those units as the draw pool during the patrol period. Omit their ordinary round-start readiness markers.

**Exceptions and limits**

- Detection grants its own ready marker before the general alarm. In the five-defender variants, the defender may withhold any number from the initial draw. Return withheld cards after selecting the starting crew, then hold the remainder as reserves.

**Related rules** — [Patrol unit](appendix-a-glossary.md#t.patrol_guard) · [Alarm state](appendix-a-glossary.md#t.alarm_state) · [Draw a crew](06-encounters.md#m.crew_sample)

`m.patrol_pool` · Source pp. 327, 328, 334, 341, 343

<a id="m.patrol_draw"></a>

#### Pick the next patrol unit

**When** — When the defending side is due an activation while the alarm is inactive.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — No alerted patrol unit has already triggered the general alarm.

**Check** — Shuffle the remaining patrol cards and draw one.

**Result** — Activate the drawn unit and return the card after its activation. A patrol unit can act several times in a round.

**Exceptions and limits**

- Keep the card out if this unit detects an attacker. After the final attacking activation, resolve one further patrol activation and then close the action phase.
- A guard with the viewing device tests its own D6 when activated. On a six raise the general alarm immediately.

**Related rules** — [Form the patrol pool](06-encounters.md#m.patrol_pool) · [Activation](appendix-a-glossary.md#t.activation) · [Mark an enemy with a viewing device](01-battle.md#m.equipment_scan_enemy)

`m.patrol_draw` · Source pp. 70, 327, 328

<a id="m.patrol_move"></a>

#### Determine patrol movement control

**When** — At the start of the drawn patrol unit’s activation.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The alarm is inactive.

**Check** — Both participants roll a D6. If unequal, the higher roller may take one ordinary repeatable move with the patrol unit. If equal, roll a direction die for an initial facing and the defender takes one such move.

**Result** — The participant who moved the unit chooses its final facing. A patrol unit may open or close a door within 1 inch before or after moving.

**Exceptions and limits**

- This tie procedure uses the random direction to establish facing before the move. Ordinary opposed-roll tie resolution does not apply.

**Related rules** — [Pick the next patrol unit](06-encounters.md#m.patrol_draw) · [Set a passage state](01-battle.md#m.door_state) · [Measure a distance](01-battle.md#m.distance) · [Action](appendix-a-glossary.md#t.action)

`m.patrol_move` · Source pp. 327

<a id="m.patrol_detect"></a>

#### Test detection after patrol movement

**When** — After a patrol unit moves, while the alarm is inactive.  
**Actor** — [Patrol unit](appendix-a-glossary.md#t.patrol_guard)

**Applies when** — At least one opposing unit lies within the sampled detection distance of a patrol unit.

**Check** — After the move, roll one 2D6 detection distance. Consider attackers within that distance of any patrol unit. For each candidate observation check D6 with −1 for a prone target. Within 3 inches or in the open requires 2+. Beyond 3 inches the threshold is 4+ in partial cover and 6+ in full cover.

**Result** — On success, the observing patrol unit detects the target.

**Exceptions and limits**

- The eligibility sentence requires the forward arc, but the 2+ entries explicitly ignore facing. The text does not settle which instruction takes precedence outside the arc.
- For a target within two inches of the luminous terrain feature, increase the range total by one for that target only. A guard with the detection accessory can check outside its arc, adds one to its detection D6 and still fails on a natural one.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Guard alert](appendix-a-glossary.md#r.guard_alert) · [Determine patrol movement control](06-encounters.md#m.patrol_move) · [Measure a distance](01-battle.md#m.distance) · [Determine visibility](01-battle.md#m.shot_sight) · [Cover grade](appendix-a-glossary.md#t.cover_grade) · [Increase the detection roll near a luminous patch](01-battle.md#m.terrain_spore_detection) · [Patrol detection accessory](appendix-a-glossary.md#t.patrol_sensor)

`m.patrol_detect` · Source pp. 38, 71, 327

<a id="m.patrol_contact"></a>

#### Automatically detect an approaching opponent

**When** — When an attacker moves into engagement with a patrol unit.  
**Actor** — [Patrol unit](appendix-a-glossary.md#t.patrol_guard)

**Applies when** — The general alarm has not been raised.

**Result** — Immediately detect the engaging attacker. No distance or detection roll applies.

**Related rules** — [Guard alert](appendix-a-glossary.md#r.guard_alert) · [Test detection after patrol movement](06-encounters.md#m.patrol_detect)

`m.patrol_contact` · Source pp. 327

<a id="topic-328"></a>

## Alarm, home advantage, darkness and containers

A guard that spots an attacker can react immediately. Its ready marker triggers the general alarm when the defender next gets an activation. A noisy shot or a low attacking priority roll from round five can raise the alarm independently. Darkness has its own reveal and concealment rules. A silent shot skips the noise roll and preserves the shooter’s concealment in darkness.

### Specification

<a id="m.patrol_mark"></a>

#### Mark a local alert

**When** — Immediately after a patrol unit detects an attacker.  
**Actor** — [Patrol unit](appendix-a-glossary.md#t.patrol_guard)

**Applies when** — The general alarm is inactive.

**Result** — Give the observer a ready marker and withhold its card from the patrol pool. This marks a local alert.

**Exceptions and limits**

- The general alarm checks that marker when the defender is next due to activate. The source gives no extra alarm check merely because the phase is ending.
- An active disguise prevents this observation from raising the general alarm and prevents targeting the bearer with either attack. The source leaves the local marker handling open.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Automatically detect an approaching opponent](06-encounters.md#m.patrol_contact) · [Test detection after patrol movement](06-encounters.md#m.patrol_detect) · [Pick the next patrol unit](06-encounters.md#m.patrol_draw) · [Alarm state](appendix-a-glossary.md#t.alarm_state) · [Protect the bearer while its disguise is active](01-battle.md#m.disguise_device)

`m.patrol_mark` · Source pp. 72, 328

<a id="m.patrol_respond"></a>

#### Resolve the observer’s immediate response

**When** — When a detecting patrol unit gains its marker.  
**Actor** — [Patrol unit](appendix-a-glossary.md#t.patrol_guard)

**Applies when** — The patrol unit just entered local alert.

**Choice** — An engaged observer may respond in contact. An unengaged observer that passes its reflex test may immediately shoot the opponent it detected.

**Check** — Only the unengaged branch requires a reflex check.

**Result** — Resolve the chosen response immediately.

**Exceptions and limits**

- An active disguise prevents this observation from raising the general alarm and prevents targeting the bearer with either attack. The source leaves the local marker handling open.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Mark a local alert](06-encounters.md#m.patrol_mark) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Protect the bearer while its disguise is active](01-battle.md#m.disguise_device)

`m.patrol_respond` · Source pp. 72, 328

<a id="m.alarm_marker"></a>

#### Raise the alarm on a defender activation opportunity

**When** — When the defending participant is next due to activate.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — At least one patrol unit has a ready marker while patrol rules are active.

**Result** — Raise the general alarm.

**Exceptions and limits**

- An active disguise prevents this observation from raising the general alarm and prevents targeting the bearer with either attack. The source leaves the local marker handling open.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Mark a local alert](06-encounters.md#m.patrol_mark) · [Alarm state](appendix-a-glossary.md#t.alarm_state) · [Protect the bearer while its disguise is active](01-battle.md#m.disguise_device)

`m.alarm_marker` · Source pp. 72, 328

<a id="m.alarm_noise"></a>

#### Check for alarm after a ranged attack

**When** — Immediately after an attacker resolves a ranged attack during patrol play.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The attacking profile does not suppress the alarm test.

**Check** — Add profile strength to 2D6. Add 2 for an area-blast profile.

**Result** — A total of at least 10 raises the general alarm.

**Exceptions and limits**

- A silent profile skips the noise roll on both a hit and a miss. A guard can still detect a unit by the ordinary observation rules. The alarm rule does not specify a numerical substitute for a nonnumeric strength field.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) · [Alarm state](appendix-a-glossary.md#t.alarm_state) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.alarm_noise` · Source pp. 88, 328

<a id="m.alarm_late"></a>

#### Check the attacker’s priority die

**When** — During priority determination from round 5 onward.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The patrol procedure remains in effect.

**Check** — Read the attacker’s priority die.

**Result** — A 1 or 2 raises the general alarm.

**Related rules** — [Determine first side](01-battle.md#m.priority_duel) · [Alarm state](appendix-a-glossary.md#t.alarm_state) · [Round](appendix-a-glossary.md#t.round)

`m.alarm_late` · Source pp. 328

<a id="m.alarm_transition"></a>

#### Switch to ordinary activations

**When** — As soon as any general alarm trigger succeeds.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The battle still uses patrol activations.

**Result** — Immediately give every patrol unit a ready marker. End patrol draws and use ordinary activation rules for defending units.

**Related rules** — [Raise the alarm on a defender activation opportunity](06-encounters.md#m.alarm_marker) · [Check for alarm after a ranged attack](06-encounters.md#m.alarm_noise) · [Check the attacker’s priority die](06-encounters.md#m.alarm_late) · [Spend the activation allowance](01-battle.md#m.action_budget)

`m.alarm_transition` · Source pp. 328

<a id="m.home_cohesion"></a>

#### Use the home-side side morale die

**When** — When a side granted home advantage takes a side morale test.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The chosen scenario grants the benefit.

**Check** — Roll two D6 and use the lower one as the ordinary side morale die.

**Result** — Finish the usual side morale test with the retained die.

**Related rules** — [Test collective morale](01-battle.md#m.side_morale_test) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.home_cohesion` · Source pp. 328

<a id="m.home_rally"></a>

#### Improve home-side rallying

**When** — When a unit attempts to rally.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Its side has home advantage under this scenario.

**Result** — Add 1 to its rally result.

**Related rules** — [Rally an individual unit](01-battle.md#m.panic_rally) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.home_rally` · Source pp. 328

<a id="m.dark_conceal"></a>

#### Apply low-light concealment

**When** — When the agreed darkness module is active.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Both participants agreed to darkness or the scenario invokes it.

**Result** — Give units concealment unless they are revealed, burning or equipped with the 5+ protection field that can burn out after a successful save.

**Exceptions and limits**

- A light-projecting equipment option keeps its bearer revealed throughout darkness.

**Related rules** — [Low-light concealment](appendix-a-glossary.md#t.concealment_marker) · [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) · [Unit](appendix-a-glossary.md#t.unit) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.dark_conceal` · Source pp. 75, 328

<a id="m.dark_range"></a>

#### Check low-light target eligibility

**When** — Before a ranged attack or charge in darkness.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The target is concealed.

**Choice** — For a ranged attack, use the targeting aid on the unit or applicable ranged item if present.

**Result** — A ranged attack against a concealed target is limited to 3 inches, or 12 inches with an applicable sight, goggles or carried light. A charge requires a visible enemy; the printed example places an otherwise concealed charge target within 3 inches.

**Exceptions and limits**

- Darkness does not cap range against a revealed or burning target or a bearer of the 5+ burnout field. Continue to check normal sight, terrain and attack range. The source explicitly assigns the 12-inch extension to ranged attacks.

**Related rules** — [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Measure a distance](01-battle.md#m.distance) · [Determine visibility](01-battle.md#m.shot_sight) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare)

`m.dark_range` · Source pp. 62, 75, 328

<a id="m.dark_restore"></a>

#### Expire temporary exposure

**When** — During each final phase under the darkness module.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is revealed.

**Result** — Restore concealment when exposure expires.

**Exceptions and limits**

- Burning prevents restoration. Persistent illumination or equipment that always reveals the bearer continues to apply.

**Related rules** — [Expose the acting unit](06-encounters.md#m.dark_reveal) · [Apply low-light concealment](06-encounters.md#m.dark_conceal)

`m.dark_restore` · Source pp. 75, 86, 328

<a id="m.dark_reveal"></a>

#### Expose the acting unit

**When** — When a concealed unit makes an attack in darkness.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — It makes a nonsilent ranged attack or a contact attack with the revealing powered-contact trait.

**Result** — Replace concealment with revealed status.

**Related rules** — [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.dark_reveal` · Source pp. 88, 328

<a id="m.container_carry"></a>

#### Move with a portable objective

**When** — During an upright, unengaged unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A container or supply point is within 1 inch.

**Choice** — Use one repeatable carrying action.

**Result** — Make an ordinary move with the object. On completion put the carried object in contact with the unit’s base.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Supply cache](appendix-a-glossary.md#t.supply_cache) · [Measure a distance](01-battle.md#m.distance) · [Spend the activation allowance](01-battle.md#m.action_budget)

`m.container_carry` · Source pp. 21, 328

<a id="m.container_open_access"></a>

#### Bypass a container lock

**When** — During an upright, unengaged unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A closed container is within 1 inch.

**Choice** — Spend one once-per-activation action attempting access.

**Check** — Test reasoning.

**Result** — On success open the container with the ordinary contents procedure.

**Exceptions and limits**

- Predetermined contents may replace the normal table.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.container_open_access` · Source pp. 21, 328, 336

<a id="m.container_open_force"></a>

#### Force an objective container

**When** — During an upright, unengaged unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A closed container is within 1 inch.

**Choice** — Spend one once-per-activation action attempting entry by force.

**Check** — Roll a D6 and add unit strength.

**Result** — On 6+ open the container. Subtract one from its contents die to a minimum result of 1.

**Exceptions and limits**

- Predetermined contents may replace the normal table.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Measure a distance](01-battle.md#m.distance)

`m.container_open_force` · Source pp. 21, 328, 336

<a id="m.container_open_result"></a>

#### Determine the open container’s contents

**When** — Immediately after an ordinary container is opened.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario uses random contents.

**Check** — Roll a D6 with the entry method’s modifier.

**Result** — On 1, replace the container with an area hazard. On 2–3 the opening side gains D6 currency. On 4–6 replace the container with a supply point.

**Exceptions and limits**

- For the currency branch the table specifies no replacement piece. A scenario can set contents secretly in advance and dictate a different reveal.

**Related rules** — [Force an objective container](06-encounters.md#m.container_open_force) · [Bypass a container lock](06-encounters.md#m.container_open_access) · [Container hazard](appendix-a-glossary.md#t.container_hazard) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Supply cache](appendix-a-glossary.md#t.supply_cache) · [Draw on a board cache](01-battle.md#m.supply_cache_use)

`m.container_open_result` · Source pp. 21, 328, 336

<a id="m.container_hazard_proximity"></a>

#### Resolve a hazard on approach

**When** — When a unit of either side comes within 2 inches of a hazard token.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the standard board hazard.

**Choice** — Pause movement while testing the token.

**Check** — Roll a D6. On 1 discard the inert token. On 2–3 leave it in place. On 4–6 resolve its one-use area profile.

**Result** — For a hazard sourced from the ordinary container, use a 5-inch area, strength 3, damage 1, no protection adjustment, and displacement. Resume interrupted movement if it does not trigger. If the resulting hit suppresses or injures the mover, end the move.

**Exceptions and limits**

- The normal container table specifies replacement only. It does not say whether creating the token beside a stationary opener counts as coming within 2 inches. The fixed-contents scenario explicitly triggers its hazardous result immediately.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Container hazard](appendix-a-glossary.md#t.container_hazard) · [Determine the open container’s contents](06-encounters.md#m.container_open_result) · [Reveal predetermined contents](06-encounters.md#m.container_fixed) · [Suppressed](appendix-a-glossary.md#t.suppressed)

`m.container_hazard_proximity` · Source pp. 63, 71, 328, 336

<a id="m.dark_light_area"></a>

#### Place and expire an illumination area

**When** — On a hit by an illuminating profile, on contact with its circular marker, and while that marker persists.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The attack has the illumination property.

**Check** — Roll D6 in each final phase for a retained marker. On 4 or more remove it; on 1–3 retain it.

**Result** — Under darkness, reveal units hit by the attack or touched by its circular marker. With both the illumination and circular properties, leave the resolved marker in place. While it remains, units at least touched by it are treated as illuminated for rules that use illumination.

**Related rules** — [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Check low-light target eligibility](06-encounters.md#m.dark_range) · [Low-light concealment](appendix-a-glossary.md#t.concealment_marker)

`m.dark_light_area` · Source pp. 86, 328

**Procedures specified elsewhere**

[Draw on a board cache](01-battle.md#m.supply_cache_use) · [Place default containers](06-encounters.md#m.default_containers)

<a id="topic-329"></a>

## Optional stationary hazard and reward adapters

With both participants’ agreement, place a stationary hazard after deployment. A unit ending its activation within six inches risks an immediate attack. Units can attack the hazard and remove it by depleting its three reserve points. At settlement, apply the campaign’s award rules to the encounter result.

### Specification

<a id="m.proximity_place"></a>

#### Add an optional stationary hazard

**When** — After both crews have deployed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Both participants agreed to use the proximity hazard.

**Choice** — The defender, or the roll-off winner when neither side defends, may place the hazard more than 6 inches from every unit. A 32 mm base is one suggested representation.

**Result** — Place an immobile board object that always counts as upright. Units may approach within 1 inch or move into base contact without a charge. Both ranged and contact attacks can target the object.

**Exceptions and limits**

- The object is separate from the unit roster. It cannot become prone or be displaced. Remove it immediately when its wound reserve reaches zero.

**Related rules** — [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.proximity_place` · Source pp. 329, 407

<a id="m.proximity_trigger"></a>

#### Test the nearby hazard

**When** — At the end of a unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is within 6 inches of the optional stationary hazard.

**Check** — Roll a D6. Trigger on a natural 6 or a result strictly greater than the distance in inches.

**Result** — On a trigger the marker immediately attacks the unit. Its contact accuracy is 4+, attack count 1, strength 6, penetration modifier −2, damage 3 and reach 6 inches.

**Exceptions and limits**

- Its attack can displace the target and uses the extended-reach contact rules. Its own resistance is 4 with 3 starting wound reserve points.

**Related rules** — [Add an optional stationary hazard](06-encounters.md#m.proximity_place) · [Profile](appendix-a-glossary.md#t.profile) · [Activation](appendix-a-glossary.md#t.activation) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.proximity_trigger` · Source pp. 329, 407

**Procedures specified elsewhere**

[Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Settle earned scenario rewards for the campaign in play](03-campaigns.md#m.scenario_campaign_settlement)

<a id="topic-330"></a>

## Points-based walled encounter

Each side chooses six units for a four-tile board or ten for a six-tile board. Use ordinary walled deployment. [Ranked departures sequence](appendix-c-encounters.md#ranked-departures "Book page") · Source p. 330.

| Ranked departures | Ruling |
| --- | --- |
| When to stop | At round end, stop if either side has no units on the board. An incapacitated unit still on the board counts as present. |
| How to decide the winner | Compare departure points even if the side with more points has left the board. The higher total wins. Equal totals give a draw. |
| What else to record | As each opposing unit flees or is removed as a casualty, record the cause and score 3 for a commander, 2 for a deputy or 1 for any other unit. For campaign rewards, also record participants, whether this was a first meeting, and whether each side failed collective morale. |

### Specification

<a id="m.tile_score"></a>

#### Score ranked opposing departures

**When** — When an opposing unit is removed as a casualty or flees in the four- or six-tile points scenario.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The departing unit belongs to the other side.

**Result** — Add 3 points for the opposing commander, 2 for a deputy, and 1 for any other unit.

**Related rules** — [Objective points owner](appendix-a-glossary.md#r.objective_points_owner) · [Unit](appendix-a-glossary.md#t.unit)

`m.tile_score` · Source pp. 330

<a id="m.tile_score_end"></a>

#### Compare points when a side empties

**When** — At each round end in the four- or six-tile points scenario.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — At least one side has no units on the board.

**Result** — End play. The higher objective total wins, and equal totals yield a draw.

**Exceptions and limits**

- A separate open-board elimination scenario uses remaining presence for victory.

**Related rules** — [Score ranked opposing departures](06-encounters.md#m.tile_score) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Round](appendix-a-glossary.md#t.round)

`m.tile_score_end` · Source pp. 330, 337

<a id="m.tile_ranked_setup"></a>

#### Select the board size and matching crews

**When** — Before deployment in the ranked-departure encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The selected encounter uses this procedure.

**Choice** — Set up four or six tiles with the ordinary walled-board procedure. Select eligible units for each crew.

**Result** — With four tiles each side chooses six units. With six tiles each chooses ten. Deploy both crews under the ordinary walled deployment rules.

**Related rules** — [Assemble the walled board](06-encounters.md#m.tile_place) · [Place doors and controls](06-encounters.md#m.tile_place_doors) · [Place obstacles and connecting passages](06-encounters.md#m.tile_place_obstacles) · [Place default containers](06-encounters.md#m.default_containers) · [Choose a crew](06-encounters.md#m.crew_choose) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy)

`m.tile_ranked_setup` · Source pp. 330

<a id="m.tile_ranked_cards"></a>

#### Allocate cards by encounter role and crew value

**When** — After the two starting crews are known, before deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The selected encounter uses this procedure.

**Choice** — Each side may take additional random draws up to its entitlement.

**Result** — When both hands are chosen, each player selects two cards. When the encounter assigns an asymmetric hand, the attacker selects two and the defender draws two at random. In either case the cheaper starting crew may draw another random card for each complete 100 currency of difference. Use the following list for the two starting cards. The extra random draws use the eligible deck.

| Starting hand | Encounters using this procedure |
| --- | --- |
| Each side may choose two general cards | Ranked departures, central exit, crowded board, moving cargo, concealed unit |
| Attacker may choose two eligible cards, defender draws two randomly | Central ambush, variable objective, guarded supplies, open ambush, central defence, protected unit, injured search, designated commander, hazard course |
| Each side may choose two eligible cards | Vault entry, environment crossing, three sites, moving platform, rotating bridge, witnessed removal, quick raid, area clearance, bystander collection, recruitment contest, supply search, timed release, landmark control, corridor pursuit, breach creation, offering contest, close engagement |

**Related rules** — [Build the tactical deck](06-encounters.md#m.card_deck) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Exchange two regular draws](06-encounters.md#m.compensation_draw) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.tile_ranked_cards` · Source pp. 330, 331, 333, 336, 339, 344, 345, 347, 350, 354, 355, 356, 358, 360, 362, 366, 367, 368, 370, 373, 374, 376, 378, 381, 382, 384, 385, 386, 388, 390, 391

<a id="m.tile_ranked_income"></a>

#### Pay currency by encounter and point rank

**When** — After a covered points encounter in a campaign using currency rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The selected encounter uses this procedure.

**Check** — Roll each side’s payment independently.

**Result** — Ranked departures pays the higher score ten times 2D6, or each side ten times D6 on a tie. The central ambush and raider encounters pay the higher score ten times D6, or each side ten times D3 on a tie. In all three, a lower score earns five times D3.

**Related rules** — [Compare points when a side empties](06-encounters.md#m.tile_score_end) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Currency](appendix-a-glossary.md#t.currency)

`m.tile_ranked_income` · Source pp. 330, 331, 333

<a id="m.tile_ranked_experience"></a>

#### Award experience for participation and command

**When** — After a covered points encounter in campaign play.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The selected encounter uses this procedure.

**Result** — Each participating unit gains one experience. The commander of the side with more points gains one additional experience even if absent. Equal scores give no command award.

**Related rules** — [Commander](appendix-a-glossary.md#t.commander) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.tile_ranked_experience` · Source pp. 330, 331, 333

<a id="m.tile_ranked_standing"></a>

#### Combine score, first meeting and morale standing awards

**When** — After a covered points encounter in campaign play.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The selected encounter uses this procedure.

**Result** — Add two standing for strictly more points than the opponent. Each side adds one on its first battle against this opponent and subtracts one if it failed collective morale. Apply all qualifying adjustments.

**Related rules** — [Test collective morale](01-battle.md#m.side_morale_test) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change)

`m.tile_ranked_standing` · Source pp. 330, 331, 333

<a id="topic-331"></a>

## Five more walled encounter variants

These enclosed encounters share procedures but use different objectives. Select the encounter before looking up crew sizes, card hands, deployment and rewards.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Central ambush](appendix-c-encounters.md#central-ambush) | 331 | Defenders deploy in groups around the centre of a five-tile cross. Their starting positions can change opening priority. Score opposing casualties by rank and add the round-end bonus before comparing totals. |
| [Container collection](appendix-c-encounters.md#container-collection) | 332 | Bring containers back to the edge of your starting tile. Isolated units risk a hazard when activated. The ordinary verdict counts secured containers even though the battle also records points. |
| [Variable objective](appendix-c-encounters.md#variable-objective) | 333 | Roll for the attacker’s secondary objective on top of casualty scoring. The result can reward removing ranked opponents, removing a nominated unit, or extracting attackers who have incapacitated an opponent. |
| [Defended marker](appendix-c-encounters.md#defended-marker) | 334–335 | The attacker approaches a single marker under patrol rules. Disabling it changes which side can win. That side also needs a unit still present that is not incapacitated. |
| [Guarded supplies](appendix-c-encounters.md#guarded-supplies) | 336 | Defenders conceal the contents of containers. The attacker needs more opened ammunition containers than there are unopened containers left on the board. Voluntary withdrawal can settle the battle first. |

### Specification

<a id="m.cross_ambush_roles"></a>

#### Assign attacker and defender by play mode

**When** — When assigning the attacker and defender in a scenario that calls for ordinary role selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — In independent play the roll-off winner selects either role.

**Check** — In independent play each participant rolls D6, repeating tied rolls.

**Result** — In a campaign assign the attack to the participant who selected this encounter. In independent play assign the selected role to the winner of the roll-off and the opposite role to the opponent.

| Field | Value |
| --- | --- |
| independent roll die sides | 6 |
| roles | attacker, defender |


**Related rules** — [Side](appendix-a-glossary.md#t.side) · [Campaign](appendix-a-glossary.md#t.campaign) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.cross_ambush_roles` · Source pp. 10, 331, 333, 334, 336, 338, 339, 341, 343, 344, 350, 355, 356, 360, 361, 367, 368, 373, 374, 376, 378, 383, 385, 386, 388, 390

<a id="m.cross_ambush_setup"></a>

#### Set up a five-tile cross and select crews

**When** — During setup of the five-tile ambush.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The defender may place every barricade. Each participant chooses a crew of ten eligible units under the normal chosen-crew method.

**Result** — The defender lays the centre tile. Alternate placement of four further tiles, two per side, each touching the centre on a different side to form a cross.

**Exceptions and limits**

- The source specifies alternation and totals without separately naming which participant places the first outer tile.

| Field | Value |
| --- | --- |
| tile count | 5 |
| outer tiles per side | 2 |
| chosen units per side | 10 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Choose a crew](06-encounters.md#m.crew_choose) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Walled tile](appendix-a-glossary.md#t.board_tile)

`m.cross_ambush_setup` · Source pp. 325, 326, 331

<a id="m.cross_ambush_first_group"></a>

#### Place the first group of defenders

**When** — Before attacker deployment in the five-tile encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant is the defender.

**Choice** — Partition the entire defending crew into groups, each with at least two members. Select one group and one member of that group.

**Result** — Deploy the selected unit at the centre of the central tile. Deploy every other member of its group within 2 inches of that unit.

| Field | Value |
| --- | --- |
| min units per group | 2 |
| first group radius in | 2 |


**Related rules** — [Set up a five-tile cross and select crews](06-encounters.md#m.cross_ambush_setup) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Measure a distance](01-battle.md#m.distance) · [Position](appendix-a-glossary.md#t.position)

`m.cross_ambush_first_group` · Source pp. 331

<a id="m.cross_ambush_outer"></a>

#### Place the ambushing crew

**When** — After the first defending group and before any remaining defending groups.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant is the attacker.

**Choice** — Select positions for the whole attacking crew on the outer tiles.

**Result** — Each chosen position must be within 6 inches of a battlefield edge and on an outer tile.

| Field | Value |
| --- | --- |
| edge band in | 6 |


**Related rules** — [Place the first group of defenders](06-encounters.md#m.cross_ambush_first_group) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Walled tile](appendix-a-glossary.md#t.board_tile) · [Measure a distance](01-battle.md#m.distance)

`m.cross_ambush_outer` · Source pp. 331

<a id="m.cross_ambush_later_group"></a>

#### Resolve placement for one remaining defender group

**When** — After the entire attacking crew has deployed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — At least one of the defender’s original groups still needs deployment.

**Choice** — Nominate one group before rolling.

**Check** — Roll a single D6 for the nominated group.

**Result** — On 1–5 place its members within 2 inches of defenders already deployed on the central tile. On 6 they may deploy anywhere, provided every placed unit is more than 2 inches from every enemy. Repeat for remaining groups.

| Field | Value |
| --- | --- |
| central faces | 1, 2, 3, 4, 5 |
| dispersed faces | 6 |
| central radius in | 2 |
| enemy exclusion in | 2 |


**Related rules** — [Place the ambushing crew](06-encounters.md#m.cross_ambush_outer) · [Place the first group of defenders](06-encounters.md#m.cross_ambush_first_group) · [Measure a distance](01-battle.md#m.distance) · [Position](appendix-a-glossary.md#t.position)

`m.cross_ambush_later_group` · Source pp. 331

<a id="m.cross_ambush_priority"></a>

#### Set opening priority from dispersed defenders

**When** — After setup, in place of the ordinary first-round priority contest.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — This is round one of the five-tile ambush.

**Check** — The defender adds the number of defenders set up outside their deployment zone to one D6.

**Result** — On a total of at least 7 give priority to the defender. Otherwise give it to the attacker. Use ordinary priority after the first round.

**Exceptions and limits**

- The placement clauses describe position relative to the central defenders but do not give a separate geometric boundary for the term deployment zone. Supply the count from the deployment adjudication.

| Field | Value |
| --- | --- |
| die sides | 6 |
| defender min total | 7 |
| bonus per outside defender | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve placement for one remaining defender group](06-encounters.md#m.cross_ambush_later_group) · [Determine first side](01-battle.md#m.priority_duel) · [Priority marker](appendix-a-glossary.md#t.order_marker) · [Round](appendix-a-glossary.md#t.round)

`m.cross_ambush_priority` · Source pp. 19, 331

<a id="m.ambush_limit"></a>

#### Check first-round action capacity

**When** — When a unit of either side activates in round one of the five-tile or open-board ambush.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Either side can be affected.

**Check** — Test composure.

**Result** — Failure limits this unit to one action in this round. Success keeps its ordinary allowance.

**Related rules** — [Composure](appendix-a-glossary.md#t.composure) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Grant a first-round activation lead](06-encounters.md#m.ambush_start)

`m.ambush_limit` · Source pp. 331, 339

<a id="m.cross_ambush_points"></a>

#### Score opposing casualties in the central ambush

**When** — When an opposing unit becomes a casualty for the purposes of the five-tile encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Increase the running total by 3 for an opposing commander, 2 for an opposing deputy and 1 for any other opposing casualty.

**Exceptions and limits**

- The casualty predicate determines whether a departure qualifies. Ordinary flight after a failed side morale test counts as a casualty for scenario purposes unless the scenario overrides it. A different departure counts only if its own rule provides equivalent treatment.

| Field | Value |
| --- | --- |
| points by rank | commander = 3 · deputy = 2 · other = 1 |


**Related rules** — [Score ranked opposing departures](06-encounters.md#m.tile_score) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.cross_ambush_points` · Source pp. 20, 330, 331

<a id="m.cross_ambush_end"></a>

#### Add the empty-side bonus and compare objective points

**When** — At round end in the central ambush or raider encounter.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — At least one side has no units on the board.

**Check** — Roll a D3 for the side opposite the empty side.

**Result** — End the battle and add the bonus to that side’s objective points. The side with more points after the bonus wins. Equal final totals give a draw.

**Exceptions and limits**

- With both sides empty the battle ends, but the text does not identify a unique recipient for the bonus. Preserve that unresolved allocation.

| Field | Value |
| --- | --- |
| bonus die sides | 3 |
| empty side threshold | 0 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Score opposing casualties in the central ambush](06-encounters.md#m.cross_ambush_points) · [End the collection scenario](06-encounters.md#m.container_end) · [Compare points when a side empties](06-encounters.md#m.tile_score_end) · [Round](appendix-a-glossary.md#t.round) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.cross_ambush_end` · Source pp. 331, 333

<a id="m.collection_layout"></a>

#### Build the seven-tile collection board

**When** — During battlefield setup for the collection encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose tile positions under the ordinary walled-board placement procedure.

**Check** — Determine the first participant by a roll-off.

**Result** — Place one central tile. Alternate the six remaining placements so each participant places three of them. Each added tile must be adjacent to the centre and obey the ordinary edge-contact rule.

| Field | Value |
| --- | --- |
| tiles | 7 |
| central tiles | 1 |
| outer tiles per participant | 3 |
| minimum edge contact in | 6 |


**Related rules** — [Walled tile](appendix-a-glossary.md#t.board_tile) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Assemble the walled board](06-encounters.md#m.tile_place)

`m.collection_layout` · Source pp. 325, 332

<a id="m.collection_crew_cap"></a>

#### Determine the chosen crew limit

**When** — Before selecting the collection encounter’s starting crews.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Select available members under the chosen-crew procedure, subject to the rolled ceiling.

**Check** — Add two D6.

**Result** — Set the maximum to five for totals 2–3, six for 4–5, seven for 6–8, eight for 9–10, and nine for 11–12.

**Exceptions and limits**

- The table gives the limit for a roll. The text does not expressly prescribe a shared roll or separate rolls per participant.

| Field | Value |
| --- | --- |
| bands | (2, 3, 5), (4, 5, 6), (6, 8, 7), (9, 10, 8), (11, 12, 9) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.collection_crew_cap` · Source pp. 326, 332

<a id="m.collection_place_containers"></a>

#### Place collection objectives

**When** — After laying out the seven tiles and before choosing starting territory.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The roll-off winner chooses a position on the central tile. Alternate placing the remaining containers.

**Check** — Roll off for the first placement.

**Result** — Place five containers, each on a different tile. Each position must be reachable from the rest of the map. Keep each new container at least six inches from every previously placed one.

| Field | Value |
| --- | --- |
| required containers | 5 |
| maximum per tile | 1 |
| minimum separation in | 6 |
| first tile | centre |


**Related rules** — [Build the seven-tile collection board](06-encounters.md#m.collection_layout) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Walled tile](appendix-a-glossary.md#t.board_tile) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Measure a distance](01-battle.md#m.distance)

`m.collection_place_containers` · Source pp. 332

<a id="m.collection_deploy"></a>

#### Deploy from the two empty collection tiles

**When** — After the fifth objective container has been placed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The winner of a fresh roll-off chooses one of the two numbered tiles without a container and deploys first. The other participant uses the remaining tile.

**Check** — Make a new roll-off after object placement.

**Result** — Each participant deploys its whole starting crew on its own selected tile, within three inches of the board edge. If the two tiles are adjacent, units of opposing sides must be more than six inches apart.

| Field | Value |
| --- | --- |
| unoccupied start tiles | 2 |
| maximum edge distance in | 3 |
| excluded enemy distance when adjacent in | 6 |


**Related rules** — [Place collection objectives](06-encounters.md#m.collection_place_containers) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Walled tile](appendix-a-glossary.md#t.board_tile) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Measure a distance](01-battle.md#m.distance)

`m.collection_deploy` · Source pp. 332

<a id="m.container_score"></a>

#### Score secured containers

**When** — On an enemy casualty and at the end of the seven-tile collection scenario.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use this scenario’s points schedule.

**Result** — Add 1 point for each opposing unit removed as a casualty. Separately, at battle end add 2 per secured container on the scoring side’s starting tile within 3 inches of the board edge.

**Exceptions and limits**

- Do not count supply caches as secured containers.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.container_score` · Source pp. 332

<a id="m.isolation_event"></a>

#### Resolve an isolated activation

**When** — When a unit activates in a scenario using isolation hazards.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — No other unit of either side is within 8 inches.

**Check** — Roll a D6.

**Result** — On 1, apply a strength-6 hit with penetration modifier −1 and damage 2. Incapacitation from it removes the unit. On 2–3 allow no actions. On 4–5 allow one action. On 6 use the normal activation.

**Related rules** — [Activation](appendix-a-glossary.md#t.activation) · [Action](appendix-a-glossary.md#t.action) · [Profile](appendix-a-glossary.md#t.profile) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.isolation_event` · Source pp. 332, 407

<a id="m.container_end"></a>

#### End the collection scenario

**When** — At round end in the seven-tile collection scenario.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — A side has no units on the board.

**Check** — Roll a D3 for the other side’s bonus.

**Result** — End play and add the bonus to the other side’s points.

**Exceptions and limits**

- The source does not allocate the bonus when both sides are empty.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Score secured containers](06-encounters.md#m.container_score) · [Round](appendix-a-glossary.md#t.round)

`m.container_end` · Source pp. 332

<a id="m.container_victory"></a>

#### Compare collections

**When** — When the seven-tile collection scenario ends.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The scenario has ended.

**Result** — The side securing more containers wins. Equal counts, including zero each, draw. Points separately determine the campaign commander experience bonus.

**Exceptions and limits**

- If one side voluntarily fails cohesion and flees, its opponent wins and claims every container still on the board.

**Related rules** — [End the collection scenario](06-encounters.md#m.container_end) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.container_victory` · Source pp. 332

<a id="m.collection_income"></a>

#### Pay for secured containers

**When** — At campaign reward settlement after the collection encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The campaign uses ordinary currency rewards.

**Check** — Roll one D6 for each secured container.

**Result** — Add ten times the sum of those dice to the side’s reserve. Use the final secured count after any withdrawal award.

**Exceptions and limits**

- The changing-resource campaign’s late phase replaces scenario currency with its special reward procedure.

| Field | Value |
| --- | --- |
| dice per secured container | 1 |
| currency per face | 10 |


**Related rules** — [Score secured containers](06-encounters.md#m.container_score) · [Compare collections](06-encounters.md#m.container_victory) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Currency](appendix-a-glossary.md#t.currency)

`m.collection_income` · Source pp. 325, 329, 332

<a id="m.collection_experience"></a>

#### Award collection experience

**When** — At campaign reward settlement after the collection encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Give each participating unit one experience. The commander on the side with more objective points receives one additional experience, including when absent. No commander gains the point if scores are equal.

**Exceptions and limits**

- The source withholds the commander award on a draw without specifying how to treat a drawn container result alongside unequal points. Both readings are recorded.

| Field | Value |
| --- | --- |
| participation award | 1 |
| commander point lead award | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Score secured containers](06-encounters.md#m.container_score) · [End the collection scenario](06-encounters.md#m.container_end) · [Compare collections](06-encounters.md#m.container_victory) · [Commander](appendix-a-glossary.md#t.commander) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.collection_experience` · Source pp. 332

<a id="m.collection_standing"></a>

#### Award collection standing

**When** — At campaign reward settlement after the collection encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Add two standing for a strictly larger final collection. Add one if this was the side’s first battle against this opponent. Deduct one if the side failed its side morale test.

**Exceptions and limits**

- Apply the campaign-specific floor and gain/loss order when committing the adjustment.

| Field | Value |
| --- | --- |
| more containers | 2 |
| first meeting | 1 |
| side morale failure | -1 |


**Related rules** — [Compare collections](06-encounters.md#m.container_victory) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Side morale failure](appendix-a-glossary.md#t.side_morale)

`m.collection_standing` · Source pp. 332

<a id="m.collection_cards"></a>

#### Allocate the collection encounter’s cards

**When** — At pre-battle card selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each participant may choose three cards. The lower-value side may also use its additional random draws.

**Result** — Compare the currency values of the two starting crews. Give the lower side the option of one random card per complete 100 currency of difference.

| Field | Value |
| --- | --- |
| chosen per side | 3 |
| difference per random draw | 100 |


**Related rules** — [Allocate tactical cards](06-encounters.md#m.card_hand) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Currency](appendix-a-glossary.md#t.currency)

`m.collection_cards` · Source pp. 332

<a id="m.tile_raider_setup"></a>

#### Choose and draw crews on a six-tile board

**When** — Before deployment in the six-tile variable-objective encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the ordinary attacker/defender role assignment.

**Choice** — The attacker chooses six eligible units.

**Check** — Roll D3+2 for defender size and draw that many eligible units at random.

**Result** — Build the usual six-tile walled board and use its ordinary deployment procedure. The undealt defending unit cards form the reserve deck. The defender receives home advantage. Use the role-dependent card allocation.

| Field | Value |
| --- | --- |
| tiles | 6 |
| chosen attackers | 6 |
| defending size die sides | 3 |
| defending size add | 2 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Place doors and controls](06-encounters.md#m.tile_place_doors) · [Place obstacles and connecting passages](06-encounters.md#m.tile_place_obstacles) · [Place default containers](06-encounters.md#m.default_containers) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion) · [Improve home-side rallying](06-encounters.md#m.home_rally) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Override defender morale in specified encounters](06-encounters.md#m.defender_withdraw_override) · [Draw recurring defender reserves at the start of closure](06-encounters.md#m.tile_defender_reserves)

`m.tile_raider_setup` · Source pp. 325, 326, 327, 333

<a id="m.tile_raider_casualty_points"></a>

#### Score opposing casualties under the selected objective

**When** — When the opposing side suffers a casualty removal.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The six-tile variable-objective encounter is in play.

**Result** — Give the scoring side 1 point for the casualty. In the rank branch, the attacker adds another 1 for a defending deputy or 2 for its commander. In the designation branch, removing the nominee adds 1 for the attacker, increased to 2 if a finishing action caused removal. In the exit branch, the casualty award is unchanged.

**Exceptions and limits**

- After the attacker fails side morale, it gains no more points from these objectives. Defender scoring continues.
- A departure that counts as a casualty only for side morale does not score casualty points. Ordinary failed-composure flight has scenario casualty equivalence unless overridden. The end-of-round bonus is a separate instruction.

| Field | Value |
| --- | --- |
| casualty | 1 |
| deputy bonus | 1 |
| commander bonus | 2 |
| nominee bonus | 1 |
| finished nominee bonus | 2 |


**Related rules** — [Determine the attacking side’s additional objective](06-encounters.md#m.tile_raider_objective) · [Extract an individually qualified attacker](06-encounters.md#m.tile_raider_qualified_exit) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Test collective morale](01-battle.md#m.side_morale_test) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.tile_raider_casualty_points` · Source pp. 20, 333

<a id="m.tile_raider_objective"></a>

#### Determine the attacking side’s additional objective

**When** — When determining the attacker’s objective; make any target designation after deployment.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side is attacking in the six-tile variable-objective encounter.

**Choice** — In the designation branch, choose one member of the defending starting crew.

**Check** — Roll D3 once for this objective.

**Result** — A 1 adds rank-dependent casualty points. A 2 rewards removing the designated defender. A 3 allows individually qualified attackers to score by leaving near a short edge.

| Field | Value |
| --- | --- |
| 1 | rank bonus |
| 2 | designated target |
| 3 | qualified exit |


**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Score opposing casualties under the selected objective](06-encounters.md#m.tile_raider_casualty_points) · [Extract an individually qualified attacker](06-encounters.md#m.tile_raider_qualified_exit)

`m.tile_raider_objective` · Source pp. 333

<a id="m.tile_raider_qualified_exit"></a>

#### Extract an individually qualified attacker

**When** — At the end of an action in the short-edge objective branch.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — This attacking unit has inflicted severe injury on an enemy at some time in this battle. Its distance to either short board edge is no more than 1 inch.

**Choice** — Take the qualifying exit.

**Result** — Remove this unit from play and add one attacking point if its side can still score objectives. For subsequent side morale tests, count the departing unit as a casualty.

**Exceptions and limits**

- Another unit’s prior injury does not qualify this unit. The removal equivalence is limited to morale.

| Field | Value |
| --- | --- |
| short edge max in | 1 |
| points | 1 |


**Related rules** — [Determine the attacking side’s additional objective](06-encounters.md#m.tile_raider_objective) · [Score opposing casualties under the selected objective](06-encounters.md#m.tile_raider_casualty_points) · [Test collective morale](01-battle.md#m.side_morale_test) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.tile_raider_qualified_exit` · Source pp. 333

<a id="m.defender_withdraw_override"></a>

#### Override defender morale in specified encounters

**When** — When resolving scenario-specific defender morale  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the defender-specific morale rule on p333 or p350.

**Result** — The p333 defender automatically passes all required tests. The p350 defender takes no tests. Either defender may still voluntarily withdraw.

**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Flight](appendix-a-glossary.md#t.flight) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.defender_withdraw_override` · Source pp. 333, 350

<a id="m.tile_defender_reentry"></a>

#### Place a defender reserve near an edge

**When** — When placing a defender drawn by the start-of-closure reserve procedure.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A defending reserve is due to enter.

**Choice** — The controller chooses a legal position.

**Result** — Set up within 1 inch of any board edge. Every attacker must be more than 12 inches away. Apply ordinary board placement restrictions.

| Field | Value |
| --- | --- |
| edge max in | 1 |
| attacker exclusion in | 12 |


**Related rules** — [Draw recurring defender reserves at the start of closure](06-encounters.md#m.tile_defender_reserves) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Position](appendix-a-glossary.md#t.position) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.tile_defender_reentry` · Source pp. 327, 333, 334

<a id="m.tile_defender_reserves"></a>

#### Draw recurring defender reserves at the start of closure

**When** — At the beginning of each final phase in either encounter that specifies this defender arrival.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The defending side has a reserve deck.

**Check** — Roll D3 for the number of arrivals.

**Result** — Draw available cards from the defender’s randomized reserve deck. The defender places the arriving units using the special edge constraints.

**Exceptions and limits**

- This timing and fixed placer replace the usual end-of-phase arrival and roll for placement authority.

| Field | Value |
| --- | --- |
| count die sides | 3 |
| first round | 1 |


**Related rules** — [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Place a defender reserve near an edge](06-encounters.md#m.tile_defender_reentry)

`m.tile_defender_reserves` · Source pp. 327, 333, 334

<a id="m.relic_crews"></a>

#### Choose attackers and sample the defender patrol

**When** — Before deployment in a defended-marker, structure-destruction or captive-release encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose any eligible attacking units. The defender may temporarily withhold units from patrol selection.

**Check** — Shuffle eligible non-withheld defenders and draw five.

**Result** — Use those five as the initial patrol. Return withheld members to the remaining eligible cards and reserve the remainder. Enable ordinary patrol detection and alarm play. The defender receives the two home-side test benefits.

**Exceptions and limits**

- The printed return instruction repeats a phrase. Return each withheld unit once. If fewer than five cards remain available after withholding, the encounter gives no short-draw instruction.

| Field | Value |
| --- | --- |
| patrol count | 5 |
| attacker count cap | — |
| home side | defender |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Form the patrol pool](06-encounters.md#m.patrol_pool) · [Switch to ordinary activations](06-encounters.md#m.alarm_transition) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion) · [Improve home-side rallying](06-encounters.md#m.home_rally) · [Draw recurring defender reserves at the start of closure](06-encounters.md#m.tile_defender_reserves) · [Place a defender reserve near an edge](06-encounters.md#m.tile_defender_reentry) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.relic_crews` · Source pp. 326, 327, 328, 334, 341, 343

<a id="m.relic_card_gate"></a>

#### Unlock defending tactical cards on alarm

**When** — When the defender attempts to play a card during one of the three patrol encounters.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant has a card with its own play window.

**Result** — Until the alarm has been raised the defender cannot play tactical cards. On alarm the embargo ends. The attacker follows the ordinary card timing.

**Exceptions and limits**

- Ending the embargo does not itself reopen a card window that has passed.

| Field | Value |
| --- | --- |
| before alarm allowed | attacker = Yes · defender = No |


**Related rules** — [Allocate the single-marker encounter hand](06-encounters.md#m.relic_cards) · [Switch to ordinary activations](06-encounters.md#m.alarm_transition) · [Alarm state](appendix-a-glossary.md#t.alarm_state) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.relic_card_gate` · Source pp. 328, 334, 341, 343

<a id="m.relic_attacker_deploy"></a>

#### Deploy mutually supported attackers along the edges

**When** — After defender deployment in the single defended-marker encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant controls the attacker.

**Choice** — Each attacker may use any edge.

**Result** — Place the entire base of each attacker within 4 inches of a chosen edge. Each must also lie within 4 inches of another member of its own crew.

**Exceptions and limits**

- Members may use different edges. The proximity requirement concerns one other crew member per attacker.

| Field | Value |
| --- | --- |
| edge band in | 4 |
| other friendly range in | 4 |
| minimum other friends | 1 |


**Related rules** — [Deploy patrol and defended marker](06-encounters.md#m.relic_defender_deploy) · [Position](appendix-a-glossary.md#t.position) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Measure a distance](01-battle.md#m.distance) · [Defended marker](appendix-a-glossary.md#t.defended_marker)

`m.relic_attacker_deploy` · Source pp. 334

<a id="m.relic_defender_deploy"></a>

#### Deploy patrol and defended marker

**When** — Before any attacker deployment in the single defended-marker encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant controls the defender.

**Choice** — Place the selected patrol anywhere on the battlefield subject to ordinary legal placement. Place one objective marker.

**Result** — The printed limit for the marker is 6 inches, but the measurement reference is described only as the battlefield. Leave its reference unresolved until the participants supply one.

**Exceptions and limits**

- Default prohibitions on placement in wholly sealed areas still apply. No reference to the centre or a particular edge is specified.

| Field | Value |
| --- | --- |
| marker reference limit in | 6 |
| reference | — |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose attackers and sample the defender patrol](06-encounters.md#m.relic_crews) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Disable an opposing local bonus](06-encounters.md#m.border_objective) · [Measure a distance](01-battle.md#m.distance) · [Defended marker](appendix-a-glossary.md#t.defended_marker)

`m.relic_defender_deploy` · Source pp. 327, 334

<a id="m.relic_cards"></a>

#### Allocate the single-marker encounter hand

**When** — During card selection before one of the three patrol encounters.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The attacker may choose up to three ordinary tactical cards.

**Check** — The defender draws two at random.

**Result** — Compare entire roster ratings. For every complete 100 currency by which the lower side trails, that side may draw one additional random card.

**Exceptions and limits**

- Use the roster values even if the two starting crew values would give a different result.

| Field | Value |
| --- | --- |
| attacker chosen max | 3 |
| defender random | 2 |
| roster difference unit | 100 |


**Related rules** — [Allocate tactical cards](06-encounters.md#m.card_hand) · [Unlock defending tactical cards on alarm](06-encounters.md#m.relic_card_gate) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.relic_cards` · Source pp. 326, 334, 341, 343

<a id="m.relic_layout"></a>

#### Assemble the defended-marker board

**When** — During setup of the single defended-marker encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use the scenario selector as attacker in a campaign. For an independent game the roll-off winner chooses its role.

**Result** — The defender places the central tile. Alternate six more placements, three per participant. Each tile must be adjacent to the original centre tile as well as meeting the ordinary minimum contact with an existing tile.

| Field | Value |
| --- | --- |
| total tiles | 7 |
| outer tiles per side | 3 |
| minimum shared edge in | 6 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Build the seven-tile collection board](06-encounters.md#m.collection_layout) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Walled tile](appendix-a-glossary.md#t.board_tile)

`m.relic_layout` · Source pp. 325, 334

<a id="m.border_objective"></a>

#### Disable an opposing local bonus

**When** — During activation in an encounter using affiliation objective markers.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is within 1 inch of an intact opposing marker.

**Choice** — A standing unit may spend both action slots to disable the marker.

**Result** — Mark that objective disabled once. Its +2 bonus to nearby friendly composure and command checks within 6 inches ceases. The acting unit gains D3 experience in a campaign.

**Exceptions and limits**

- A disabled marker cannot be disabled again. The two-sided border scenario places one in each side’s own half, at least 5 inches from every board edge.

**Related rules** — [Composure](appendix-a-glossary.md#t.composure) · [Command](appendix-a-glossary.md#t.command) · [Double action](appendix-a-glossary.md#t.double_action) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Marker beneficiaries](appendix-a-glossary.md#r.marker_beneficiaries) · [Defended marker](appendix-a-glossary.md#t.defended_marker)

`m.border_objective` · Source pp. 25, 334, 340

<a id="m.relic_end"></a>

#### Resolve the single defended-marker encounter

**When** — On voluntary defending withdrawal or at round end if either side has no units on the board.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — For the ordinary ending count all on-board units to test termination, then exclude incapacitated units when testing victory.

**Result** — A defender with a qualifying unit wins if its marker is intact. An attacker with a qualifying unit wins if that marker was disabled. Any other ordinary ending is a draw.

**Exceptions and limits**

- If the defender voluntarily fails side morale and flees, the attacker wins automatically. Credit the attacking commander with disabling the marker. An ordinary flight after a failed check does not by itself enable this override.

| Field | Value |
| --- | --- |
| test at | end round |
| min qualifying presence | 1 |
| withdrawal credit | attacking commander |


**Related rules** — [Disable an opposing local bonus](06-encounters.md#m.border_objective) · [Declare a whole-side withdrawal](03-campaigns.md#m.withdraw_declare) · [Test for an empty side](06-encounters.md#m.presence_end) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Commander](appendix-a-glossary.md#t.commander) · [Battle](appendix-a-glossary.md#t.battle) · [Defended marker](appendix-a-glossary.md#t.defended_marker)

`m.relic_end` · Source pp. 334

<a id="m.relic_income"></a>

#### Pay both sides according to defended marker state

**When** — After this encounter in a campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — If the marker was disabled, roll D6 for the attacker and D3 for the defender. If intact, roll D3 for the attacker and D6 for the defender.

**Result** — Multiply each side’s own die by ten and add that currency to its reserve.

**Exceptions and limits**

- The marker outcome determines the dice even when the battle ends in a draw.

| Field | Value |
| --- | --- |
| multiplier | 10 |
| dice if disabled | 6, 3 |
| dice if intact | 3, 6 |


**Related rules** — [Resolve the single defended-marker encounter](06-encounters.md#m.relic_end) · [Currency](appendix-a-glossary.md#t.currency) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Defended marker](appendix-a-glossary.md#t.defended_marker)

`m.relic_income` · Source pp. 335

<a id="m.relic_experience"></a>

#### Credit participation and qualify an unspecified command bonus

**When** — After this encounter in a campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Add one experience if the unit participated. For a draw award neither commander a bonus. Otherwise the text gives one additional experience to the higher point scorer’s commander even if absent, but this encounter supplies no point schedule. Leave that recipient unresolved.

**Exceptions and limits**

- The D3 for disabling a marker is a separate event under the shared marker rule. A battle win alone does not supply the missing point ranking.

| Field | Value |
| --- | --- |
| participation | 1 |
| possible command bonus | 1 |
| points schedule | — |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve the single defended-marker encounter](06-encounters.md#m.relic_end) · [Disable an opposing local bonus](06-encounters.md#m.border_objective) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.relic_experience` · Source pp. 334, 335

<a id="m.relic_standing"></a>

#### Apply defended-marker standing changes

**When** — After this encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Give each side 1 standing for a first meeting with the opponent. If the marker was disabled add 2 to the attacker and subtract 2 from the defender. For each side that failed side morale subtract 1 more from its own standing.

| Field | Value |
| --- | --- |
| first meeting bonus | 1 |
| disabled marker delta | 2, -2 |
| failed morale delta | -1 |


**Related rules** — [Resolve the single defended-marker encounter](06-encounters.md#m.relic_end) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Defended marker](appendix-a-glossary.md#t.defended_marker)

`m.relic_standing` · Source pp. 335

<a id="m.guarded_setup"></a>

#### Prepare opposed crews on six tiles

**When** — Before battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The five-container guarded encounter is in use.

**Choice** — In a campaign the scenario chooser attacks. In standalone play the roll-off winner chooses their role.

**Check** — Roll a D6 for defender crew size.

**Result** — Use the ordinary six-tile board and deployment procedures. Choose ten attackers, randomly draw D6 + 3 defenders and apply the asymmetric card allowance.

**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles)

`m.guarded_setup` · Source pp. 336

<a id="m.guarded_place"></a>

#### Conceal the contents of five guarded containers

**When** — During defender deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The five-container guarded encounter is in use.

**Choice** — Assign three supply contents, one empty and one hazardous, hidden from the attacker.

**Result** — Place all five closed containers in the defender’s zone, each at least four inches from the board edge. Keep the assignment secret until opening.

**Related rules** — [Reveal predetermined contents](06-encounters.md#m.container_fixed) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Objective container](appendix-a-glossary.md#t.objective_container)

`m.guarded_place` · Source pp. 336

<a id="m.container_fixed"></a>

#### Reveal predetermined contents

**When** — When the attacker opens a container in the five-container guarded objective scenario.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Five closed containers were secretly stocked by the defender during deployment with three supplies, one empty and one hazardous.

**Choice** — Only the attacker may open these containers.

**Result** — Reveal the preassigned result without rolling. Count a supplies result as a supply-bearing container and an empty result as worthless. Resolve a hazardous result immediately and remove that container.

**Related rules** — [Determine the open container’s contents](06-encounters.md#m.container_open_result) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Container hazard](appendix-a-glossary.md#t.container_hazard)

`m.container_fixed` · Source pp. 336

<a id="m.guarded_result"></a>

#### Determine control of the guarded supplies

**When** — At round end when a side has no units present, or when a side voluntarily fails morale and leaves.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The five-container guarded encounter is in use.

**Result** — Voluntary withdrawal awards the opponent victory. When the defender withdraws the attacker earns the remaining container rewards without triggering hazards. A defender winning by withdrawal earns the ordinary unopened-container rewards. Otherwise compare opened supply containers with the unopened containers still on the board. The attacker needs strictly more, and the defender wins a tie.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Reveal predetermined contents](06-encounters.md#m.container_fixed) · [Pay per supply-bearing container](06-encounters.md#m.guarded_income) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.guarded_result` · Source pp. 336

<a id="m.guarded_income"></a>

#### Pay per supply-bearing container

**When** — After this encounter in a campaign with currency rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The five-container guarded encounter is in use.

**Check** — For each qualifying container roll one D6 for the attacker or two D6 for the defender.

**Result** — Multiply each sum by ten. The attacker earns payments for opened supplies and the defender for unopened supplies. When the defender voluntarily withdraws, award remaining supply payments to the attacker without opening a hazard.

**Related rules** — [Determine control of the guarded supplies](06-encounters.md#m.guarded_result) · [Reveal predetermined contents](06-encounters.md#m.container_fixed) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Currency](appendix-a-glossary.md#t.currency)

`m.guarded_income` · Source pp. 336

<a id="m.guarded_experience"></a>

#### Award experience for the guarded encounter

**When** — After the encounter in a campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The five-container guarded encounter is in use.

**Result** — Each participating unit earns one experience. If attackers opened at least two supply containers, their commander earns one additional experience even if absent.

**Related rules** — [Commander](appendix-a-glossary.md#t.commander) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Reveal predetermined contents](06-encounters.md#m.container_fixed)

`m.guarded_experience` · Source pp. 336

<a id="m.guarded_standing"></a>

#### Award standing for opened supplies and the hazard

**When** — After the encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The five-container guarded encounter is in use.

**Result** — For each supply container opened, add one standing to the attacker and subtract one from the defender. The attacker loses one for opening the hazard. For each side separately, add one for a first meeting and subtract one for failed collective morale.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Reveal predetermined contents](06-encounters.md#m.container_fixed) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.guarded_standing` · Source pp. 336

**Procedures specified elsewhere**

[Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Award experience for participation and command](06-encounters.md#m.tile_ranked_experience) · [Combine score, first meeting and morale standing awards](06-encounters.md#m.tile_ranked_standing) · [Form the patrol pool](06-encounters.md#m.patrol_pool) · [Pay currency by encounter and point rank](06-encounters.md#m.tile_ranked_income)

<a id="topic-337"></a>

## Open-board elimination encounter

Each side chooses ten units and uses ordinary open-board deployment. [Open presence sequence](appendix-c-encounters.md#open-presence "Book page") · Source p. 337.

| Open presence | Ruling |
| --- | --- |
| When to stop | After the final phase at round end, count units on the board. Stop if either side has none. An incapacitated unit still on the board counts as present. |
| How to decide the winner | The sole side with any unit on the board wins, even if its only unit is incapacitated. If both sides have left, record a draw. |
| What else to record | Keep a separate points total for each side. For each opponent who flees or is removed as a casualty, score 3 for a commander, 2 for a deputy or 1 for any other unit. For campaign rewards, also record participants, whether this was a first meeting, and whether each side failed collective morale. |

Source p. 337 uses both the points leader and the battle result in its award wording. If the two give different answers, record the campaign ruling on income and command experience. [Income](#m.presence_income "Book page") · [Command experience](#m.presence_experience "Book page").

### Specification

<a id="m.presence_setup"></a>

#### Set up the board-presence scenario

**When** — Before round one in the two-side board-presence scenario.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Both sides choose ten available units for their starting crews. Each participant may select two eligible general tactical cards.

**Result** — Use the ordinary open board and its deployment procedure. Compare total value of the two starting crews. The lower-value side may draw one extra random tactical card per full 100 difference.

**Exceptions and limits**

- The crew-value calculation differs from the roster-rating test for the separate compensation deck.

| Field | Value |
| --- | --- |
| chosen units | 10 |
| chosen general cards | 2 |
| currency gap per extra draw | 100 |


**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Build the tactical deck](06-encounters.md#m.card_deck) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Place default containers](06-encounters.md#m.default_containers)

`m.presence_setup` · Source pp. 325, 326, 327, 337

<a id="m.presence_points"></a>

#### Credit ranked enemy departures

**When** — When an opposing unit is removed as a casualty or flees in the board-presence scenario.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Score 3 for the commander, 2 for a deputy and 1 for any other rank. Keep a running total per side.

| Field | Value |
| --- | --- |
| commander | 3 |
| deputy | 2 |
| other | 1 |


**Related rules** — [Scenario scoring](appendix-a-glossary.md#r.scenario_scoring) · [Unit rank](appendix-a-glossary.md#t.unit_rank) · [Determine the survivor result](06-encounters.md#m.presence_result) · [Presence transition](appendix-a-glossary.md#r.presence_transition)

`m.presence_points` · Source pp. 337

<a id="m.presence_end"></a>

#### Test for an empty side

**When** — At round end in the board-presence scenario, after end-phase procedures.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Count units physically on the board for each side.

**Result** — End immediately if either count is zero. Otherwise begin another round.

**Exceptions and limits**

- An incapacitated unit still on the board counts as present.

**Related rules** — [Advance the round](01-battle.md#m.round_order) · [Determine the survivor result](06-encounters.md#m.presence_result) · [Removed](appendix-a-glossary.md#t.removed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.presence_end` · Source pp. 337

<a id="m.presence_result"></a>

#### Determine the survivor result

**When** — On termination by the empty-side test.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Result** — The side with any unit remaining wins. If neither side remains, record a draw.

**Related rules** — [Test for an empty side](06-encounters.md#m.presence_end) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Compare points when a side empties](06-encounters.md#m.tile_score_end)

`m.presence_result` · Source pp. 337

<a id="m.presence_income"></a>

#### Pay encounter income

**When** — After this scenario in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — This campaign uses the printed credit rewards.

**Check** — Roll the specified die for each payment.

**Result** — The higher point scorer receives D6 × 10 currency and the loser receives D3 × 5. For a draw the entry gives both sides D6 × 5.

**Exceptions and limits**

- The source mixes point-leader and result terminology; when they designate different sides consult the provenance note.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Credit ranked enemy departures](06-encounters.md#m.presence_points) · [Determine the survivor result](06-encounters.md#m.presence_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.presence_income` · Source pp. 325, 337

<a id="m.presence_experience"></a>

#### Award participation and command experience

**When** — After this scenario in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Give each participating unit 1 experience. Give 1 extra to the commander of the higher point scorer, including an absent commander. A draw gives neither commander the extra point.

**Exceptions and limits**

- The entry switches from points to a draw without defining which kind of tie it means if board result and point result differ.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Credit ranked enemy departures](06-encounters.md#m.presence_points) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander)

`m.presence_experience` · Source pp. 337

<a id="m.presence_standing"></a>

#### Update standing after this scenario

**When** — After this scenario in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Give the highest scoring side 2 standing. Each side gains 1 for a first battle against this opponent. A side that failed collective morale loses 1.

**Related rules** — [Credit ranked enemy departures](06-encounters.md#m.presence_points) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Side morale failure](appendix-a-glossary.md#t.side_morale)

`m.presence_standing` · Source pp. 337

<a id="topic-338"></a>

## Five more open-board encounter variants

Each open-board encounter defines its own objective and exit conditions. Use its procedure for victory even when its campaign reward calls for a separate comparison.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Container raid](appendix-c-encounters.md#container-raid) | 338 | Raiders take four designated containers toward their escape edge while the defender receives growing reserve waves. Compare the number claimed with the number left on the board. Defender withdrawal lets the attackers claim them all. |
| [Open ambush](appendix-c-encounters.md#open-ambush) | 339 | Defenders caught in the ambush can escape at a board edge. The attackers need more defender casualties than escapes. Defenders who flee after morale failure contribute to neither count. |
| [Opposed markers](appendix-c-encounters.md#opposed-markers) | 340 | Each side places a marker that helps nearby friendly units until an opponent disables it. Check the state of both markers and the condition of surviving units. Voluntary withdrawal also credits the winning commander with disabling the opposing marker. |
| [Structure destruction](appendix-c-encounters.md#structure-destruction) | 341–342 | Raiders infiltrate to destroy a fixed structure. They win by destroying it while losing fewer than half their crew as casualties. Destroying it with heavier losses yields a draw. |
| [Captive release](appendix-c-encounters.md#captive-release) | 343 | Rescuers must release the detainees and get them off the board. Extracting all wins, extracting none gives the defender victory, and a partial extraction yields a draw. |

### Specification

<a id="m.raid_roster_cards"></a>

#### Allocate raid cards using the two roster ratings

**When** — During pre-battle card selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the four-container open-board raid.

**Choice** — The attacker may choose two general cards. The defender shuffles and draws two at random. Either side may take its optional extra draws.

**Check** — Compare full roster ratings.

**Result** — Only the side with lower roster value gets an additional random draw per complete 100 currency of difference. Equal ratings and differences below 100 grant no extra draw.

| Field | Value |
| --- | --- |
| chosen attacker cards | 2 |
| random defender cards | 2 |
| roster gap per extra | 100 |


**Related rules** — [Build the tactical deck](06-encounters.md#m.card_deck) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.raid_roster_cards` · Source pp. 326, 338

<a id="m.raid_initial_crews"></a>

#### Select the crews for a four-object raid

**When** — During setup after assigning attacker and defender.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the four-container open-board raid.

**Choice** — The attacker chooses eligible roster members without a numerical crew limit.

**Check** — Roll D3+4 for the defender and draw that many eligible units at random.

**Result** — Use the ordinary open board. Set the undealt defending cards aside for later reserve draws. Give the defender home advantage. The encounter has its own object and unit deployment procedure.

| Field | Value |
| --- | --- |
| defender crew die sides | 3 |
| defender crew add | 4 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Place the four raid objects and deploy the crews](06-encounters.md#m.raid_initial_placement) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion) · [Improve home-side rallying](06-encounters.md#m.home_rally) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.raid_initial_crews` · Source pp. 325, 326, 338

<a id="m.raid_initial_placement"></a>

#### Place the four raid objects and deploy the crews

**When** — After terrain setup and crew selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the four-container open-board raid.

**Choice** — The defender locates the four objective containers anywhere on the board, then deploys its crew. The attacker chooses one edge as the extraction route.

**Result** — Every defender must start within 3 inches of at least one of the four objects. Deploy the entire attacking crew within 6 inches of the chosen edge. Retain the four object IDs and the chosen edge for later claims.

| Field | Value |
| --- | --- |
| starting objects | 4 |
| defender max to any object in | 3 |
| attacker max to chosen edge in | 6 |


**Related rules** — [Select the crews for a four-object raid](06-encounters.md#m.raid_initial_crews) · [Claim designated containers](06-encounters.md#m.raid_claim) · [Leave through the raid edge](06-encounters.md#m.raid_escape) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Position](appendix-a-glossary.md#t.position)

`m.raid_initial_placement` · Source pp. 338

<a id="m.raid_claim"></a>

#### Claim designated containers

**When** — At the start of each final phase in the four-container raid.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side is the attacker and has not failed side morale.

**Check** — Check whether each originally designated container lies within 1 inch of the escape edge chosen during deployment.

**Result** — Claim and remove each qualifying object. Its opened state does not matter. A converted supply cache still qualifies.

**Exceptions and limits**

- An exhausted cache is unavailable. Newly introduced containers do not count.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Supply cache](appendix-a-glossary.md#t.supply_cache) · [Move with a portable objective](06-encounters.md#m.container_carry)

`m.raid_claim` · Source pp. 338

<a id="m.raid_escape"></a>

#### Leave through the raid edge

**When** — At the start of each final phase in the four-container raid.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An attacking unit is within 1 inch of the chosen edge.

**Choice** — Remove that unit if desired.

**Result** — Record departure and count the escaped unit as removed for subsequent side morale tests.

**Exceptions and limits**

- An incapacitated attacker can escape. Failure of side morale blocks claims but still permits unit exits.

**Related rules** — [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Claim designated containers](06-encounters.md#m.raid_claim) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.raid_escape` · Source pp. 338

<a id="m.raid_increasing_reserve"></a>

#### Increase the defending reserve wave each round

**When** — At the start of every final phase.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the four-container open-board raid.

**Check** — Draw randomly from the defending reserve deck.

**Result** — Request one unit in round 1, two in round 2 and one additional unit for each later round. Use available undealt defending units. Apply the ordinary placement roll and edge restrictions.

**Exceptions and limits**

- The raid explicitly advances the usual reserve timing from the end to the start of the final phase. It does not replace the ordinary method for deciding who places arrivals.

| Field | Value |
| --- | --- |
| first wave | 1 |
| added per round | 1 |


**Related rules** — [Select the crews for a four-object raid](06-encounters.md#m.raid_initial_crews) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Round](appendix-a-glossary.md#t.round)

`m.raid_increasing_reserve` · Source pp. 327, 338

<a id="m.raid_result"></a>

#### Resolve the raid and transfer currency

**When** — On a round ending with either side empty in the four-container raid.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Compare the attacker’s claimed count with the count still on the field.

**Result** — A strict majority over the remaining count awards victory to the attacker. Otherwise the defender wins. In campaign play transfer ten times D3 per claimed object from defender to attacker, limited by available funds.

**Exceptions and limits**

- If the defender voluntarily withdraws, the attacker wins and may claim every remaining container.

**Related rules** — [Claim designated containers](06-encounters.md#m.raid_claim) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Currency](appendix-a-glossary.md#t.currency)

`m.raid_result` · Source pp. 338

<a id="m.raid_experience"></a>

#### Award participation and objective experience

**When** — After this encounter in a campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the four-container open-board raid.

**Result** — Add one experience for each unit that participated. Add one more for the attacking commander if the attackers claimed two or more containers, regardless of whether that commander deployed.

| Field | Value |
| --- | --- |
| participant xp | 1 |
| minimum claims | 2 |
| commander bonus | 1 |


**Related rules** — [Claim designated containers](06-encounters.md#m.raid_claim) · [Resolve the raid and transfer currency](06-encounters.md#m.raid_result) · [Commander](appendix-a-glossary.md#t.commander) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.raid_experience` · Source pp. 338

<a id="m.raid_standing"></a>

#### Count claimed and remaining objectives for standing

**When** — After this encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the four-container open-board raid.

**Result** — On the four-object board, each side gains one standing for its first meeting with this opponent. The attacker adds one per claimed object and the defender adds one per object left on the board. If the attacker claimed all four, subtract two from the defender. If all four stayed on the board, subtract two from the attacker.

**Exceptions and limits**

- The text explicitly excludes later-added containers from attacker claims. It does not specify whether an introduced container still present contributes to defender standing. Keep that adjudication separate when additions exist.

| Field | Value |
| --- | --- |
| first meeting | 1 |
| per object | 1 |
| all object count | 4 |
| opposed sweep penalty | -2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Claim designated containers](06-encounters.md#m.raid_claim) · [Resolve the raid and transfer currency](06-encounters.md#m.raid_result) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change)

`m.raid_standing` · Source pp. 338

<a id="m.open_ambush_terrain"></a>

#### Reserve the centre of an open board

**When** — During terrain placement before either crew deploys.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The defender may place all small obstacles.

**Check** — Measure from the nearest part of a large feature to the board centre.

**Result** — Use the ordinary open-board structure and obstacle passes. Keep large features more than 12 inches from the centre. Small obstacles may lie inside that area. The defending deployment area extends 6 inches from the board centre.

**Exceptions and limits**

- Normal container placement still applies because this encounter gives no replacement.

| Field | Value |
| --- | --- |
| large exclusion radius in | 12 |
| defending radius in | 6 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Place default containers](06-encounters.md#m.default_containers) · [Set up a delayed defensive reserve](06-encounters.md#m.ambush_place) · [Measure a distance](01-battle.md#m.distance)

`m.open_ambush_terrain` · Source pp. 14, 325, 339

<a id="m.open_ambush_crews"></a>

#### Choose the attackers and draw the defenders

**When** — Before allocating cards in the open-board centre encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose any number of eligible attackers and a configuration for each selected attacker with alternatives.

**Check** — Roll D3 and add five. Draw that many defenders from the shuffled eligible-unit deck, which has one randomly selected configuration per defender.

**Result** — Use the chosen attackers and the drawn defenders as the respective starting crews. Apply the ordinary role-dependent hand allocation using starting crew value.

**Exceptions and limits**

- The random selection instructions do not specify a fallback if fewer cards exist than the requested draw.

| Field | Value |
| --- | --- |
| defender crew die sides | 3 |
| defender crew constant | 5 |
| attacker limit | — |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Set up a delayed defensive reserve](06-encounters.md#m.ambush_place) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.open_ambush_crews` · Source pp. 326, 339

<a id="m.ambush_place"></a>

#### Set up a delayed defensive reserve

**When** — During deployment of the centre ambush.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The defender uses a randomly selected crew of D3+5. The attacker chooses its crew.

**Choice** — Defender orders its units. No large terrain is placed within 12 inches of centre. The defender may place all scatter terrain.

**Check** — Roll D6 per defender. Place a 1–5 result within 6 inches of centre and set a 6 aside.

**Result** — Deploy attackers at least 12 inches from defenders, reduced to 6 inches if no defender can see the attacker. Then deploy the set-aside defenders anywhere outside enemy engagement.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Determine visibility](01-battle.md#m.shot_sight) · [Engagement](appendix-a-glossary.md#t.contact) · [Reserve the centre of an open board](06-encounters.md#m.open_ambush_terrain) · [Choose the attackers and draw the defenders](06-encounters.md#m.open_ambush_crews)

`m.ambush_place` · Source pp. 339

<a id="m.ambush_result"></a>

#### Compare defender losses with extractions

**When** — When a round ends with either side empty in the centre ambush.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — A defending unit within 1 inch of any edge at the start of a final phase could elect to escape even if incapacitated.

**Check** — Compare defenders actually removed as a casualty against those that escaped through an edge.

**Result** — Award the attacker victory only if actual removals exceed escapes. Otherwise the defender wins.

**Exceptions and limits**

- Fleeing units do not count toward this comparison. Voluntary edge escapes count as removals solely for side morale tests.

**Related rules** — [Flight](appendix-a-glossary.md#t.flight) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Removed](appendix-a-glossary.md#t.removed) · [Test collective morale](01-battle.md#m.side_morale_test) · [Extract a defender at a board edge](06-encounters.md#m.open_ambush_escape)

`m.ambush_result` · Source pp. 339

<a id="m.ambush_start"></a>

#### Grant a first-round activation lead

**When** — Before the first activation of the centre ambush.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side is the attacker.

**Check** — Roll D3.

**Result** — Give the attacker first-round priority and allow that many attacking units to activate before the defender’s first unit.

**Related rules** — [Determine first side](01-battle.md#m.priority_duel) · [Activation](appendix-a-glossary.md#t.activation)

`m.ambush_start` · Source pp. 339

<a id="m.open_ambush_escape"></a>

#### Extract a defender at a board edge

**When** — At the start of each final phase in the open-board centre encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is a defender on the board within 1 inch of any battlefield edge.

**Choice** — Its controller may remove it through that edge.

**Result** — Remove the unit and increase the defender extraction total. Treat it as a removed casualty on subsequent side morale tests. In campaign play award that unit one experience immediately.

**Exceptions and limits**

- An incapacitated defender may still use this option. Treat this departure as an extraction when comparing losses with escapes. Ordinary flight gives no extraction or extraction experience.

| Field | Value |
| --- | --- |
| edge range in | 1 |
| campaign experience | 1 |


**Related rules** — [Compare defender losses with extractions](06-encounters.md#m.ambush_result) · [Test collective morale](01-battle.md#m.side_morale_test) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.open_ambush_escape` · Source pp. 339

<a id="m.open_ambush_experience"></a>

#### Award participation and prevention of extraction

**When** — After the open-board centre encounter in a campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Award a unit one experience for participation. If the defender extraction total is zero, award the attacking commander one additional experience.

**Exceptions and limits**

- The commander receives the prevention bonus even when absent. Each separate award for an actual extraction belongs to the individual escaping defender.

| Field | Value |
| --- | --- |
| participation experience | 1 |
| no escape commander experience | 1 |


**Related rules** — [Extract a defender at a board edge](06-encounters.md#m.open_ambush_escape) · [Compare defender losses with extractions](06-encounters.md#m.ambush_result) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.open_ambush_experience` · Source pp. 339

<a id="m.open_ambush_standing"></a>

#### Compare losses and extractions for campaign standing

**When** — After the open-board centre encounter in campaign play.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Compare actual defender casualties against voluntary defender extractions, using the same two tallies as the victory comparison.

**Result** — If actual casualties exceed extractions, add one standing to the attacker. If extractions exceed actual casualties, add two to the defender. Independently subtract one from each side that failed side morale.

**Exceptions and limits**

- Equal counts give neither side the comparison award even though the defender wins a tie.

| Field | Value |
| --- | --- |
| attacker gain | 1 |
| defender gain | 2 |
| morale penalty | -1 |
| tie gain | 0 |


**Related rules** — [Compare defender losses with extractions](06-encounters.md#m.ambush_result) · [Extract a defender at a board edge](06-encounters.md#m.open_ambush_escape) · [Test collective morale](01-battle.md#m.side_morale_test) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.open_ambush_standing` · Source pp. 339

<a id="m.border_crews"></a>

#### Draw two crews and reserve the remaining units

**When** — During setup of the two-marker encounter on the ordinary open board.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — For each side use a D3 plus 3 for its random crew size.

**Result** — Deal the required count from that side’s shuffled eligible unit cards. Set the remaining cards aside for its own reserves.

**Exceptions and limits**

- The general selection rule supplies one randomized configuration per eligible unit. No procedure resolves a required draw larger than the available deck.

| Field | Value |
| --- | --- |
| crew size | D3+3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Set up the open board](06-encounters.md#m.terrain_open_board) · [Draw a crew](06-encounters.md#m.crew_sample) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.border_crews` · Source pp. 325, 326, 340

<a id="m.border_opening_cards"></a>

#### Determine the initial tactical draw allowance

**When** — Before the two-marker battle starts.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The lower-rated side may take random cards under its allowance.

**Check** — Compare full roster ratings. Count complete differences of 100 currency units.

**Result** — Begin with zero guaranteed cards each. The lower-rated side may draw one additional random card per complete increment.

| Field | Value |
| --- | --- |
| guaranteed | 0 |
| rating step | 100 |
| draws per step | 1 |


**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Accumulate a tactical card after the opening round](06-encounters.md#m.border_round_cards)

`m.border_opening_cards` · Source pp. 340

<a id="m.border_round_cards"></a>

#### Accumulate a tactical card after the opening round

**When** — At the start of a round in the two-marker encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The current round is at least the second.

**Check** — Each participant draws one random card from their own deck.

**Result** — Add the draw to that participant’s available hand. Unused cards can accumulate for use during the battle.

| Field | Value |
| --- | --- |
| first draw round | 2 |
| random cards per side | 1 |


**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Round](appendix-a-glossary.md#t.round) · [Determine the initial tactical draw allowance](06-encounters.md#m.border_opening_cards)

`m.border_round_cards` · Source pp. 340

<a id="m.border_centre_pair"></a>

#### Place one randomly drawn unit per side near the centre

**When** — At the start of two-marker deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The roll-off winner picks a half and places their drawn unit first.

**Check** — Resolve a roll-off, then draw one random unit from each side’s starting crew.

**Result** — Place the first unit in the selected half exactly 1 inch from the board centre. Place the other unit at the same distance in the opposite half.

**Exceptions and limits**

- The ordinary 12-inch separation from the dividing line applies only to the remaining crew members.

| Field | Value |
| --- | --- |
| centre distance in | 1 |
| central units per side | 1 |


**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Position](appendix-a-glossary.md#t.position) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Alternate remaining deployments before placing two markers](06-encounters.md#m.border_deploy_rest)

`m.border_centre_pair` · Source pp. 10, 327, 340

<a id="m.border_deploy_rest"></a>

#### Alternate remaining deployments before placing two markers

**When** — After the two central units have been placed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Select the order of your remaining crew members and choose a legal marker location in your own half.

**Result** — Starting with the first central unit’s participant, alternate one placement per side. Each remaining unit must be in its own half at least 12 inches from the dividing line. After all units are down, each participant places one defended marker in their own half, at least 5 inches from every board edge.

**Exceptions and limits**

- A token or a small terrain feature can represent the marker.

| Field | Value |
| --- | --- |
| minimum line distance in | 12 |
| markers per side | 1 |
| minimum marker edge distance in | 5 |


**Related rules** — [Place one randomly drawn unit per side near the centre](06-encounters.md#m.border_centre_pair) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Defended marker](appendix-a-glossary.md#t.defended_marker) · [Disable an opposing local bonus](06-encounters.md#m.border_objective)

`m.border_deploy_rest` · Source pp. 327, 340

<a id="m.border_reserves"></a>

#### Alternate random arrivals in priority order

**When** — At the start of each final phase in the two-marker encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Place the arriving reserve units one at a time in alternating order, starting with the priority holder.

**Check** — Each participant rolls a D3 and draws that many available cards from their own reserve pool.

**Result** — Deploy those units on board edges more than 6 inches from enemies. When one side runs out, finish deploying the other side’s arrivals.

**Exceptions and limits**

- This scenario brings reserves in at the start of the phase and supplies its own placement order.

| Field | Value |
| --- | --- |
| reserve count per side | D3 |
| enemy exclusion in | 6 |
| placement batch | 1 |


**Related rules** — [Priority marker](appendix-a-glossary.md#t.order_marker) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Draw two crews and reserve the remaining units](06-encounters.md#m.border_crews)

`m.border_reserves` · Source pp. 327, 340

<a id="m.border_result"></a>

#### Resolve the two-objective border battle

**When** — At round end in the two-objective border encounter.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Either side has no units on the field.

**Result** — A side with its own intact marker and at least one unit present that is not incapacitated wins. If both objectives were disabled the result is a draw.

**Exceptions and limits**

- Voluntary withdrawal gives the opponent a win and awards its commander the opposing objective. Other unmatched result combinations are unspecified.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Disable an opposing local bonus](06-encounters.md#m.border_objective) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Commander](appendix-a-glossary.md#t.commander)

`m.border_result` · Source pp. 340

<a id="m.border_income"></a>

#### Calculate two-marker campaign income

**When** — At campaign reward settlement after the two-marker battle.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — For each side roll a D6 if its own marker stayed intact, or a D3 if it was disabled.

**Result** — Multiply the side’s result by 10 and award that amount of currency.

**Exceptions and limits**

- Apply the late-phase scarcity reward replacement when that campaign variant requires it.

| Field | Value |
| --- | --- |
| intact | D6 |
| disabled | D3 |
| currency multiplier | 10 |


**Related rules** — [Defended marker](appendix-a-glossary.md#t.defended_marker) · [Currency](appendix-a-glossary.md#t.currency) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Resolve the two-objective border battle](06-encounters.md#m.border_result)

`m.border_income` · Source pp. 325, 340

<a id="m.border_experience"></a>

#### Award two-marker battle experience

**When** — At campaign reward settlement after the two-marker battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Identify participating units and whether exactly one side had any units left on the board.

**Result** — Give each participating unit 1 experience. Award another 1 to the commander of the sole side with a unit still on the board, including a commander who did not take part.

**Exceptions and limits**

- The command award has no exclusion for incapacitated units in the board count. The marker-disabling experience award is separate.

| Field | Value |
| --- | --- |
| participation | 1 |
| sole present side commander | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander) · [Resolve the two-objective border battle](06-encounters.md#m.border_result) · [Disable an opposing local bonus](06-encounters.md#m.border_objective)

`m.border_experience` · Source pp. 340

<a id="m.border_standing"></a>

#### Settle standing from meetings, markers and failed morale

**When** — At campaign reward settlement after the two-marker battle.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Check each side’s previous meetings, its morale failure and which markers were disabled.

**Result** — A side gains 1 standing for its first battle with this opponent and loses 1 for failing side morale. When exactly one marker was disabled, its owner loses 2 and the other side gains 2.

| Field | Value |
| --- | --- |
| first meeting | 1 |
| morale failure | -1 |
| sole disabled owner | -2 |
| sole intact owner | 2 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Test collective morale](01-battle.md#m.side_morale_test) · [Resolve the two-objective border battle](06-encounters.md#m.border_result) · [Defended marker](appendix-a-glossary.md#t.defended_marker)

`m.border_standing` · Source pp. 340

<a id="m.sabotage_setup"></a>

#### Designate the structure and lay out the board

**When** — Before board setup in the structure-destruction encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The selected encounter specifies this procedure.

**Choice** — In campaign play the attacker targets either a specific opposing holding or the defender’s general area.

**Result** — The defender places the objective before setting up the rest of the open board. A footprint of at least two inches square and placement near the centre are recommended.

**Related rules** — [Set up the open board](06-encounters.md#m.terrain_open_board) · [Damage the fixed raid target](06-encounters.md#m.sabotage_target) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Structure](appendix-a-glossary.md#t.structure)

`m.sabotage_setup` · Source pp. 341

<a id="m.open_patrol_deploy"></a>

#### Deploy patrol first and attackers along the board edges

**When** — After terrain and crew selection in the open-board destruction or rescue encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The selected encounter specifies this procedure.

**Choice** — The defender places the patrol anywhere legal and includes any detainees in the rescue encounter. The attacker chooses any edges and may use several.

**Result** — Place each attacking unit within two inches of an edge. Both encounters use the ordinary open-board setup, five-unit patrol, defending home advantage, asymmetric roster-based cards and the alarm restriction on defender cards.

**Related rules** — [Set up the open board](06-encounters.md#m.terrain_open_board) · [Choose attackers and sample the defender patrol](06-encounters.md#m.relic_crews) · [Allocate the single-marker encounter hand](06-encounters.md#m.relic_cards) · [Unlock defending tactical cards on alarm](06-encounters.md#m.relic_card_gate) · [Assign detained units and patrol](06-encounters.md#m.rescue_setup) · [Improve home-side rallying](06-encounters.md#m.home_rally) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion)

`m.open_patrol_deploy` · Source pp. 341, 343

<a id="m.sabotage_target"></a>

#### Damage the fixed raid target

**When** — When an attacker selects the structure in the destruction encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The defender has placed the target before the rest of terrain.

**Check** — Apply +2 to ranged hit rolls and automatically hit with contact attacks. Use resistance 6 and a 5+ save.

**Result** — At four wounds suffered the objective is destroyed. In a campaign award the acting unit one experience per wound it causes and one extra if it destroys the target.

**Related rules** — [Structure](appendix-a-glossary.md#t.structure) · [Resistance](appendix-a-glossary.md#t.resistance) · [Wounding hit](appendix-a-glossary.md#t.wounding_hit) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.sabotage_target` · Source pp. 341

<a id="m.sabotage_escape"></a>

#### Extract after objective destruction

**When** — At the start of a final phase after the fixed raid target is destroyed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An attacking unit is within 1 inch of any edge.

**Choice** — Remove that unit if desired.

**Result** — Record a scenario exit. It counts as removed for subsequent side morale tests.

**Exceptions and limits**

- An incapacitated attacker may also leave.

**Related rules** — [Damage the fixed raid target](06-encounters.md#m.sabotage_target) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.sabotage_escape` · Source pp. 341

<a id="m.alarm_reserves"></a>

#### Schedule defending reserves on alarm

**When** — In the alarm round and every round thereafter in the destruction or rescue encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side defends and reserves remain.

**Check** — Roll D6 arrivals for this round.

**Result** — Bring in the sampled reserves until the full defending force has arrived.

**Exceptions and limits**

- Resolve the standard arrival procedure where the scenario gives no further placement instruction.

**Related rules** — [Switch to ordinary activations](06-encounters.md#m.alarm_transition) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.alarm_reserves` · Source pp. 341, 343

<a id="m.sabotage_score"></a>

#### Check damage objective and attacker losses

**When** — At round end with at least one side empty in the destruction encounter.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Check target destruction and the share of attacking crew removed as a casualty.

**Result** — An intact target gives the defender victory. A destroyed target gives the attacker victory only below half the crew removed as a casualty. A destroyed target with half or more lost yields a draw.

**Related rules** — [Damage the fixed raid target](06-encounters.md#m.sabotage_target) · [Extract after objective destruction](06-encounters.md#m.sabotage_escape) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.sabotage_score` · Source pp. 341

<a id="m.sabotage_income"></a>

#### Pay for the structure outcome

**When** — During campaign rewards following the destruction encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The selected encounter specifies this procedure.

**Check** — The receiving side rolls one D6.

**Result** — Pay the attacker ten times the die if the target was destroyed. Otherwise pay the defender instead.

**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Check damage objective and attacker losses](06-encounters.md#m.sabotage_score) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.sabotage_income` · Source pp. 342

<a id="m.sabotage_experience"></a>

#### Distribute experience for the structure encounter

**When** — During campaign rewards after the encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The selected encounter specifies this procedure.

**Result** — Give each participant one experience and give the attacker’s commander one additional experience if the structure was destroyed, even when absent.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander) · [Extract after objective destruction](06-encounters.md#m.sabotage_escape)

`m.sabotage_experience` · Source pp. 342

<a id="m.sabotage_standing"></a>

#### Update standing for the structure encounter

**When** — During campaign rewards after the encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The selected encounter specifies this procedure.

**Result** — Each side gains one standing for a first meeting and loses one for failing collective morale. If the target was destroyed, add three to the attacker and subtract one from the defender.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Test collective morale](01-battle.md#m.side_morale_test) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change)

`m.sabotage_standing` · Source pp. 342

<a id="m.rescue_setup"></a>

#### Assign detained units and patrol

**When** — Before deploying a rescue encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — In a campaign the defender must hold at least one attacker in custody.

**Choice** — In a standalone game choose one attacking unit at random as the detainee. The defender sets up patrol units and detainees anywhere, then the attacker deploys within 2 inches of any edges.

**Result** — Mark every detainee ineligible to be attacked, readied or activated while held. Use the stealth patrol procedure for the defender.

**Exceptions and limits**

- For the five-unit random patrol the defender may set units aside before the draw, then return them to the remaining reserve deck.

**Related rules** — [Custody holder](appendix-a-glossary.md#r.custody_holder) · [Form the patrol pool](06-encounters.md#m.patrol_pool) · [Draw a crew](06-encounters.md#m.crew_sample) · [Custody record](appendix-a-glossary.md#t.custody_record)

`m.rescue_setup` · Source pp. 343

<a id="m.rescue_assisted"></a>

#### Free an adjacent detainee

**When** — During an attacker’s activation in the rescue encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting attacker is not itself a captive. A detainee is within 1 inch.

**Choice** — A standing attacker may spend a once-per-activation action to release the detainee.

**Check** — Roll a D6.

**Result** — On 3+ release the detainee. On 1–2 leave it bound. A successful rescuer gains D3 experience in a campaign.

**Related rules** — [Assign detained units and patrol](06-encounters.md#m.rescue_setup) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.rescue_assisted` · Source pp. 25, 343

<a id="m.rescue_self"></a>

#### Attempt unaided release

**When** — In any final phase of the rescue encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — One or more attacking units are still detained.

**Choice** — Nominate any number of them.

**Check** — For each nominated unit roll 2D6 and add its strength.

**Result** — At 13+ release it. At 6 or less inflict one minor injury on the detainee. On intermediate totals it stays held.

**Related rules** — [Assign detained units and patrol](06-encounters.md#m.rescue_setup) · [Strength](appendix-a-glossary.md#t.strength) · [Minor injury](appendix-a-glossary.md#t.minor_injury)

`m.rescue_self` · Source pp. 343

<a id="m.rescue_return"></a>

#### Restore equipment and readiness after release

**When** — Immediately upon release in the rescue encounter and at following round start.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The detainee has just been freed.

**Result** — Return the unit’s equipment on release. Its first ordinary activation opportunity follows the next round’s readiness grant.

**Related rules** — [Free an adjacent detainee](06-encounters.md#m.rescue_assisted) · [Attempt unaided release](06-encounters.md#m.rescue_self) · [Readiness](appendix-a-glossary.md#t.readiness) · [Equipment set](appendix-a-glossary.md#t.unit_loadout)

`m.rescue_return` · Source pp. 343

<a id="m.rescue_escape"></a>

#### Extract released units and their rescuers

**When** — At the start of a final phase in the rescue encounter after detainees have been freed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An attacking unit is within 1 inch of any board edge.

**Choice** — The controller may extract it even if incapacitated.

**Result** — Record departure and count this unit as removed solely for subsequent side morale tests.

**Exceptions and limits**

- The text uses a collective release trigger without saying whether a first release unlocks extraction when multiple detainees remain.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Restore equipment and readiness after release](06-encounters.md#m.rescue_return) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.rescue_escape` · Source pp. 343

<a id="m.rescue_result"></a>

#### Compare freed and extracted detainees

**When** — When a round ends with at least one side absent in the rescue encounter.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Compare the original detained group to those freed and extracted.

**Result** — All freed and extracted gives the attacker victory. None extracted gives the defender victory. Any partial extraction gives a draw.

**Exceptions and limits**

- A defender voluntarily withdrawing gives the attacker automatic victory and frees the captive. The override uses singular wording when a scenario can include several.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign detained units and patrol](06-encounters.md#m.rescue_setup) · [Extract released units and their rescuers](06-encounters.md#m.rescue_escape) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.rescue_result` · Source pp. 343

<a id="m.rescue_experience"></a>

#### Distribute experience for the release encounter

**When** — During campaign rewards after the encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The selected encounter specifies this procedure.

**Result** — Give each participating unit one experience. A released detainee that extracted gains one additional experience. The attacking commander gains one extra, regardless of participation, if every original detainee was released and extracted.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander) · [Extract released units and their rescuers](06-encounters.md#m.rescue_escape)

`m.rescue_experience` · Source pp. 343

<a id="m.rescue_standing"></a>

#### Update standing for the release encounter

**When** — During campaign rewards after the encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The selected encounter specifies this procedure.

**Result** — For each detainee released, add two standing to the attacker and subtract one from the defender. Each side also loses one standing for failing collective morale.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Test collective morale](01-battle.md#m.side_morale_test) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change)

`m.rescue_standing` · Source pp. 343

**Procedures specified elsewhere**

[Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Allocate the single-marker encounter hand](06-encounters.md#m.relic_cards) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Check first-round action capacity](06-encounters.md#m.ambush_limit) · [Choose attackers and sample the defender patrol](06-encounters.md#m.relic_crews) · [Disable an opposing local bonus](06-encounters.md#m.border_objective) · [Unlock defending tactical cards on alarm](06-encounters.md#m.relic_card_gate)

<a id="topic-344"></a>

## Thirteen narrative encounters and moderated alternatives

Narrative encounters add a specific objective, object or timed event. Follow the chosen encounter’s sequence from setup through settlement, including any moderator-controlled alternative.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Central defence](appendix-c-encounters.md#central-defence) | 344 | The attacker replenishes its crew, including recycled casualties. The defender needs a unit still able to hold the position at the start of round seven. Check the separate round-end rule when either side empties. |
| [Central exit](appendix-c-encounters.md#central-exit) | 345–346 | Both sides bring containers through the central exit as the board contracts from the outside. Count containers carried through first, then units that escaped there to break a tie. |
| [Crowded board](appendix-c-encounters.md#crowded-board) | 347–348 | Neutral bystanders respond to the crews and move during the final phase. A sole remaining crew wins only if no more than half the bystanders have become casualties or broken. |
| [Narrow approach](appendix-c-encounters.md#narrow-approach) | 349 | The crews approach while testing composure. Once the accumulated failures trigger the confrontation, resolve the opening activations by reflex and equipment. Sole presence decides the battle. |
| [Moving cargo](appendix-c-encounters.md#moving-cargo) | 350–351 | The defender moves a transport along a clear route before priority each round. Upright, free attackers can collect cargo within one inch of it. The ordinary verdict requires at least ten retained markers when play ends. |
| [Resource harvest](appendix-c-encounters.md#resource-harvest) | 352–353 | Crew members harvest four deposits while risking exposure and temporary abilities. Compare each side’s retained markers at the end. Equal totals draw. |
| [Vault entry](appendix-c-encounters.md#vault-entry) | 354 | Both crews compete for control of a device that opens an objective door. Once it opens, send units inside. The larger group inside wins, and equal counts draw. |
| [Protected unit](appendix-c-encounters.md#protected-unit) | 355 | The defender escorts a special crew member to an extraction edge and tests for departure. Getting there creates the opportunity to leave. Only successful extraction gives the defender victory. |
| [Injured search](appendix-c-encounters.md#injured-search) | 356–357 | The attacker locates and escorts an injured unit amid independent units. The defender wins if the injured unit becomes a casualty. Otherwise the attacker wins when play ends. |
| [Concealed unit](appendix-c-encounters.md#concealed-unit) | 358–359 | A concealed independent unit emerges from a host and follows a directive. The side that destroys the independent unit wins. If neither side destroys it, the result is a draw. |
| [Designated commander](appendix-c-encounters.md#designated-commander) | 360 | The attacker targets the defending commander during a restricted opening. From round two, the reserve clause names the attacker even though setup creates a defending reserve. At the end, an incapacitated or removed commander gives the attacker victory. |
| [Hazard course](appendix-c-encounters.md#hazard-course) | 361–362 | Attackers run a course to claim its objective while defenders may remain off board. Heavy losses can allow the attackers to withdraw. They must claim the objective to win. |
| [Emerging target](appendix-c-encounters.md#emerging-target) | 363–364 | Injuries place hazard markers. Destroying the sixth marker brings out the primary target. Victory goes to the side that destroys that target. The optional replacement has its own profile and possible companion. |

### Specification

<a id="m.holdout_configuration"></a>

#### Set the participants and special rule for central defence

**When** — Before a moderated or multiplayer battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The central defence encounter is in use.

**Choice** — The moderator may take the attacking role with an original roster of roughly the defender’s value. Alternatively two or more attacking sides can cooperate, optionally with moderator assistance.

**Result** — Compare the combined attacking roster value with the defender’s. With multiple attackers at or above twice the defender’s value, disable the special rule that recycles casualties and offers round-end reserves. The separately listed final-phase arrival has no such exclusion.

**Related rules** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Schedule successive attacking reserves](06-encounters.md#m.holdout_wave) · [Return an attacking casualty to its reserve pool](06-encounters.md#m.holdout_recycle)

`m.holdout_configuration` · Source pp. 344

<a id="m.holdout_crews"></a>

#### Select attackers and sample the defending crew

**When** — During central defence setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The central defence encounter is in use.

**Choice** — Choose the required attackers; the defender draws at random.

**Check** — Roll D3 separately for each side.

**Result** — On the standard board, the attacker chooses D3 + 6 units, keeping the unchosen units as reserves. Draw D3 + 5 eligible defenders. The defender has home advantage. Use the encounter role assignment and asymmetric card hand based on crew values.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Improve home-side rallying](06-encounters.md#m.home_rally) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards)

`m.holdout_crews` · Source pp. 344

<a id="m.holdout_deploy"></a>

#### Place defenders near the centre before placing attackers

**When** — After forming the starting crews.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The central defence encounter is in use.

**Choice** — The attacker may use any combination of edges.

**Result** — Place the full defending crew within six inches of board centre. Then place each attacker within two inches of a chosen edge, with no requirement to group the attackers.

**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Board](appendix-a-glossary.md#t.board) · [Measure a distance](01-battle.md#m.distance)

`m.holdout_deploy` · Source pp. 344

<a id="m.holdout_result"></a>

#### Check board presence and the seventh-round defence

**When** — At round end and at the start of round seven.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The central defence encounter is in use.

**Result** — End the battle at round end if either side has no units on the board. At the start of round seven, award victory to the defender if at least one defending unit on the board is neither incapacitated nor panicked. Otherwise the attacker wins. The text gives no express procedure for reaching that checkpoint if the attackers alone leave earlier while defenders remain.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Round](appendix-a-glossary.md#t.round) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Board](appendix-a-glossary.md#t.board)

`m.holdout_result` · Source pp. 344

<a id="m.holdout_wave"></a>

#### Schedule successive attacking reserves

**When** — During each final phase or at round end, including round one.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The central defence encounter is in use.

**Choice** — The special rule makes the round-end wave optional.

**Check** — Roll D6 for the number of arriving reserve units.

**Result** — The special rule permits an attacking wave at the end of each round. A second instruction gives the attacker a D6 wave at the beginning of each final phase. Use ordinary random draws and reserve placement. The source does not say whether the instructions describe separate arrivals or one wave at different times.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Set the participants and special rule for central defence](06-encounters.md#m.holdout_configuration) · [Return an attacking casualty to its reserve pool](06-encounters.md#m.holdout_recycle)

`m.holdout_wave` · Source pp. 344

<a id="m.holdout_recycle"></a>

#### Return an attacking casualty to its reserve pool

**When** — When an attacking unit suffers casualty removal under the enabled special rule.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The central defence encounter is in use.

**Result** — Remove it from the board. Replace the ordinary persistent-injury roll with adding its card to the attacking reserve pool. If drawn again it returns fresh and its previous conditions are cleared.

**Related rules** — [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Set the participants and special rule for central defence](06-encounters.md#m.holdout_configuration)

`m.holdout_recycle` · Source pp. 344

<a id="m.holdout_rewards"></a>

#### Pay currency and adjust standing by duration

**When** — At campaign settlement, based on the round the defenders reached.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The central defence encounter is in use.

**Check** — Use independent dice for each side’s currency.

**Result** — For rounds 1–2, attackers gain three standing and ten times 2D6 currency; defenders lose three standing and earn zero. For 3–4, attackers gain two standing and ten times D6, defenders one standing and ten times D3. For 5–6, attackers gain one standing and ten times D3, defenders two standing and ten times D6. From round seven, attackers lose three standing and earn zero; defenders gain three standing and ten times 2D6.

| Field | Value |
| --- | --- |
| side order | attacker, defender |
| currency multiplier | 10 |
| rows | (min round = 1 · standing delta = 3, -3 · currency dice = (2, 6), (0, 6)), (min round = 3 · standing delta = 2, 1 · currency dice = (1, 6), (1, 3)), (min round = 5 · standing delta = 1, 2 · currency dice = (1, 3), (1, 6)), (min round = 7 · standing delta = -3, 3 · currency dice = (0, 6), (2, 6)) |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.holdout_rewards` · Source pp. 344

<a id="m.holdout_experience"></a>

#### Award participation and surviving-defender experience

**When** — At campaign settlement following central defence.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The central defence encounter is in use.

**Check** — Roll D3 separately for each qualifying defender.

**Result** — Each participant gains one experience. Add D3 for each defending unit still present at round seven that is neither incapacitated nor panicked.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Panic](appendix-a-glossary.md#t.withdrawal_condition)

`m.holdout_experience` · Source pp. 344

<a id="m.central_exit_setup"></a>

#### Establish a central exit and draw crews

**When** — Before deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The shrinking-board central-exit encounter is in use.

**Choice** — Use the ordinary setup for the chosen board format. Mark the centre as the escape point. On an open board prefer an elevated central position when suitable terrain is available.

**Check** — For each side roll D3+4 and draw that many eligible crew members at random.

**Result** — Both participants may choose two general cards. The cheaper starting crew may take one extra random card per complete 100 of difference in starting crew value.

**Exceptions and limits**

- The tile variant gives no tile count of its own. Supply the agreed layout when applying the ordinary tile rules.

| Field | Value |
| --- | --- |
| crew die sides | 3 |
| crew add | 4 |
| chosen cards | 2 |
| crew value gap per extra draw | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.central_exit_setup` · Source pp. 325, 326, 345

<a id="m.central_exit_container_place"></a>

#### Place spaced objects before crew deployment

**When** — After establishing the exit and before placing either crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The central-exit encounter is in use.

**Choice** — The roll-off winner places the first container. The participants then take turns placing the others.

**Check** — Measure to the closest edge, every object already placed, and the central exit.

**Result** — A proposed position needs at least 8 inches of clearance from each edge and each earlier container, and at least 12 inches from the exit.

**Exceptions and limits**

- The general object rule calls for at least two. The encounter specifies placement order and distances but gives no final count.

| Field | Value |
| --- | --- |
| edge min in | 8 |
| object min in | 8 |
| exit min in | 12 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Place default containers](06-encounters.md#m.default_containers)

`m.central_exit_container_place` · Source pp. 325, 328, 345

<a id="m.central_exit_deploy"></a>

#### Deploy the crews along opposite edges

**When** — After placing the containers.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Both sides are ready for crew deployment.

**Choice** — The winner of a fresh roll-off chooses a board edge and deploys its entire crew first.

**Check** — Roll one D6 per side and repeat ties for this separate roll-off.

**Result** — The first crew deploys within 6 inches of its chosen edge. The other crew deploys within 6 inches of the opposite edge.

| Field | Value |
| --- | --- |
| edge max in | 6 |


**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Place spaced objects before crew deployment](06-encounters.md#m.central_exit_container_place)

`m.central_exit_deploy` · Source pp. 10, 345

<a id="m.central_exit_result"></a>

#### Resolve contraction, round-end presence and central-exit victory

**When** — At round start on full contraction, at round end on an empty side, or when one side voluntarily abandons the encounter.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The central-exit encounter is in use.

**Result** — End immediately when contraction removes the last playable area at round start. At round end stop if either side has no units on the board. Compare containers physically carried out through the exit, then numbers of units that left through it. Equal counts on both measures give a draw.

**Exceptions and limits**

- A voluntary morale failure followed by flight makes the opponent the winner. The winner claims containers still on the board. Track these claims separately from objects physically carried through the exit.

| Field | Value |
| --- | --- |
| tiebreak order | containers through exit, units through exit |


**Related rules** — [Battle](appendix-a-glossary.md#t.battle) · [Round](appendix-a-glossary.md#t.round) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Leave through the central exit](06-encounters.md#m.central_exit_departure) · [Declare a whole-side withdrawal](03-campaigns.md#m.withdraw_declare)

`m.central_exit_result` · Source pp. 345

<a id="m.central_exit_contraction"></a>

#### Decide whether the board contracts this round

**When** — At round start from round three onward.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The encounter continues and playable terrain remains.

**Check** — The priority holder rolls D6. Close the board on 3–6.

**Result** — On a successful check apply the contraction rule for the current board format. Continue testing each round until the encounter or board ends.

**Exceptions and limits**

- In a moderated game the moderator may decide when a contraction occurs instead of rolling. That alternative does not explicitly resolve whether contraction may begin before the normal third-round window.

| Field | Value |
| --- | --- |
| first ordinary round | 3 |
| trigger min | 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Remove one outside tile on contraction](06-encounters.md#m.central_exit_tile_loss) · [Remove opposing board strips on contraction](06-encounters.md#m.central_exit_strip_loss) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Priority marker](appendix-a-glossary.md#t.order_marker) · [Round](appendix-a-glossary.md#t.round)

`m.central_exit_contraction` · Source pp. 345

<a id="m.central_exit_moderator_entities"></a>

#### Introduce optional independent units near a contraction

**When** — When moderating the central-exit encounter.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderated alternative is active.

**Choice** — At the start of a round the moderator may put one stationary hazard anywhere on the board. The moderator may also add independent mobile units, assign their profiles and have them head for the exit.

**Result** — Use the ordinary proximity-trigger profile for a placed stationary hazard. The added mobile units use the profiles chosen for them.

**Exceptions and limits**

- The stationary marker timing and placement here override its ordinary once-after-deployment placement restrictions. The source does not supply a mandatory count or fixed profile for mobile additions.

| Field | Value |
| --- | --- |
| optional stationary markers per round | 1 |


**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Test the nearby hazard](06-encounters.md#m.proximity_trigger) · [Add an optional stationary hazard](06-encounters.md#m.proximity_place) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.central_exit_moderator_entities` · Source pp. 329, 345

<a id="m.central_exit_tile_loss"></a>

#### Remove one outside tile on contraction

**When** — When contraction occurs on the tile board.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — At least one tile remains.

**Check** — Select one of the outermost remaining tiles at random.

**Result** — Remove the selected tile. Keep the tile bearing the central exit until only that tile is left. Process units caught on the removed tile.

**Exceptions and limits**

- When the final tile goes, the round-start termination applies immediately.

| Field | Value |
| --- | --- |
| tiles removed per contraction | 1 |


**Related rules** — [Walled tile](appendix-a-glossary.md#t.board_tile) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Test a unit caught in a vanishing area](06-encounters.md#m.central_exit_displacement) · [Resolve contraction, round-end presence and central-exit victory](06-encounters.md#m.central_exit_result)

`m.central_exit_tile_loss` · Source pp. 345

<a id="m.central_exit_strip_loss"></a>

#### Remove opposing board strips on contraction

**When** — When contraction occurs on an open board.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The board still has playable area.

**Check** — Choose one board edge at random and identify its opposite.

**Result** — Remove the playable strip within 6 inches of each of these two edges, including terrain there. Identify units caught in the disappearing areas and use the displacement check.

**Exceptions and limits**

- If the paired strips consume the entire board the battle ends at this round start.

| Field | Value |
| --- | --- |
| strip depth in | 6 |
| edges per contraction | 2 |


**Related rules** — [Board](appendix-a-glossary.md#t.board) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Test a unit caught in a vanishing area](06-encounters.md#m.central_exit_displacement) · [Resolve contraction, round-end presence and central-exit victory](06-encounters.md#m.central_exit_result)

`m.central_exit_strip_loss` · Source pp. 345

<a id="m.central_exit_displacement"></a>

#### Test a unit caught in a vanishing area

**When** — On removal of a tile or an open-board strip.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is caught in the removed area.

**Check** — Check reflexes on D6, passing when the die reaches or exceeds the rating.

**Result** — On failure remove the unit as a casualty. On success move it to the nearest tile or area still on the board.

**Exceptions and limits**

- If several positions are equally near the source does not prescribe a tie order. A passed test on the final disappearing board has no surviving destination; the battle ends under the contraction rule.

| Field | Value |
| --- | --- |
| die sides | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Reflex](appendix-a-glossary.md#t.reflex) · [Position](appendix-a-glossary.md#t.position) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Resolve contraction, round-end presence and central-exit victory](06-encounters.md#m.central_exit_result)

`m.central_exit_displacement` · Source pp. 7, 345

<a id="m.central_exit_departure"></a>

#### Leave through the central exit

**When** — At the start of any final phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is on the board within 1 inch of the central exit.

**Choice** — Either side may choose to remove its qualifying unit, including an incapacitated unit.

**Result** — Record an escape through the centre and remove the unit for the rest of the battle. Count it as a casualty from then on when checking its side’s morale. Record any container it actually carries through the exit.

| Field | Value |
| --- | --- |
| exit max in | 1 |


**Related rules** — [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Move with a portable objective](06-encounters.md#m.container_carry) · [Test collective morale](01-battle.md#m.side_morale_test) · [Resolve contraction, round-end presence and central-exit victory](06-encounters.md#m.central_exit_result)

`m.central_exit_departure` · Source pp. 345

<a id="m.central_exit_income"></a>

#### Pay for containers carried through the centre

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Campaign currency rewards apply.

**Check** — Roll one D3 per container that the side carried out through the escape point.

**Result** — Add ten times the sum to the side’s reserve currency.

| Field | Value |
| --- | --- |
| payment die sides | 3 |
| currency multiplier | 10 |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Leave through the central exit](06-encounters.md#m.central_exit_departure) · [Resolve contraction, round-end presence and central-exit victory](06-encounters.md#m.central_exit_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.central_exit_income` · Source pp. 325, 346

<a id="m.central_exit_experience"></a>

#### Award participation, escape and carrying experience

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the central-exit encounter’s unit rewards.

**Result** — Award one experience for participation. Give a further one for leaving through the centre and one more to a unit that carried a container when leaving. Apply these awards to the individual unit.

| Field | Value |
| --- | --- |
| participation | 1 |
| escape | 1 |
| carried container on escape | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Leave through the central exit](06-encounters.md#m.central_exit_departure)

`m.central_exit_experience` · Source pp. 346

<a id="m.central_exit_standing"></a>

#### Award standing for successful extraction

**When** — After the central-exit encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use actual unit escapes and carried containers.

**Result** — Add one standing if any member of the side left via the centre. Add one more for each container the side carried off the board.

| Field | Value |
| --- | --- |
| any escape bonus | 1 |
| per container | 1 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Leave through the central exit](06-encounters.md#m.central_exit_departure) · [Resolve contraction, round-end presence and central-exit victory](06-encounters.md#m.central_exit_result)

`m.central_exit_standing` · Source pp. 346

<a id="m.crowd_setup"></a>

#### Prepare two crews for an encounter with bystanders

**When** — Before deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each side may choose two tactical cards. The side with the cheaper starting crew may draw additional random cards.

**Check** — For each side roll D3, add four, and draw that many cards from its shuffled eligible crew deck.

**Result** — Use ordinary battlefield setup. Add one optional random tactical draw per full 100 currency by which a starting crew trails its opponent.

**Exceptions and limits**

- The source gives no special terrain arrangement. Its suggested scenery is optional. Pages 326 and 347 give no reduced-deck procedure if there are fewer eligible cards than the draw.

| Field | Value |
| --- | --- |
| crew die sides | 3 |
| crew constant | 4 |
| chosen cards | 2 |
| difference per draw | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Place default containers](06-encounters.md#m.default_containers) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_setup` · Source pp. 325, 326, 347

<a id="m.crowd_deploy_unit"></a>

#### Alternate deployment across the board

**When** — Before placing bystanders.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Place one remaining crew unit anywhere satisfying the separation rule.

**Check** — Roll off to determine the first participant.

**Result** — Alternate unit placement. Each proposed position must be at least 6 inches from every previously deployed unit on either side. The first unit has no existing unit to clear.

| Field | Value |
| --- | --- |
| separation in | 6 |


**Related rules** — [Prepare two crews for an encounter with bystanders](06-encounters.md#m.crowd_setup) · [Measure a distance](01-battle.md#m.distance) · [Position](appendix-a-glossary.md#t.position) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_deploy_unit` · Source pp. 10, 347

<a id="m.crowd_deploy_bystander"></a>

#### Place the encountered population

**When** — After both crews have finished deploying.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — In ordinary play alternate placement of one bystander per participant. In the optional refereed mode the referee chooses all positions.

**Check** — Roll one D6 and add six to determine the population.

**Result** — In ordinary play place each bystander at least 6 inches from the board edge. In refereed play the referee may place the same population anywhere on the board.

**Exceptions and limits**

- The ordinary instructions do not identify the first bystander placer. The six-inch separation used for crew deployment does not carry over to the bystanders.

| Field | Value |
| --- | --- |
| population die sides | 6 |
| population constant | 6 |
| ordinary edge min in | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Alternate deployment across the board](06-encounters.md#m.crowd_deploy_unit) · [Use the bystander profile in the crowd encounter](06-encounters.md#m.crowd_profile) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Measure a distance](01-battle.md#m.distance) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_deploy_bystander` · Source pp. 347

<a id="m.crowd_result"></a>

#### End the encounter and test the surviving population

**When** — At the end of each round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Count bystanders removed as casualties or currently panicked once each against the initial population.

**Result** — If either participating side has no crew units remaining, end the battle. If exactly one side has crew units left and no more than half the population is affected, that side wins. In every other terminal state the result is a draw.

**Exceptions and limits**

- Bystanders are outside both competing crews. A bystander that rallied before the final count contributes only if also removed.

| Field | Value |
| --- | --- |
| safe threshold numerator | 1 |
| safe threshold denominator | 2 |


**Related rules** — [Place the encountered population](06-encounters.md#m.crowd_deploy_bystander) · [Remove a bystander upon loss of its last reserve point](06-encounters.md#m.crowd_damage) · [Resolve a triggered bystander’s response](06-encounters.md#m.crowd_reaction) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Test for an empty side](06-encounters.md#m.presence_end) · [Battle](appendix-a-glossary.md#t.battle) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_result` · Source pp. 347

<a id="m.crowd_reaction"></a>

#### Resolve a triggered bystander’s response

**When** — After a qualifying action has finished resolving.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — This bystander triggered from that action.

**Choice** — In referee-controlled play the referee chooses one of the three responses in place of rolling.

**Check** — Otherwise roll a separate D6 for this bystander.

**Result** — On 1–2 take one ranged action with the encounter’s designated sidearm against the nearest unit. On 3–4 do nothing. On 5–6 gain panic, applying the normal panic procedures, including the final-phase composure check to rally.

**Exceptions and limits**

- The nearest target need not have caused the triggering event. The table gives no tiebreak for equally near targets and gives no sidearm statistics in the encounter entry.

| Field | Value |
| --- | --- |
| ranged faces | 1, 2 |
| hold faces | 3, 4 |
| panic faces | 5, 6 |
| ranged actions | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Identify bystanders reacting to one resolved action](06-encounters.md#m.crowd_triggers) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Ranged item](appendix-a-glossary.md#t.ranged_item) · [Reaction attack](appendix-a-glossary.md#t.reaction) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_reaction` · Source pp. 347

<a id="m.crowd_extra_side"></a>

#### Allow an optional referee-controlled side to enter

**When** — During round three of a refereed encounter.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The participants use the optional refereed form.

**Choice** — The referee may create and introduce an additional side.

**Result** — Create the optional side under the referee’s control. The general guidance permits an existing roster template, a standalone-style budget roughly matching the participants or a larger one, and equipment and skills appropriate to the role.

**Exceptions and limits**

- The optional paragraph supplies no exact arrival step, deployment position, activation order or change to the two-side victory conditions.

| Field | Value |
| --- | --- |
| arrival round | 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place the encountered population](06-encounters.md#m.crowd_deploy_bystander) · [Roster](appendix-a-glossary.md#t.roster) · [Round](appendix-a-glossary.md#t.round) · [Scenario](appendix-a-glossary.md#t.scenario) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_extra_side` · Source pp. 266, 347

<a id="m.crowd_damage"></a>

#### Remove a bystander upon loss of its last reserve point

**When** — When resolving reserve loss against an on-board bystander.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Result** — Reduce its reserve as normal. If this reaches zero immediately remove the bystander as a casualty and skip the injury roll.

| Field | Value |
| --- | --- |
| removal threshold | 0 |
| injury dice at zero | 0 |


**Related rules** — [Use the bystander profile in the crowd encounter](06-encounters.md#m.crowd_profile) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Injury die](appendix-a-glossary.md#t.injury_die) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_damage` · Source pp. 347

<a id="m.crowd_profile"></a>

#### Use the bystander profile in the crowd encounter

**When** — When creating a bystander in this encounter.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Result** — Use the listed ordinary profile for each bystander. Move, resolve stray hits, engage and apply suppression under the usual unit rules. Give the bystander its encounter reactions and final-phase movement in place of an ordinary action-phase activation.

**Exceptions and limits**

- The general reference permits referee-selected inexpensive equipment. The encounter specifies the sidearm for its ranged reaction.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 5 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 5 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 8 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 9 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 9 |


**Related rules** — [Identify bystanders reacting to one resolved action](06-encounters.md#m.crowd_triggers) · [Remove a bystander upon loss of its last reserve point](06-encounters.md#m.crowd_damage) · [Move each bystander in the final phase](06-encounters.md#m.crowd_drift) · [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Determine ordinary upright engagement](01-battle.md#m.standing_contact_state) · [Assign independent bystander activations](07-independent-units.md#m.civilian_control) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Reflex](appendix-a-glossary.md#t.reflex) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Command](appendix-a-glossary.md#t.command) · [Composure](appendix-a-glossary.md#t.composure) · [Resolve](appendix-a-glossary.md#t.resolve) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_profile` · Source pp. 266, 347, 406

<a id="m.crowd_triggers"></a>

#### Identify bystanders reacting to one resolved action

**When** — After resolving the action and its effects.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Check** — Measure from each bystander to the unit taking a ranged action, the unit taking a contact action, the final centre of an area marker after scatter, and any unit or bystander hit by a ranged attack, as applicable.

**Result** — Trigger a bystander within 12 inches of the ranged action or within 6 inches of any of the other three events. Resolve one reaction separately for each triggered bystander for this action.

**Exceptions and limits**

- A scattered area uses its final location. A single action can meet several trigger conditions for the same bystander. The page gives no explicit repeat or nesting limit if a reaction itself generates another qualifying action.

| Field | Value |
| --- | --- |
| trigger radii in | ranged action = 12 · contact action = 6 · area marker after scatter = 6 · ranged hit on unit or bystander = 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve a triggered bystander’s response](06-encounters.md#m.crowd_reaction) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Resolve a contact attack and its replies in order](01-battle.md#m.contact_sequence) · [Measure a distance](01-battle.md#m.distance) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_triggers` · Source pp. 347

<a id="m.crowd_drift"></a>

#### Move each bystander in the final phase

**When** — During the final phase, for bystanders remaining on the board.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Take turns moving bystanders. On a marked hit the current mover chooses its direction. In referee-controlled play the referee controls the bystanders.

**Check** — Roll a direction die separately for each bystander. On an arrow use its indicated direction.

**Result** — Move its full movement allowance along the resulting direction, stopping at terrain contact or the one-inch boundary around another model.

**Exceptions and limits**

- The rules supply no separate ordering for this encounter movement relative to individual rally.

| Field | Value |
| --- | --- |
| default move in | 5 |
| other model boundary in | 1 |


**Related rules** — [Use the bystander profile in the crowd encounter](06-encounters.md#m.crowd_profile) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Measure a distance](01-battle.md#m.distance) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_drift` · Source pp. 266, 347

<a id="m.crowd_liability"></a>

#### Settle the penalty for one attributable bystander casualty

**When** — After the battle when settling campaign rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side was responsible for this bystander being removed as a casualty.

**Choice** — Pay the full assessed amount if able, or forgo payment.

**Check** — For this bystander roll D3 and multiply by ten for the charge. If unable or unwilling to pay, roll D3 for the alternative standing loss.

**Result** — Subtract the full charge from available currency when paid. Otherwise reduce standing by the penalty roll. Resolve each attributable removal separately.

**Exceptions and limits**

- Panic alone creates no charge. The encounter supplies no special method for assigning responsibility for indirect or contested removals.

| Field | Value |
| --- | --- |
| currency die sides | 3 |
| currency multiplier | 10 |
| standing die sides | 3 |


**Related rules** — [Remove a bystander upon loss of its last reserve point](06-encounters.md#m.crowd_damage) · [Currency](appendix-a-glossary.md#t.currency) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Campaign](appendix-a-glossary.md#t.campaign) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_liability` · Source pp. 348

<a id="m.crowd_experience"></a>

#### Award experience for participation and bystander outcomes

**When** — After the battle in campaign play.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Count the original population still free of both casualty removal and panic.

**Result** — Each participant gains one experience. A participating unit on the victorious side gets one additional experience if at least half the population is free of both states, increased to two additional experience if all are free.

**Exceptions and limits**

- An absent unit gets neither award. A drawn encounter supplies no victorious side for the bonus.

| Field | Value |
| --- | --- |
| participation | 1 |
| half or more bonus | 1 |
| all free bonus | 2 |


**Related rules** — [End the encounter and test the surviving population](06-encounters.md#m.crowd_result) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Campaign](appendix-a-glossary.md#t.campaign) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_experience` · Source pp. 348

<a id="m.crowd_standing"></a>

#### Award side standing for attendance and a qualifying victory

**When** — After the battle in campaign play.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D3 for the additional qualifying award.

**Result** — Add one standing to each participating side. A side alone on the board gains a further D3+1 if no more than half of the bystanders are removed or panicked.

**Exceptions and limits**

- Apply casualty-related financial penalties and their alternative standing losses separately.

| Field | Value |
| --- | --- |
| participation | 1 |
| bonus die sides | 3 |
| bonus constant | 1 |


**Related rules** — [End the encounter and test the surviving population](06-encounters.md#m.crowd_result) · [Settle the penalty for one attributable bystander casualty](06-encounters.md#m.crowd_liability) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Campaign](appendix-a-glossary.md#t.campaign) · [Bystander](appendix-a-glossary.md#t.bystander)

`m.crowd_standing` · Source pp. 348

<a id="m.narrow_approach_setup"></a>

#### Set up the narrow board and small crews

**When** — Before deploying for the approach encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use either a straight walled corridor of three tiles or an open board roughly 36 inches long by 12 inches wide.

**Check** — Each side deals a random crew of D3+1 eligible units.

**Result** — Keep a clear sight line along the length of the board. Both sides play without tactical cards.

| Field | Value |
| --- | --- |
| walled tile count | 3 |
| open board approx in | 36, 12 |
| random crew | D3+1 |
| card count | 0 |


**Related rules** — [Draw a crew](06-encounters.md#m.crew_sample) · [Walled tile](appendix-a-glossary.md#t.board_tile) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.narrow_approach_setup` · Source pp. 326, 349

<a id="m.narrow_approach_deploy"></a>

#### Deploy each crew as a group at a short edge

**When** — During narrow-board deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Place the entire first crew, then the other crew. Each places its units on ground level 10 inches from its short edge.

**Check** — Roll off for first placement. Check each unit against another friendly unit within 1 inch and check that the crews can see each other.

**Result** — A unit can meet the companion requirement by being near any other friendly unit. The crew need not form a single connected group.

| Field | Value |
| --- | --- |
| edge distance in | 10 |
| companion radius in | 1 |
| minimum other companions | 1 |


**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Position](appendix-a-glossary.md#t.position) · [Determine visibility](01-battle.md#m.shot_sight) · [Trace sight on flat tiles](01-battle.md#m.shot_sight_tile) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.narrow_approach_deploy` · Source pp. 10, 349

<a id="m.narrow_approach_test"></a>

#### Accumulate composure failures by unit and crew

**When** — When a unit activates before either crew triggers the synchronized sequence.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Make the unit’s composure check by comparing 2D6 with its threshold.

**Result** — On failure add one to the unit’s count and its crew’s total. At six failures across that crew, interrupt the approach immediately and begin the synchronized sequence.

**Exceptions and limits**

- A unit may contribute more than one failure across successive activations. The count includes earlier rounds.

| Field | Value |
| --- | --- |
| crew failure trigger | 6 |
| failed check increment | 1 |


**Related rules** — [Composure](appendix-a-glossary.md#t.composure) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Restore all on-board units to readiness](06-encounters.md#m.narrow_approach_trigger) · [Activation](appendix-a-glossary.md#t.activation)

`m.narrow_approach_test` · Source pp. 7, 349

<a id="m.narrow_approach_trigger"></a>

#### Restore all on-board units to readiness

**When** — Immediately on the sixth approach failure by one crew.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Result** — Mark every unit still on the board ready, including units that activated earlier. Then test each on-board unit’s reflex for the synchronized sequence.

| Field | Value |
| --- | --- |
| readied scope | all on board |


**Related rules** — [Restore activation eligibility](01-battle.md#m.ready_board) · [Accumulate composure failures by unit and crew](06-encounters.md#m.narrow_approach_test) · [Test reflex with the currently used item](06-encounters.md#m.narrow_reflex_check) · [Activation](appendix-a-glossary.md#t.activation)

`m.narrow_approach_trigger` · Source pp. 349

<a id="m.narrow_approach_move"></a>

#### Restrict approach movement before the trigger

**When** — While the initial approach continues during a unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The unit may take at most one repeatable movement action and no other action.

**Result** — The move must approach the opposing crew, cover no more than 3 inches and stay out of new cover. If the proposed path would bring the unit closer than 4 inches to any enemy, the unit takes no action.

| Field | Value |
| --- | --- |
| maximum move in | 3 |
| minimum enemy distance in | 4 |
| maximum move actions | 1 |


**Related rules** — [Move along a path](01-battle.md#m.ordinary_move) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Cover grade](appendix-a-glossary.md#t.cover_grade) · [Accumulate composure failures by unit and crew](06-encounters.md#m.narrow_approach_test)

`m.narrow_approach_move` · Source pp. 349

<a id="m.narrow_reflex_check"></a>

#### Test reflex with the currently used item

**When** — After all on-board units become ready for the synchronized sequence.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll a D6 against the unit’s reflex threshold. Add 1 when using a sidearm. The cumbersome item clause combines a subtraction instruction with a signed value of −2.

**Result** — Record whether the modified roll meets the threshold. The signed-penalty reading applies −2. Literal subtraction of the printed negative number applies +2.

**Exceptions and limits**

- Use the item being used for the test. Carrying an unused item does not change the roll.

| Field | Value |
| --- | --- |
| sidearm roll modifier | 1 |
| cumbersome signed modifier | -2 |
| cumbersome literal subtraction modifier | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Reflex](appendix-a-glossary.md#t.reflex) · [Trait](appendix-a-glossary.md#t.trait) · [Resolve the synchronized activation groups](06-encounters.md#m.narrow_activation_order)

`m.narrow_reflex_check` · Source pp. 7, 349

<a id="m.narrow_activation_order"></a>

#### Resolve the synchronized activation groups

**When** — Once each on-board unit has tested reflex.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Place all passing units before all failing units. Within each group use ascending numerical reflex rating, independent of the modified die total.

**Result** — Units sharing the same pass status and reflex rating activate simultaneously. Within a simultaneous group resolve shooting before movement or charging. Resume ordinary round procedures in the following rounds.

**Exceptions and limits**

- The encounter supplies no additional ordering for other tied action types.

| Field | Value |
| --- | --- |
| pass before fail | Yes |
| rating order | ascending |
| precedence | (shoot, move), (shoot, charge) |


**Related rules** — [Test reflex with the currently used item](06-encounters.md#m.narrow_reflex_check) · [Reflex](appendix-a-glossary.md#t.reflex) · [Activation](appendix-a-glossary.md#t.activation) · [Round](appendix-a-glossary.md#t.round)

`m.narrow_activation_order` · Source pp. 349

<a id="m.narrow_moderator_roster"></a>

#### Assign the optional organizer force and nominated units

**When** — During setup if the organizer uses the narrow-board variant.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The organizer elects to take part.

**Choice** — Nominate one unit from each opposing crew.

**Result** — Against one other participant, the organizer replaces one player and fields one specialist hire with two ordinary hires. Against multiple participants, field one specialist and two ordinary hires per opposing side and designate a unit from each opposing crew.

**Exceptions and limits**

- The variant gives no separate reward or automatic victory for removing a nominated unit.

| Field | Value |
| --- | --- |
| specialists per opponent | 1 |
| ordinary hires per opponent | 2 |
| nominations per opponent | 1 |


**Related rules** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Choose a hire and validate its equipment allowance](03-campaigns.md#m.hire_contract_loadout)

`m.narrow_moderator_roster` · Source pp. 232, 233, 349

<a id="m.narrow_survivor_result"></a>

#### Check round-end presence in the narrow encounter

**When** — At the end of each round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — In the ordinary two-side encounter, check whether either side has zero units on the board.

**Result** — End the battle when a side is empty. Award victory to the sole side still represented on the board, counting any unit still present.

**Exceptions and limits**

- If no unit remains, no side satisfies the winner condition. No draw is explicitly awarded. The optional multiplayer variant does not say how two-side ending language applies when several sides remain after an elimination.

| Field | Value |
| --- | --- |
| timing | round end |
| winner | sole present side |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Test for an empty side](06-encounters.md#m.presence_end) · [Battle](appendix-a-glossary.md#t.battle) · [Assign the optional organizer force and nominated units](06-encounters.md#m.narrow_moderator_roster)

`m.narrow_survivor_result` · Source pp. 349

<a id="m.narrow_income"></a>

#### Pay the winning side for enemy casualties

**When** — During campaign reward settlement after the narrow-board encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — This side won.

**Check** — Roll one D6 for each qualifying enemy casualty.

**Result** — Multiply the sum by 5 and award that amount of currency to the winning side.

**Exceptions and limits**

- The late scarcity-phase reward replacement suppresses scenario currency.

| Field | Value |
| --- | --- |
| currency per casualty | D6*5 |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Check round-end presence in the narrow encounter](06-encounters.md#m.narrow_survivor_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.narrow_income` · Source pp. 325, 349

<a id="m.narrow_experience"></a>

#### Reward participation and an unbroken approach record

**When** — During campaign experience settlement after the narrow-board encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit took part in the battle.

**Check** — Inspect that unit’s own approach failure count.

**Result** — Grant 1 experience for participation. Give the unit 1 more if it failed no composure checks before the synchronized sequence.

| Field | Value |
| --- | --- |
| participation | 1 |
| no individual failures | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Accumulate composure failures by unit and crew](06-encounters.md#m.narrow_approach_test)

`m.narrow_experience` · Source pp. 349

<a id="m.narrow_standing"></a>

#### Reward participation and the second side’s remaining composure margin

**When** — At campaign standing settlement after the narrow-board encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side took part.

**Check** — For the side that drew second, subtract that crew’s approach failures from six.

**Result** — Each participating side gains 1 standing. Add the calculated margin to the second side only, independently of victory.

**Exceptions and limits**

- The optional multiplayer setup gives no ordering rule for multiple non-triggering crews.

| Field | Value |
| --- | --- |
| participation | 1 |
| second side base | 6 |
| subtract own failures | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Accumulate composure failures by unit and crew](06-encounters.md#m.narrow_approach_test) · [Assign the optional organizer force and nominated units](06-encounters.md#m.narrow_moderator_roster)

`m.narrow_standing` · Source pp. 349

<a id="m.cargo_setup"></a>

#### Prepare an unobstructed route and deploy both crews

**When** — Before the first round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the moving cargo encounter.

**Choice** — Use ordinary role assignment and board setup. Both sides choose ten crew members and use the symmetric crew-value card allocation. Campaign defenders may take one free temporary hire per unit absent through injury.

**Result** — Build a traversable route between opposite edges. The defender places the transport touching the starting edge, then each defender aboard it or within 12 inches. Each attacker deploys within six inches of an edge other than the starting edge. Apply the defender’s morale exemption and voluntary withdrawal option.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Choose a crew](06-encounters.md#m.crew_choose) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Override defender morale in specified encounters](06-encounters.md#m.defender_withdraw_override) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport)

`m.cargo_setup` · Source pp. 350

<a id="m.cargo_result"></a>

#### Resolve the moving transport encounter

**When** — Immediately upon reaching the far edge, on voluntary withdrawal with flight, or at round end with a side empty.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Use the moving cargo encounter.

**Choice** — If defenders voluntarily withdraw, the winning attacker may award bonus cargo to its crew.

**Check** — If elected, roll D3 extra markers for each attacking crew member who is neither incapacitated nor a casualty.

**Result** — Withdrawal awards victory to the opponent. Otherwise ten or more retained markers at battle end wins for the attacker and a smaller count wins for the defender. Reaching ten during play does not itself trigger the end.

**Related rules** — [Move the cargo transport before priority](06-encounters.md#m.cargo_move) · [Take cargo from a moving objective](06-encounters.md#m.scenario_collect_transport_cargo) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport) · [Cargo carriage](appendix-a-glossary.md#r.cargo_carriage) · [Cargo marker](appendix-a-glossary.md#t.cargo_marker)

`m.cargo_result` · Source pp. 350, 351

<a id="m.cargo_options"></a>

#### Select moderator and mounted-item permissions

**When** — When enabling encounter options and when a rider shoots.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the moving cargo encounter.

**Choice** — The moderator may control the defenders or add an allied crew, and may direct transport movement. Participants may enable use of mounted items represented on the transport.

**Result** — An eligible rider uses a shooting action for the mounted profile and ignores its heavy-handling restriction.

**Related rules** — [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Move the cargo transport before priority](06-encounters.md#m.cargo_move) · [Get onto or leave a scenario transport](06-encounters.md#m.scenario_board_transport) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport)

`m.cargo_options` · Source pp. 350

<a id="m.cargo_move"></a>

#### Move the cargo transport before priority

**When** — At the beginning of each round before any priority roll.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the moving cargo encounter.

**Choice** — The defender moves the transport up to six inches toward the opposite edge.

**Result** — Keep it at ground level and avoid structures and impassable terrain. Other objects do not slow it. Carry riders along, shift intersected units by the least distance needed and remove obstacles that it crosses. It blocks sight, grants riders partial cover and cannot be attacked.

**Related rules** — [Get onto or leave a scenario transport](06-encounters.md#m.scenario_board_transport) · [Measure a distance](01-battle.md#m.distance) · [Partial cover](appendix-a-glossary.md#t.partial_cover) · [Structure](appendix-a-glossary.md#t.structure) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport)

`m.cargo_move` · Source pp. 350

<a id="m.scenario_board_transport"></a>

#### Get onto or leave a scenario transport

**When** — During an activation in a scenario that enables boarding a vehicle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — A standing unit may board or disembark with one repeatable action.

**Result** — Place the unit aboard the transport or move it off. In the moving-cargo encounter, riders travel with the transport and have partial cover.

**Exceptions and limits**

- The boarding rule specifies no numeric reach. The 1-inch condition is attached to the separate cargo-taking action.

**Related rules** — [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Partial cover](appendix-a-glossary.md#t.partial_cover) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport)

`m.scenario_board_transport` · Source pp. 25, 350

<a id="m.scenario_collect_transport_cargo"></a>

#### Take cargo from a moving objective

**When** — During an attacking unit’s activation in the moving-cargo encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is upright, free of engagement and within 1 inch of the cargo transport.

**Choice** — Spend a repeatable action.

**Result** — Record one cargo marker on this unit for each use. Its markers count toward the raid’s return. Discard them all upon the carrier’s removal as a casualty.

**Related rules** — [Upright and free](appendix-a-glossary.md#t.upright_free) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport) · [Cargo carriage](appendix-a-glossary.md#r.cargo_carriage) · [Cargo marker](appendix-a-glossary.md#t.cargo_marker)

`m.scenario_collect_transport_cargo` · Source pp. 25, 350

<a id="m.cargo_income"></a>

#### Pay for cargo carried at battle end

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the moving cargo encounter.

**Check** — Roll one D6 per retained marker for the attacker. Roll one D6 for the defender, plus three more if the attacker retained fewer than five.

**Result** — Multiply each side’s sum by ten. Exclude markers lost when a carrier became a casualty. Include cargo held by carriers who fled. The defender’s base income applies irrespective of victory.

**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Flight](appendix-a-glossary.md#t.flight) · [Take cargo from a moving objective](06-encounters.md#m.scenario_collect_transport_cargo) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport) · [Cargo carriage](appendix-a-glossary.md#r.cargo_carriage) · [Cargo marker](appendix-a-glossary.md#t.cargo_marker)

`m.cargo_income` · Source pp. 351

<a id="m.cargo_experience"></a>

#### Award campaign experience for cargo and interception

**When** — During campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the moving cargo encounter.

**Result** — Give one experience for participation. A unit that collected any cargo and avoided casualty removal gains one extra. A defender who removed an opposing cargo carrier as a casualty gains one extra. Neither bonus scales with the number of markers carried.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Take cargo from a moving objective](06-encounters.md#m.scenario_collect_transport_cargo) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport) · [Cargo carriage](appendix-a-glossary.md#r.cargo_carriage) · [Cargo marker](appendix-a-glossary.md#t.cargo_marker)

`m.cargo_experience` · Source pp. 351

<a id="m.cargo_standing"></a>

#### Reward cargo milestones for each participating side

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the moving cargo encounter.

**Check** — Roll D3 for each qualifying bonus.

**Result** — Award both sides one standing. The attacker earns another D3 + 1 for recovering ten or more markers. The defender earns another D3 + 1 if the transport exited at the far edge while the attacker’s count was below ten.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Resolve the moving transport encounter](06-encounters.md#m.cargo_result) · [Cargo transport](appendix-a-glossary.md#t.cargo_transport)

`m.cargo_standing` · Source pp. 351

<a id="m.harvest_setup"></a>

#### Select harvest crews and place deposits

**When** — Before deploying both sides on the ordinary board.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Choice** — Each side chooses its units. The holder of priority places the first deposit, followed by alternating participants.

**Check** — Roll D3 + 4 for the chosen crew size.

**Result** — Place four obstacle-sized deposits after the board is set up. The whole feature is available for base contact. Use ordinary deployment and draw two random tactical cards per side. In moderated play the moderator places the deposits behind locked doors and may add more.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Collect a resource from a deposit](06-encounters.md#m.scenario_harvest_deposit) · [Check whether a tactical card works](06-encounters.md#m.harvest_card) · [Harvest deposit](appendix-a-glossary.md#t.harvest_deposit)

`m.harvest_setup` · Source pp. 352, 353

<a id="m.scenario_harvest_deposit"></a>

#### Collect a resource from a deposit

**When** — During an activation in the resource-harvest encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The upright, unengaged actor’s base touches the deposit. The feature’s whole footprint counts.

**Choice** — Take a double action.

**Check** — Test the actor’s reasoning.

**Result** — If successful, record one resource marker on this unit and roll a D6. A 6+ exhausts the deposit and removes it. Losing the carrier as a casualty discards its resource markers. Each attempted harvest also exposes the actor to the resource, including failed attempts.

**Related rules** — [Upright and free](appendix-a-glossary.md#t.upright_free) · [Double action](appendix-a-glossary.md#t.double_action) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Resolve exposure after a harvest attempt](06-encounters.md#m.scenario_harvest_exposure) · [Harvest source](appendix-a-glossary.md#r.harvest_source) · [Harvest deposit](appendix-a-glossary.md#t.harvest_deposit) · [Harvested resource](appendix-a-glossary.md#t.harvest_resource)

`m.scenario_harvest_deposit` · Source pp. 25, 352

<a id="m.harvest_resistance"></a>

#### Test exposure after attempting a harvest

**When** — After each harvest attempt, including a failed attempt.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Choice** — The unit may deliberately take the resource effect even on a successful resistance check.

**Check** — Test resistance on D6. The specified breathing equipment adds two.

**Result** — Apply the exposure table when the check fails or the unit elects exposure. The encounter does not identify whether the equipment modifies the rating or the die. A positive die modifier makes an at-most check harder, whereas a positive rating modifier makes it easier.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve exposure after a harvest attempt](06-encounters.md#m.scenario_harvest_exposure) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resistance](appendix-a-glossary.md#t.resistance)

`m.harvest_resistance` · Source pp. 7, 352

<a id="m.scenario_harvest_exposure"></a>

#### Resolve exposure after a harvest attempt

**When** — Immediately after any attempt at harvesting in the resource-harvest encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The harvester may choose exposure even if its resistance check succeeds.

**Check** — Resolve the exposure resistance check and its breathing-equipment modifier. On failure or deliberate exposure roll one D6.

**Result** — On 1–3 the opposing participant immediately controls another activation of the harvester. On 4–5 it gains the unlicensed ability-user status and one randomly selected scenario power for the battle. On 6 it gains the same ability package and adds 2 to every dice roll for the rest of the battle.

**Exceptions and limits**

- The 4–5 and 6 entries say their result has no effect on a unit that already uses abilities and knows a power. A unit can acquire at most one power from the scenario’s D6 power table.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Resistance](appendix-a-glossary.md#t.resistance) · [Ability user](appendix-a-glossary.md#t.ability_user) · [Ability effect](appendix-a-glossary.md#t.ability_effect) · [Activation](appendix-a-glossary.md#t.activation) · [Test exposure after attempting a harvest](06-encounters.md#m.harvest_resistance) · [Draw the temporary ability from the encounter list](06-encounters.md#m.harvest_power)

`m.scenario_harvest_exposure` · Source pp. 352

<a id="m.harvest_card"></a>

#### Check whether a tactical card works

**When** — Whenever a player plays a tactical card.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Check** — Roll D6.

**Result** — From four upward resolve the card normally. On a lower result discard the card without applying it and draw one random replacement from the same deck.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Build the tactical deck](06-encounters.md#m.card_deck) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.harvest_card` · Source pp. 352

<a id="m.harvest_power"></a>

#### Draw the temporary ability from the encounter list

**When** — When an exposure result awards a random ability.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Check** — Roll one D6.

**Result** — Use the corresponding ability in the six-entry list. A unit may have at most one ability from this table. The user follows ordinary ability rules. The first three entries have encounter-specific wording.

**faces**

| Field | Value |
| --- | --- |
| 1 | [Resolve the encounter displacement ability](06-encounters.md#m.harvest_displace) |
| 2 | [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) |
| 3 | [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap) |
| 4 | [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) |
| 5 | [Force a penalized panic test](01-battle.md#m.ability_induce_panic) |
| 6 | [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) |


**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve exposure after a harvest attempt](06-encounters.md#m.scenario_harvest_exposure) · [Resolve the encounter displacement ability](06-encounters.md#m.harvest_displace) · [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) · [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility)

`m.harvest_power` · Source pp. 352

<a id="m.harvest_displace"></a>

#### Resolve the encounter displacement ability

**When** — Upon resolving a once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Choice** — Pick a visible enemy or obstacle within twelve inches.

**Check** — Make a ranged attack.

**Result** — A hit lets the user shift an enemy D3 inches in a direction of its choice. Obstacles can be selected, but the effect only describes moving an enemy.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Displace the target of a successful hit](01-battle.md#m.ability_displace_single)

`m.harvest_displace` · Source pp. 352

<a id="m.harvest_defences"></a>

#### Place optional patrols and fixed defences

**When** — During moderated setup.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Choice** — Add locked defences, stationary gun positions or patrols. The moderator can field patrols against one side or alongside a game with multiple sides.

**Result** — Stationary defences use ranged accuracy 5+, resistance 5 and two reserve points. Treat them as upright, free and ready at all times with the interrupting shot skill. Select either of the two ordinary profiles in the parameters. Adding patrols permits stealth setup.

| Field | Value |
| --- | --- |
| item profiles | heavy burst = range inches = 20, 40 · accuracy modifiers = 0, -1 · strength = 4 · penetration = -1 · damage = 1 · supply target = 4 · multiple hit dice = 2 · heavy handling = Yes · heavy high impact burst = range inches = 18, 36 · accuracy modifiers = 1, 0 · strength = 5 · penetration = -2 · damage = 2 · supply target = 6 · multiple hit dice = 2 · heavy handling = Yes |


**Related rules** — [Select harvest crews and place deposits](06-encounters.md#m.harvest_setup) · [Form the patrol pool](06-encounters.md#m.patrol_pool) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Resistance](appendix-a-glossary.md#t.resistance) · [Harvest deposit](appendix-a-glossary.md#t.harvest_deposit)

`m.harvest_defences` · Source pp. 61, 353

<a id="m.harvest_result"></a>

#### Compare retained harvest markers at battle end

**When** — At round end with either side empty, or upon voluntary withdrawal with flight.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Choice** — A side that wins by opposing withdrawal may grant additional markers to its eligible crew.

**Check** — If elected, roll D3 for each winning unit still eligible.

**Result** — The withdrawing side loses automatically. Its opponent may grant those markers to crew members who are neither incapacitated nor removed as casualties, without exposure. Otherwise the side with more retained markers wins and equal totals draw.

**Related rules** — [Collect a resource from a deposit](06-encounters.md#m.scenario_harvest_deposit) · [Test collective morale](01-battle.md#m.side_morale_test) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Harvested resource](appendix-a-glossary.md#t.harvest_resource)

`m.harvest_result` · Source pp. 353

<a id="m.harvest_store"></a>

#### Sell or store retained resources

**When** — During campaign rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Choice** — Choose which markers to retain as consumables.

**Check** — Roll one D6 per sold marker.

**Result** — For each marker on a carrier that avoided casualty removal, take ten times D6 currency or put one bag in reserve inventory. During post-battle equipment distribution after any game each stored bag can be assigned to any unit.

**Related rules** — [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Currency](appendix-a-glossary.md#t.currency) · [Spend a retained resource bag during an activation](06-encounters.md#m.harvest_consume) · [Harvested resource](appendix-a-glossary.md#t.harvest_resource)

`m.harvest_store` · Source pp. 353

<a id="m.harvest_consume"></a>

#### Spend a retained resource bag during an activation

**When** — During any activation after the unit has received the bag.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Choice** — Spend a repeatable action to consume one bag.

**Check** — Roll once on the harvest exposure table.

**Result** — Remove one bag and apply the rolled exposure effect directly.

**Related rules** — [Resolve exposure after a harvest attempt](06-encounters.md#m.scenario_harvest_exposure) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Sell or store retained resources](06-encounters.md#m.harvest_store) · [Harvested resource](appendix-a-glossary.md#t.harvest_resource)

`m.harvest_consume` · Source pp. 353

<a id="m.harvest_experience"></a>

#### Award participation, resource and ability experience

**When** — During campaign settlement and on the first successful ability use.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Result** — Each participant gains one experience. A unit that harvested at least one bag and avoided casualty removal gains one extra. Its first successful use of an ability also earns one experience.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Draw the temporary ability from the encounter list](06-encounters.md#m.harvest_power)

`m.harvest_experience` · Source pp. 353

<a id="m.harvest_standing"></a>

#### Award standing for participation and harvest yield

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The resource-harvest encounter or its retained consumable invokes this rule.

**Result** — Give each participating side one standing. Add three if it successfully harvested five or more bags.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Collect a resource from a deposit](06-encounters.md#m.scenario_harvest_deposit) · [Harvested resource](appendix-a-glossary.md#t.harvest_resource)

`m.harvest_standing` · Source pp. 353

<a id="m.vault_setup"></a>

#### Prepare the board and choose the two crews

**When** — Before deploying the device or the crews.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each side chooses the rolled number of eligible units and its preferred configuration for each unit. Each may choose two tactical cards.

**Check** — Each side adds seven to D3 for its crew size.

**Result** — Use ordinary setup and deployment for the selected board type. The side with the lower starting crew value may draw one extra random card per full 100 currency difference.

**Exceptions and limits**

- Neither the encounter nor the ordinary chosen-crew text specifies how to fill a crew if the eligible roster is smaller than the roll.

| Field | Value |
| --- | --- |
| crew die sides | 3 |
| crew constant | 7 |
| chosen cards | 2 |
| value difference per extra | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Place default containers](06-encounters.md#m.default_containers) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves)

`m.vault_setup` · Source pp. 325, 326, 327, 354

<a id="m.vault_enter"></a>

#### Move a crew unit through the opened objective door

**When** — When a unit of either side moves off the battlefield through the device-opened route.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The door is open and this unit is still on the board.

**Choice** — The controller may use the doorway as an exit.

**Result** — Transfer the unit from the board to its side’s entry area. Retain the unit’s identity for scoring, currency and experience.

**Exceptions and limits**

- The opening persists for both sides after the device powers down.

| Field | Value |
| --- | --- |
| eligible sides | 2 |


**Related rules** — [Open the extraction route](06-encounters.md#m.device_door) · [Release the default device](06-encounters.md#m.device_shutdown) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Test the terminal condition and compare entries](06-encounters.md#m.vault_end)

`m.vault_enter` · Source pp. 354

<a id="m.vault_markers"></a>

#### Place the controlled device and the entry door

**When** — After board setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Randomly select one edge that belongs to neither participant’s deployment area.

**Result** — Place the entry door on that edge as close to its midpoint as placement permits. Place the device marker at the board centre.

**Exceptions and limits**

- The source supplies no fallback if no edge qualifies or a door cannot be placed on the selected edge.

| Field | Value |
| --- | --- |
| device start | board centre |
| edge selection | random among eligible |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Prepare the board and choose the two crews](06-encounters.md#m.vault_setup) · [Open the extraction route](06-encounters.md#m.device_door) · [Controllable device](appendix-a-glossary.md#t.activatable_device) · [Door](appendix-a-glossary.md#t.passage) · [Position](appendix-a-glossary.md#t.position)

`m.vault_markers` · Source pp. 354

<a id="m.vault_profile"></a>

#### Apply the device ratings, loadout and suppression immunity

**When** — When setting up this auxiliary or applying effects to it.  
**Actor** — [Controllable device](appendix-a-glossary.md#t.activatable_device)

**Choice** — In the refereed option the referee may include multiple devices and replace their profiles or equipment.

**Result** — Use the default ratings and equipment parameters below. The device cannot gain suppression. Its ordinary protection succeeds on 4+ before modifiers. At short range its ranged item can remove a unit when reserve reaches zero. The item cannot reload once depleted. Its contact item uses both hands.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 4 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 5 |
| [Strength](appendix-a-glossary.md#t.strength) | 5 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 5 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 5 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 6 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 3 |
| [Command](appendix-a-glossary.md#t.command) | 12 |
| [Composure](appendix-a-glossary.md#t.composure) | 2 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 10 |


| Field | Value |
| --- | --- |
| loadout | save target = 4 · ranged = ranges in = 6, 12 · accuracy = 1, 0 · strength = 8 · penetration = -4 · damage = 3 · supply target = 4 · short band zero reserve removes = Yes · reloadable = No · contact = strength bonus = 4 · penetration = -4 · damage = 3 · occupies both hands = Yes |
| suppression immune | Yes |


**Related rules** — [Take temporary control of an inactive device](06-encounters.md#m.device_start) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Resolve one protection check](01-battle.md#m.impact_save) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Reflex](appendix-a-glossary.md#t.reflex) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Command](appendix-a-glossary.md#t.command) · [Composure](appendix-a-glossary.md#t.composure) · [Resolve](appendix-a-glossary.md#t.resolve) · [Reasoning](appendix-a-glossary.md#t.reasoning)

`m.vault_profile` · Source pp. 59, 64, 66, 87, 88, 89, 354, 417

<a id="m.device_start"></a>

#### Take temporary control of an inactive device

**When** — Set the initial state at battle start. An operator may attempt activation during its own activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The scenario uses a controllable device. It starts inactive unless the moderator chooses another state. For ordinary activation, an operator from either side must be within 1 inch of the inactive device.

**Choice** — A standing operator may spend one repeatable action to start the device.

**Check** — Test the operator’s reasoning.

**Result** — Success powers up the device, readies it at once and assigns it to the operator’s side until shutdown.

**Exceptions and limits**

- In the moderated vault variant, one or more devices start active and defend the objective while independent. A unit must touch a device and pass its reasoning check to gain control for one round. The moderator may vary the devices’ profiles and equipment.

**Related rules** — [Device control](appendix-a-glossary.md#r.device_control) · [Activation](appendix-a-glossary.md#t.activation) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Release the default device](06-encounters.md#m.device_shutdown)

`m.device_start` · Source pp. 26, 354, 417

<a id="m.device_shutdown"></a>

#### Release the default device

**When** — In the final phase of the round.  
**Actor** — [Controllable device](appendix-a-glossary.md#t.activatable_device)

**Applies when** — The device is using its ordinary temporary control rule.

**Result** — Deactivate the device and end the controlling side’s authority over it.

**Related rules** — [Device control](appendix-a-glossary.md#r.device_control) · [Round](appendix-a-glossary.md#t.round)

`m.device_shutdown` · Source pp. 354, 417

<a id="m.device_door"></a>

#### Open the extraction route

**When** — When the controlled device activates in the vault-entry scenario.  
**Actor** — [Controllable device](appendix-a-glossary.md#t.activatable_device)

**Applies when** — The device is active and begins its activation within 1 inch of the vault door.

**Choice** — The standing device may spend both action slots to destroy the door.

**Result** — Destroy the door and allow units of either side to leave the board through the opening and enter the vault.

**Exceptions and limits**

- Only the device may open this route.

**Related rules** — [Take temporary control of an inactive device](06-encounters.md#m.device_start) · [Scenario](appendix-a-glossary.md#t.scenario) · [Unit](appendix-a-glossary.md#t.unit)

`m.device_door` · Source pp. 26, 354

<a id="m.vault_end"></a>

#### Test the terminal condition and compare entries

**When** — At round end, or when one side voluntarily fails side morale and flees.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — For an ordinary finish compare the two counts inside the entry area.

**Result** — End when one side has no units left under the scenario’s end test. The side with more entries wins, and equal entries including zero give a draw. A side whose opponent voluntarily withdraws wins immediately regardless of entries.

**Exceptions and limits**

- Page 354 describes units inside the area as off-board but includes them in the empty-board sentence. If treating them as absent versus present changes whether the encounter ends, the timing remains unresolved unless participants supply an interpretation.
- During temporary control the device acts as a member of the controlling side, but the text does not say explicitly whether an auxiliary counts as that side’s unit for the end test. Supply the applicable counted crew state.

| Field | Value |
| --- | --- |
| terminal boundary | round end |
| tie | draw |
| voluntary withdrawal | opponent wins |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Move a crew unit through the opened objective door](06-encounters.md#m.vault_enter) · [Take temporary control of an inactive device](06-encounters.md#m.device_start) · [Battle](appendix-a-glossary.md#t.battle) · [Flight](appendix-a-glossary.md#t.flight) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.vault_end` · Source pp. 354

<a id="m.vault_income"></a>

#### Pay for entries and eligible survivors after opponent withdrawal

**When** — When settling entry rewards or the voluntary-withdrawal award.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll a separate D6 per unit inside for campaign income. If the opponent voluntarily withdrew, roll another D6 per winning unit still on the board and not incapacitated.

**Result** — Credit ten times each qualifying die. Add the withdrawal bonus to any applicable ordinary entry income.

**Exceptions and limits**

- An entrant has left the board and cannot also count as a surviving on-board unit for the withdrawal bonus. The withdrawal paragraph places its bonus outside the campaign-rewards heading.

| Field | Value |
| --- | --- |
| entry die sides | 6 |
| survivor die sides | 6 |
| multiplier | 10 |


**Related rules** — [Move a crew unit through the opened objective door](06-encounters.md#m.vault_enter) · [Test the terminal condition and compare entries](06-encounters.md#m.vault_end) · [Currency](appendix-a-glossary.md#t.currency) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.vault_income` · Source pp. 354

<a id="m.vault_experience"></a>

#### Award crew and device-removal experience

**When** — When settling campaign experience after the encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — In the refereed version roll D3 for the qualifying device-removal bonus.

**Result** — Gain one experience for participating and one more for having entered the objective area. A unit credited with removing a device earns a further D3 experience in refereed play.

**Exceptions and limits**

- The referee may introduce multiple devices. The experience clause does not state whether one unit removing multiple devices takes D3 once or once per device. Both bonus counts are preserved when they differ.

| Field | Value |
| --- | --- |
| participation | 1 |
| entry experience | 1 |
| refereed removal die sides | 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Move a crew unit through the opened objective door](06-encounters.md#m.vault_enter) · [Apply the device ratings, loadout and suppression immunity](06-encounters.md#m.vault_profile) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.vault_experience` · Source pp. 354

<a id="m.vault_standing"></a>

#### Award attendance and a strict entry lead

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D3 only for the side that has more units in the entry area.

**Result** — Each participating side gains one standing. Add the D3 solely to the side with the larger entry count.

**Exceptions and limits**

- Tied counts give no bonus. The comparison still uses entries if voluntary withdrawal gave the opposing side automatic victory.

| Field | Value |
| --- | --- |
| attendance | 1 |
| leading side bonus die sides | 3 |


**Related rules** — [Move a crew unit through the opened objective door](06-encounters.md#m.vault_enter) · [Test the terminal condition and compare entries](06-encounters.md#m.vault_end) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.vault_standing` · Source pp. 354

<a id="m.protected_setup"></a>

#### Prepare an encounter with a protected defender

**When** — Before selecting crews and deploying.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the protected-unit encounter.

**Choice** — Assign attack to the campaign participant who picked the encounter. In independent play the roll-off winner chooses a role. Use the ordinary board and deployment methods for the chosen format.

**Check** — Compare total starting crew values.

**Result** — The attacker may choose two cards and the defender draws two at random. The lower-value crew may also draw one random card per full 100 difference.

**Exceptions and limits**

- No value is supplied for the additional protected unit. Use the supplied starting crew totals. No encounter-specific tile count is given.

| Field | Value |
| --- | --- |
| attacker chosen | 2 |
| defender random | 2 |
| extra card interval | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves)

`m.protected_setup` · Source pp. 325, 326, 327, 355

<a id="m.protected_crews"></a>

#### Select unequal crews and add one protected member

**When** — During crew selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use eligible roster units with one legal configuration per unit.

**Choice** — Choose attacking members. Deal the defending members at random.

**Check** — Roll one D3 for each side. Add five for the attacker and seven for the defender.

**Result** — Set the rest of the attacking deck aside for reinforcements. Add the distinct protected unit to the defending crew beyond its dealt number for the duration of the game.

**Exceptions and limits**

- Only the attacker is given a reserve deck. The source has no short-deck replacement process.

| Field | Value |
| --- | --- |
| die sides | 3 |
| attacker offset | 5 |
| defender offset | 7 |
| extra defender | 1 |


**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Assign the protected member its profile and equipment](06-encounters.md#m.protected_profile)

`m.protected_crews` · Source pp. 326, 355

<a id="m.protected_result"></a>

#### End play on extraction, loss or an empty side

**When** — Immediately on extraction or casualty removal of the protected unit, on voluntary defending withdrawal and flight, or at round end.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Applies when** — The protected-unit encounter is in play.

**Check** — At round end test whether either side has zero members on the board.

**Result** — Successful extraction wins for the defender. If the encounter ends for any other listed reason the attacker wins.

**Exceptions and limits**

- Defender voluntary failure and flight specifically awards an attacking win. Attacker voluntary failure alone has no corresponding defender-win provision. Count the protected unit as a defender while on the board.

**Related rules** — [Attempt an increasingly likely extraction](06-encounters.md#m.protected_extract) · [Select unequal crews and add one protected member](06-encounters.md#m.protected_crews) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.protected_result` · Source pp. 355

<a id="m.protected_profile"></a>

#### Assign the protected member its profile and equipment

**When** — For the duration of the encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the extra member of the defending crew.

**Choice** — Identify the individual clearly to the opposing participant, using a distinct model if possible.

**Result** — Use the twelve ratings and item parameters below. The unit carries primary protection with a 5+ save and a hit-triggered displacement device. Its one-handed ranged item has an automatic reload and can contribute to a contact attack.

**Exceptions and limits**

- The displacement device uses the usual field rules, including the unsupported-strength exclusion and its movement and landing consequences.
- The one-handed item provides at most one contact attack. Its range accuracy bonus applies only to ranged attacks.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 4 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 5 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 4 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 2 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 6 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 7 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 7 |


| Field | Value |
| --- | --- |
| armour target | 5 |
| field | [Resolve a displacement field](01-battle.md#m.field_displace) |
| ranged item | short inches = 8 · long inches = 12 · short modifier = 1 · long modifier = 0 · strength = 3 · penetration = 0 · damage = 1 · supply target = 2 · automatic reload = Yes · contact attack limit = 1 · contact accuracy modifier = 0 |


**Related rules** — [Profile](appendix-a-glossary.md#t.profile) · [Choose alternate field protection](01-battle.md#m.field_select) · [Resolve a displacement field](01-battle.md#m.field_displace) · [Test displacement hazards](01-battle.md#m.field_landing) · [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Select contact attacks](01-battle.md#m.contact_select)

`m.protected_profile` · Source pp. 55, 67, 68, 87, 88, 355

<a id="m.protected_extract"></a>

#### Attempt an increasingly likely extraction

**When** — In a final phase after the protected unit has reached the required edge.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The protected unit remains in play. The required edge is the one nearest the attacking deployment area.

**Check** — The defender rolls a D6, adding one for every previous failed extraction roll.

**Result** — On a modified result of five or higher remove the unit successfully and end the encounter. Otherwise retry in each later final phase.

**Exceptions and limits**

- The trigger is recorded on reaching the edge. The printed retry rule supplies no new distance check or reset on a later phase.

| Field | Value |
| --- | --- |
| first target | 5 |
| die sides | 6 |
| bonus per failure | 1 |


**Related rules** — [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [End play on extraction, loss or an empty side](06-encounters.md#m.protected_result) · [Assign the protected member its profile and equipment](06-encounters.md#m.protected_profile)

`m.protected_extract` · Source pp. 10, 355

<a id="m.protected_moderator"></a>

#### Choose a moderator-controlled protection team

**When** — During preparation of the optional moderated encounter.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator opposes one or more participants.

**Choice** — The moderator controls the protected member. Create an organised escort using the general moderated roster guidance, or choose a small group of elite hired guards.

**Result** — For the organised option, p266 suggests an existing roster, an independent-play budget comparable to the opposition or higher for greater difficulty, equipment from appropriate lists and suitable skills. Use the attached guards to protect the objective unit.

**Exceptions and limits**

- The elite alternative has no fixed team size, ratings or budget on p355.

| Field | Value |
| --- | --- |
| minimum opponents | 1 |


**Related rules** — [Roster](appendix-a-glossary.md#t.roster) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Assign the protected member its profile and equipment](06-encounters.md#m.protected_profile)

`m.protected_moderator` · Source pp. 266, 355

<a id="m.protected_reserves"></a>

#### Draw one attacking reserve from the second round onward

**When** — At the end of each final phase from the second round.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The attack has cards left in its reserve pool.

**Check** — Draw one random attacking reserve and use the ordinary placement die.

**Result** — Deploy the drawn unit using the standard edge placement and clearance rules. Keep the unused reserve cards for later rounds.

**Exceptions and limits**

- The defender receives no corresponding arrival. There is no draw in the opening round.

| Field | Value |
| --- | --- |
| first round | 2 |
| per round | 1 |


**Related rules** — [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Select unequal crews and add one protected member](06-encounters.md#m.protected_crews)

`m.protected_reserves` · Source pp. 327, 355

<a id="m.protected_income"></a>

#### Award currency for causing the protected objective outcome

**When** — After the encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Credit the actual objective event to the appropriate side.

**Check** — Roll D6 for the qualifying side.

**Result** — Pay ten times the die result to the defender for extraction or to the attacker for causing the protected unit’s casualty removal.

**Exceptions and limits**

- An attacking win without the attacker causing removal gives no currency under this clause. Apply campaign-specific reward substitutions when in effect.

| Field | Value |
| --- | --- |
| die sides | 6 |
| multiplier | 10 |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [End play on extraction, loss or an empty side](06-encounters.md#m.protected_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.protected_income` · Source pp. 325, 355

<a id="m.protected_experience"></a>

#### Credit participation and the individual causing removal

**When** — After the encounter in a campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Evaluate the individual whose experience is being awarded.

**Check** — If this individual caused the protected casualty, roll D3.

**Result** — Award one experience for participating. If this unit personally caused the protected unit’s casualty removal, add the die result.

**Exceptions and limits**

- The individual bonus has no side qualifier.

| Field | Value |
| --- | --- |
| participation | 1 |
| bonus die sides | 3 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [End play on extraction, loss or an empty side](06-encounters.md#m.protected_result) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.protected_experience` · Source pp. 355

<a id="m.protected_standing"></a>

#### Adjust standing for the objective and failed side morale

**When** — After the encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the actual cause of the protected unit’s departure and each side’s morale history.

**Check** — For a defender extraction or attacker-caused casualty roll one D3.

**Result** — Add the die to the side responsible for that objective. Independently subtract one from each side that failed its side morale.

**Exceptions and limits**

- Otherwise no objective bonus is earned, even if a side won. A qualifying side can gain the bonus and incur the penalty in the same battle.

| Field | Value |
| --- | --- |
| objective die sides | 3 |
| failed morale penalty | 1 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [End play on extraction, loss or an empty side](06-encounters.md#m.protected_result) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change)

`m.protected_standing` · Source pp. 355

<a id="m.injured_search_cards"></a>

#### Assign tactical choices and draws in the recovery encounter

**When** — Before the injured-unit recovery battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The attacker chooses two cards. The defender draws two at random. The cheaper starting crew may take additional random draws.

**Check** — Compare the two starting crews’ total values. Count complete intervals of 100 currency.

**Result** — Give the cheaper starting crew one optional extra random card per interval.

| Field | Value |
| --- | --- |
| chosen | 2, 0 |
| mandatory random | 0, 2 |
| value step | 100 |


**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards)

`m.injured_search_cards` · Source pp. 356

<a id="m.injured_search_setup"></a>

#### Assign roles and prepare the recovery encounter board

**When** — At setup of the injured-unit recovery encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — In independent play the roll-off winner chooses which role to take. In a campaign the chooser of the encounter attacks.

**Result** — Use the ordinary board construction and deployment rules for the chosen board type. The injured attacking unit has its own placement instruction.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Place the injured objective and suspend ordinary recovery](06-encounters.md#m.injured_search_state)

`m.injured_search_setup` · Source pp. 10, 325, 327, 356

<a id="m.injured_search_crews"></a>

#### Draw the injured member before the rest of the crews

**When** — Before deploying sides in the recovery encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Each side samples D3+2 starting units. First draw the injured attacker at random from its available line members and trainees.

**Result** — Fill the remaining attacking places from its randomized eligible deck, excluding the already drawn unit. Deal the defending crew randomly. Unselected members of both sides form their respective reserve pools.

| Field | Value |
| --- | --- |
| crew size | D3+2 |
| target counts as starting member | Yes |


**Related rules** — [Line member](appendix-a-glossary.md#t.line_member) · [Trainee](appendix-a-glossary.md#t.trainee) · [Draw a crew](06-encounters.md#m.crew_sample) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.injured_search_crews` · Source pp. 326, 356

<a id="m.injured_search_state"></a>

#### Place the injured objective and suspend ordinary recovery

**When** — At deployment and throughout the recovery encounter while the objective remains present.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacking side randomly selected this unit for the objective.

**Choice** — The attacker places the unit face down within 8 inches of board centre.

**Result** — Treat it as incapacitated until it escapes or becomes a casualty. Omit its ordinary final-phase recovery roll. It may still use the ordinary double action to crawl and can be removed by a legal ordinary finishing action.

| Field | Value |
| --- | --- |
| centre radius in | 8 |
| recovery roll | No |


**Related rules** — [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Move while prone](01-battle.md#m.prone_crawl) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Position](appendix-a-glossary.md#t.position)

`m.injured_search_state` · Source pp. 21, 22, 356

<a id="m.injured_search_carry"></a>

#### Move a friendly unit together with the injured objective

**When** — On activation of an ally of the injured unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The ally starts its activation within 1 inch of the injured unit.

**Choice** — Spend both action slots to carry the injured unit.

**Result** — Move the acting unit and injured unit together up to the acting unit’s movement allowance.

**Exceptions and limits**

- Use the carrier’s movement rating. Carrying the objective does not clear its incapacitation.

| Field | Value |
| --- | --- |
| activation start radius in | 1 |
| slots | 2 |


**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Place the injured objective and suspend ordinary recovery](06-encounters.md#m.injured_search_state)

`m.injured_search_carry` · Source pp. 356

<a id="m.injured_search_exit"></a>

#### Allow the injured objective to leave at its own activation

**When** — At the start of the injured unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is within 1 inch of the board edge closest to the attacking deployment area.

**Choice** — The controller may move the injured unit off the board.

**Result** — If elected, mark the unit escaped and end the battle.

**Exceptions and limits**

- The description also mentions the unit being carried off the board. It gives no separate permission window or edge test for crossing during the carrier’s own move.

| Field | Value |
| --- | --- |
| exit distance in | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Move a friendly unit together with the injured objective](06-encounters.md#m.injured_search_carry) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [End the recovery encounter on objective removal, escape or absence](06-encounters.md#m.injured_search_result)

`m.injured_search_exit` · Source pp. 356, 357

<a id="m.injured_search_profile"></a>

#### Use the standard independent unit profile

**When** — When creating standard external units for the recovery encounter.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Result** — Apply the listed profile. Use an unarmed contact attack regardless of the appearance of the game piece.

**Exceptions and limits**

- An organizer may introduce independent units with another supplied profile.

| Field | Value |
| --- | --- |
| profile | movement allowance = 6 · contact accuracy = 5 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 3 · attack count = 1 · command = 9 · composure = 7 · resolve = 9 · reasoning = 11 |
| contact item | unarmed |


**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Profile](appendix-a-glossary.md#t.profile) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply optional organizer control, hidden markers or defending roster](06-encounters.md#m.injured_search_organizer)

`m.injured_search_profile` · Source pp. 356

<a id="m.injured_search_place"></a>

#### Place independent units after both crews

**When** — After both sides and the injured objective are deployed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — The priority holder rolls D6+3 for the number of independent units.

**Result** — Starting with the priority holder, alternate placements one unit at a time. Each placement must be at least 12 inches from every unit, including the injured objective.

**Exceptions and limits**

- The organizer variant may replace this placement method.

| Field | Value |
| --- | --- |
| count | D6+3 |
| minimum unit distance in | 12 |


**Related rules** — [Use the standard independent unit profile](06-encounters.md#m.injured_search_profile) · [Priority marker](appendix-a-glossary.md#t.order_marker) · [Position](appendix-a-glossary.md#t.position) · [Apply optional organizer control, hidden markers or defending roster](06-encounters.md#m.injured_search_organizer)

`m.injured_search_place` · Source pp. 356

<a id="m.injured_search_moves"></a>

#### Alternate control of independent-unit movement

**When** — During each final phase of the recovery encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Starting with the priority holder, alternate moving the independent units.

**Result** — Use the current priority holder to set the first mover in each final phase. Resolve any contact effect at the end of each unit’s movement.

**Exceptions and limits**

- The optional organizer may take control of the independent units.

| Field | Value |
| --- | --- |
| alternating | Yes |
| first | current priority holder |


**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Priority marker](appendix-a-glossary.md#t.order_marker) · [Resolve an independent unit’s contact and retreat](06-encounters.md#m.injured_search_contact) · [Apply optional organizer control, hidden markers or defending roster](06-encounters.md#m.injured_search_organizer)

`m.injured_search_moves` · Source pp. 356

<a id="m.injured_search_contact"></a>

#### Resolve an independent unit’s contact and retreat

**When** — When an external unit ends its movement touching a unit.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Check** — After resolving the mandatory unarmed once-per-activation contact attack, roll a D3.

**Result** — Move the external unit the rolled distance directly away from that unit. The target cannot make reaction attacks.

| Field | Value |
| --- | --- |
| separation in | D3 |
| target reactions | No |


**Related rules** — [Engagement](appendix-a-glossary.md#t.contact) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Reaction attack](appendix-a-glossary.md#t.reaction) · [Select contact attacks](01-battle.md#m.contact_select) · [Use the standard independent unit profile](06-encounters.md#m.injured_search_profile)

`m.injured_search_contact` · Source pp. 356

<a id="m.injured_search_reserve_position"></a>

#### Place each arrival clear of attacking units

**When** — As a reserve arrives in the recovery encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A reserve belongs to this participant.

**Choice** — The controlling participant chooses a position within 1 inch of any board edge.

**Result** — Require more than 12 inches between the proposed arrival position and any attacking unit already on the board. Apply this same exclusion to either side’s arrival.

**Exceptions and limits**

- The excluded units are keyed to the attacking role, even for an attacking-side arrival.

| Field | Value |
| --- | --- |
| edge band in | 1 |
| attacker exclusion in | 12 |
| placer | owner |


**Related rules** — [Draw reserves for both sides starting in round two](06-encounters.md#m.injured_search_reserves) · [Position](appendix-a-glossary.md#t.position) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy)

`m.injured_search_reserve_position` · Source pp. 356

<a id="m.injured_search_reserves"></a>

#### Draw reserves for both sides starting in round two

**When** — In each final phase from round two onward.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D3 for each side and draw up to that many available random reserve members.

**Result** — Bring those units in under the recovery encounter placement rule. Undrawn members stay in the pool.

| Field | Value |
| --- | --- |
| first round | 2 |
| arrivals per side | D3 |


**Related rules** — [Draw the injured member before the rest of the crews](06-encounters.md#m.injured_search_crews) · [Place each arrival clear of attacking units](06-encounters.md#m.injured_search_reserve_position) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.injured_search_reserves` · Source pp. 356

<a id="m.injured_search_organizer"></a>

#### Apply optional organizer control, hidden markers or defending roster

**When** — At setup and on approaches to concealed independent units in an organized recovery encounter.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The participants use the organizer variant.

**Choice** — The organizer may control the external units or supply alternatives, place them anywhere on the board, and conceal their identities behind position tokens. Alternatively the organizer may play the defender and optionally use the roster pattern referenced on page 125.

**Result** — For concealed units keep the position public and reveal the identity when the unit comes within 3 inches of a unit. Ordinary control, placement and profiles apply where their options are unused.

| Field | Value |
| --- | --- |
| reveal radius in | 3 |


**Related rules** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Roster](appendix-a-glossary.md#t.roster) · [Allow a moderator to control scenario elements](05-standalone.md#m.event_moderated_play) · [Place independent units after both crews](06-encounters.md#m.injured_search_place)

`m.injured_search_organizer` · Source pp. 125, 356

<a id="m.minor_ordinary_profile"></a>

#### Select one of six ordinary minor independent-unit profiles

**When** — When an encounter calls for a minor independent unit or another permitted substitute.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use the generic profile or choose an alternative appropriate to the encounter environment.

**Result** — Use the selected row’s twelve ratings, listed attack options, protection and listed abilities. The unarmed row uses ordinary unarmed attacks. The concealed-deployment row has 4+ normal protection and uses the exposed-target accuracy skill. The converter may attack unarmed or use a club profile, including an item used as a club. The evasive row has an intrinsic 4+ save immune to penetration. The second armoured row has 5+ normal protection. The guardian can accompany a bystander as that unit’s linked companion.

**Exceptions and limits**

- A null ranged rating denotes the printed dash. Fixed strength and user strength are kept distinct. The concealed-deployment row’s attack uses engagement range and lists only the extra-damage trait; its trait cell does not explicitly list the qualifying contact property. The generic row also has the small-target rule here, beyond its profile on page 356.

**profiles**

| Entry | Ratings | Attack options | Rules | Protection threshold | Protection ignores penetration |
| --- | --- | --- | --- | --- | --- |
| generic unarmed | movement allowance = 6 · contact accuracy = 5 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 3 · attack count = 1 · command = 9 · composure = 7 · resolve = 9 · reasoning = 11 | unarmed = short range = — · long range = engagement · short accuracy = — · long accuracy = — · strength = user · penetration = 0 · damage = 1 · supply threshold = — · traits = ∅ | [Apply a small-unit target profile](07-independent-units.md#m.small_external_target) | — | No |
| armoured infiltrator | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 6 · strength = 3 · resistance = 4 · reserve points = 2 · reflex = 3 · attack count = 3 · command = 5 · composure = 7 · resolve = 9 · reasoning = 11 | fixed contact = short range = — · long range = engagement · short accuracy = — · long accuracy = — · strength = 3 · penetration = 0 · damage = 1 · supply threshold = — · traits = six wound damage | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) | 4 | No |
| resilient converter | movement allowance = 2D6 · contact accuracy = 5 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 6 · attack count = 1 · command = 12 · composure = 4 · resolve = 6 · reasoning = 12 | impact item = short range = — · long range = engagement · short accuracy = — · long accuracy = — · strength = user · penetration = 1 · damage = 2 · supply threshold = — · traits = contact · unarmed = short range = — · long range = engagement · short accuracy = — · long accuracy = — · strength = user · penetration = 0 · damage = 1 · supply threshold = — · traits = ∅ | [Move the resilient independent unit](07-independent-units.md#m.random_contact_move), [Apply the resilient injury override](07-independent-units.md#m.replacement_injury), [Restore the resilient unit](07-independent-units.md#m.replacement_recovery), [Replace a defeated enemy](07-independent-units.md#m.end_conversion) | — | No |
| evasive contact | movement allowance = 6 · contact accuracy = 4 · ranged accuracy = — · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 3 · attack count = 1 · command = 10 · composure = 8 · resolve = 10 · reasoning = 9 | fixed contact = short range = — · long range = engagement · short accuracy = — · long accuracy = — · strength = 3 · penetration = 0 · damage = 1 · supply threshold = — · traits = contact, outside arc strength | [Apply a small-unit target profile](07-independent-units.md#m.small_external_target) | 4 | Yes |
| armoured contact | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = — · strength = 4 · resistance = 4 · reserve points = 2 · reflex = 6 · attack count = 2 · command = 8 · composure = 6 · resolve = 7 · reasoning = 11 | contact item = short range = — · long range = engagement · short accuracy = — · long accuracy = — · strength = user · penetration = -1 · damage = 1 · supply threshold = — · traits = contact, six wound damage | ∅ | 5 | No |
| linked guardian | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = — · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 6 · attack count = 2 · command = 8 · composure = 6 · resolve = 7 · reasoning = 11 | contact item = short range = — · long range = engagement · short accuracy = — · long accuracy = — · strength = user · penetration = -2 · damage = 1 · supply threshold = — · traits = unarmed reactions on six, contact | [Apply a small-unit target profile](07-independent-units.md#m.small_external_target), [Protect an attached unit’s owner](07-independent-units.md#m.guardian_block), [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) | — | No |


| Field | Value |
| --- | --- |
| source order | 408 = generic unarmed, armoured infiltrator, resilient converter · 409 = evasive contact, armoured contact, linked guardian |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Profile](appendix-a-glossary.md#t.profile) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Linked unit](appendix-a-glossary.md#t.linked_companion) · [Use the standard independent unit profile](06-encounters.md#m.injured_search_profile) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply a small-unit target profile](07-independent-units.md#m.small_external_target) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Protect an attached unit’s owner](07-independent-units.md#m.guardian_block) · [Move the resilient independent unit](07-independent-units.md#m.random_contact_move) · [Apply the resilient injury override](07-independent-units.md#m.replacement_injury) · [Restore the resilient unit](07-independent-units.md#m.replacement_recovery) · [Replace a defeated enemy](07-independent-units.md#m.end_conversion) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage)

`m.minor_ordinary_profile` · Source pp. 45, 64, 85, 86, 88, 91, 92, 356, 408, 409

<a id="m.injured_search_result"></a>

#### End the recovery encounter on objective removal, escape or absence

**When** — At objective removal or escape, or at the end of a round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Check the injured unit’s outcome and, at round end, whether either side has no units on the board.

**Result** — Objective casualty or escape ends the battle immediately. Either side being empty at round end also ends it. The defender wins when the injured unit became a casualty; in every other ending the attacker wins.

**Exceptions and limits**

- A casualty caused by an independent unit still satisfies the defender’s victory condition.

**Related rules** — [Casualty removal](appendix-a-glossary.md#t.casualty) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Allow the injured objective to leave at its own activation](06-encounters.md#m.injured_search_exit) · [Test for an empty side](06-encounters.md#m.presence_end)

`m.injured_search_result` · Source pp. 357

<a id="m.injured_search_experience"></a>

#### Award participation and the individual removal bonus

**When** — During campaign experience settlement after the recovery encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Award one experience to every participating unit. Award another one to the unit that personally removed the injured objective as a casualty.

| Field | Value |
| --- | --- |
| participation | 1 |
| personal removal | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [End the recovery encounter on objective removal, escape or absence](06-encounters.md#m.injured_search_result)

`m.injured_search_experience` · Source pp. 357

<a id="m.injured_search_standing"></a>

#### Settle standing for retrieval, credited removal and morale

**When** — During campaign standing settlement after the recovery encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll a D3 if the attacker got the injured unit off the board.

**Result** — Give the attacker that result in standing for extraction. Give the defender 1 standing if it caused the objective casualty. Each side that failed side morale loses 1 standing.

**Exceptions and limits**

- A casualty caused only by an external unit gives the defender victory but no credited-removal standing bonus.

| Field | Value |
| --- | --- |
| attacker extraction | D3 |
| defender credited removal | 1 |
| morale failure | -1 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Test collective morale](01-battle.md#m.side_morale_test) · [End the recovery encounter on objective removal, escape or absence](06-encounters.md#m.injured_search_result)

`m.injured_search_standing` · Source pp. 357

<a id="m.infiltrator_setup"></a>

#### Prepare the concealed-unit encounter

**When** — Before deploying for the concealed-unit encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each side chooses its available starting crew and may select two tactical cards. Use the normal construction and deployment procedure for the board type.

**Check** — Compare the total currency values of the two starting crews.

**Result** — The cheaper starting crew may draw up to one extra random tactical card per complete difference of 100. Begin with the concealed independent unit off the board pending a reveal.

| Field | Value |
| --- | --- |
| chosen cards per side | 2 |
| crew value interval | 100 |


**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Reveal a hidden independent unit](06-encounters.md#m.infiltrator_reveal)

`m.infiltrator_setup` · Source pp. 325, 326, 327, 358

<a id="m.infiltrator_reveal"></a>

#### Reveal a hidden independent unit

**When** — When a unit suffers a wound from an item hit whose damage entry is other than a dash, before the concealed unit appears.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use before the first appearance in the concealed-unit encounter. Outside it, enable the optional infiltrator module first.

**Check** — The wounded unit’s owner rolls D6.

**Result** — On 5+ replace the wounded unit on the board with the infiltrator. The removed unit counts as neither incapacitated nor removed as a casualty.

**Exceptions and limits**

- A dash in the damage field excludes that attack from the reveal test.

**Related rules** — [Apply numeric damage](01-battle.md#m.impact_damage) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Removed](appendix-a-glossary.md#t.removed)

`m.infiltrator_reveal` · Source pp. 358, 417

<a id="m.infiltrator_profile"></a>

#### Instantiate the revealed independent unit

**When** — When a host is replaced with the independent unit.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Result** — Use the listed twelve ratings, two accuracy-enhanced sidearms, a ranged item with expendable special ammunition, an area item and a penetrating item. Equip a displacement field and rigid protection. Apply the repeatable shot, paired sidearms and unarmed defence skills.

**Exceptions and limits**

- Page 358 leaves the grade of rigid protection unnamed. The detailed profile on page 417 specifies the lighter version with a 4+ ordinary save and supplies the numerical ranged profiles. The short-range sidearm bonus in that table already includes the attachment.

| Field | Value |
| --- | --- |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 2 · strength = 4 · resistance = 5 · reserve points = 3 · reflex = 4 · attack count = 3 · command = 8 · composure = 3 · resolve = 5 · reasoning = 8 |


**ranged items from entity reference**

| Entry | Count | Ranges inches | Accuracy | Strength | Penetration | Damage | Supply threshold | Traits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paired sidearms | 2 | 6, 12 | 2, 0 | 4 | -1 | 2 | 6 | sidearm, multi hit 1 |
| special round | 1 | 4, 16 | -1, 1 | 4 | -2 | 2 | 6 | displacement, expendable stock |
| area item | 1 | 6, 24 | -1, 0 | 3 | 0 | 1 | 6 | area diameter 3, displacement |
| penetrating item | 1 | 6, 24 | -1, 0 | 6 | -2 | 2 | 6 | ∅ |


| Field | Value |
| --- | --- |
| ordinary lighter grade save | 4 |
| encounter grade | unspecified |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Profile](appendix-a-glossary.md#t.profile) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Resolve a displacement field](01-battle.md#m.field_displace) · [Change the shot action class](01-battle.md#m.skill_repeat_shot) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Resolve marker recipients](01-battle.md#m.area_recipients)

`m.infiltrator_profile` · Source pp. 66, 68, 91, 95, 358, 417

<a id="m.infiltrator_encounter_injury"></a>

#### Use the encounter version of independent-unit injury and recovery

**When** — When the revealed unit takes injury, faces a finishing action or reaches final-phase recovery in this encounter.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — Use the encounter text on page 358.

**Check** — While incapacitated and above zero resistance, roll a D6 against current resistance instead of rolling an injury die. A result at or below that value succeeds.

**Result** — Convert injury-die casualty results to incapacitation. Recovery gives one minor injury. A finishing action cannot remove the unit above zero resistance. At zero it cannot recover, may still crawl while incapacitated and can be removed with a legal finishing action. Sensory disruption, gas, toxin and suppression have no effect. Burning can affect the unit and still allows actions.

**Exceptions and limits**

- The independent profile on page 417 explicitly ignores prior minor injuries for the recovery roll. This encounter text omits that exception. Both versions use the actual zero-resistance limit.

| Field | Value |
| --- | --- |
| recovery comparison | D6 &lt;= current_resistance |
| minor injuries per recovery | 1 |
| finishing threshold | 0 |


**Related rules** — [Override infiltrator injury and recovery](07-independent-units.md#m.infiltrator_recovery) · [Move while prone](01-battle.md#m.prone_crawl) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Resistance](appendix-a-glossary.md#t.resistance)

`m.infiltrator_encounter_injury` · Source pp. 7, 358, 417

<a id="m.infiltrator_result"></a>

#### End the concealed-unit battle and identify the destroyer

**When** — At the end of each round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Check whether either ordinary side is empty or the revealed independent unit has left the board.

**Result** — Either event ends the battle. Award victory to the participant who destroyed the independent unit. If neither participant destroyed it, record a draw.

**Exceptions and limits**

- A hidden unit that has never appeared has not been removed. Departure under the exit directive alone supplies no destroyer. The organizer alternative can reveal three units, but the source gives no replacement ending or victory rule for several removals or competing destroyers.

| Field | Value |
| --- | --- |
| termination timing | round end |
| winner | credited destroyer |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Reveal a hidden independent unit](06-encounters.md#m.infiltrator_reveal) · [Execute an exit directive](06-encounters.md#m.infiltrator_extract) · [Create the optional concealed-host force](06-encounters.md#m.infiltrator_organizer_force) · [Round](appendix-a-glossary.md#t.round)

`m.infiltrator_result` · Source pp. 358, 359

<a id="m.infiltrator_directive"></a>

#### Assign the infiltrator’s objective

**When** — When the infiltrator first appears.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant holds priority.

**Check** — Roll D6.

**Result** — On 1–2 assign the general attack directive. On 3–4 assign the commander-only directive. On 5–6 assign the exit directive. Whoever currently has priority controls it under that directive.

**Exceptions and limits**

- The infiltrator never counts as friendly to either side, including its temporary controller.

**Related rules** — [Reveal a hidden independent unit](06-encounters.md#m.infiltrator_reveal) · [Priority marker](appendix-a-glossary.md#t.order_marker) · [Commander](appendix-a-glossary.md#t.commander) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

`m.infiltrator_directive` · Source pp. 358, 417, 418

<a id="m.infiltrator_attack"></a>

#### Execute an attack directive

**When** — During an infiltrator activation under the general or commander-only directive.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — An attack directive is active.

**Check** — Use normal composure tests for attacks directed past the nearest target.

**Result** — Fight when engaged. Otherwise shoot the nearest visible unit and spread shooting actions as evenly as possible over visible units, nearest first. If none is visible move toward the nearest unit.

**Exceptions and limits**

- The commander-only variant restricts targets to commanders, except other units engaging it or obstructing its path to a commander.

**Related rules** — [Assign the infiltrator’s objective](06-encounters.md#m.infiltrator_directive) · [Select the target by priority](01-battle.md#m.shot_priority) · [Engagement](appendix-a-glossary.md#t.contact) · [Commander](appendix-a-glossary.md#t.commander)

`m.infiltrator_attack` · Source pp. 358, 418

<a id="m.infiltrator_extract"></a>

#### Execute an exit directive

**When** — When revealed with the exit directive and during each later activation.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — The exit directive is active.

**Choice** — At reveal, find the board edge most distant from the infiltrator. The priority holder chooses an exit point along it.

**Result** — Spend at least one move advancing toward that point per activation if possible. If in base contact with the point at round end, leave the board.

**Exceptions and limits**

- The controller may also shoot the closest targets under its ordinary target distribution procedure.

**Related rules** — [Assign the infiltrator’s objective](06-encounters.md#m.infiltrator_directive) · [Execute an attack directive](06-encounters.md#m.infiltrator_attack) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.infiltrator_extract` · Source pp. 358, 418

<a id="m.infiltrator_organizer_force"></a>

#### Create the optional concealed-host force

**When** — During setup when an organizer runs the multi-host alternative.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The organizer opposes one or more participants.

**Choice** — Choose host pieces and a host profile. The ordinary bystander rules are one suggestion.

**Result** — Place at least three hosts per opposing unit. The organizer runs the host force. Up to three independent units can appear from those hosts.

| Field | Value |
| --- | --- |
| minimum hosts per opposing unit | 3 |
| maximum reveals | 3 |


**Related rules** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Bystander](appendix-a-glossary.md#t.bystander) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Replace a removed host with another independent unit](06-encounters.md#m.infiltrator_host_reveal) · [Check attack permission at host activation](06-encounters.md#m.infiltrator_host_actions)

`m.infiltrator_organizer_force` · Source pp. 359

<a id="m.infiltrator_host_reveal"></a>

#### Replace a removed host with another independent unit

**When** — When a host becomes a casualty in the organizer alternative.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Fewer than three independent units have already been revealed in this encounter.

**Check** — Roll a D6. On 4+ reveal an independent unit and roll its directive.

**Result** — Increment the cumulative reveal count on success. Failed checks remove the host without a replacement. After three reveals, no further hosts produce an independent unit.

**Exceptions and limits**

- This variant tests host casualty, unlike the ordinary reveal at a qualifying wound. Previously revealed units still count after leaving the board.

| Field | Value |
| --- | --- |
| reveal threshold | 4 |
| total reveal cap | 3 |


**Related rules** — [Reveal a hidden independent unit](06-encounters.md#m.infiltrator_reveal) · [Assign the infiltrator’s objective](06-encounters.md#m.infiltrator_directive) · [Create the optional concealed-host force](06-encounters.md#m.infiltrator_organizer_force) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.infiltrator_host_reveal` · Source pp. 358, 359

<a id="m.infiltrator_host_actions"></a>

#### Check attack permission at host activation

**When** — At the beginning of a host’s activation in the organizer alternative.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Check** — Measure the distance to the nearest revealed independent unit.

**Result** — The organizer may normally take only movement actions with a host. If it activates within 12 inches of a revealed independent unit, the organizer may also take attack actions with that host.

| Field | Value |
| --- | --- |
| attack permission radius in | 12 |


**Related rules** — [Replace a removed host with another independent unit](06-encounters.md#m.infiltrator_host_reveal) · [Action](appendix-a-glossary.md#t.action) · [Activation](appendix-a-glossary.md#t.activation) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

`m.infiltrator_host_actions` · Source pp. 359

<a id="m.infiltrator_income"></a>

#### Pay currency to the side delivering the finishing action

**When** — During campaign settlement after the concealed-unit battle.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A unit belonging to this side delivered the finishing action to the independent unit.

**Check** — Sum three D6 and multiply by 10.

**Result** — Add the result to the side’s currency.

**Exceptions and limits**

- The late scarcity phase replaces scenario currency awards.

| Field | Value |
| --- | --- |
| currency | 3D6*10 |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [End the concealed-unit battle and identify the destroyer](06-encounters.md#m.infiltrator_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.infiltrator_income` · Source pp. 325, 359

<a id="m.infiltrator_experience"></a>

#### Award experience for participation and wounding the independent unit

**When** — During campaign experience settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Check whether the unit inflicted at least one wound on the revealed independent unit.

**Result** — Grant 1 experience for participation and 1 further experience to a unit that inflicted a wound. Multiple wounds by the same unit still give a single additional point.

| Field | Value |
| --- | --- |
| participation | 1 |
| inflicted any wound | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Wounding hit](appendix-a-glossary.md#t.wounding_hit) · [Reveal a hidden independent unit](06-encounters.md#m.infiltrator_reveal)

`m.infiltrator_experience` · Source pp. 359

<a id="m.infiltrator_standing"></a>

#### Settle finishing-action standing and morale losses

**When** — During campaign standing settlement after the concealed-unit battle.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D3 for the side that delivered the finishing action.

**Result** — Give that side the rolled standing. Each side that failed side morale loses one standing.

| Field | Value |
| --- | --- |
| finishing side | D3 |
| morale failure | -1 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.infiltrator_standing` · Source pp. 359

<a id="m.leader_encounter_crews"></a>

#### Choose attackers and add a commander to the sampled defence

**When** — Before deployment on the ordinary board.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The designated-commander encounter applies.

**Choice** — The attacker chooses the required number of eligible units.

**Check** — Roll D3 + 5 per side. Draw the indicated number of other defenders randomly.

**Result** — Include the defending commander in addition to the sampled units. Set aside the remaining defenders as reserves. Apply ordinary role assignment and give the sides the asymmetric crew-value card allocation.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Commander](appendix-a-glossary.md#t.commander)

`m.leader_encounter_crews` · Source pp. 360

<a id="m.leader_encounter_placement"></a>

#### Place the commander and supporting units

**When** — During deployment, defender first.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The designated-commander encounter applies.

**Choice** — Place the commander and two other defenders within twelve inches of the board centre.

**Check** — For every remaining starting defender, roll one D6.

**Result** — On 5+ place that defender anywhere legal. Otherwise it must be within eight inches of the commander. Then deploy the attackers within two inches of any edge and at least six inches from every opposing unit.

**Related rules** — [Choose attackers and add a commander to the sampled defence](06-encounters.md#m.leader_encounter_crews) · [Measure a distance](01-battle.md#m.distance)

`m.leader_encounter_placement` · Source pp. 360

<a id="m.leader_encounter_opening"></a>

#### Assign opening priority and restrict defending actions

**When** — At opening priority and throughout the first round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The designated-commander encounter applies.

**Result** — Give the attacker first-round priority. Each defending unit may perform at most one action in its activation that round. Later rounds follow the ordinary sequence.

**Related rules** — [Determine first side](01-battle.md#m.priority_duel) · [Spend the activation allowance](01-battle.md#m.action_budget)

`m.leader_encounter_opening` · Source pp. 360

<a id="m.leader_encounter_arrivals"></a>

#### Schedule the single reserve from round two

**When** — In the final phase of round two and every round thereafter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The designated-commander encounter applies.

**Check** — Randomly draw one reserve.

**Result** — The arrival clause names the attacking side. Setup only forms a defending reserve, and the surrounding account describes defenders arriving. Record which reading applies before choosing the deck. Use ordinary reserve placement.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose attackers and add a commander to the sampled defence](06-encounters.md#m.leader_encounter_crews) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy)

`m.leader_encounter_arrivals` · Source pp. 360

<a id="m.leader_encounter_ending"></a>

#### Check the commander’s condition at battle end

**When** — At round end when either side has no units present.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The designated-commander encounter applies.

**Result** — The attacker wins if the defending commander is incapacitated or was removed as a casualty. Otherwise the defender wins. A change in the commander’s condition alone does not close the battle.

**Related rules** — [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Round](appendix-a-glossary.md#t.round)

`m.leader_encounter_ending` · Source pp. 360

<a id="m.leader_encounter_experience"></a>

#### Award experience for participation and commander wounds

**When** — During campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The designated-commander encounter applies.

**Check** — Roll D3 for a qualifying individual bonus.

**Result** — Each participant receives one experience. An attacker that wounded the defending commander receives D3 more. The defending commander gains D3 if neither incapacitated nor removed as a casualty when play ends.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.leader_encounter_experience` · Source pp. 360

<a id="m.leader_encounter_standing"></a>

#### Apply commander-based standing awards

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The designated-commander encounter applies.

**Check** — Roll a D3 for incapacitation or a D6 for casualty removal. Separately roll D3 if the commander remains present.

**Result** — Award the first roll to the attacker, using the casualty branch in place of the incapacitation award. Give the second roll to the defender if its commander is on the board, including while incapacitated. Each side that failed collective morale loses one standing.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Test collective morale](01-battle.md#m.side_morale_test) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.leader_encounter_standing` · Source pp. 360

<a id="m.leader_encounter_moderator"></a>

#### Allow a moderator-built attacking crew

**When** — During setup of the moderated version.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The designated-commander encounter applies.

**Choice** — The moderator may construct the attacking roster or substitute a group of external units.

**Result** — Use the selected profiles for the attacking crew in this encounter.

**Related rules** — [Choose attackers and add a commander to the sampled defence](06-encounters.md#m.leader_encounter_crews) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

`m.leader_encounter_moderator` · Source pp. 360

<a id="m.course_deployment"></a>

#### Place the attackers first and assign opening priority

**When** — At the start of the encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Deploy the attackers within 6 inches of the centre of the unlit junction tile. Then deploy the defending crew outside that tile or keep it off-board.

**Result** — Give the attacker priority in round one. Off-board defenders take no part until they enter. Ordinary later-round priority resumes.

**Exceptions and limits**

- The initial placement sentence refers to the crew collectively and does not explicitly clarify a split between initially placed and hidden defenders. Later redeployment is explicitly by individual.

| Field | Value |
| --- | --- |
| attacker radius in | 6 |
| attacker priority round | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assemble the five-tile course](06-encounters.md#m.course_board) · [Choose one crew and draw the other for the course](06-encounters.md#m.course_crews) · [Choose the defender’s off-board or activation option](06-encounters.md#m.course_hidden_turn) · [Determine first side](01-battle.md#m.priority_duel) · [Measure a distance](01-battle.md#m.distance)

`m.course_deployment` · Source pp. 361, 362

<a id="m.course_hidden_turn"></a>

#### Choose the defender’s off-board or activation option

**When** — Each time the defending participant receives an activation opportunity.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Pass, activate a ready unit normally, bring one hidden unit onto the board, or withdraw one eligible on-board unit into hiding.

**Check** — For entry, every opposing unit must be at least 3 inches from the chosen position.

**Result** — Entry uses the activation. Place the entrant without a ready marker and apply ordinary readiness at the beginning of the following round. A unit withdrawn into hiding takes no part until it returns.

**Exceptions and limits**

- Withdrawal is restricted to an upright free unit or a prone suppressed unit. The text does not require a ready marker for withdrawal. The initial tile exclusion is absent from the later entry rule.

| Field | Value |
| --- | --- |
| enemy clearance in | 3 |
| options | pass, activate, enter, hide |


**Related rules** — [Place the attackers first and assign opening priority](06-encounters.md#m.course_deployment) · [Restore activation eligibility](01-battle.md#m.ready_board) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Readiness](appendix-a-glossary.md#t.readiness) · [Activation](appendix-a-glossary.md#t.activation)

`m.course_hidden_turn` · Source pp. 361

<a id="m.course_withdraw_gate"></a>

#### Open a loss-dependent withdrawal window

**When** — At the start of each round in the five-tile course encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — This side is the attacker. Neither side makes ordinary side morale tests in this scenario.

**Choice** — The attacker may choose failed side morale if casualties reach the threshold.

**Result** — Count the attacking crew members who are incapacitated or removed as casualties. The voluntary failure option opens when their total reaches half the attacking crew, rounding the required count up.

**Related rules** — [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Removed](appendix-a-glossary.md#t.removed) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.course_withdraw_gate` · Source pp. 361

<a id="m.course_crews"></a>

#### Choose one crew and draw the other for the course

**When** — During encounter selection and crew preparation.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use the shared campaign or standalone role assignment. The attacker chooses its units and two tactical cards. The defender draws its units and two random tactical cards.

**Check** — Roll D6+4 for the attacker’s chosen crew size and D3+4 for the defender’s random crew size.

**Result** — Use the normal chosen and random methods, including their respective rules for alternative unit configurations. Allow the lower-value starting crew one additional random tactical draw per full 100 currency difference.

**Exceptions and limits**

- The source gives no reduced-deck or reduced-roster instruction if there are fewer eligible units than the number specified.

| Field | Value |
| --- | --- |
| attacker die sides | 6 |
| defender die sides | 3 |
| crew constant | 4 |
| initial cards | 2 |
| bonus card value step | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.course_crews` · Source pp. 326, 361, 362

<a id="m.course_board"></a>

#### Assemble the five-tile course

**When** — Before deploying either crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — After the four doors are installed, the defender may place zero to four barricades anywhere on the board.

**Result** — Use the fixed grid below, shown by rows from the top of the printed diagram. The left column contains the heated pit and the secured room below it. Put a single objective container in that room. All four doors are closed. Only the secured-room entrance is locked. Apply the tile-specific hazards and protections.

**Exceptions and limits**

- The ordinary secured-room terrain requires an exterior terminal, forbids an alternate narrow passage into the room and strengthens forcible and remote access. The generic terrain pages allow alternate physical representations of the hazards and room on other boards. Those suggestions do not supply an alternate encounter layout.

| Field | Value |
| --- | --- |
| tile grid | (heated pit, turbine, bridge, unlit junction), (secured room, —, —, —) |
| doors | (tile = unlit junction · position = lit opening nearest bridge · width = 2 · locked = No), (tile = turbine · position = single gap nearest bridge · width = 1 · locked = No), (tile = turbine · position = marked stripe gap · width = 2 · locked = No), (tile = secured room · position = room entrance · width = 2 · locked = Yes) |
| all doors start closed | Yes |
| barricade max | 4 |
| container count | 1 |


**Related rules** — [Apply a heated pit’s fall and sight modifiers](01-battle.md#m.terrain_furnace_crossing) · [Resolve suction and entry into a turbine](01-battle.md#m.terrain_turbine_pull) · [Redirect a scattering area marker toward a turbine](01-battle.md#m.terrain_turbine_scatter) · [Apply darkness to a designated area](01-battle.md#m.terrain_local_darkness) · [Cross an open pit](01-battle.md#m.cross_pit) · [Apply a reinforced access profile](01-battle.md#m.restricted_access) · [Set a passage state](01-battle.md#m.door_state) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Place the attackers first and assign opening priority](06-encounters.md#m.course_deployment)

`m.course_board` · Source pp. 32, 35, 40, 41, 42, 362

<a id="m.course_end"></a>

#### End the course and award the objective result

**When** — Immediately upon opening the objective container, or at a round start.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — At a round start compare each crew’s casualty count with its full starting size.

**Result** — An attacker opening the room’s objective container claims its prize and wins at once. If every unit of either crew has instead been removed as a casualty at round start, end the battle. Any finish without an attacker claiming the prize gives the defender victory.

**Exceptions and limits**

- Defenders hidden off-board are not casualties. Incapacitated units are not removed casualties. The threshold for voluntary morale failure is a separate test; choosing failure alone does not immediately finish the encounter.

| Field | Value |
| --- | --- |
| casualty boundary | round start |
| objective boundary | immediate |
| winner without claim | defender |


**Related rules** — [Assemble the five-tile course](06-encounters.md#m.course_board) · [Choose the defender’s off-board or activation option](06-encounters.md#m.course_hidden_turn) · [Open a loss-dependent withdrawal window](06-encounters.md#m.course_withdraw_gate) · [Bypass a container lock](06-encounters.md#m.container_open_access) · [Force an objective container](06-encounters.md#m.container_open_force) · [Close a declared withdrawal](03-campaigns.md#m.withdraw_close) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.course_end` · Source pp. 361, 362

<a id="m.course_income"></a>

#### Pay ranked opposing casualties and optionally sell the prize

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — If the attacker claimed the prize, keep it or sell it.

**Check** — For a sale roll two D6, sum them and multiply by 20.

**Result** — Each side receives 10 currency per opposing line member or trainee removed, 20 per opposing deputy and 40 for the opposing commander. Add sale proceeds only for the attacker that elects to sell.

**Exceptions and limits**

- The table names four ranks and supplies no payout for other classifications. No future use for a retained prize is specified.

| Field | Value |
| --- | --- |
| rank currency | line = 10 · trainee = 10 · deputy = 20 · commander = 40 |
| sale dice | 2 |
| sale die sides | 6 |
| sale multiplier | 20 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [End the course and award the objective result](06-encounters.md#m.course_end) · [Line member](appendix-a-glossary.md#t.line_member) · [Trainee](appendix-a-glossary.md#t.trainee) · [Deputy](appendix-a-glossary.md#t.deputy) · [Commander](appendix-a-glossary.md#t.commander) · [Currency](appendix-a-glossary.md#t.currency) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.course_income` · Source pp. 362

<a id="m.course_experience"></a>

#### Award role-specific course experience

**When** — After the battle in campaign play.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D3 for each attacking unit that reached the secured-room tile.

**Result** — Award each participant one experience. A defending crew member gains an extra one per attacker it removed as a casualty. An attacking crew member that reached the secured-room tile adds its D3 result.

**Exceptions and limits**

- Tile entry qualifies even if the attacker never reached the room or opened the container. A defender that remained hidden throughout took no part under the scenario’s setup rule.

| Field | Value |
| --- | --- |
| participation | 1 |
| defender xp per attributed attacker | 1 |
| attacker tile die sides | 3 |


**Related rules** — [Choose the defender’s off-board or activation option](06-encounters.md#m.course_hidden_turn) · [Assemble the five-tile course](06-encounters.md#m.course_board) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.course_experience` · Source pp. 361, 362

<a id="m.course_standing"></a>

#### Award course participation and victory standing

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Each participating side gains one standing. Add one more for a defending victory or three more for an attacking victory.

| Field | Value |
| --- | --- |
| participation | 1 |
| defender victory | 1 |
| attacker victory | 3 |


**Related rules** — [End the course and award the objective result](06-encounters.md#m.course_end) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.course_standing` · Source pp. 362

<a id="m.hunt_setup"></a>

#### Draw crews and select compensation cards

**When** — During preparation for the independent-target encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Both sides use the ordinary board layout and deployment for the chosen format.

**Choice** — Choose up to two general cards per participant, then optionally choose additional cards on the lower-value side.

**Check** — Each participant rolls D3+7 and deals that many eligible units at random. Compare the sides’ total unit values.

**Result** — Allow one extra selected card for each complete 100 of difference in favour of the opposing side.

**Exceptions and limits**

- The page gives no count for a tiled board and leaves the comparison population less specific than encounters that explicitly use starting-crew values. Supply the agreed layout and actual compared totals.

| Field | Value |
| --- | --- |
| size offset | 7 |
| size die sides | 3 |
| base chosen per side | 2 |
| extra chosen interval | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Draw a crew](06-encounters.md#m.crew_sample) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Build the tactical deck](06-encounters.md#m.card_deck)

`m.hunt_setup` · Source pp. 325, 326, 327, 363

<a id="m.hunt_marker_injury"></a>

#### Place a proximity marker on a qualifying injury

**When** — Immediately when a unit suffers a minor injury or becomes severely incapacitated.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the primary independent-target rules.

**Choice** — The injured unit’s controller chooses the marker location.

**Check** — Roll one D6 to determine maximum placement distance in inches from the injured unit.

**Result** — Put a stationary proximity hazard within that distance. Use the referenced immobile hazard profile and its activation-end reaction.

**Exceptions and limits**

- A casualty result alone does not trigger placement. This event uses its own timing and clearance in place of the ordinary optional after-deployment placement. The injury trigger has no stated cutoff after the primary appears.

| Field | Value |
| --- | --- |
| radius die sides | 6 |


**Related rules** — [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Add an optional stationary hazard](06-encounters.md#m.proximity_place) · [Test the nearby hazard](06-encounters.md#m.proximity_trigger) · [Restrict shooting at an encounter marker](06-encounters.md#m.hunt_marker_target)

`m.hunt_marker_injury` · Source pp. 329, 363

<a id="m.hunt_marker_target"></a>

#### Restrict shooting at an encounter marker

**When** — When choosing a marker as an attack target.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The marker uses the hazard profile in the independent-target encounter.

**Check** — For a shooting action compare attacker-to-marker distance with six inches.

**Result** — Forbid that shooting target beyond six inches. At or inside the limit apply ordinary attack eligibility. The usual contact-attack option remains available.

**Exceptions and limits**

- The marker remains upright, immovable, and separate from the unit roster. Its own activation-end attack remains a distinct procedure.

| Field | Value |
| --- | --- |
| shooting max inches | 6 |


**Related rules** — [Add an optional stationary hazard](06-encounters.md#m.proximity_place) · [Test the nearby hazard](06-encounters.md#m.proximity_trigger) · [Proximity hazard](appendix-a-glossary.md#t.proximity_marker)

`m.hunt_marker_target` · Source pp. 329, 363

<a id="m.hunt_emergence"></a>

#### Replace the sixth destroyed marker with the primary target

**When** — Whenever a proximity marker is destroyed.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Applies when** — Count marker destruction across both sides.

**Check** — Increment the battle-wide count.

**Result** — On reaching six, put the primary independent unit at the position of that just-destroyed marker.

**Exceptions and limits**

- Further marker losses neither repeat the threshold nor relocate the primary.

| Field | Value |
| --- | --- |
| destruction threshold | 6 |


**Related rules** — [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Apply the primary or optional replacement profile](06-encounters.md#m.hunt_profile) · [Add an optional stationary hazard](06-encounters.md#m.proximity_place)

`m.hunt_emergence` · Source pp. 363

<a id="m.hunt_profile"></a>

#### Apply the primary or optional replacement profile

**When** — When introducing a target or optional companion.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Applies when** — Use the parameter set corresponding to the unit in play.

**Choice** — The p364 alternative substitutes a different primary. It may have accompanying smaller units.

**Check** — Use the listed profile for each attack and defence.

**Result** — The ordinary primary has a 5+ save, cannot become suppressed and cannot be removed by the finishing action. Its attacks use strength seven, penetration −3 and damage two. The replacement primary and optional companion have contact-range attacks, stronger saves, and separate skill lists. The companion adds one damage on a natural six to wound.

**Exceptions and limits**

- Both alternative profiles have a skill for deferred initial deployment, which applies only if they would otherwise deploy at the start. The replacement primary also has the pre-recovery skill. The companion instead penalises ranged hits when exposed. The alternative page gives neither companion count nor a separate procedure for introduction, timing or victory attribution. Only the ordinary profile explicitly states the two immunities.

**primary**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 3 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 5 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 6 |
| [Strength](appendix-a-glossary.md#t.strength) | 7 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 6 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 8 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 4 |
| [Command](appendix-a-glossary.md#t.command) | 9 |
| [Composure](appendix-a-glossary.md#t.composure) | 2 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 12 |


| Field | Value |
| --- | --- |
| save target | 5 |
| attack | strength = 7 · penetration = -3 · damage = 2 |
| skills | ∅ |
| attack traits | ∅ |
| explicit immunities | suppression, finishing action |


**replacement**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 3 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 6 |
| [Strength](appendix-a-glossary.md#t.strength) | 6 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 6 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 7 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 4 |
| [Command](appendix-a-glossary.md#t.command) | 6 |
| [Composure](appendix-a-glossary.md#t.composure) | 2 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 12 |


| Field | Value |
| --- | --- |
| save target | 3 |
| attack | strength = 6 · penetration = -3 · damage = 2 |
| skills | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) |
| attack traits | ∅ |
| explicit immunities | ∅ |


**companion**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 4 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 6 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 4 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 2 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 3 |
| [Command](appendix-a-glossary.md#t.command) | 5 |
| [Composure](appendix-a-glossary.md#t.composure) | 7 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 9 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 11 |


| Field | Value |
| --- | --- |
| save target | 4 |
| attack | strength = 3 · penetration = 0 · damage = 1 |
| skills | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) |
| attack traits | [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |
| explicit immunities | ∅ |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Profile](appendix-a-glossary.md#t.profile) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

`m.hunt_profile` · Source pp. 88, 92, 363, 364

<a id="m.hunt_behaviour"></a>

#### Resolve the primary target’s final-phase action

**When** — At the start of each final phase after the primary has emerged.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — The ordinary primary independent unit is present.

**Check** — Identify all units in base contact. If none, find the nearest unit and determine whether a charge can reach it.

**Result** — Fight the units in contact. Without contact, charge the nearest unit if in range or otherwise move toward it.

**Exceptions and limits**

- The source provides no priority between equally near units. It specifies neither one additional full attack pool per contact nor a special method to allocate attacks among contacts.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Apply the primary or optional replacement profile](06-encounters.md#m.hunt_profile) · [Replace the sixth destroyed marker with the primary target](06-encounters.md#m.hunt_emergence) · [Resolve a contact attack and its replies in order](01-battle.md#m.contact_sequence) · [Close into contact](01-battle.md#m.charge_in)

`m.hunt_behaviour` · Source pp. 363

<a id="m.hunt_moderator"></a>

#### Control an independent target or use multiple roaming targets

**When** — At setup, then at applicable round and final-phase windows.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Use a moderated encounter.

**Choice** — With the ordinary primary, the moderator controls it and may place proximity markers anywhere at round start. Alternatively introduce several units with moderator-chosen profiles in place of the ordinary primary rules.

**Check** — On the ordinary branch resolve the primary’s movement and fighting at the start of the final phase after emergence.

**Result** — In the multiple-target branch the independent units wander the board and attack participants’ units in the final phase. Determine the winner from credited removals.

**Exceptions and limits**

- No fixed marker quota, roster size, routes or target-selection algorithm is supplied for the added options. Only the single primary branch states the start-of-phase action window.

**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Resolve the primary target’s final-phase action](06-encounters.md#m.hunt_behaviour) · [Determine victory from independent target removals](06-encounters.md#m.hunt_result)

`m.hunt_moderator` · Source pp. 363

<a id="m.hunt_result"></a>

#### Determine victory from independent target removals

**When** — When the primary dies or either side has no units on the board. In the multiple-target option score when the encounter ends.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Applies when** — Track who caused each objective casualty.

**Check** — For the ordinary target check for a credited side. For the moderated multiple-target variant compare each side’s removal count.

**Result** — Ordinary play ends immediately on either trigger. A credited primary kill wins. If neither side killed it, draw. In the alternative, the side credited with more independent removals wins.

**Exceptions and limits**

- No round-end delay applies to an empty side in ordinary play. The multiple-target paragraph supplies no replacement end trigger for the single-primary death and no method for equal counts.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Replace the sixth destroyed marker with the primary target](06-encounters.md#m.hunt_emergence) · [Control an independent target or use multiple roaming targets](06-encounters.md#m.hunt_moderator) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.hunt_result` · Source pp. 363

<a id="m.hunt_income"></a>

#### Pay the side credited with the primary target

**When** — After the encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side killed the ordinary primary objective unit.

**Check** — Roll three D6 and sum their values.

**Result** — Pay ten currency per point of the sum.

**Exceptions and limits**

- No separate payment is printed for a draw, marker destruction or multiple-target victory. Apply a campaign reward substitution where required.

| Field | Value |
| --- | --- |
| dice | 3 |
| die sides | 6 |
| multiplier | 10 |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Determine victory from independent target removals](06-encounters.md#m.hunt_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.hunt_income` · Source pp. 325, 329, 363

<a id="m.hunt_experience"></a>

#### Award participation, marker and target experience

**When** — After the encounter in a campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Evaluate each individual’s participation and credited events.

**Check** — Use D6 for the ordinary primary’s final blow. Use D3 for qualifying moderated removal.

**Result** — Add one for participation and one if the individual destroyed a proximity marker. Add each applicable rolled award.

**Exceptions and limits**

- The marker clause states a qualification, not an award for each marker. The moderated clause gives D3 to a unit credited with removing a target but does not specify whether it repeats for multiple removals. The implementation evaluates that qualification once per unit; pass the kill and moderated flags independently when both apply.

| Field | Value |
| --- | --- |
| participation | 1 |
| any marker destroyed | 1 |
| primary final die | 6 |
| moderated removal die | 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Replace the sixth destroyed marker with the primary target](06-encounters.md#m.hunt_emergence) · [Determine victory from independent target removals](06-encounters.md#m.hunt_result)

`m.hunt_experience` · Source pp. 363

<a id="m.hunt_standing"></a>

#### Award standing for participation and a primary kill

**When** — After the encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Track participation and credited defeat of the primary.

**Check** — For the side that killed the target roll one D6.

**Result** — Add one to each participating side. Add the die plus one to the credited killing side.

**Exceptions and limits**

- This award lists no separate side-morale penalty. The multiple-target alternative does not specify a substituted standing bonus.

| Field | Value |
| --- | --- |
| participation | 1 |
| kill bonus fixed | 1 |
| kill die sides | 6 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Determine victory from independent target removals](06-encounters.md#m.hunt_result) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change)

`m.hunt_standing` · Source pp. 363

**Procedures specified elsewhere**

[Add an optional stationary hazard](06-encounters.md#m.proximity_place) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) · [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap) · [Override defender morale in specified encounters](06-encounters.md#m.defender_withdraw_override) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check)

<a id="topic-365"></a>

## Environmental encounters

Environmental encounters make the board itself part of the objective. Establish the relevant terrain and the timing of its changes before the first activation.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Environment crossing](appendix-c-encounters.md#environment-crossing) | 365–366 | Crews cross a changing environment. Escape more units to win and carry containers out for a separate campaign payment. If only one side flees after failing morale, its opponent’s remaining units count as escaped. |
| [Three sites](appendix-c-encounters.md#three-sites) | 367 | The attacker arms three sites and the defender can disarm them. All three must detonate for an attacking victory. |
| [Moving platform](appendix-c-encounters.md#moving-platform) | 368 | Defenders ride a platform whose movement changes the surrounding terrain. The attackers try to clear it before the defenders complete nine rounds. |
| [Spreading area](appendix-c-encounters.md#spreading-area) | 369 | A spreading hazard impairs sight and movement and threatens units left inside. Track each marker’s growth and use the specified board-presence checks to close the battle. |
| [Rotating bridge](appendix-c-encounters.md#rotating-bridge) | 370–371 | A rotating bridge can disconnect units from their side of the river. After round three, sole presence within twelve inches of its centre can end play even with both crews still on the board. |

### Specification

<a id="m.hostile_layout_option"></a>

#### Adapt the board to an optional environment

**When** — When setting up an encounter in the environmental series.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The corresponding environmental encounter or layout guidance applies.

**Choice** — Use its environment and event tables when appropriate to the selected encounter.

**Result** — Fit any prescribed terrain and objectives to the chosen environment so units can reach and interact with them, including when some of the ground is impassable or hazardous. Individual encounters may supply more specific generation instructions.

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Battlefield environment](appendix-a-glossary.md#t.environment_mode) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

`m.hostile_layout_option` · Source pp. 365

<a id="m.crossing_setup"></a>

#### Set up a crossing with four extractable containers

**When** — Before deployment in the opposite-edge crossing encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The corresponding environmental encounter or layout guidance applies.

**Choice** — Use ordinary board setup, crew selection and deployment. In moderated play the moderator may choose the environment and select later events.

**Result** — Use ten chosen units per side, two chosen cards per side and optional random cards for full 100-unit starting-crew value differences. After placing terrain, alternate placing four containers at least eight inches from every edge. The crossing asks for an environment and describes table or card generation, but points to the event table on page 307; ordinary environment generation is on page 305. Set up the board for the selected environment.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Adapt the board to an optional environment](06-encounters.md#m.hostile_layout_option) · [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Choose a crew](06-encounters.md#m.crew_choose) · [Extract a unit and adjacent container](06-encounters.md#m.edge_extract)

`m.crossing_setup` · Source pp. 305, 307, 325, 326, 327, 366

<a id="m.edge_extract"></a>

#### Extract a unit and adjacent container

**When** — During the final phase of the hostile-environment crossing scenario.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is unengaged and within 1 inch of the edge nearest the opposing deployment area.

**Choice** — Leave play, optionally taking a container that is within 1 inch.

**Result** — Count the unit as escaped. Exclude it from both crew size and removals for side morale tests.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.edge_extract` · Source pp. 366

<a id="m.event_expiry_override"></a>

#### Expire the environmental event

**When** — After an event has applied for one round in the hostile-environment crossing scenario.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The event remains in play.

**Result** — Discard the event even when its normal discard trigger did not occur.

**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Round](appendix-a-glossary.md#t.round)

`m.event_expiry_override` · Source pp. 366

<a id="m.edge_extract_result"></a>

#### Compare escapes

**When** — At round end in the hostile-environment crossing scenario.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — At least one side has no units left on the board.

**Result** — End play. Higher escape count wins, equal counts draw.

**Exceptions and limits**

- When one side fails collective morale and flees while the other stays, also credit every remaining opposing unit as escaped.

**Related rules** — [Extract a unit and adjacent container](06-encounters.md#m.edge_extract) · [Round](appendix-a-glossary.md#t.round)

`m.edge_extract_result` · Source pp. 366

<a id="m.crossing_income"></a>

#### Pay for containers taken off the board

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The corresponding environmental encounter or layout guidance applies.

**Check** — Roll two D6 for each container carried out.

**Result** — Add ten times the total to the side’s currency reserve. Automatic escape for units still on the board does not specify automatic collection of nearby containers.

**Related rules** — [Extract a unit and adjacent container](06-encounters.md#m.edge_extract) · [Compare escapes](06-encounters.md#m.edge_extract_result) · [Currency](appendix-a-glossary.md#t.currency)

`m.crossing_income` · Source pp. 366

<a id="m.crossing_experience"></a>

#### Award participation and escape experience

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The corresponding environmental encounter or layout guidance applies.

**Result** — Award one experience to each participant and one additional experience to a unit credited with escaping.

**Related rules** — [Compare escapes](06-encounters.md#m.edge_extract_result) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.crossing_experience` · Source pp. 366

<a id="m.crossing_standing"></a>

#### Award standing for extracting at least half a crew

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The corresponding environmental encounter or layout guidance applies.

**Check** — Roll D3 if at least half the crew escaped.

**Result** — Add that D3 to standing on qualification. Independently subtract one if the side failed collective morale. Use the starting crew size for this award; the escape exclusion from crew size is specific to morale checks.

**Related rules** — [Compare escapes](06-encounters.md#m.edge_extract_result) · [Extract a unit and adjacent container](06-encounters.md#m.edge_extract) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.crossing_standing` · Source pp. 366

<a id="m.three_site_cards"></a>

#### Allow chosen tactical cards plus a crew-value adjustment

**When** — During pre-battle tactical card selection for the three-site encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each participant may choose two tactical cards. The cheaper starting crew may take additional random draws.

**Check** — Compare the total value of starting-crew members on each side.

**Result** — Allow one optional random draw per complete 100 currency units of difference to the cheaper starting crew.

| Field | Value |
| --- | --- |
| chosen per side | 2 |
| starting crew value step | 100 |


**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards)

`m.three_site_cards` · Source pp. 367

<a id="m.three_site_setup"></a>

#### Assign the three-site encounter roles and board

**When** — At setup of the three-site encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The campaign participant who selected the encounter attacks. In independent play the roll-off winner chooses a role. Use either standard board type and its deployment procedure.

**Result** — Assign the other participant the remaining role. Deploy both crews before placing sites. An organizer may instead control the defender and may use the optional defender roster guidelines.

**Exceptions and limits**

- The suggested organizer roster can use an existing roster template with an independent-play budget comparable to the opposition or optionally larger, role-appropriate equipment and skills.

| Field | Value |
| --- | --- |
| organizer role | defender |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Allow an optional referee-controlled side to enter](06-encounters.md#m.crowd_extra_side) · [Arm a marked raid objective](06-encounters.md#m.scenario_arm_timer)

`m.three_site_setup` · Source pp. 10, 266, 325, 327, 367

<a id="m.three_site_crews"></a>

#### Select the attacking crew and sample the defending crew

**When** — Before deployment in the three-site encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The attacker chooses eligible members with no encounter-specific size limit.

**Check** — The defender samples D3+5 eligible members at random.

**Result** — Deploy the selected crews. Defending members who are off the board at the start form the defending reserve pool.

**Exceptions and limits**

- Apply the ordinary inclusion and equipment-configuration rules for chosen and randomly sampled crews.

| Field | Value |
| --- | --- |
| defender size | D3+5 |
| attacker size | chosen |


**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Bring in defending reserves from round two](06-encounters.md#m.three_site_reserves)

`m.three_site_crews` · Source pp. 326, 367

<a id="m.scenario_arm_timer"></a>

#### Arm a marked raid objective

**When** — After both crews deploy, designate the sites. A unit may arm a site during its activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacking side places three markers. Each is at least 16 inches from its deployment area and at least 12 inches from every other marker. The acting attacker touches a designated site.

**Choice** — A standing attacker may spend both action slots to arm the site.

**Result** — Mark the site armed with its counter at 1. A site that defenders previously disarmed can be armed again in the same way. An attacker who successfully arms or rearms a site earns 1 experience in a campaign.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Double action](appendix-a-glossary.md#t.double_action) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.scenario_arm_timer` · Source pp. 25, 367

<a id="m.scenario_raid_timer_check"></a>

#### Advance or trigger an armed raid marker

**When** — During the final phase of the marked-site raid.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Resolve each armed marker separately.

**Check** — The attacker rolls one D6 and adds the marker’s current counter.

**Result** — On a total below 7, increment this counter by one. At 7 or above resolve the single-use marker with a 5-inch circular area, strength 6, damage D3, neutral penetration and the displacement trait. The same effect resolves immediately after disarming fails on a double.

**Exceptions and limits**

- The scenario ends when all three sites have triggered. The printed text keeps planted devices on the board until battle end.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Hit](appendix-a-glossary.md#t.impact) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Apply numeric damage](01-battle.md#m.impact_damage)

`m.scenario_raid_timer_check` · Source pp. 25, 63, 71, 367

<a id="m.scenario_disarm_timer"></a>

#### Deactivate an armed raid objective

**When** — During a defending unit’s activation in the marked-site raid.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The defender’s base touches an armed site.

**Choice** — A standing defender may spend both action slots to disarm the site.

**Check** — Test reasoning.

**Result** — On a pass, deactivate the site and reset its counter to 1. It must be armed again by an attacker before it can trigger. In a campaign, give the successful defender D3 experience. A failed double immediately triggers the site. Other failures leave it armed.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Double action](appendix-a-glossary.md#t.double_action) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.scenario_disarm_timer` · Source pp. 25, 367

<a id="m.three_site_terrain"></a>

#### Lower the activation threshold of working terrain

**When** — When a qualifying terrain feature is checked for activation in the three-site encounter.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The feature uses the industrial terrain activation rule that ordinarily requires a 6.

**Check** — Roll a D6. An activation check in this encounter succeeds on 3 or higher.

**Result** — Apply the normal effect of the activated feature. Use the lower threshold whether the rule checks spontaneous activation or an activation initiated during play.

| Field | Value |
| --- | --- |
| ordinary threshold | 6 |
| encounter threshold | 3 |


**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Activate a smoke-emitting fixture](01-battle.md#m.terrain_smoke_vent) · [Limit ordinary movement near an active vent](01-battle.md#m.terrain_smoke_vent_move) · [Modify burning hits near an active vent](01-battle.md#m.terrain_smoke_vent_hits)

`m.three_site_terrain` · Source pp. 34, 367

<a id="m.three_site_reserves"></a>

#### Bring in defending reserves from round two

**When** — At the end of the final phase of round two and each later round.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The defending side has reserves available.

**Check** — Roll D3 and draw that many available random defending units.

**Result** — Bring in the drawn defenders using ordinary reserve placement, including its placement-control roll and board-edge requirements.

| Field | Value |
| --- | --- |
| first round | 2 |
| arrivals | D3 |
| side | defender |


**Related rules** — [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Select the attacking crew and sample the defending crew](06-encounters.md#m.three_site_crews)

`m.three_site_reserves` · Source pp. 327, 367

<a id="m.three_site_result"></a>

#### Resolve the three-site victory condition

**When** — Whenever all three sites have triggered, or at round end.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Count the distinct triggered sites. At round end check whether either side is empty.

**Result** — If all three sites triggered, end immediately and award victory to the attacker. If either side is empty at round end with fewer than three triggered sites, the defender wins. Otherwise continue.

| Field | Value |
| --- | --- |
| attacker required triggers | 3 |


**Related rules** — [Advance or trigger an armed raid marker](06-encounters.md#m.scenario_raid_timer_check) · [Deactivate an armed raid objective](06-encounters.md#m.scenario_disarm_timer) · [Test for an empty side](06-encounters.md#m.presence_end) · [Battle](appendix-a-glossary.md#t.battle)

`m.three_site_result` · Source pp. 367

<a id="m.three_site_income"></a>

#### Pay the successful defender

**When** — During campaign settlement after the three-site encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The defender won.

**Check** — Sum two D6 and multiply by 10.

**Result** — Add that currency to the defending side’s reserve.

**Exceptions and limits**

- The late-phase scarcity reward replacement supersedes scenario currency where applicable.

| Field | Value |
| --- | --- |
| defender win income | 2D6*10 |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Resolve the three-site victory condition](06-encounters.md#m.three_site_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.three_site_income` · Source pp. 325, 367

<a id="m.three_site_experience"></a>

#### Credit participation in the three-site encounter

**When** — At campaign experience settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit took part.

**Result** — Award one experience for participation. Keep the additional experience from successful site actions separate.

**Exceptions and limits**

- A successful attacking arm or rearm earns 1 experience. A successful defending deactivation earns D3 experience under its action rule.

| Field | Value |
| --- | --- |
| participation | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Arm a marked raid objective](06-encounters.md#m.scenario_arm_timer) · [Deactivate an armed raid objective](06-encounters.md#m.scenario_disarm_timer)

`m.three_site_experience` · Source pp. 367

<a id="m.three_site_standing"></a>

#### Settle standing according to the number of triggered sites

**When** — During campaign standing settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Count triggered sites. For three sites roll D3 for the attacker. For no sites roll D6 for the defender. For one or two sites roll D3 for the defender.

**Result** — Add the resulting award to its recipient’s standing. Each side that failed side morale loses 1 standing.

| Field | Value |
| --- | --- |
| awards by trigger count | defender_D6, defender_D3, defender_D3, attacker_D3 |
| morale failure | -1 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Resolve the three-site victory condition](06-encounters.md#m.three_site_result) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.three_site_standing` · Source pp. 367

<a id="m.platform_board"></a>

#### Place a central platform and four surrounding objectives

**When** — After assigning roles and before deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose either a walled or an open board. The defender chooses the central tile or a terrain feature roughly 12 inches in diameter.

**Check** — Each objective must be within 12 inches of the platform edge.

**Result** — Put the platform in the board centre. The attacker sets up the surroundings in its chosen configuration, then places four portable objective containers or equivalent markers.

| Field | Value |
| --- | --- |
| approx open platform diameter in | 12 |
| markers per level | 4 |
| marker max distance in | 12 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Walled tile](appendix-a-glossary.md#t.board_tile) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Move with a portable objective](06-encounters.md#m.container_carry) · [Measure a distance](01-battle.md#m.distance)

`m.platform_board` · Source pp. 368

<a id="m.platform_crews"></a>

#### Choose two ten-unit crews and allocate cards

**When** — During pre-battle setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each side selects ten eligible units and their configuration under the ordinary chosen-crew procedure. Each may select two tactical cards.

**Check** — Compare values of the starting crews.

**Result** — The cheaper starting crew may draw one additional random card per full 100 currency difference. Campaign and independent play use the usual selector or roll-off role assignment.

**Exceptions and limits**

- Pages 326 and 368 do not specify how to fill a crew if fewer than ten eligible units are available.

| Field | Value |
| --- | --- |
| crew size | 10 |
| base choices | 2 |
| value step | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Place a central platform and four surrounding objectives](06-encounters.md#m.platform_board) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.platform_crews` · Source pp. 326, 368

<a id="m.platform_deployment"></a>

#### Place the defenders on the platform and attackers at a distance

**When** — During initial deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The attacker may use any position on the board satisfying the initial separation.

**Result** — Deploy all defenders on the platform. Place each attacker at least 16 inches from it.

**Exceptions and limits**

- Later attacker redeployment instead uses a 12-inch maximum.

| Field | Value |
| --- | --- |
| attacker min in | 16 |


**Related rules** — [Place a central platform and four surrounding objectives](06-encounters.md#m.platform_board) · [Replace the surroundings after a platform move](06-encounters.md#m.platform_rebuild) · [Measure a distance](01-battle.md#m.distance) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.platform_deployment` · Source pp. 368

<a id="m.platform_transition"></a>

#### Test whether the platform changes levels

**When** — During each final phase or immediately when a qualifying structural collapse is generated.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — The defender rolls D6 in the final phase. Add one for each preceding turn the platform remained stationary. Move on 6 or more.

**Result** — Reset the stationary count upon movement. A stationary turn adds one to the next check. If the optional environment module is in use, randomly select a fresh environment whenever the platform moves. A structural collapse forces immediate movement. A power-interruption event suppresses the movement test while in play.

**Exceptions and limits**

- The power interruption cancels the test, not the directly triggered collapse transition. A final phase spent stationary with a suppressed test still counts as stationary. The collapse event itself also instructs an environment change; neither text specifies two successive replacements for the same transition.

| Field | Value |
| --- | --- |
| die sides | 6 |
| move threshold | 6 |
| bonus per stationary turn | 1 |


**Related rules** — [Replace the surroundings after a platform move](06-encounters.md#m.platform_rebuild) · [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Disable terrain effects and ordinary door controls](04-moderated-play.md#m.field_event_blackout) · [Resolve a structural collapse](04-moderated-play.md#m.field_event_collapse) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Round](appendix-a-glossary.md#t.round)

`m.platform_transition` · Source pp. 305, 307, 308, 315, 368

<a id="m.platform_rebuild"></a>

#### Replace the surroundings after a platform move

**When** — Immediately whenever the platform moves.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The attacker reconfigures the board around the retained platform and places four fresh objective markers. Deploy eligible attackers within 12 inches of the platform.

**Check** — Measure the new objectives from the platform edges, using the same 12-inch maximum as setup.

**Result** — Remove the old surrounding tiles and terrain. A unit in the surroundings leaves the board and loses all conditions without becoming a casualty. Units on the platform remain there with their state intact. Leave off-platform defenders out of play. Redeploy attackers except those still on the platform or removed as casualties.

**Exceptions and limits**

- An ordinary morale-flight removal precludes further participation by its separate rule. Removing conditions during a transition does not erase injuries, casualties or other state outside the condition list.
- Four new objectives are added after each transition. Preserve objectives aboard the retained platform. The paragraph gives no separate disposition for an old marker outside the platform.
- The text directs the attacker to deploy any of their eligible units without clarifying whether a subset may intentionally be left out. A partial set of placements is reported for adjudication.

| Field | Value |
| --- | --- |
| reentry max in | 12 |
| new markers | 4 |
| stationary aboard units | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Test whether the platform changes levels](06-encounters.md#m.platform_transition) · [Place a central platform and four surrounding objectives](06-encounters.md#m.platform_board) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Condition](appendix-a-glossary.md#t.condition) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Measure a distance](01-battle.md#m.distance)

`m.platform_rebuild` · Source pp. 20, 368

<a id="m.platform_referee"></a>

#### Choose referee control of attackers or successive environments

**When** — When setting up a refereed game or preparing its stages.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Choice** — The referee may create and control the attacking side. Alternatively it can oversee two player-controlled sides. In either arrangement it may design the successive boards and environments in advance.

**Result** — Use the referee-selected attacking composition or stage sequence when chosen. The referee may use existing environment profiles or design its own.

**Exceptions and limits**

- The optional examples supply no fixed additional profiles, encounter-size adjustments or victory changes.

| Field | Value |
| --- | --- |
| optional attacker control | Yes |
| optional prepared stages | Yes |
| custom environment allowed | Yes |


**Related rules** — [Place a central platform and four surrounding objectives](06-encounters.md#m.platform_board) · [Choose two ten-unit crews and allocate cards](06-encounters.md#m.platform_crews) · [Test whether the platform changes levels](06-encounters.md#m.platform_transition) · [Battlefield environment](appendix-a-glossary.md#t.environment_mode) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.platform_referee` · Source pp. 368

<a id="m.platform_end"></a>

#### End on defender absence or the ninth completed round

**When** — When the defending side has no units on the board, or when round nine finishes.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Result** — End immediately when there is no defender on the board, including after off-platform removal. Also end after nine full rounds. The attacker wins for absence of defenders at a round end. The defender wins for completing all nine rounds.

**Exceptions and limits**

- At the ninth round end with no defenders, both victory clauses apply and no precedence is given. An immediate finish for an empty defending side before round end has no explicit victory award at that instant.

| Field | Value |
| --- | --- |
| last completed round | 9 |
| defender presence threshold | 0 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Replace the surroundings after a platform move](06-encounters.md#m.platform_rebuild) · [Battle](appendix-a-glossary.md#t.battle) · [Round](appendix-a-glossary.md#t.round) · [Side](appendix-a-glossary.md#t.side)

`m.platform_end` · Source pp. 368

<a id="m.platform_income"></a>

#### Pay the winning defender for objectives aboard

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The defender won.

**Check** — Roll one D6 for each objective container or marker on the platform at battle end.

**Result** — Add ten times the sum to the defender’s currency. This entry gives no currency to an attacking winner or to a losing defender.

| Field | Value |
| --- | --- |
| die sides | 6 |
| currency per pip | 10 |


**Related rules** — [End on defender absence or the ninth completed round](06-encounters.md#m.platform_end) · [Replace the surroundings after a platform move](06-encounters.md#m.platform_rebuild) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Currency](appendix-a-glossary.md#t.currency)

`m.platform_income` · Source pp. 368

<a id="m.platform_experience"></a>

#### Award platform experience by role and timing

**When** — When the platform moves and at campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Give each participant one experience. Give an attacker one additional experience for each move on which it is aboard the platform. Give a defender one additional experience if it is on the platform at battle end.

**Exceptions and limits**

- A displaced attacker redeployed after the move misses the award for that move. The defender’s end-position award has no win requirement.

| Field | Value |
| --- | --- |
| participation | 1 |
| attacker per aboard move | 1 |
| defender end aboard | 1 |


**Related rules** — [Test whether the platform changes levels](06-encounters.md#m.platform_transition) · [Replace the surroundings after a platform move](06-encounters.md#m.platform_rebuild) · [End on defender absence or the ninth completed round](06-encounters.md#m.platform_end) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.platform_experience` · Source pp. 368

<a id="m.platform_standing"></a>

#### Award standing according to the ending round

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D3 for the side meeting the time requirement.

**Result** — If the battle ended before round nine, give the attacker D3 standing. If all nine rounds were completed, give the defender D3 standing.

**Exceptions and limits**

- A finish during round nine before its completion satisfies neither stated timing condition.

| Field | Value |
| --- | --- |
| award die sides | 3 |
| defender completed rounds | 9 |


**Related rules** — [End on defender absence or the ninth completed round](06-encounters.md#m.platform_end) · [Round](appendix-a-glossary.md#t.round) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.platform_standing` · Source pp. 368

<a id="m.spreading_area_setup"></a>

#### Prepare the spreading-area encounter and starting crews

**When** — Before play.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use either a tiled board or an open terrain board, with ordinary deployment.

**Choice** — Each side chooses ten eligible members.

**Check** — Compare the values of the two starting crews.

**Result** — Each participant may take two random cards, plus one optional random card for each complete 100 by which the other starting crew exceeds theirs. At the beginning of play add a marker at the board centre, using the most central tile for tiled play.

**Exceptions and limits**

- No initial tile count or method of breaking a tie between central tiles is specified. The opening hand is described as random even though taking it is elective.

| Field | Value |
| --- | --- |
| chosen crew | 10 |
| opening random | 2 |
| extra random interval | 100 |
| initial markers | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Build the tactical deck](06-encounters.md#m.card_deck)

`m.spreading_area_setup` · Source pp. 325, 326, 327, 369

<a id="m.spreading_area_coverage"></a>

#### Identify the area affected by a marker

**When** — When determining whether a unit or location is in the spreading area.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Applies when** — At least one marker affects a portion of the board.

**Check** — On a tile board check whether the location occupies a marked tile. On the open board measure to existing markers.

**Result** — Each marked tile is affected in full. On the open board a location within twelve inches of any marker is affected.

**Exceptions and limits**

- A location covered by more than one marker is still inside the affected area. The count used for spread and termination is the number of markers on the board.

| Field | Value |
| --- | --- |
| open radius inches | 12 |


**Related rules** — [Area marker](appendix-a-glossary.md#t.area_marker) · [Prepare the spreading-area encounter and starting crews](06-encounters.md#m.spreading_area_setup) · [Test the persistent condition at activation boundaries](06-encounters.md#m.spreading_area_exposure) · [Roll once for each existing area marker](06-encounters.md#m.spreading_area_spread)

`m.spreading_area_coverage` · Source pp. 369

<a id="m.spreading_area_exposure"></a>

#### Test the persistent condition at activation boundaries

**When** — At the start or the end of an activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is in an affected location at that boundary and remains on the board.

**Check** — Treat the event as an already resolved hit with the condition-applying property: on a D6 result of four or higher apply the persistent burning condition.

**Result** — Use the ordinary condition activation and clearing rules once the marker is present.

**Exceptions and limits**

- Crossing the area only in the middle of an activation does not qualify. A protective breathing item lifts the movement cap but gives no exception to this application test. Severe injury inside the area has its own removal rule.

| Field | Value |
| --- | --- |
| test die sides | 6 |
| target | 4 |


**Related rules** — [Identify the area affected by a marker](06-encounters.md#m.spreading_area_coverage) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Resolve compulsory movement while burning](01-battle.md#m.burn_condition_activation) · [Test to clear the burning marker](01-battle.md#m.burn_condition_clear) · [Limit Move actions and remove severely incapacitated units](06-encounters.md#m.spreading_area_restriction)

`m.spreading_area_exposure` · Source pp. 16, 85, 369

<a id="m.spreading_area_sight"></a>

#### Limit sight through the affected area

**When** — When tracing a sight line through affected terrain.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Normal visibility requirements also apply.

**Check** — Apply a six-inch visibility limit through the area.

**Result** — Lines wholly inside the affected area cannot extend beyond six inches. Lines that do not traverse it have no additional limit here.

**Exceptions and limits**

- For mixed lines, the text does not establish whether the limit measures the whole line or its length through affected terrain. Both readings block a line with over six affected inches and allow one of at most six inches in total, subject to ordinary sight.

| Field | Value |
| --- | --- |
| maximum inches | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Determine visibility](01-battle.md#m.shot_sight) · [Trace sight on flat tiles](01-battle.md#m.shot_sight_tile) · [Identify the area affected by a marker](06-encounters.md#m.spreading_area_coverage)

`m.spreading_area_sight` · Source pp. 369

<a id="m.spreading_area_restriction"></a>

#### Limit Move actions and remove severely incapacitated units

**When** — While the unit is inside an affected area.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Evaluate its current equipment, action count and injury state.

**Check** — Check for a protective breathing item and count Move actions taken in this activation.

**Result** — Allow at most one Move action in the activation while inside unless equipped with the breathing item. A severely incapacitated unit in the area is removed as a casualty.

**Exceptions and limits**

- The item relieves the Move-action limit only. The clause names the Move action without adding a general limit on all changes of position. Removal does not require another activation or a failed recovery test.

| Field | Value |
| --- | --- |
| max move actions without item | 1 |


**Related rules** — [Action](appendix-a-glossary.md#t.action) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Identify the area affected by a marker](06-encounters.md#m.spreading_area_coverage) · [Resolve each injury face](01-battle.md#m.injury_outcome)

`m.spreading_area_restriction` · Source pp. 369

<a id="m.spreading_area_spread"></a>

#### Roll once for each existing area marker

**When** — During each final phase after its start-of-phase end condition.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The battle is ongoing. Use the marker set as it exists when testing for spread.

**Check** — The priority holder rolls a D6 for each existing marker. A four or higher requires one directional die for that marker.

**Result** — Place one additional marker along each successful direction. New markers from this set of rolls do not generate additional rolls within the same set.

**Exceptions and limits**

- When nine or more markers already exist at final-phase start, the scenario ends before spread. Reaching nine during spread is not the same timing window.

| Field | Value |
| --- | --- |
| die sides | 6 |
| target | 4 |
| rolls per existing marker | 1 |


**Related rules** — [Resolve two timing windows and compare remaining sides](06-encounters.md#m.spreading_area_result) · [Place a new marker in the indicated direction](06-encounters.md#m.spreading_area_placement) · [Area marker](appendix-a-glossary.md#t.area_marker)

`m.spreading_area_spread` · Source pp. 369

<a id="m.spreading_area_placement"></a>

#### Place a new marker in the indicated direction

**When** — For each successful spread roll.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the direction on the scatter die from the source marker.

**Check** — For tiles, find the closest other tile in the indicated direction. On the open board measure twelve inches along that direction.

**Result** — Place a new marker on the selected tile or at the measured open-board position. If the intended position would leave the board, place the marker touching the edge.

**Exceptions and limits**

- There is no instruction to redirect a result just because its area overlaps an earlier one. The text supplies no tile tie-breaker or tile assignment for a direction that leaves the tiled board without another tile.

| Field | Value |
| --- | --- |
| open separation inches | 12 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Roll once for each existing area marker](06-encounters.md#m.spreading_area_spread) · [Identify the area affected by a marker](06-encounters.md#m.spreading_area_coverage) · [Area marker](appendix-a-glossary.md#t.area_marker)

`m.spreading_area_placement` · Source pp. 10, 369

<a id="m.spreading_area_moderator"></a>

#### Replace area markers with destructible hazard terrain

**When** — During preparation and whenever a new site is placed in the moderated variant.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator controls the spreading area against one or more participants.

**Choice** — Use hazard terrain pieces as the centres, retaining the normal spread tests. Participants try to contain them by destroying them. Optionally add hostile independent units when placing each new piece.

**Check** — For the optional units, roll D6 for each new piece and deploy that many within six inches of it.

**Result** — The terrain uses its selected p38–39 hazard profile and can be removed with the p39 destruction procedure. The added units use the p356 unarmed profile and attack the participants’ units.

**Exceptions and limits**

- Use the p369 placement count and radius instead of the p356 starting population and setup exclusions. The encounter does not supply a separate quantitative containment victory or campaign payout against the moderator.

| Field | Value |
| --- | --- |
| optional units per site die sides | 6 |
| optional unit radius inches | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Roll once for each existing area marker](06-encounters.md#m.spreading_area_spread) · [Place a new marker in the indicated direction](06-encounters.md#m.spreading_area_placement) · [Optionally remove a damaged grove](01-battle.md#m.terrain_grove_clearance) · [Resolve a movement-triggered snaring hit](01-battle.md#m.terrain_snare_contact) · [Resolve a stationary grove’s end-phase volley](01-battle.md#m.terrain_grove_ranged_burst) · [Use the standard independent unit profile](06-encounters.md#m.injured_search_profile)

`m.spreading_area_moderator` · Source pp. 38, 39, 356, 369

<a id="m.spreading_area_result"></a>

#### Resolve two timing windows and compare remaining sides

**When** — At final-phase start and at each round end.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Applies when** — Ordinary two-side encounter.

**Check** — At final-phase start count all area markers. At round end check whether either side has no units on the board.

**Result** — End play on nine or more markers at the first window, or an empty side at the second. If exactly one side still has units there, that side wins. If both or neither do, draw.

**Exceptions and limits**

- Check marker count again at the next specified phase start if it rose to nine during spread. An empty side at another time does not by itself invoke the round-end rule.

| Field | Value |
| --- | --- |
| marker limit | 9 |


**Related rules** — [Roll once for each existing area marker](06-encounters.md#m.spreading_area_spread) · [Side](appendix-a-glossary.md#t.side) · [Round](appendix-a-glossary.md#t.round)

`m.spreading_area_result` · Source pp. 369

<a id="m.spreading_area_experience"></a>

#### Award participation experience

**When** — After the encounter in a campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The encounter grants one experience for participation.

**Result** — Give one experience to a unit that took part.

**Exceptions and limits**

- No extra award for site destruction or surviving is listed.

| Field | Value |
| --- | --- |
| participation | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Resolve two timing windows and compare remaining sides](06-encounters.md#m.spreading_area_result)

`m.spreading_area_experience` · Source pp. 369, 382, 401

<a id="m.spreading_area_standing"></a>

#### Apply sole-side standing and morale adjustments

**When** — After the encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use final board presence and each side’s failed-morale history.

**Check** — If only one side has any units on the board, roll D3 for it.

**Result** — Award that side the rolled standing. Deduct one from each side that failed its side morale.

**Exceptions and limits**

- The deduction can apply to the sole remaining side. If both or neither side has units, no D3 is awarded.

| Field | Value |
| --- | --- |
| sole side die sides | 3 |
| failed morale penalty | 1 |


**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Resolve two timing windows and compare remaining sides](06-encounters.md#m.spreading_area_result) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change)

`m.spreading_area_standing` · Source pp. 369

<a id="m.bridge_setup"></a>

#### Set the crews on opposite banks

**When** — During board and crew setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The rotating-bridge encounter is in use.

**Choice** — Use either board format. If both participants agree, add floating debris in groups along the banks or spaced across the river.

**Result** — Leave an otherwise empty twelve-inch-wide corridor down the middle, crossed by one narrow bridge. Begin with the ends connected to shore. Each side chooses ten crew members, deploys on its own bank and uses the symmetric starting-crew-value card allocation.

**Related rules** — [Adapt the board to an optional environment](06-encounters.md#m.hostile_layout_option) · [Choose a crew](06-encounters.md#m.crew_choose) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Cross the scenario river on floating terrain](06-encounters.md#m.scenario_debris_crossing) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves)

`m.bridge_setup` · Source pp. 370

<a id="m.scenario_debris_crossing"></a>

#### Cross the scenario river on floating terrain

**When** — During activation in the bridge encounter. Test balance at its end and on a prone-status change.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Both participants have agreed to add floating debris. Units cannot enter the river voluntarily.

**Choice** — Leap between pieces of debris, or, while standing on a piece, spend both action slots to move it up to the actor’s strength in inches.

**Result** — A unit using either method tests reflex at activation end while on debris. A unit that becomes suppressed or prone on a piece also tests reflex. Failure drops it into the river. Immediately remove any unit that falls into this river as a casualty.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Double action](appendix-a-glossary.md#t.double_action) · [Strength](appendix-a-glossary.md#t.strength) · [Reflex](appendix-a-glossary.md#t.reflex) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.scenario_debris_crossing` · Source pp. 26, 370

<a id="m.bridge_moderated"></a>

#### Enable a defended crossing and pay for exits

**When** — When arranging a moderated crossing against one or more players.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The rotating-bridge encounter is in use.

**Choice** — The moderator may defend the bridge, add barricades or a guardian, or field an extra force on the far bank.

**Check** — Roll D6 per unit that crosses and exits.

**Result** — A player unit that reaches the far side can escape through the enemy edge. For each such exit pay its side ten times the die in currency. Crossing the river alone qualifies for the separate experience award.

**Related rules** — [Set the crews on opposite banks](06-encounters.md#m.bridge_setup) · [Award experience for crossing the river](06-encounters.md#m.bridge_experience) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Currency](appendix-a-glossary.md#t.currency)

`m.bridge_moderated` · Source pp. 370

<a id="m.bridge_pivot"></a>

#### Rotate the bridge in the final phase

**When** — Once in the final phase of round three and each subsequent round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The rotating-bridge encounter is in use.

**Check** — Roll D6.

**Result** — On five rotate a quarter turn to the right. On six rotate a quarter turn to the left. Lower results leave the bridge still. A quarter turn alternates between touching the banks and lying parallel to them.

**Related rules** — [Set the crews on opposite banks](06-encounters.md#m.bridge_setup) · [Test units near an end of the rotating bridge](06-encounters.md#m.bridge_end_fall) · [Suspend ordinary flight checks on a disconnected bridge](06-encounters.md#m.bridge_flight)

`m.bridge_pivot` · Source pp. 370

<a id="m.bridge_end_fall"></a>

#### Test units near an end of the rotating bridge

**When** — Immediately when the bridge pivots.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The rotating-bridge encounter is in use.

**Choice** — Measure the unit’s distance to the nearest bridge end.

**Check** — Test reflex for each unit within one inch.

**Result** — A pass prevents the fall. On failure use the position before the pivot. If the bridge was connected, place the unit prone on the bank. Otherwise it falls into the water and is removed as a casualty.

**Related rules** — [Rotate the bridge in the final phase](06-encounters.md#m.bridge_pivot) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Reflex](appendix-a-glossary.md#t.reflex) · [Prone](appendix-a-glossary.md#t.prone) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.bridge_end_fall` · Source pp. 370

<a id="m.bridge_flight"></a>

#### Suspend ordinary flight checks on a disconnected bridge

**When** — When collective morale has failed and individual flight checks apply.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The rotating-bridge encounter is in use.

**Result** — A unit on the disconnected bridge skips the normal composure check for flight. As soon as the bridge reconnects the normal tests apply again. Units elsewhere use their ordinary flight rules.

**Related rules** — [Rotate the bridge in the final phase](06-encounters.md#m.bridge_pivot) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Side morale failure](appendix-a-glossary.md#t.side_morale)

`m.bridge_flight` · Source pp. 370

<a id="m.bridge_result"></a>

#### Resolve bridge control or loss of board presence

**When** — At round end for absence and after the third round is complete for bridge control.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The rotating-bridge encounter is in use.

**Result** — If either side is empty at round end, finish the encounter. After the third round, exclusive presence within twelve inches of bridge centre also ends it. A side wins for sole board presence or sole presence in the centre radius. If neither test gives a winner, record a draw.

**Related rules** — [Set the crews on opposite banks](06-encounters.md#m.bridge_setup) · [Round](appendix-a-glossary.md#t.round) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Measure a distance](01-battle.md#m.distance)

`m.bridge_result` · Source pp. 370, 371

<a id="m.bridge_income"></a>

#### Pay the side controlling the bridge

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The rotating-bridge encounter is in use.

**Check** — Only the winning side rolls three D6.

**Result** — Add ten times the sum to the winner’s reserve currency. Neither side earns this payment on a draw.

**Related rules** — [Resolve bridge control or loss of board presence](06-encounters.md#m.bridge_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Currency](appendix-a-glossary.md#t.currency)

`m.bridge_income` · Source pp. 371

<a id="m.bridge_experience"></a>

#### Award experience for crossing the river

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The rotating-bridge encounter is in use.

**Check** — Roll D3 for a unit that crossed.

**Result** — Award one experience for participation and D3 more to each unit that crossed the river. This is independent of victory or use of the moderator’s board-edge exit.

**Related rules** — [Resolve bridge control or loss of board presence](06-encounters.md#m.bridge_result) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.bridge_experience` · Source pp. 371

<a id="m.bridge_standing"></a>

#### Award standing for participation and bridge victory

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The rotating-bridge encounter is in use.

**Check** — Roll D3 for the winner.

**Result** — Give each participating side one standing and add the die for the winning side. A draw preserves the participation gain.

**Related rules** — [Resolve bridge control or loss of board presence](06-encounters.md#m.bridge_result) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.bridge_standing` · Source pp. 371

**Procedures specified elsewhere**

[Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles)

<a id="topic-372"></a>

## Twelve campaign-linked encounters

A campaign encounter can change custody, holdings or roster resources. Record which side controls the objective, which members leave the board and which campaign records the outcome affects.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Witnessed removal](appendix-c-encounters.md#witnessed-removal) | 372–373 | The sides score different acts. Attackers benefit from witnessed removals. Defenders can score casualties or move qualifying units off the opposing edge. Compare points once only one side remains. |
| [Quick raid](appendix-c-encounters.md#quick-raid) | 374–375 | An opening raid gives eligible defenders a chance to react. Either side scores for enemy casualties. Attackers can slip away unseen without giving the defender a casualty point. Compare points once only one side remains. |
| [Area clearance](appendix-c-encounters.md#area-clearance) | 376–377 | Assign crew members to search defined areas. Defenders can recover the objectives, while attackers can destroy them. Compare points when the objectives are exhausted or one side remains. |
| [Bystander collection](appendix-c-encounters.md#bystander-collection) | 378–379 | Defenders draw bystanders toward them and guide them off the board. Attackers score by removing bystanders. Track those two outcomes separately for points and campaign payment. |
| [Recruitment contest](appendix-c-encounters.md#recruitment-contest) | 380–381 | Recruit independent units or turn an opponent’s recruit. The ordinary victory check measures each crew’s remaining presence. |
| [Supply search](appendix-c-encounters.md#supply-search) | 382 | Search each marked site once and remove it. Its result contributes to the searching side’s total. Compare points when the sites run out or only one side remains. |
| [Timed release](appendix-c-encounters.md#timed-release) | 383–384 | A detainee faces a countdown. Attackers can interrupt it and release the detainee. Escape and execution give opposite verdicts. A detainee still present uses the encounter’s fallback. |
| [Landmark control](appendix-c-encounters.md#landmark-control) | 385 | The attacker captures each of three sites by local numerical superiority. Capture persists after the units move away. All three sites or sole attacking presence can win. |
| [Corridor pursuit](appendix-c-encounters.md#corridor-pursuit) | 386–387 | Defenders move along a corridor assembled from tile rows as they advance. Attackers arrive in waves. The defender can win by surviving the nine-round pursuit. |
| [Breach creation](appendix-c-encounters.md#breach-creation) | 388–389 | A designated defender advances a counter through a cumulative event table. Its terminal result wins for the defender. Sole presence can decide the outcome earlier at round start. |
| [Offering contest](appendix-c-encounters.md#offering-contest) | 390 | Casualties can remain as objectives. Attackers move them and score by contact. Five tokens suffice at battle end, and sole attacking presence at round end also gives victory. |
| [Close engagement](appendix-c-encounters.md#close-engagement) | 391 | Compulsory movement and checks on ranged actions push crews into contact. Check which side alone has units present at the start of a round. |

### Specification

<a id="m.campaign_encounter_select"></a>

#### Choose or roll a campaign-series encounter

**When** — When determining the encounter, after establishing the applicable selection permissions.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Play uses this campaign-series selection table.

**Choice** — Include these encounters when either participant has an unrestricted choice. The table may also be used for random selection or in standalone play.

**Check** — For random selection roll a D3 for the tens digit and a D6 for the units digit.

**Result** — Read the ordered pair against the eighteen entries. The final six codes point to multiplayer encounters. These encounters can be used in the associated campaign, other campaigns or standalone battles.

**rows**

| Entry | Code | Encounter | First page | Multiplayer |
| --- | --- | --- | --- | --- |
| 1 | 11 | witnessed removal | 373 | No |
| 2 | 12 | quick raid | 374 | No |
| 3 | 13 | area clearance | 376 | No |
| 4 | 14 | bystander collection | 378 | No |
| 5 | 15 | recruitment contest | 380 | No |
| 6 | 16 | supply search | 382 | No |
| 7 | 21 | timed release | 383 | No |
| 8 | 22 | landmark control | 385 | No |
| 9 | 23 | corridor pursuit | 386 | No |
| 10 | 24 | breach creation | 388 | No |
| 11 | 25 | offering contest | 390 | No |
| 12 | 26 | close engagement | 391 | No |
| 13 | 31 | surrounded groups | 395 | Yes |
| 14 | 32 | transferred host | 396 | Yes |
| 15 | 33 | lowest cost crew | 398 | Yes |
| 16 | 34 | structure collapse | 400 | Yes |
| 17 | 35 | advance units | 401 | Yes |
| 18 | 36 | terminal evacuation | 402 | Yes |


**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Campaign](appendix-a-glossary.md#t.campaign) · [Participant](appendix-a-glossary.md#t.participant)

`m.campaign_encounter_select` · Source pp. 372

<a id="m.witness_result"></a>

#### Compare points after board presence drops to one side

**When** — When only one side has any units on the battlefield.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The selected encounter specifies this settlement procedure.

**Result** — Higher objective score wins, even if the scoring side has no units left. For a tie in the associated campaign the side whose affiliation has the current advantage wins. Otherwise record a draw. Both sides disappearing together would leave no sole side to trigger the stated ending.

**Exceptions and limits**

- When both tied sides qualify through the same advantaged affiliation, the text gives no unique winner.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Score a witnessed opposing removal](06-encounters.md#m.witness_score) · [Score casualty removals for the defender](06-encounters.md#m.witness_defender_score) · [Credit an eligible defender leaving at the opposing edge](06-encounters.md#m.witness_escape) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.witness_result` · Source pp. 373, 374

<a id="m.witness_deploy"></a>

#### Place commanders before the remainder of both crews

**When** — During ordinary board setup and deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The witnessed-removal encounter applies.

**Choice** — Determine roles by the usual campaign or independent-play procedure. Use priority to order commander placement, then alternate the remaining units.

**Result** — Place both commanders within six inches of the centre. Each other unit must be at least twelve inches from the nearest commander and at least six inches from every previously placed unit. Both sides receive the symmetric crew-value card allowance. The special deployment does not designate a defender zone even though escape refers to an edge opposite it.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Schedule recurring attacking reserves](06-encounters.md#m.asymmetric_reserve) · [Credit an eligible defender leaving at the opposing edge](06-encounters.md#m.witness_escape)

`m.witness_deploy` · Source pp. 373

<a id="m.asymmetric_reserve"></a>

#### Schedule recurring attacking reserves

**When** — During setup and at round end in the witnessed-removal scenario.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side is the attacker.

**Check** — Use D3+7 chosen attackers and D3+5 randomly selected defenders.

**Result** — Set aside remaining attacking roster members. From round 2 onward use the reserve procedure to bring in one random unit in each final phase while reserves last.

**Related rules** — [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample)

`m.asymmetric_reserve` · Source pp. 373

<a id="m.witness_score"></a>

#### Score a witnessed opposing removal

**When** — When a defending unit is removed as a casualty in the witnessed-removal scenario.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side is the attacker.

**Check** — Measure from the departing defender to the closest other defending crew member.

**Result** — Add two points if another defending crew member is within 6 inches. Otherwise add one point.

**Related rules** — [Objective points](appendix-a-glossary.md#t.mission_score) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.witness_score` · Source pp. 373

<a id="m.witness_escape"></a>

#### Credit an eligible defender leaving at the opposing edge

**When** — During the final phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The witnessed-removal encounter applies.

**Choice** — A defender may leave if unengaged and within two inches of the escape edge opposite its deployment zone.

**Result** — Remove the unit as an escape. Add one defender objective point. Exclude it from starting crew size for subsequent morale checks and do not add a casualty.

**Related rules** — [Place commanders before the remainder of both crews](06-encounters.md#m.witness_deploy) · [Test collective morale](01-battle.md#m.side_morale_test) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.witness_escape` · Source pp. 373

<a id="m.witness_defender_score"></a>

#### Score casualty removals for the defender

**When** — When a unit becomes a casualty in the witnessed-removal encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The witnessed-removal encounter applies.

**Result** — Alongside its escape points the defender scores one per casualty. The text gives no side restriction. An attacking casualty qualifies under either reading. For a defending casualty the opposing-side reading gives no point and the literal unrestricted reading gives one.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Score a witnessed opposing removal](06-encounters.md#m.witness_score) · [Credit an eligible defender leaving at the opposing edge](06-encounters.md#m.witness_escape) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.witness_defender_score` · Source pp. 373

<a id="m.witness_resources"></a>

#### Pay resources for casualties according to the campaign phase

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The selected encounter specifies this settlement procedure.

**Check** — For ordinary campaigns and the early phase roll one D6 per defending casualty for the attacker.

**Result** — The attacker receives ten times that sum. In the late phase each side instead gains one ration per enemy casualty it caused, and the victor may add one salvage roll.

**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override)

`m.witness_resources` · Source pp. 373, 375

<a id="m.witness_experience"></a>

#### Award participant and defender-escape experience

**When** — At campaign settlement in any applicable phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The witnessed-removal encounter applies.

**Result** — Each participant gains one experience. Escaping defenders gain one additional experience.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Credit an eligible defender leaving at the opposing edge](06-encounters.md#m.witness_escape)

`m.witness_experience` · Source pp. 373

<a id="m.witness_standing"></a>

#### Award victory standing and apply the morale penalty

**When** — At campaign settlement in any applicable phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The selected encounter specifies this settlement procedure.

**Check** — Roll D3 for the winning side.

**Result** — Add D3 to the victor’s standing. Independently deduct one for each side that failed collective morale.

**Related rules** — [Compare points after board presence drops to one side](06-encounters.md#m.witness_result) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.witness_standing` · Source pp. 373, 375, 377, 379, 381, 382, 384, 385, 389, 390, 391, 397, 399, 401

<a id="m.centre_spot_setup"></a>

#### Assign roles, select the board and allocate tactical cards

**When** — Before the centre-spotting encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use ordinary board setup. The encounter chooser attacks in a campaign. In independent play the roll-off winner chooses a role. Each participant may choose two tactical cards.

**Check** — Compare the two starting crews’ total values.

**Result** — Give the cheaper starting crew one additional optional random draw per complete difference of 100 currency. Use the encounter’s own deployment, scoring and exit procedures. Resolve the sole-side ending, score comparison and affiliation tie-break under the linked result rule.

| Field | Value |
| --- | --- |
| chosen tactical cards per side | 2 |
| crew value interval | 100 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Deploy defenders centrally and attackers outside their exclusion distance](06-encounters.md#m.centre_spot_deploy) · [Award objective points for an opposing casualty](06-encounters.md#m.centre_spot_points) · [Compare points after board presence drops to one side](06-encounters.md#m.witness_result)

`m.centre_spot_setup` · Source pp. 10, 325, 374

<a id="m.centre_spot_crews"></a>

#### Choose attackers and draw defenders for the centre-spotting encounter

**When** — During starting crew selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The attacker chooses the required number of eligible units under the ordinary chosen-crew procedure.

**Check** — Roll D3+7 for the attacking crew size and D6+7 for the defending crew size.

**Result** — Select the required number of attackers and deal the required number of defenders from their shuffled eligible deck.

**Exceptions and limits**

- The repeated attacking selection sentence describes the same crew. It supplies neither a second draw nor a reserve pool.

| Field | Value |
| --- | --- |
| attacker chosen | D3+7 |
| defender sampled | D6+7 |


**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample)

`m.centre_spot_crews` · Source pp. 326, 374

<a id="m.centre_spot_deploy"></a>

#### Deploy defenders centrally and attackers outside their exclusion distance

**When** — During setup, before opening sight checks.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The defender places the entire defending crew first. The attacker then places the attacking crew.

**Result** — Require each defender to be within 6 inches of the board centre. Allow each attacker anywhere on the board at least 8 inches from every enemy.

| Field | Value |
| --- | --- |
| defender centre radius in | 6 |
| minimum attacker to enemy in | 8 |


**Related rules** — [Position](appendix-a-glossary.md#t.position) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Test each eligible defender for one opening action](06-encounters.md#m.centre_spot_check)

`m.centre_spot_deploy` · Source pp. 374

<a id="m.centre_spot_points"></a>

#### Award objective points for an opposing casualty

**When** — When the opposing side suffers a casualty removal in the centre-spotting encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Check whether the casualty is the opposing commander.

**Result** — Add one objective point for each opposing casualty. Add two further points when that casualty is the opposing commander, for a total of three. Apply symmetrically.

**Exceptions and limits**

- An attacker leaving under the encounter’s special exit is not a casualty.

| Field | Value |
| --- | --- |
| enemy casualty | 1 |
| additional enemy commander bonus | 2 |


**Related rules** — [Objective points](appendix-a-glossary.md#t.mission_score) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Commander](appendix-a-glossary.md#t.commander) · [Attempt an unseen attacking-unit exit](06-encounters.md#m.centre_spot_exit) · [Compare points after board presence drops to one side](06-encounters.md#m.witness_result)

`m.centre_spot_points` · Source pp. 374

<a id="m.centre_spot_check"></a>

#### Test each eligible defender for one opening action

**When** — After both crews have been deployed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A defending unit has line of sight to at least one attacker and has not made its opening sight check.

**Choice** — The defender chooses the order of eligible observers. On success its unit may make one shooting action or one movement action.

**Check** — Test the observer’s reasoning using 2D6. Apply −1 for a target in partial cover or −2 for full cover. Apply a further −2 if the distance is greater than 12 inches.

**Result** — On reaching the reasoning threshold, allow the optional action. A failed check gives no action. Mark the observer tested regardless of result.

**Exceptions and limits**

- Multiple visible attackers still give only one check for this defender. When several are visible the page does not specify which supplies distance and cover. A participant-supplied observed target establishes the modifiers.

| Field | Value |
| --- | --- |
| observer check limit | 1 |
| cover roll modifiers | open = 0 · partial = -1 · full = -2 |
| long distance above in | 12 |
| long distance modifier | -2 |
| maximum bonus actions | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Reasoning](appendix-a-glossary.md#t.reasoning) · [Cover grade](appendix-a-glossary.md#t.cover_grade) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Determine visibility](01-battle.md#m.shot_sight) · [Trace sight on flat tiles](01-battle.md#m.shot_sight_tile) · [Move along a path](01-battle.md#m.ordinary_move) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare)

`m.centre_spot_check` · Source pp. 7, 374

<a id="m.centre_spot_exit"></a>

#### Attempt an unseen attacking-unit exit

**When** — During an attacking unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — No enemy unit has line of sight to the acting unit. Every upright, unengaged enemy is at least 6 inches away.

**Choice** — Spend two action slots to attempt the exit.

**Check** — Make a reasoning check.

**Result** — On success remove the unit from the board as an escape. Exclude it from collective morale calculations and record no casualty. Failure spends the action and leaves the unit in play.

**Exceptions and limits**

- All enemy postures matter for visibility. Only the upright, unengaged status contributes to the six-inch exclusion. No board-edge condition is given.

| Field | Value |
| --- | --- |
| slots | 2 |
| minimum upright free enemy distance in | 6 |
| successful exit morale crew delta | -1 |


**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Test collective morale](01-battle.md#m.side_morale_test) · [Determine visibility](01-battle.md#m.shot_sight)

`m.centre_spot_exit` · Source pp. 7, 15, 16, 374

<a id="m.centre_spot_experience"></a>

#### Award participation and the defending unit’s commander-removal bonus

**When** — At campaign settlement after the centre-spotting encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Check whether this unit took part and whether a defending unit personally removed an opposing commander.

**Result** — Award one experience for participation and one extra to a defender credited with removing the opposing commander. Apply the same awards in both early and late changing-resource phases and in other campaigns.

**Exceptions and limits**

- For currency, rations and salvage, use the phase-specific resource rule. For victory standing and morale, use the shared standing rule. Neither the damage total nor an attacking unit’s own commander removal adds this defending bonus.

| Field | Value |
| --- | --- |
| participation | 1 |
| defending unit removes enemy commander | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander) · [Award objective points for an opposing casualty](06-encounters.md#m.centre_spot_points) · [Pay resources for casualties according to the campaign phase](06-encounters.md#m.witness_resources) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing)

`m.centre_spot_experience` · Source pp. 375

<a id="m.quarter_search_result"></a>

#### Compare objective points when the search encounter ends

**When** — As soon as all four objectives have been destroyed or recovered, or exactly one side has any units on the board.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Use the four original objectives and their resolved final states.

**Check** — Compare one point per destruction for the attacker with two points per recovery for the defender.

**Result** — Higher points win independently of board presence. In a tied game of the changing-resource campaign, a side wins if its affiliation uniquely has the current advantage. Otherwise draw.

**Exceptions and limits**

- A hidden or merely revealed objective is still unresolved. A simultaneous loss of both crews with objectives outstanding does not satisfy the sole-side clause. Conversion by ordinary opening has no printed mission resolution.

| Field | Value |
| --- | --- |
| original objectives | 4 |
| attacker per destroyed | 1 |
| defender per recovered | 2 |


**Related rules** — [Recover a searched objective in the defending zone](06-encounters.md#m.quarter_search_recover) · [Destroy a contacted objective with assistance](06-encounters.md#m.quarter_search_destroy) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.quarter_search_result` · Source pp. 376

<a id="m.quarter_search_setup"></a>

#### Prepare four hidden objectives and unequal crews

**When** — During setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the ordinary board and deployment for the chosen format.

**Choice** — Divide the board into four equal areas and conceal one objective per area. In a campaign the chooser attacks. In independent play the roll-off winner chooses a role. The attacker chooses ten eligible units.

**Check** — The defender deals D3+3 eligible units at random and keeps the remainder of the deck for reserve arrivals. Compare starting crew values.

**Result** — Each side may select two cards and the lower-value crew may draw one extra at random per complete 100 of value difference.

**Exceptions and limits**

- The encounter supplies no required total tile count or procedure for a roster too small to meet the stated crew draw.

| Field | Value |
| --- | --- |
| equal areas | 4 |
| per area | 1 |
| chosen attackers | 10 |
| defender size die | 3 |
| defender size add | 3 |
| base chosen | 2 |
| value gap | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Objective container](appendix-a-glossary.md#t.objective_container)

`m.quarter_search_setup` · Source pp. 325, 326, 327, 376

<a id="m.quarter_search_declare"></a>

#### Commit units to area searches in place of activation

**When** — At round start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Each designated searcher must be upright and free, already in the area being searched, and more than six inches from every board edge.

**Choice** — A participant may declare any number of eligible searchers across one or more areas.

**Result** — Remove readiness from each designated unit and prevent it from activating for the rest of the round. Track each declaration by unit, side and area until the final phase.

**Exceptions and limits**

- There is no search designation at an ordinary mid-round activation. A unit exactly six inches from an edge is ineligible.

| Field | Value |
| --- | --- |
| edge exclusion inches | 6 |


**Related rules** — [Upright and free](appendix-a-glossary.md#t.upright_free) · [Activation](appendix-a-glossary.md#t.activation) · [Resolve searchers by area and priority](06-encounters.md#m.quarter_search_reveal) · [Prepare four hidden objectives and unequal crews](06-encounters.md#m.quarter_search_setup)

`m.quarter_search_declare` · Source pp. 376

<a id="m.quarter_search_reveal"></a>

#### Resolve searchers by area and priority

**When** — In the final phase after units committed to searches.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — One hidden objective belongs to the area. The declared unit must still be upright and free to roll.

**Choice** — Resolve the priority side first in an area where both sides search.

**Check** — Roll one D6 for each qualifying searcher. Five or six reveals the area’s objective.

**Result** — Place one container next to the successful searcher. Failed searches leave the objective hidden; another side with searchers there can try if the first side fails. Once the area has yielded its one container, further searches cannot reveal a second.

**Exceptions and limits**

- No placement tie-break is given for simultaneous successes by same-side searchers. If an outside effect moved a declared searcher into a different area, the paragraph does not explicitly address reassignment; resolve that unit’s area eligibility before rolling.

| Field | Value |
| --- | --- |
| die sides | 6 |
| success at | 5 |
| maximum objectives per area | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Commit units to area searches in place of activation](06-encounters.md#m.quarter_search_declare) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Upright and free](appendix-a-glossary.md#t.upright_free)

`m.quarter_search_reveal` · Source pp. 376

<a id="m.quarter_search_recover"></a>

#### Recover a searched objective in the defending zone

**When** — In the final phase after a defending unit moved the container into its own deployment zone.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The container was revealed and remains in play. The defending unit is active.

**Choice** — The eligible defender may remove the recovered container.

**Result** — Remove that objective once and add two points to the defender. The four search objectives also use ordinary container interaction and carriage rules.

**Exceptions and limits**

- Discovery alone is worth no points. The scenario does not state how to score or recover an objective after an ordinary container-opening result has replaced it with another object.

| Field | Value |
| --- | --- |
| defender points | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve searchers by area and priority](06-encounters.md#m.quarter_search_reveal) · [Move with a portable objective](06-encounters.md#m.container_carry) · [Bypass a container lock](06-encounters.md#m.container_open_access) · [Determine the open container’s contents](06-encounters.md#m.container_open_result) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.quarter_search_recover` · Source pp. 21, 328, 376

<a id="m.quarter_search_destroy"></a>

#### Destroy a contacted objective with assistance

**When** — During the attacking unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — An attacking unit is in base contact with a revealed objective.

**Choice** — Spend both action slots to attempt destruction of one such objective.

**Check** — Test reasoning on 2D6, adding one to the total per friendly unit within two inches.

**Result** — On success destroy the objective and score one attacking point. Failure leaves it in place and still consumes the action.

**Exceptions and limits**

- Apply the distance bonus to the roll. No line-of-sight or posture restriction on the nearby friendly units is printed. The text does not expressly say whether the acting unit counts itself; supply the qualifying friendly units after resolving that convention. Ordinary container conversion has no bespoke scoring rule.

| Field | Value |
| --- | --- |
| slots | 2 |
| assist radius inches | 2 |
| bonus per qualifying unit | 1 |
| attacker points | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve searchers by area and priority](06-encounters.md#m.quarter_search_reveal) · [Double action](appendix-a-glossary.md#t.double_action) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.quarter_search_destroy` · Source pp. 7, 376

<a id="m.quarter_search_reserves"></a>

#### Draw one defending reserve each round from round two

**When** — At the end of the final phase starting with round two.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The encounter specifies this schedule for its defender reserves.

**Check** — Draw one defender at random and apply the ordinary entry procedure.

**Result** — Place the arrival according to the usual placement die, edge and enemy-clearance restrictions. Keep the remaining deck for subsequent rounds.

**Exceptions and limits**

- No round-one or attacking arrival is supplied by this encounter.

| Field | Value |
| --- | --- |
| first round | 2 |
| per round | 1 |


**Related rules** — [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Prepare four hidden objectives and unequal crews](06-encounters.md#m.quarter_search_setup) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.quarter_search_reserves` · Source pp. 327, 376, 383

<a id="m.quarter_search_resources"></a>

#### Pay for objective outcomes according to campaign phase

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use counts of objectives actually destroyed by the attacker and removed by the defender.

**Check** — In an ordinary campaign or the early phase roll a D3 per destruction and a D6 per defending recovery.

**Result** — Each side gains ten times its own dice sum in currency. In the late phase give each side one ration per opposing casualty it caused. Award one salvage roll per objective destroyed and two to the defender per objective recovered.

**Exceptions and limits**

- The late-phase table lists these objective-specific salvage awards and no victory-only award. The general late-phase campaign passage also mentions victory and claimed containers, but gives no stacking instruction for this encounter’s bespoke table. Output the specific table separately without adding a duplicate payment.

| Field | Value |
| --- | --- |
| destruction income die | 3 |
| recovery income die | 6 |
| currency multiplier | 10 |
| late rations per enemy casualty | 1 |
| late salvage per destroyed | 1 |
| late salvage per recovered | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Compare objective points when the search encounter ends](06-encounters.md#m.quarter_search_result) · [Destroy a contacted objective with assistance](06-encounters.md#m.quarter_search_destroy) · [Recover a searched objective in the defending zone](06-encounters.md#m.quarter_search_recover) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Currency](appendix-a-glossary.md#t.currency) · [Ration](appendix-a-glossary.md#t.weekly_supply)

`m.quarter_search_resources` · Source pp. 325, 329, 377

<a id="m.quarter_search_experience"></a>

#### Award participation and personal objective experience

**When** — After the encounter in any applicable campaign phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Evaluate the unit’s participation and its personally completed role objective.

**Check** — Roll D3 for a defending unit that personally removed a qualifying container.

**Result** — Award one experience for participation. Award one more to an attacker who destroyed a container, or the D3 result to a defender who removed one.

**Exceptions and limits**

- These bullets qualify individuals who completed an objective. Unlike the currency rule they do not explicitly repeat the bonus per container for an individual completing more than one. All phases use the same experience and shared victory-standing rule.

| Field | Value |
| --- | --- |
| participation | 1 |
| attacker personal bonus | 1 |
| defender bonus die | 3 |


**Related rules** — [Destroy a contacted objective with assistance](06-encounters.md#m.quarter_search_destroy) · [Recover a searched objective in the defending zone](06-encounters.md#m.quarter_search_recover) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.quarter_search_experience` · Source pp. 377

<a id="m.guided_end"></a>

#### End on marker depletion or a sole remaining side

**When** — Immediately when all bystander markers have left the board or only one player side has units on it.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Compare points from credited attacking removals and defender extractions.

**Result** — The higher score wins. For tied points in the changing-resource campaign, the side aligned with the current weekly advantage wins. Other ties are draws.

**Exceptions and limits**

- With no crew units on either side, the sole-side condition does not apply, although removing all markers still ends the battle. If both tied sides share the advantaged affiliation the text provides no unique winner.

| Field | Value |
| --- | --- |
| initial markers | 12 |
| credited removal points | 1 |
| extraction points | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve a listed impact on a bystander marker](06-encounters.md#m.guided_impact) · [Remove a guided marker for defender points](06-encounters.md#m.guided_extraction) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.guided_end` · Source pp. 378

<a id="m.guided_setup"></a>

#### Draw two small crews and set aside the other units

**When** — Before deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Both participants may choose two tactical cards and use the lower-value starting crew’s optional extra draws.

**Check** — For each side add two to a D3. Shuffle the eligible roster cards and draw that number.

**Result** — Use ordinary board setup and deployment for the board style. The drawn units form the starting crew. Retain the other eligible units for random reinforcement. A side may draw one extra random tactical card per full 100 currency by which its starting crew trails the opponent.

**Exceptions and limits**

- Neither the encounter nor the referenced random selection method states what to do with a deck smaller than the rolled count.

| Field | Value |
| --- | --- |
| crew size d3 constant | 2 |
| crew size die sides | 3 |
| base chosen cards | 2 |
| bonus value step | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Draw a crew](06-encounters.md#m.crew_sample) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Draw one reinforcement for each side from round two](06-encounters.md#m.guided_reserves)

`m.guided_setup` · Source pp. 325, 326, 327, 378

<a id="m.guided_roles"></a>

#### Assign roles with a roster-category override

**When** — Before setting up the encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — When ordinary standalone role assignment applies, the roll-off winner chooses whether to attack or defend.

**Result** — If exactly one participant’s roster belongs to the encounter’s three designated categories, that participant attacks. The eligible categories are the two specified founding roster types and the specified converted-roster status. Otherwise use the ordinary rule: the campaign selector attacks, or use the standalone roll-off.

| Field | Value |
| --- | --- |
| designated founding categories | 2 |
| designated conversion categories | 1 |
| override qualifying side count | 1 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Roster](appendix-a-glossary.md#t.roster) · [Side](appendix-a-glossary.md#t.side) · [Participant](appendix-a-glossary.md#t.participant)

`m.guided_roles` · Source pp. 10, 378, 383, 390

<a id="m.guided_placement"></a>

#### Place twelve profileless bystander markers

**When** — After both crews deploy.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Starting with the attacker, alternate placing one marker anywhere that meets the edge restriction.

**Result** — Place twelve markers, each strictly more than 8 inches from every board edge. They have no unit profile. Use the scenario-specific movement and impact rules.

**Exceptions and limits**

- Tokens, dice, markers or figures are equivalent representations here. The profiled bystanders elsewhere in the book have different rules.

| Field | Value |
| --- | --- |
| population | 12 |
| edge exclusion in | 8 |
| first side | attacker |


**Related rules** — [Draw two small crews and set aside the other units](06-encounters.md#m.guided_setup) · [Resolve a listed impact on a bystander marker](06-encounters.md#m.guided_impact) · [Move isolated bystander markers in the final phase](06-encounters.md#m.guided_drift) · [Measure a distance](01-battle.md#m.distance) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

`m.guided_placement` · Source pp. 378

<a id="m.guided_impact"></a>

#### Resolve a listed impact on a bystander marker

**When** — When a circular area or template touches the marker, or a ranged or contact attack hits it.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Check** — Roll D6 for the affected marker. If a contact hit fails to remove it, also roll D6 for movement.

**Result** — A circular area touch, template touch or ranged hit removes the marker on 5+. A contact hit removes it on 3+. On a failed contact removal move it the second die’s distance directly away from the actor. Other failures leave it unaffected. Each removal credited to the attacker adds one attacker point.

**Exceptions and limits**

- Only a removal caused by the attacking side can earn attacker credit. The credit clause immediately follows the contact paragraph and refers to the foregoing method. Whether it also covers the earlier ranged and area paragraphs is unresolved.
- The paragraph does not specify extra checks for the same marker when one effect matches more than one listed trigger.

| Field | Value |
| --- | --- |
| area ranged threshold | 5 |
| contact threshold | 3 |
| failure movement die sides | 6 |
| attacker point | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place twelve profileless bystander markers](06-encounters.md#m.guided_placement) · [End on marker depletion or a sole remaining side](06-encounters.md#m.guided_end) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.guided_impact` · Source pp. 378

<a id="m.guided_drift"></a>

#### Move isolated bystander markers in the final phase

**When** — Each final phase.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Check** — For each marker farther than 2 inches from all defenders, roll a direction die and 2D6 for distance.

**Result** — Move in the indicated direction up to the rolled distance. Stop on contact with impassable terrain or at the one-inch boundary around any unit. A marker within 2 inches of any defender does not drift.

| Field | Value |
| --- | --- |
| defender protection in | 2 |
| movement dice | 2 |
| movement die sides | 6 |
| unit boundary in | 1 |


**Related rules** — [Place twelve profileless bystander markers](06-encounters.md#m.guided_placement) · [Remove a guided marker for defender points](06-encounters.md#m.guided_extraction) · [Measure a distance](01-battle.md#m.distance) · [Position](appendix-a-glossary.md#t.position)

`m.guided_drift` · Source pp. 378

<a id="m.guided_action"></a>

#### Draw nearby markers toward a defending unit

**When** — During an eligible defending unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Spend one once-per-activation action.

**Check** — Make an ordinary command check. On success determine 2D6 movement toward the acting unit.

**Result** — Each marker within 8 inches moves immediately directly toward the acting defender by its indicated roll. A failed check produces no marker movement.

**Exceptions and limits**

- The source does not explicitly say whether to roll one distance shared by the group or a separate distance for each affected marker. Both input forms are represented. The special stopping boundaries from final-phase drift are not specified for this action.

| Field | Value |
| --- | --- |
| action slots | 1 |
| range in | 8 |
| distance dice | 2 |
| distance die sides | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place twelve profileless bystander markers](06-encounters.md#m.guided_placement) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Command](appendix-a-glossary.md#t.command) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Measure a distance](01-battle.md#m.distance)

`m.guided_action` · Source pp. 7, 378

<a id="m.guided_extraction"></a>

#### Remove a guided marker for defender points

**When** — During the final phase.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The defender may remove a marker that satisfies both location tests.

**Result** — If the marker is inside the defender’s deployment zone and within 2 inches of a defending unit, remove it as safely extracted and give the defender two points.

**Exceptions and limits**

- Being near a defender elsewhere suppresses drift but does not permit extraction.

| Field | Value |
| --- | --- |
| defender range in | 2 |
| points per marker | 2 |


**Related rules** — [Draw nearby markers toward a defending unit](06-encounters.md#m.guided_action) · [Move isolated bystander markers in the final phase](06-encounters.md#m.guided_drift) · [End on marker depletion or a sole remaining side](06-encounters.md#m.guided_end) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.guided_extraction` · Source pp. 378

<a id="m.guided_reserves"></a>

#### Draw one reinforcement for each side from round two

**When** — At the end of round two’s final phase and at the same point in later rounds.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Draw one unit at random from each side’s remaining eligible reserves.

**Result** — Deploy each arriving unit by the ordinary reinforcement placement procedure. The depleted deck supplies no more arrivals.

| Field | Value |
| --- | --- |
| first round | 2 |
| per side per round | 1 |


**Related rules** — [Draw two small crews and set aside the other units](06-encounters.md#m.guided_setup) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Round](appendix-a-glossary.md#t.round)

`m.guided_reserves` · Source pp. 327, 378

<a id="m.guided_resources"></a>

#### Settle marker-related currency, rations and salvage

**When** — When recording campaign rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — In the late scarcity phase, the winner may take one extra salvage entitlement.

**Check** — For ordinary or early-series currency roll one D3 per credited attacker removal and one D6 per defender extraction, multiplying each by ten.

**Result** — In the late phase apply the general replacement for currency. Each side gains one ration per opposing unit it removed as a casualty. The attacker gains one further ration per credited marker removal. The defender gains one salvage roll per extraction, in addition to the optional winner’s roll.

**Exceptions and limits**

- Page 379 repeats the currency clause under the series heading without a phase label. The general late-phase instruction explicitly replaces currency awards. No extra generic winner salvage roll is added on top of the scenario’s winner award.

| Field | Value |
| --- | --- |
| attacker currency die sides | 3 |
| defender currency die sides | 6 |
| multiplier | 10 |
| rations per enemy casualty | 1 |
| attacker rations per credited marker | 1 |
| defender salvage per extraction | 1 |
| winner optional salvage | 1 |


**Related rules** — [End on marker depletion or a sole remaining side](06-encounters.md#m.guided_end) · [Resolve a listed impact on a bystander marker](06-encounters.md#m.guided_impact) · [Remove a guided marker for defender points](06-encounters.md#m.guided_extraction) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Currency](appendix-a-glossary.md#t.currency)

`m.guided_resources` · Source pp. 325, 329, 379

<a id="m.guided_experience"></a>

#### Award participation experience in either campaign mode

**When** — At settlement in all applicable phases.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The encounter awards experience for participation.

**Result** — Each unit that participated gains one experience. Use the shared D3 winner standing and one-point failed-morale penalty in the same settlement.

| Field | Value |
| --- | --- |
| participation | 1 |


**Related rules** — [End on marker depletion or a sole remaining side](06-encounters.md#m.guided_end) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.guided_experience` · Source pp. 379, 401

<a id="m.recruit_setup"></a>

#### Select four units on each side and agree on recruit profiles

**When** — Before placing recruits.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The recruitment contest is in use.

**Choice** — Use ordinary board setup and deployment. Each player chooses four roster members. Both players agree on the items represented by each recruit before play.

**Result** — Supply twelve recruits. The suggested common profile is given in the parameters. Allocate both card hands using the symmetric crew-value procedure.

**suggested profile**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 4 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 8 |
| [Composure](appendix-a-glossary.md#t.composure) | 7 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 7 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 8 |


**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Profile](appendix-a-glossary.md#t.profile) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards)

`m.recruit_setup` · Source pp. 380, 381

<a id="m.recruit_placement"></a>

#### Alternate twelve recruit placements

**When** — After both crews deploy.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The recruitment contest is in use.

**Choice** — The side with priority places first. Alternate sides until all twelve recruits are on the board.

**Result** — The printed connective permits a spot more than twelve inches from the edge or within three inches of another unit. Reading the second distance as another exclusion instead requires both an edge distance over twelve and a unit distance over three. Retain the selected reading when testing all placements.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Bystander](appendix-a-glossary.md#t.bystander) · [Position](appendix-a-glossary.md#t.position) · [Select four units on each side and agree on recruit profiles](06-encounters.md#m.recruit_setup)

`m.recruit_placement` · Source pp. 380

<a id="m.scenario_convert_bystander"></a>

#### Recruit or turn an unaffiliated scenario unit

**When** — During an activation in the side-recruitment encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The actor is within 3 inches of a recruitable scenario unit.

**Choice** — A standing actor may select that unit and spend a once-per-activation action to recruit it.

**Check** — Test the actor’s command. Failure has no effect.

**Result** — On success with an uncommitted target, mark it as belonging to the actor’s side. It is a member for all purposes and becomes ready at the start of the next round.

**Exceptions and limits**

- For an opposing recruit, a successful command check instead prompts a resolve check for the target, adding 1 per friendly unit within 3 inches of it. A pass permits an immediate free ranged attack on the actor. On failure the recruit switches sides and loses any readiness marker. It can change sides repeatedly.

**Related rules** — [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Command](appendix-a-glossary.md#t.command) · [Resolve](appendix-a-glossary.md#t.resolve) · [Readiness](appendix-a-glossary.md#t.readiness) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare)

`m.scenario_convert_bystander` · Source pp. 25, 380

<a id="m.recruit_result"></a>

#### Decide the recruitment contest by remaining presence

**When** — Check board presence during the encounter.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The recruitment contest is in use.

**Result** — Play continues while both sides have units on the board. A sole remaining side wins. If both sides are absent at settlement, score a draw.

**Related rules** — [Recruit or turn an unaffiliated scenario unit](06-encounters.md#m.scenario_convert_bystander) · [Side](appendix-a-glossary.md#t.side)

`m.recruit_result` · Source pp. 381

<a id="m.recruit_resources"></a>

#### Settle recruit control or late-phase casualties

**When** — At settlement.   
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The recruitment contest is in use.

**Check** — In ordinary campaigns and the early series phase roll one D3 for each recruit controlled at the end.

**Result** — Add ten times the sum to currency. In the late series phase award one ration per enemy casualty caused instead. A winner may add a salvage roll in that phase.

**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Salvage roll](appendix-a-glossary.md#t.salvage_entitlement)

`m.recruit_resources` · Source pp. 381

<a id="m.recruit_experience"></a>

#### Award experience for turning an opposing recruit

**When** — At settlement in campaign play.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recruitment contest is in use.

**Result** — Give one experience for taking part and one to a unit that successfully recruited from the opposing side. Initial recruitment of an unaffiliated unit does not earn the second point.

**Related rules** — [Recruit or turn an unaffiliated scenario unit](06-encounters.md#m.scenario_convert_bystander) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.recruit_experience` · Source pp. 381

<a id="m.supply_search_result"></a>

#### Compare search points when sites or opposing presence run out

**When** — When no sites remain or exactly one side retains board presence.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The supply search encounter is in use.

**Result** — Higher accumulated loot wins regardless of remaining presence. For a tie in the associated campaign the uniquely advantaged affiliation wins. Otherwise draw. Both sides vanishing while sites remain leaves the stated trigger unresolved. Two tied sides sharing the advantaged affiliation also lack a unique winner.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Search a site once and remove it](06-encounters.md#m.supply_search_action) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.supply_search_result` · Source pp. 382

<a id="m.supply_search_setup"></a>

#### Choose variable crews and count search objects

**When** — During standard board setup and deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The supply search encounter is in use.

**Choice** — Choose the indicated number of units from each roster. Use movable markers or objects for the search sites.

**Check** — Each side rolls D3 for its crew size. Roll two D6 together for the number of search sites.

**Result** — Each side chooses seven units plus its D3 result. Put one search site into play for each point of the two-die sum. Allocate the symmetric card hands.

**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards)

`m.supply_search_setup` · Source pp. 382

<a id="m.supply_search_placement"></a>

#### Alternate legal search-site placements

**When** — After determining the number of search sites.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The supply search encounter is in use.

**Choice** — The priority holder places the first object. Alternate players until every site is placed.

**Result** — Each site must be at least six inches from the board edge and at least three inches from any battlefield object.

**Related rules** — [Choose variable crews and count search objects](06-encounters.md#m.supply_search_setup) · [Position](appendix-a-glossary.md#t.position)

`m.supply_search_placement` · Source pp. 382

<a id="m.supply_search_action"></a>

#### Search a site once and remove it

**When** — During an activation within one inch of a remaining search site.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The supply search encounter is in use.

**Choice** — Spend a double action.

**Check** — Roll D6. A one triggers the area device, two or three yield nothing, and four or higher adds one loot point to the acting side.

**Result** — Remove the site for every die result. For the triggered device use its five-inch area profile at strength three, no penetration adjustment and damage one, with displacement and single-use traits.

**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

`m.supply_search_action` · Source pp. 63, 382

<a id="m.supply_search_settlement"></a>

#### Pay search points in currency or salvage entitlements

**When** — After the encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The supply search encounter is in use.

**Check** — Roll a D3 per point in ordinary campaigns or the early series phase.

**Result** — Credit ten times the sum. In the late phase each enemy casualty caused earns a ration and each loot point earns a salvage roll. Each participating unit gains one experience in all modes. Apply the shared victory and morale standing changes.

**Related rules** — [Ration](appendix-a-glossary.md#t.weekly_supply) · [Salvage roll](appendix-a-glossary.md#t.salvage_entitlement) · [Currency](appendix-a-glossary.md#t.currency) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing)

`m.supply_search_settlement` · Source pp. 382

<a id="m.timed_release_setup"></a>

#### Prepare the timed release encounter

**When** — Before deploying either crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use the ordinary board setup. If exactly one side belongs to either designated founding roster type or the designated converted roster category, it attacks. Otherwise use the campaign chooser or the independent-play roll-off.

**Check** — Compare the starting crews’ total currency values.

**Result** — Use two chosen tactical cards per participant and give the lower-value starting crew one optional random draw per complete 100 of difference. Use the encounter-specific central deployment.

| Field | Value |
| --- | --- |
| chosen cards each | 2 |
| crew value interval | 100 |


**Related rules** — [Assign roles with a roster-category override](06-encounters.md#m.guided_roles) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Place the detainee before the crews and initialize the clock](06-encounters.md#m.timed_release_deploy)

`m.timed_release_setup` · Source pp. 10, 325, 383, 384

<a id="m.timed_release_crews"></a>

#### Select rescue crews and set aside the defending reserves

**When** — During timed release crew selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose attacking crew members using ordinary chosen selection.

**Check** — Require D3+7 attackers. Deal D3+5 defenders from the shuffled eligible defending crew deck.

**Result** — Hold the undealt eligible defenders as reserves. One random defender arrives at the end of round two and each later round while reserves remain, using ordinary reserve placement.

| Field | Value |
| --- | --- |
| attacker count | D3+7 |
| defender count | D3+5 |
| first defender arrival round | 2 |
| arrivals each | 1 |


**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Draw one defending reserve each round from round two](06-encounters.md#m.quarter_search_reserves) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy)

`m.timed_release_crews` · Source pp. 326, 327, 383

<a id="m.timed_release_deploy"></a>

#### Place the detainee before the crews and initialize the clock

**When** — At timed release deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The defender places the detainee at board centre and then places all defending crew members within 6 inches of the detainee. The attacker deploys afterwards, within 2 inches of any board edge.

**Result** — Set the public clock to six, using a counter next to the detainee or at the board edge.

| Field | Value |
| --- | --- |
| defender radius in | 6 |
| attacker edge band in | 2 |
| initial clock | 6 |


**Related rules** — [Position](appendix-a-glossary.md#t.position) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Pause or decrement the detainee clock](06-encounters.md#m.timed_release_clock)

`m.timed_release_deploy` · Source pp. 383

<a id="m.timed_release_clock"></a>

#### Pause or decrement the detainee clock

**When** — During each final phase while the detainee remains held and the counter is positive.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Pause until the next final phase if an upright unengaged attacker is within 3 inches of the detainee, no defender sees any attacker, or an attacker possesses the designated timing item and can use it.

**Result** — If no pause applies, subtract one for a nearby upright unengaged defender within 3 inches and test the defender-casualty and commander-loss clauses. At zero or below initiate a terminal test. No listed condition means no decrement.

**Exceptions and limits**

- The printed casualty bullet joins two sentences: at least one defending casualty this round, and loss of the defending commander. It does not state whether these produce two decrements or one per printed bullet when both apply. Only the first sentence explicitly says this round.

| Field | Value |
| --- | --- |
| proximity in | 3 |
| initial clock | 6 |
| per condition | 1 |
| minimum trigger | 0 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Upright and free](appendix-a-glossary.md#t.upright_free) · [Commander](appendix-a-glossary.md#t.commander) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Determine visibility](01-battle.md#m.shot_sight) · [Trace sight on flat tiles](01-battle.md#m.shot_sight_tile) · [Resolve the expired counter and growing test pool](06-encounters.md#m.timed_release_terminal) · [Release the detainee at the start of an adjacent activation](06-encounters.md#m.timed_release_free)

`m.timed_release_clock` · Source pp. 15, 16, 72, 383

<a id="m.timed_release_terminal"></a>

#### Resolve the expired counter and growing test pool

**When** — When the counter would reach zero or lower, then in each following final phase while still held.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Roll one injury die on expiry. A later test adds one die for every round the detainee has been in this state.

**Result** — Any result other than minor injury removes the detainee and gives the clock its successful result. If all dice show minor injury, leave the detainee on the board and repeat in the following final phase. Freeing the detainee ends the clock rules.

**Exceptions and limits**

- An initial minor injury uses one die, then the first repeat uses two. The page does not state whether a newly present clock-pause condition defers a repeat test after the counter has already expired.

| Field | Value |
| --- | --- |
| initial dice | 1 |
| additional die per round | 1 |
| surviving d6 faces | 1, 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Pause or decrement the detainee clock](06-encounters.md#m.timed_release_clock) · [Release the detainee at the start of an adjacent activation](06-encounters.md#m.timed_release_free) · [Resolve the timed release ending](06-encounters.md#m.timed_release_result)

`m.timed_release_terminal` · Source pp. 47, 383

<a id="m.timed_release_free"></a>

#### Release the detainee at the start of an adjacent activation

**When** — During the activation of an attacking unit that began within 1 inch of the held detainee.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — While held, the detainee is inactive. Direct and area attacks cannot affect it.

**Choice** — Spend both action slots to free the detainee.

**Result** — End the clock immediately. In ordinary play the released unit uses the attacking roster’s line-member or equivalent profile, is targetable by defenders and receives no ready markers. In the roster-captive variant, give it a ready marker and add it to the attacking crew with its recorded weapons.

**Exceptions and limits**

- The ordinary automatic final-phase movement does not apply to a released roster captive. No skill or characteristic check is required to release either version.

| Field | Value |
| --- | --- |
| activation start distance in | 1 |
| slots | 2 |
| ordinary ready | No |
| captive variant immediately ready | Yes |


**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Line member](appendix-a-glossary.md#t.line_member) · [Roster](appendix-a-glossary.md#t.roster) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Move the ordinary released detainee toward an edge](06-encounters.md#m.timed_release_flight) · [Apply the optional captured-roster recovery variant](06-encounters.md#m.timed_release_roster) · [Pause or decrement the detainee clock](06-encounters.md#m.timed_release_clock)

`m.timed_release_free` · Source pp. 383

<a id="m.timed_release_flight"></a>

#### Move the ordinary released detainee toward an edge

**When** — In each final phase after ordinary release.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The detainee is free and is not the alternate roster captive.

**Choice** — The attacker moves the unit toward the nearest board edge.

**Check** — Sum three D6 for the movement distance.

**Result** — Maintain at least 1 inch of clearance from enemies. Apply all ordinary unit rules to the released detainee, including eligibility as a target. It never becomes ready. Remove it as soon as it reaches the edge. If it remains on the board, repeat the move during the next final phase.

**Exceptions and limits**

- The page gives no specific solution for an obstructed route or a tied nearest edge. The procedure accepts a legally adjudicated route toward a nearest edge.

| Field | Value |
| --- | --- |
| movement in | 3D6 |
| minimum enemy distance in | 1 |
| ready | No |


**Related rules** — [Line member](appendix-a-glossary.md#t.line_member) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Position](appendix-a-glossary.md#t.position) · [Release the detainee at the start of an adjacent activation](06-encounters.md#m.timed_release_free)

`m.timed_release_flight` · Source pp. 383

<a id="m.timed_release_roster"></a>

#### Apply the optional captured-roster recovery variant

**When** — When the attacker selects the encounter in place of an ordinary recovery mission, then at settlement.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An attacking roster member is held in custody.

**Choice** — Replace the ordinary detainee with that member.

**Result** — When freed, restore the member under its own roster record with immediate readiness and no automatic flight. If the attacker fails to save that captive, remove it from the attacking roster as a disposed or transferred captive.

**Exceptions and limits**

- The page does not define a full saved predicate after release for a captive who rejoins the crew and remains on the board or leaves by another route. Use the established rescue outcome for those cases. The text does not award a sale payment here.

| Field | Value |
| --- | --- |
| variant optional | Yes |
| unsaved | remove roster member |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale) · [Roster](appendix-a-glossary.md#t.roster) · [Release the detainee at the start of an adjacent activation](06-encounters.md#m.timed_release_free) · [Resolve the timed release ending](06-encounters.md#m.timed_release_result)

`m.timed_release_roster` · Source pp. 146, 149, 343, 383

<a id="m.timed_release_result"></a>

#### Resolve the timed release ending

**When** — Immediately on removal of the detainee or when only one side retains on-board units.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Distinguish escape, removal by the clock, other removal and a detainee still on the board.

**Result** — Clock removal gives victory to the defender. Escape gives victory to the attacker. If the detainee remains present and play ends, award victory in the changing-resource campaign to the side with the current affiliation advantage. Otherwise record a draw.

**Exceptions and limits**

- A different removal of an already freed detainee ends the battle but supplies neither the clock-removal nor escape result. If both sides disappear together while the detainee remains, no sole side satisfies the written end trigger.

| Field | Value |
| --- | --- |
| clock removal winner | defender |
| escape winner | attacker |
| other removal | draw |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Pause or decrement the detainee clock](06-encounters.md#m.timed_release_clock) · [Resolve the expired counter and growing test pool](06-encounters.md#m.timed_release_terminal) · [Move the ordinary released detainee toward an edge](06-encounters.md#m.timed_release_flight) · [Weekly advantage](appendix-a-glossary.md#t.campaign_influence) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage)

`m.timed_release_result` · Source pp. 384

<a id="m.timed_release_resources"></a>

#### Pay custody-outcome currency or late-phase supplies

**When** — During settlement after the timed release encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — In an ordinary campaign or the early phase, roll two D6 for an attacker that saved the detainee, or one D6 for a defender that achieved clock removal.

**Result** — Multiply the relevant sum by 10 and award currency. In the late phase instead award each side one ration per enemy casualty it caused. The winner may also add one salvage roll.

**Exceptions and limits**

- A victory granted by affiliation advantage alone does not establish either currency condition. When a roster captive’s saved status is uncertain, settle it under the variant before paying.

| Field | Value |
| --- | --- |
| saved attacker | 2D6*10 |
| clock success defender | D6*10 |
| late ration per enemy casualty | 1 |
| late optional winner salvage | 1 |


**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Salvage roll](appendix-a-glossary.md#t.salvage_entitlement) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Apply the optional captured-roster recovery variant](06-encounters.md#m.timed_release_roster) · [Resolve the timed release ending](06-encounters.md#m.timed_release_result)

`m.timed_release_resources` · Source pp. 325, 384

<a id="m.timed_release_experience"></a>

#### Credit participation and personal release

**When** — At campaign reward settlement in all listed phases.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Give one experience to each participant and another one to the unit that freed the detainee. Apply the shared victory-standing and morale rule separately.

| Field | Value |
| --- | --- |
| participation | 1 |
| personal release | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Release the detainee at the start of an adjacent activation](06-encounters.md#m.timed_release_free) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing)

`m.timed_release_experience` · Source pp. 384

<a id="m.landmark_contest_setup"></a>

#### Choose crews and deploy the attacker first

**When** — During preparation and deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Set up the ordinary board with the three required sites.

**Choice** — Assign the attack to the campaign encounter chooser or let the independent-play roll-off winner choose a role. The attacker chooses ten eligible members and the defender deals ten at random.

**Check** — Compare the starting crew values.

**Result** — Apply ordinary deployment zones with the attacker deploying first. Each participant may choose two cards. The lower-value starting crew may draw an extra random card per complete 100 difference.

**Exceptions and limits**

- The encounter does not specify a tile count or short-crew replacement. Its deployment exception changes order; the other board restrictions still apply.

| Field | Value |
| --- | --- |
| crew sizes | 10, 10 |
| opening selected cards | 2 |
| compensation step | 100 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Place three defendable control sites](06-encounters.md#m.landmark_contest_place)

`m.landmark_contest_setup` · Source pp. 325, 326, 327, 385

<a id="m.landmark_contest_place"></a>

#### Place three defendable control sites

**When** — During battlefield setup.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The defender designates exactly three sites, represented by terrain or markers.

**Choice** — Choose accessible points and use the centre of a terrain feature as its reference point.

**Check** — Each site must be at most eighteen inches from the board centre. Every pair must be at least twelve inches apart.

**Result** — All three sites start under defending control.

**Exceptions and limits**

- A site within impassable terrain, or surrounded by it, is ineligible even if all measured distances pass.

| Field | Value |
| --- | --- |
| site count | 3 |
| max centre inches | 18 |
| min pair inches | 12 |


**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Capture a site permanently by local numerical superiority](06-encounters.md#m.landmark_contest_capture)

`m.landmark_contest_place` · Source pp. 385

<a id="m.landmark_contest_capture"></a>

#### Capture a site permanently by local numerical superiority

**When** — In the final phase, separately for each site.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The site remains under defending control.

**Check** — Count on-board units from each side within three inches of the site point or feature centre.

**Result** — A strict attacking majority transfers the site to the attacker. Record the attacking participants in that capture for individual rewards. Otherwise the current owner stays in control.

**Exceptions and limits**

- The defender cannot retake a captured site. No posture filter is specified and an equal headcount does not transfer control.

| Field | Value |
| --- | --- |
| control radius inches | 3 |
| recapture allowed | No |


**Related rules** — [Place three defendable control sites](06-encounters.md#m.landmark_contest_place) · [Award experience for participation and contributing to a capture](06-encounters.md#m.landmark_contest_experience) · [End play by site capture, round limit or board presence](06-encounters.md#m.landmark_contest_result)

`m.landmark_contest_capture` · Source pp. 385

<a id="m.landmark_contest_result"></a>

#### End play by site capture, round limit or board presence

**When** — At round end or at the start of a round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Track whether only attacking units were present at any completed round end.

**Check** — At round end test for all three sites captured or completion of round ten. At round start test whether exactly one side has units on the board.

**Result** — When play ends the attacker wins if all sites were captured or only attackers were on the board at a round end. Otherwise the defender wins.

**Exceptions and limits**

- A presence check for ending play uses a different boundary from the attacking presence criterion for victory. Both sides absent does not satisfy the sole-side clause.

| Field | Value |
| --- | --- |
| captured sites | 3 |
| final round | 10 |


**Related rules** — [Capture a site permanently by local numerical superiority](06-encounters.md#m.landmark_contest_capture) · [Round](appendix-a-glossary.md#t.round) · [Side](appendix-a-glossary.md#t.side)

`m.landmark_contest_result` · Source pp. 385

<a id="m.landmark_contest_resources"></a>

#### Settle resources for site control by campaign phase

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use actual site captures and the encounter winner.

**Check** — In ordinary campaigns and the early changing-resource phase roll one D6 per captured site for the attacker, and two D6 for a winning defender.

**Result** — Pay ten times each side’s sum. In the late phase each side instead gains one ration per opposing casualty it caused, and the winner may add a salvage roll.

**Exceptions and limits**

- The attacking site payment does not require victory. A victorious defender and a partially successful attacker can both receive currency.

| Field | Value |
| --- | --- |
| attack d6 per site | 1 |
| defender win d6 | 2 |
| multiplier | 10 |
| late ration per casualty | 1 |
| late winner salvage | 1 |


**Related rules** — [End play by site capture, round limit or board presence](06-encounters.md#m.landmark_contest_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Currency](appendix-a-glossary.md#t.currency) · [Ration](appendix-a-glossary.md#t.weekly_supply)

`m.landmark_contest_resources` · Source pp. 385

<a id="m.landmark_contest_experience"></a>

#### Award experience for participation and contributing to a capture

**When** — After the battle in any campaign phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Evaluate each roster member’s individual participation.

**Result** — Add one experience for taking part and one more to a unit that participated in capturing a site.

**Exceptions and limits**

- The source qualifies individual contributors but does not say to add the bonus for every site. The shared campaign standing award gives the winner D3 and deducts one for each side that failed morale.

| Field | Value |
| --- | --- |
| participation | 1 |
| contributed to capture | 1 |


**Related rules** — [Capture a site permanently by local numerical superiority](06-encounters.md#m.landmark_contest_capture) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.landmark_contest_experience` · Source pp. 385

<a id="m.rolling_board_setup"></a>

#### Prepare a traversable six-tile pursuit board

**When** — During crew selection, battlefield preparation and initial deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the ordinary role assignment. The attacker lays out three rows of two tiles with a route connecting the two short edges.

**Choice** — The attacker chooses eligible crew members without a stated maximum. Deal D3+3 random defenders. The defender chooses one short edge and puts all selected units in base contact with it.

**Check** — Compare starting crew values for the normal two selected cards per side and optional extra random draw per full 100 difference.

**Result** — Record the chosen edge as the trailing edge and the opposite one as the leading edge. Keep the selected attackers off the board for initial deployment.

**Exceptions and limits**

- No numbered cap on the attacking custom selection is printed. The attacker and defender identify participants, not additional opening units.

| Field | Value |
| --- | --- |
| tiles wide | 2 |
| tiles long | 3 |
| defender die sides | 3 |
| defender size add | 3 |
| attacking start count | 0 |


**Related rules** — [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Enter attackers in staged waves and allow recycling](06-encounters.md#m.rolling_board_wave) · [Replace the rear tile row when defenders approach the front](06-encounters.md#m.rolling_board_advance)

`m.rolling_board_setup` · Source pp. 326, 386

<a id="m.rolling_board_advance"></a>

#### Replace the rear tile row when defenders approach the front

**When** — In the final phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — At least one defender is within two inches of the current leading edge.

**Choice** — The attacker chooses and places two replacement tiles against the leading edge. The removed tiles may be reused. The attacker may then add doors and terrain to the new row.

**Check** — Identify units on the two tiles nearest the trailing edge before any tiles are recycled.

**Result** — Return attackers from those tiles to the eligible entry pool. Remove defenders there as casualties, rolling once on the persistent injury table for each in campaign play. Retain the middle and front rows, append the new tiles and reset both edge designations.

**Exceptions and limits**

- Keep the board two tiles wide, three tiles long and traversable from one short edge to the other. Attackers removed from the row are eligible to return. The printed trigger does not repeat once per qualifying defender.

| Field | Value |
| --- | --- |
| front distance inches | 2 |
| removed tiles | 2 |
| added tiles | 2 |
| persistent rolls per defender | 1 |


**Related rules** — [Prepare a traversable six-tile pursuit board](06-encounters.md#m.rolling_board_setup) · [Enter attackers in staged waves and allow recycling](06-encounters.md#m.rolling_board_wave) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Place doors and controls](06-encounters.md#m.tile_place_doors)

`m.rolling_board_advance` · Source pp. 48, 145, 386

<a id="m.rolling_board_arrival"></a>

#### Place arriving attackers against a legal board edge

**When** — For each attacker entering a wave.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The unit was selected to enter.

**Check** — For the second-round wave require contact with the defender’s edge and forbid base contact with an enemy. For a later wave permit that edge, or any board edge within eight inches of an already deployed friendly unit.

**Result** — Place each unit at a permitted position subject to ordinary placement legality.

**Exceptions and limits**

- The eight-inch requirement applies to the alternative edge and does not restrict the defender-edge option. The text calls this the defender’s edge without explicitly redefining it after a board shift; use the agreed edge designation for the current layout.

| Field | Value |
| --- | --- |
| alternative edge friendly inches | 8 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Enter attackers in staged waves and allow recycling](06-encounters.md#m.rolling_board_wave) · [Prepare a traversable six-tile pursuit board](06-encounters.md#m.rolling_board_setup) · [Replace the rear tile row when defenders approach the front](06-encounters.md#m.rolling_board_advance)

`m.rolling_board_arrival` · Source pp. 386

<a id="m.rolling_board_wave"></a>

#### Enter attackers in staged waves and allow recycling

**When** — At round start from round two.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use available attackers, including eligible units set aside by removal of a rear row.

**Choice** — The second-round wave is compulsory. In later rounds the attacker may deploy an additional wave while eligible members remain.

**Check** — Roll D3+3 for the first wave and draw that many at random. Roll D3 for a later elected wave.

**Result** — Place the wave according to the entry location rule. Second-round arrivals are explicitly made ready and can activate normally.

**Exceptions and limits**

- The later clause does not expressly require random selection or separately award readiness. It stops when available members are deployed. A short deck for the compulsory initial draw is not addressed.

| Field | Value |
| --- | --- |
| first round | 2 |
| first size d3 add | 3 |
| later size die sides | 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Prepare a traversable six-tile pursuit board](06-encounters.md#m.rolling_board_setup) · [Place arriving attackers against a legal board edge](06-encounters.md#m.rolling_board_arrival) · [Replace the rear tile row when defenders approach the front](06-encounters.md#m.rolling_board_advance) · [Activation](appendix-a-glossary.md#t.activation)

`m.rolling_board_wave` · Source pp. 386

<a id="m.rolling_board_result"></a>

#### Resolve the round cap and sole-side ending in a delayed-entry encounter

**When** — At round start and at the end of round nine.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Track attacking-only board presence at completed round ends.

**Check** — At round start check whether exactly one side still has units on the board. At round end check for completion of round nine.

**Result** — When play ends the attacker wins if only attacking units occupied the board at any round end. Otherwise the defender wins.

**Exceptions and limits**

- Initially only the defender is on the board. A literal opening check ends the encounter before the compulsory second-round wave. Deferring the sole-side test until the first wave is an adjudication that permits the pursuit to begin. When testing at round two also distinguish before and after entry. The text provides no timing priority that resolves the conflict.

| Field | Value |
| --- | --- |
| final round | 9 |
| first attackers round | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Enter attackers in staged waves and allow recycling](06-encounters.md#m.rolling_board_wave) · [Prepare a traversable six-tile pursuit board](06-encounters.md#m.rolling_board_setup) · [Round](appendix-a-glossary.md#t.round) · [Side](appendix-a-glossary.md#t.side)

`m.rolling_board_result` · Source pp. 386

<a id="m.rolling_board_experience"></a>

#### Award participation and role-specific individual bonuses

**When** — After the pursuit in all campaign modes.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Evaluate each individual that took part.

**Result** — Award one experience for participation. Award one more to an attacker who personally caused a defending unit’s casualty removal, or to a defender still on the board at battle end.

**Exceptions and limits**

- The attacking bonus is written as an individual qualification, without an explicit per-casualty multiplier. The defender bonus does not require a victory.

| Field | Value |
| --- | --- |
| participation | 1 |
| personal removal for attacker | 1 |
| present defender | 1 |


**Related rules** — [Resolve the round cap and sole-side ending in a delayed-entry encounter](06-encounters.md#m.rolling_board_result) · [Replace the rear tile row when defenders approach the front](06-encounters.md#m.rolling_board_advance) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.rolling_board_experience` · Source pp. 387

<a id="m.rolling_board_standing"></a>

#### Award pursuit standing to the victorious side

**When** — After the pursuit in all campaign modes.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side won the encounter.

**Check** — Roll one D3.

**Result** — Add the result to the winner’s standing.

**Exceptions and limits**

- Neither reward block lists a deduction for failed side morale.

| Field | Value |
| --- | --- |
| winner die sides | 3 |


**Related rules** — [Resolve the round cap and sole-side ending in a delayed-entry encounter](06-encounters.md#m.rolling_board_result) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.rolling_board_standing` · Source pp. 387

<a id="m.rolling_board_resources"></a>

#### Award late-phase rations and optional victory salvage

**When** — After the pursuit in the late changing-resource phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the actual opposing casualties each side caused.

**Result** — Each side gains one ration per opposing casualty for which it was responsible, and the victorious side may add one salvage roll.

**Exceptions and limits**

- No currency is listed for this encounter, and ordinary or early campaign play has no corresponding resource payment. Terrain-caused defending casualties are not automatically credited to an attacking unit.

| Field | Value |
| --- | --- |
| rations per credited enemy casualty | 1 |
| salvage offer for winning | 1 |


**Related rules** — [Replace the rear tile row when defenders approach the front](06-encounters.md#m.rolling_board_advance) · [Resolve the round cap and sole-side ending in a delayed-entry encounter](06-encounters.md#m.rolling_board_result) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Ration](appendix-a-glossary.md#t.weekly_supply)

`m.rolling_board_resources` · Source pp. 387

<a id="m.counter_setup"></a>

#### Select asymmetric ten-unit crews

**When** — During setup in the escalating-counter encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The attacker chooses ten eligible units, including their configuration. Both participants may choose two tactical cards.

**Check** — Shuffle the defender’s eligible crew deck and deal ten units.

**Result** — Use ordinary board setup. The side with the cheaper starting crew may draw an extra random card for every full 100 currency of difference.

**Exceptions and limits**

- The normal crew procedures and encounter do not specify what to do if a side has fewer than ten eligible units.

| Field | Value |
| --- | --- |
| crew size | 10 |
| base cards | 2 |
| crew value step | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assign the designated roster to defence](06-encounters.md#m.counter_roles)

`m.counter_setup` · Source pp. 325, 326, 388

<a id="m.counter_roles"></a>

#### Assign the designated roster to defence

**When** — Before preparation in the escalating-counter encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use the campaign selector or independent roll-off when the override does not apply.

**Result** — If exactly one side meets any of the three designated roster predicates, assign that side to defence. The predicate covers two founding roster categories and one converted status. In other cases the ordinary selector or roll-off procedure decides roles.

| Field | Value |
| --- | --- |
| founding categories | 2 |
| converted categories | 1 |
| forced role | defender |


**Related rules** — [Assign roles with a roster-category override](06-encounters.md#m.guided_roles) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Roster](appendix-a-glossary.md#t.roster) · [Side](appendix-a-glossary.md#t.side)

`m.counter_roles` · Source pp. 10, 388

<a id="m.counter_deployment"></a>

#### Deploy defenders centrally and attackers along edges

**When** — After selecting both crews.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The defender chooses positions within 12 inches of board centre. The attacker then chooses positions in base contact with any board edge.

**Result** — Place the entire defending crew first and the attacking crew second under the stated position constraints.

| Field | Value |
| --- | --- |
| defender radius in | 12 |
| attacker edge contact | Yes |


**Related rules** — [Select asymmetric ten-unit crews](06-encounters.md#m.counter_setup) · [Measure a distance](01-battle.md#m.distance) · [Position](appendix-a-glossary.md#t.position)

`m.counter_deployment` · Source pp. 388

<a id="m.counter_designation"></a>

#### Designate a defending unit to generate progress

**When** — After defensive deployment, or at the start of the round following loss of the designated unit.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose any member of the defending crew initially. If the designee became incapacitated or was removed as a casualty, the defender may choose a different member at the following round start.

**Result** — While designated, that unit cannot activate or take actions. The appointment does not require command rank. It can produce progress only in the upright free state.

**Exceptions and limits**

- Engagement and suppression prevent counter production without granting the specified replacement opportunity.

| Field | Value |
| --- | --- |
| allowed replacement states | incapacitated, removed as casualty |


**Related rules** — [Advance the counter and resolve a cumulative event table](06-encounters.md#m.counter_table) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Activation](appendix-a-glossary.md#t.activation)

`m.counter_designation` · Source pp. 15, 388

<a id="m.counter_table"></a>

#### Advance the counter and resolve a cumulative event table

**When** — In each final phase.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — If the designated unit is on-board, upright and free, add one counter. If any counters now exist, the defender rolls D6 and adds their total.

**Result** — At totals up to 3 apply no extra effect. From 4 give instability to all on-board units except the designee. From 7 impose −2 on every resolve and composure check and prohibit group activations. From 10 choose a random on-board unit for an immediate host effect. From 13 resolve checks and injuries for all attackers and end the battle. Apply every threshold reached on the current roll.

**Exceptions and limits**

- Existing counters still produce a roll when no new counter can be placed. The source makes the current table cumulative but does not specify the duration of a previously generated global penalty or group restriction after a later lower roll.

| Field | Value |
| --- | --- |
| die sides | 6 |
| per eligible final phase | 1 |
| thresholds | 4, 7, 10, 13 |
| resolve composure roll adjustment | -2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Designate a defending unit to generate progress](06-encounters.md#m.counter_designation) · [Select the unit receiving the host effect](06-encounters.md#m.counter_host) · [Resolve terminal checks for all attackers](06-encounters.md#m.counter_terminal_check) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Nominate a command group](01-battle.md#m.group_nominate) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Composure](appendix-a-glossary.md#t.composure) · [Resolve](appendix-a-glossary.md#t.resolve)

`m.counter_table` · Source pp. 15, 22, 388

<a id="m.counter_host"></a>

#### Select the unit receiving the host effect

**When** — When the cumulative table reaches a total of at least 10.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Randomly select one unit from all units on the battlefield.

**Result** — Immediately apply the manifested host state. Its profile and departure mechanics come from the referenced encounter. This selection does not require a hidden host or a later manifestation roll.

**Exceptions and limits**

- The designee is exempt from the instability row only and remains eligible here. The source gives no explicit resolution for selecting an already occupied host on a later table roll.

| Field | Value |
| --- | --- |
| random targets | 1 |
| threshold | 10 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Advance the counter and resolve a cumulative event table](06-encounters.md#m.counter_table) · [Apply the transferable host profile](06-encounters.md#m.manifested_host_profile) · [Transfer or remove an occupying entity](06-encounters.md#m.manifested_host_exit) · [Unit](appendix-a-glossary.md#t.unit)

`m.counter_host` · Source pp. 388, 396

<a id="m.counter_terminal_check"></a>

#### Resolve terminal checks for all attackers

**When** — On a cumulative table total of 13 or more, before ending the encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Each attacking unit on the board makes a resolve check, applying the cumulative −2 check modifier. Roll one injury die for each unit that fails.

**Result** — Apply that unit’s injury result. Once all checks have been resolved end the battle and award it to the defender.

| Field | Value |
| --- | --- |
| terminal threshold | 13 |
| resolve modifier | -2 |
| injury dice per failure | 1 |


**Related rules** — [Advance the counter and resolve a cumulative event table](06-encounters.md#m.counter_table) · [Award the counter finish or sole presence at round start](06-encounters.md#m.counter_end) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Resolve](appendix-a-glossary.md#t.resolve)

`m.counter_terminal_check` · Source pp. 7, 47, 48, 388

<a id="m.counter_end"></a>

#### Award the counter finish or sole presence at round start

**When** — After the terminal table result or at the start of any round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Result** — If the terminal counter result occurred the defender wins after its effects resolve. Otherwise, at a round start, if precisely one side has units on the board, that side wins. With neither side present the sole-side trigger is unsatisfied.

| Field | Value |
| --- | --- |
| terminal table winner | defender |
| presence boundary | round start |


**Related rules** — [Advance the counter and resolve a cumulative event table](06-encounters.md#m.counter_table) · [Resolve terminal checks for all attackers](06-encounters.md#m.counter_terminal_check) · [Battle](appendix-a-glossary.md#t.battle) · [Round](appendix-a-glossary.md#t.round)

`m.counter_end` · Source pp. 388

<a id="m.counter_compulsory_experience"></a>

#### Award participation, survival and special-removal experience

**When** — After either encounter in any campaign phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — In the counter encounter roll D3 for a qualifying entity-removal award.

**Result** — Award one experience for participation and another for being on the board at battle end. In the counter encounter a unit that destroys an occupying entity gains D3 additional experience. In the compulsory-movement encounter a unit that removes an enemy with a contact item gains one additional experience.

**Exceptions and limits**

- A friendly casualty under compulsory movement does not qualify. The awards describe qualifying units rather than explicitly granting an amount per removal. If a unit qualifies more than once, the repetition rule is unresolved.

| Field | Value |
| --- | --- |
| participation | 1 |
| presence | 1 |
| entity removal die sides | 3 |
| enemy contact removal bonus | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Award the counter finish or sole presence at round start](06-encounters.md#m.counter_end) · [Award sole board presence at round start](06-encounters.md#m.compulsory_end) · [Transfer or remove an occupying entity](06-encounters.md#m.manifested_host_exit) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.counter_compulsory_experience` · Source pp. 389, 391

<a id="m.counter_compulsory_resources"></a>

#### Settle late-phase rations and salvage

**When** — After either encounter in a campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — The winning side may take one salvage entitlement in the late phase.

**Result** — Only in the late changing-resource phase, bank one ration per enemy unit the side removed as a casualty. Apply the ordinary winner-standing D3 and failed-morale standing loss in both campaign modes. Neither encounter lists a currency payment.

| Field | Value |
| --- | --- |
| late rations per enemy casualty | 1 |
| late winner optional salvage | 1 |


**Related rules** — [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.counter_compulsory_resources` · Source pp. 389, 391

<a id="m.offering_setup"></a>

#### Select a fixed attack crew and reserve the remaining defenders

**When** — During ordinary board setup and deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The offering contest applies.

**Choice** — Apply the three-category role override. The attacker chooses ten eligible units.

**Check** — Roll D3 and add three for the number of randomly drawn defenders.

**Result** — Keep the remaining eligible defenders in reserve. Both participants use the symmetric card allowance based on starting crew values.

**Related rules** — [Assign roles with a roster-category override](06-encounters.md#m.guided_roles) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.offering_setup` · Source pp. 390

<a id="m.scenario_retain_casualty"></a>

#### Leave a removed unit available as an objective

**When** — Upon a unit’s casualty removal in the casualty-collection scenario.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Resolve the normal lasting injury roll. Leave the unit on the board face down, turning it over if needed. It counts as a casualty and can never gain readiness or act while in this state.

**Related rules** — [Casualty removal](appendix-a-glossary.md#t.casualty) · [Readiness](appendix-a-glossary.md#t.readiness) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Retained objective](appendix-a-glossary.md#r.retained_objective) · [Retained casualty](appendix-a-glossary.md#t.retained_casualty)

`m.scenario_retain_casualty` · Source pp. 25, 390

<a id="m.scenario_drag_casualty"></a>

#### Move a retained casualty with the acting unit

**When** — During an activation in the casualty-collection scenario.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A downed casualty remains on the board under this scenario’s removal exception.

**Choice** — A standing unit may spend both action slots to drag the casualty.

**Result** — Move the actor and the casualty together up to the actor’s movement allowance.

**Exceptions and limits**

- No numerical starting distance for the drag is specified. The separate scoring action does require contact.

**Related rules** — [Casualty removal](appendix-a-glossary.md#t.casualty) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Double action](appendix-a-glossary.md#t.double_action) · [Retained objective](appendix-a-glossary.md#r.retained_objective) · [Retained casualty](appendix-a-glossary.md#t.retained_casualty)

`m.scenario_drag_casualty` · Source pp. 25, 390

<a id="m.scenario_score_casualty"></a>

#### Score from contact with a retained casualty

**When** — During an attacking unit’s activation in the casualty-collection scenario.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker’s base touches the downed casualty.

**Choice** — A standing attacker may spend both action slots to score from the casualty.

**Result** — Give the attacking side one scoring token. Immediately test the casualty’s resistance. Success leaves it on the board, while failure removes it. In either listed campaign format, an attacking unit that generates a token earns 1 experience.

**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Resistance](appendix-a-glossary.md#t.resistance) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Retained objective](appendix-a-glossary.md#r.retained_objective) · [Retained casualty](appendix-a-glossary.md#t.retained_casualty)

`m.scenario_score_casualty` · Source pp. 25, 390

<a id="m.offering_reserve"></a>

#### Bring in a random defender from round two onward

**When** — In the final phase of round two and each later round.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The offering contest applies.

**Result** — Draw one random unit from the remaining defender reserve and place it under the ordinary arrival rules. An empty reserve sends nobody.

**Related rules** — [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Select a fixed attack crew and reserve the remaining defenders](06-encounters.md#m.offering_setup)

`m.offering_reserve` · Source pp. 327, 390

<a id="m.offering_result"></a>

#### Separate the round boundary that ends play from the boundary that awards victory

**When** — Check presence at each round start and check the time limit at the end of round nine.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The offering contest applies.

**Result** — End on reaching the time limit or when exactly one side has units present at a round start. The attacker wins with five or more tokens at settlement or if a round has ended with only attacking units left. Otherwise the defender wins. Record an attacker-only round end so its result survives the change of round.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Score from contact with a retained casualty](06-encounters.md#m.scenario_score_casualty) · [Leave a removed unit available as an objective](06-encounters.md#m.scenario_retain_casualty) · [Objective points](appendix-a-glossary.md#t.mission_score)

`m.offering_result` · Source pp. 390

<a id="m.offering_experience"></a>

#### Credit participation and successful token generation

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The offering contest applies.

**Result** — Award one experience for participation and one to an attacking unit that generated a token. The bonus identifies the unit that qualifies and specifies no multiplier for repeated actions.

**Related rules** — [Score from contact with a retained casualty](06-encounters.md#m.scenario_score_casualty) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.offering_experience` · Source pp. 390

<a id="m.offering_resources"></a>

#### Settle late-phase casualty rations and optional victory salvage

**When** — During late-phase settlement in the associated campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The encounter uses late-phase casualty and victory rewards.

**Result** — Award each side one ration per enemy casualty it caused in the late phase. Offer the victor one salvage roll in the same phase. The listed amounts add no currency or standing. Resolve other encounter rewards separately.

**Related rules** — [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Salvage roll](appendix-a-glossary.md#t.salvage_entitlement)

`m.offering_resources` · Source pp. 390, 395, 397, 399, 400, 401, 403

<a id="m.compulsory_setup"></a>

#### Draw crews for the compulsory-movement encounter

**When** — During normal setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each side can choose two tactical cards.

**Check** — Each side rolls D3+7 and draws the resulting number of eligible units.

**Result** — Use ordinary setup and deployment for the chosen type of board. The cheaper starting crew may draw one additional random tactical card for every full 100 currency difference.

**Exceptions and limits**

- The text gives no reduced-deck rule for an eligible roster that is smaller than the rolled crew size.

| Field | Value |
| --- | --- |
| crew constant | 7 |
| crew die sides | 3 |
| base cards | 2 |
| bonus value step | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Draw a crew](06-encounters.md#m.crew_sample) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board)

`m.compulsory_setup` · Source pp. 325, 326, 327, 391

<a id="m.compulsory_ranged"></a>

#### Apply the ranged penalty and check a declared ranged action

**When** — For a ranged hit check or just after a ranged attack action is declared.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test resolve after declaration of a ranged attack action.

**Result** — All ranged attacks take a further −2 to hit alongside other modifiers. A successful declaration check permits the action. Failure spends the action without making the attack.

**Exceptions and limits**

- The hit penalty applies to all ranged attacks. The separate resolve gate specifies a declared ranged attack action.

| Field | Value |
| --- | --- |
| hit adjustment | -2 |
| failed check consumes action | Yes |


**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Resolve](appendix-a-glossary.md#t.resolve) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy)

`m.compulsory_ranged` · Source pp. 7, 391

<a id="m.compulsory_activation"></a>

#### Check compulsory movement at unit activation

**When** — Whenever a unit activates.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — At totals 10–13 use the printed options against the nearest enemy: charge if possible or spend both actions approaching as closely as possible.

**Check** — Roll 2D6 and add the unit’s strength.

**Result** — Below 10 continue normally. At 14 or more charge and attack the closest other unit, whether friendly or opposing. If no unit is within charge range, roll one injury die for the activating unit and apply it.

**Exceptions and limits**

- At 14+ apply the specific all-sides target rule. The source does not choose among equally near candidates or reconcile an unreachable nearest unit with someone farther who is reachable. At 10–13 it gives no replacement if there is no enemy.

| Field | Value |
| --- | --- |
| dice | 2 |
| die sides | 6 |
| approach threshold | 10 |
| any unit threshold | 14 |
| approach actions | 2 |
| no charge injury dice | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Close into contact](01-battle.md#m.charge_in) · [Measure a distance](01-battle.md#m.distance) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Strength](appendix-a-glossary.md#t.strength) · [Activation](appendix-a-glossary.md#t.activation)

`m.compulsory_activation` · Source pp. 47, 48, 391

<a id="m.compulsory_end"></a>

#### Award sole board presence at round start

**When** — At the start of each round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Result** — If exactly one side has units on the board, that side wins. With both sides present or both absent, the specified ending does not trigger.

| Field | Value |
| --- | --- |
| remaining sides for end | 1 |


**Related rules** — [Award the counter finish or sole presence at round start](06-encounters.md#m.counter_end) · [Round](appendix-a-glossary.md#t.round) · [Battle](appendix-a-glossary.md#t.battle)

`m.compulsory_end` · Source pp. 391

**Procedures specified elsewhere**

[Allocate cards by encounter role and crew value](06-encounters.md#m.tile_ranked_cards) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles) · [Award participation experience](06-encounters.md#m.spreading_area_experience)

<a id="topic-392"></a>

## Two multiplayer encounter formats

With more than two participants, identify the sides involved in each choice or check. A single event can affect turn order, hostility or rewards for several participants.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Commander meeting](appendix-c-encounters.md#commander-meeting) | 392 | Only the commanders begin ready. Nearby gunfire can alert other units, and an attacked unit can become ready directly. The sole remaining side still needs a commander present who is not incapacitated. |
| [Deputy contest](appendix-c-encounters.md#deputy-contest) | 393 | Each side fields a deputy. Injury results change and equipment restrictions relax over successive rounds. One remaining deputy ends play immediately. If all are removed, check at round end for a draw. |

### Specification

<a id="m.conference_setup"></a>

#### Start with one commander ready per crew

**When** — During standard board setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the multiplayer commander meeting.

**Choice** — Include the commander and randomly draw the rest. Shuffle each side’s own deck and draw two cards.

**Check** — Roll D3 and add five for the number of other crew members.

**Result** — Only the commanders receive readiness at the outset. Other units can acquire readiness through the alert procedure.

**Related rules** — [Alert nearby inactive units](06-encounters.md#m.parley_alert) · [Commander](appendix-a-glossary.md#t.commander) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.conference_setup` · Source pp. 392

<a id="m.conference_deploy"></a>

#### Deploy all commanders before other meeting participants

**When** — Before the meeting begins.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the multiplayer commander meeting.

**Choice** — Place commanders in priority order within six inches of the centre. Then take turns placing other units.

**Result** — Every subsequent placement needs at least twelve inches to every commander and at least six inches to every unit already in play, including allies.

**Related rules** — [Commander](appendix-a-glossary.md#t.commander) · [Start with one commander ready per crew](06-encounters.md#m.conference_setup) · [Position](appendix-a-glossary.md#t.position)

`m.conference_deploy` · Source pp. 392

<a id="m.parley_alert"></a>

#### Alert nearby inactive units

**When** — When a shooting action occurs in the negotiation scenario.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is other than the acting unit, lacks readiness and lies within 12 inches of the shooting unit. Only commanders start ready in this scenario.

**Choice** — The unit may attempt a test.

**Check** — Test reasoning.

**Result** — Success readies this unit immediately.

**Exceptions and limits**

- Silent attacks skip the noise test. Surviving targets of a ranged hit or of a contact attack become ready independently of the noise test.

**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Activation](appendix-a-glossary.md#t.activation) · [Readiness](appendix-a-glossary.md#t.readiness) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.parley_alert` · Source pp. 392

<a id="m.parley_reposition"></a>

#### Move an unaware unit

**When** — During the final phase of the negotiation scenario.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — One of the participant’s units lacks a ready marker.

**Choice** — The participant may move the unit 6 inches in any direction.

**Result** — Update its position.

**Related rules** — [Alert nearby inactive units](06-encounters.md#m.parley_alert) · [Round](appendix-a-glossary.md#t.round)

`m.parley_reposition` · Source pp. 392

<a id="m.multiplayer_moderator"></a>

#### Select encounter-specific moderator interventions

**When** — During setup or at the indicated later opportunity.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — A moderator elects to intervene in a listed multiplayer encounter.

**Choice** — At the meeting a moderator may add a crew with its commander present or send a reserve crew to apprehend commanders. In the deputy contest the moderator may lay out the arena and its hazards.

**Result** — Use the normal reserve procedure for a later meeting intervention. In the deputy contest additional pits, traps, passages or other features can enter during the final phase. The source leaves their selection and layout to the moderator.

*Optional rule.*

**Related rules** — [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Board](appendix-a-glossary.md#t.board) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

`m.multiplayer_moderator` · Source pp. 392, 393

<a id="m.conference_result"></a>

#### Test sole board presence and the remaining commander

**When** — At the end of a round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Use the multiplayer commander meeting.

**Result** — If exactly one side still has units, end immediately. That side wins only if its commander is on the board and is not incapacitated. Otherwise everyone draws. The ending clause omits a simultaneous empty board.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Commander](appendix-a-glossary.md#t.commander) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Battle](appendix-a-glossary.md#t.battle)

`m.conference_result` · Source pp. 392

<a id="m.conference_experience"></a>

#### Pay participation, casualty and last-commander experience

**When** — After a campaign meeting.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the multiplayer commander meeting.

**Check** — Roll D6 for the last commander on the board.

**Result** — Add one experience for participating, one per opposing unit personally removed as a casualty, and the D6 bonus for the qualifying commander.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Commander](appendix-a-glossary.md#t.commander)

`m.conference_experience` · Source pp. 392

<a id="m.conference_standing"></a>

#### Award attendance and commander-related standing

**When** — After a campaign meeting.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the multiplayer commander meeting.

**Result** — Give one standing for attendance. Give two more if any member removed an opposing commander, and another three if the side had the last commander standing.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Commander](appendix-a-glossary.md#t.commander)

`m.conference_standing` · Source pp. 392

<a id="m.arena_setup"></a>

#### Field one deputy from each side

**When** — During ordinary board setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the multiplayer deputy contest.

**Choice** — Each player chooses a deputy and may select one card from their own deck.

**Check** — An enclosed small board is an alternative. A maximum of twenty-four inches per side is advisory.

**Result** — Take turns placing deputies against board edges, maintaining at least twelve inches to each previously placed deputy.

**Related rules** — [Deputy](appendix-a-glossary.md#t.deputy) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Board](appendix-a-glossary.md#t.board) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.arena_setup` · Source pp. 393

<a id="m.arena_result"></a>

#### End immediately for one remaining deputy or later for none

**When** — Check board presence during play and at the round boundary.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Use the multiplayer deputy contest.

**Result** — A sole remaining deputy wins for their side immediately. If every deputy is a casualty at round end, end in a draw. If nobody remains at settlement, all participants draw.

**Related rules** — [Casualty removal](appendix-a-glossary.md#t.casualty) · [Deputy](appendix-a-glossary.md#t.deputy) · [Battle](appendix-a-glossary.md#t.battle)

`m.arena_result` · Source pp. 393

<a id="m.arena_injury"></a>

#### Replace two injury-die outcomes in the deputy contest

**When** — When interpreting injury dice, before applying their effects.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the multiplayer deputy contest.

**Result** — Ignore original minor-injury faces. Treat each original incapacitation face as a minor injury. Direct casualty faces still apply. The finishing action against an incapacitated opponent is unavailable.

**Related rules** — [Injury die](appendix-a-glossary.md#t.injury_die) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.arena_injury` · Source pp. 393

<a id="m.arena_item"></a>

#### Lift equipment restrictions in three round bands

**When** — Before using an item during the contest.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the multiplayer deputy contest.

**Result** — Rounds one and two prohibit ranged items and throwable explosives. Rounds three and four prohibit cumbersome ranged items and throwable explosives. From round five the scenario imposes no item restriction.

**Related rules** — [Ranged item](appendix-a-glossary.md#t.ranged_item) · [Item category](appendix-a-glossary.md#t.item_category) · [Round](appendix-a-glossary.md#t.round)

`m.arena_item` · Source pp. 393

<a id="m.arena_awards"></a>

#### Settle currency, experience and standing for the deputy contest

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the multiplayer deputy contest.

**Check** — The winner receives five times D6 per opposing participant and an additional D3 experience.

**Result** — Each participant gains one experience, plus one per enemy personally removed. Attending sides gain one standing, survival to round six adds two, and victory adds four. The text does not specify whether to share or repeat the D6 across opponents.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [End immediately for one remaining deputy or later for none](06-encounters.md#m.arena_result) · [Currency](appendix-a-glossary.md#t.currency) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.arena_awards` · Source pp. 393

<a id="topic-394"></a>

## Six campaign-linked multiplayer encounter formats

These multiplayer encounters attach campaign consequences to shared objectives. Resolve each participant’s position and eligibility before assigning individual rewards.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Surrounded groups](appendix-c-encounters.md#surrounded-groups) | 394–396 | Independent units enter in waves and pursue the crews. Sole remaining presence wins. If several crews finish round nine, compare how many independent units each removed. |
| [Transferred host](appendix-c-encounters.md#transferred-host) | 396–397 | An entity can reveal itself in a host and move between hosts. Credit casualties to the controlling participant and score removal of the entity itself. Use on-board numbers to break a points tie. |
| [Lowest cost crew](appendix-c-encounters.md#lowest-cost-crew) | 398–399 | Each side fields its three least expensive units, with their regular equipment stored away. They recover weapons from marked sites or fallen carriers and compete to be the last crew present. |
| [Structure collapse](appendix-c-encounters.md#structure-collapse) | 400 | Damage a central structure, then escape the spreading collapse. To win on escape count, a side must also have damaged the structure. Compare damage when escape counts tie. |
| [Advance units](appendix-c-encounters.md#advance-units) | 401 | Each side begins with one scout. Later arrivals need a friendly unit nearby and cover from enemy sight. At the end, compare units on board, then enemy units incapacitated or removed. |
| [Terminal evacuation](appendix-c-encounters.md#terminal-evacuation) | 402–403 | The arena becomes more dangerous while crews await a transport. Passengers contest the decision to depart. On departure, compare passengers aboard, then survivors still on the board. |

### Specification

<a id="m.multiparticipant_setup_option"></a>

#### Adjust multiplayer setup for unequal roster strength

**When** — While organizing a multiplayer encounter.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator elects to adapt the encounter to relative roster strengths.

**Choice** — Assess the sides and select one or more setup adjustments as appropriate.

**Result** — The moderator may place stronger sides in exposed positions or farther from an objective. Another option is to require random crew selection for the stronger sides while allowing weaker sides to choose their crews. These examples leave selection of the adjustment and the assessment of relative strength to the moderator.

*Optional rule.*

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.multiparticipant_setup_option` · Source pp. 394

<a id="m.surrounded_setup"></a>

#### Deal small crews and count the independent units

**When** — During ordinary board setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The surrounded-crew encounter applies.

**Choice** — Randomly deal each participant’s starting crew.

**Check** — Roll one D3 per participant for their crew size.

**Result** — Start with three independent pursuit units per ordinary unit. Use the profile parameters and the unarmed attack profile. Whenever able, pursuit units must apply the three listed skills. Treat them as units for other rules.

**profile**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 5 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 4 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 9 |
| [Composure](appendix-a-glossary.md#t.composure) | 4 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 10 |


**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Activate independent units in rotation](06-encounters.md#m.external_schedule) · [Resolve compulsory pursuit](06-encounters.md#m.external_pursuit) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression)

`m.surrounded_setup` · Source pp. 395

<a id="m.surrounded_placement"></a>

#### Use centre and edge placement bands in sequence

**When** — First deploy crews, then deploy the independent units.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The surrounded-crew encounter applies.

**Choice** — The player with priority begins each sequence. Deploy one entire crew per turn, then alternate placement of the independent units.

**Result** — Crews must deploy within twelve inches of centre. Initial independent units go within six inches of an edge. Later arrivals use the same edge band and must be more than one inch from each deployed unit.

**Related rules** — [Deal small crews and count the independent units](06-encounters.md#m.surrounded_setup) · [Add a fresh group before independent activations](06-encounters.md#m.surrounded_arrivals) · [Position](appendix-a-glossary.md#t.position)

`m.surrounded_placement` · Source pp. 395

<a id="m.external_schedule"></a>

#### Activate independent units in rotation

**When** — In the final phase of a scenario using compulsory pursuit units.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — There are such independent units on the board.

**Result** — Starting with the participant holding priority, alternate taking control of one independent unit at a time for its activation. These units activate only in this phase.

**Exceptions and limits**

- Available skills on this profile are compulsory whenever usable.

**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Activation](appendix-a-glossary.md#t.activation) · [Round](appendix-a-glossary.md#t.round)

`m.external_schedule` · Source pp. 395, 406

<a id="m.external_pursuit"></a>

#### Resolve compulsory pursuit

**When** — When controlling a compulsory pursuit unit.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — The unit is resolving its final-phase activation.

**Result** — Charge a participant’s unit if possible. If already engaged, spend actions fighting. If neither applies, move towards the nearest participant’s unit.

**Related rules** — [Activate independent units in rotation](06-encounters.md#m.external_schedule) · [Unit](appendix-a-glossary.md#t.unit) · [Action](appendix-a-glossary.md#t.action)

`m.external_pursuit` · Source pp. 395, 406

<a id="m.external_end"></a>

#### End the timed survival scenario

**When** — At start of each round or at end of round 9.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Use the scenario with independent pursuit units and a nine-round limit.

**Result** — End at round start if exactly one side still has units present. Otherwise end after round 9. A sole remaining side wins. Otherwise compare the numbers of pursuit units each side removed as casualties.

**Exceptions and limits**

- The page supplies no further tiebreaker for equal removal counts.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Activate independent units in rotation](06-encounters.md#m.external_schedule) · [Scenario](appendix-a-glossary.md#t.scenario) · [Round](appendix-a-glossary.md#t.round)

`m.external_end` · Source pp. 395

<a id="m.surrounded_arrivals"></a>

#### Add a fresh group before independent activations

**When** — At the beginning of each final phase, before activating pursuit units.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The surrounded-crew encounter applies.

**Choice** — Beginning with priority, take turns placing the new units.

**Check** — Roll D3 and add three for the arriving group.

**Result** — Apply the arrival placement limits. New arrivals may activate in the current phase. Record removals caused by each side for the encounter tiebreaker.

**Related rules** — [Use centre and edge placement bands in sequence](06-encounters.md#m.surrounded_placement) · [Activate independent units in rotation](06-encounters.md#m.external_schedule) · [End the timed survival scenario](06-encounters.md#m.external_end)

`m.surrounded_arrivals` · Source pp. 395

<a id="m.surrounded_cards"></a>

#### Assign lowest-value draws and identify the referenced defender

**When** — Before play.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The surrounded-crew encounter applies.

**Choice** — Each participant tied for lowest total crew value may draw one additional random card. The defender may choose two cards.

**Result** — The encounter specifies no defender assignment. If the table has not identified a defender, resolve the low-value allowance and leave the two chosen cards unassigned.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.surrounded_cards` · Source pp. 395

<a id="m.surrounded_experience"></a>

#### Pay additional experience to units still present

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The surrounded-crew encounter applies.

**Check** — Roll a D3 for each unit remaining on the board.

**Result** — Give one experience per participant unit, adding the D3 only for a unit still on the battlefield.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [End the timed survival scenario](06-encounters.md#m.external_end)

`m.surrounded_experience` · Source pp. 395

<a id="m.surrounded_standing"></a>

#### Award standing separately to each side still present

**When** — During campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The surrounded-crew encounter applies.

**Check** — Roll D3 for each side that still has units on the board.

**Result** — Increase that side’s standing by its roll. A side without board presence receives zero.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [End the timed survival scenario](06-encounters.md#m.external_end)

`m.surrounded_standing` · Source pp. 396

<a id="m.transfer_encounter_cards"></a>

#### Assign selected cards and the lowest-rating bonus

**When** — During tactical card selection in the host-transfer encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each participant may choose two tactical cards. Each participant tied for the lowest total crew rating may also take one random card.

**Check** — Compare all starting crew ratings simultaneously.

**Result** — The random allowance is one regardless of the size of the rating gap. All participants qualify when all ratings are equal.

| Field | Value |
| --- | --- |
| chosen cards each | 2 |
| optional lowest bonus | 1 |


**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Deal the host-transfer crews and prepare the board](06-encounters.md#m.transfer_encounter_setup)

`m.transfer_encounter_cards` · Source pp. 396

<a id="m.transfer_encounter_setup"></a>

#### Deal the host-transfer crews and prepare the board

**When** — At host-transfer encounter setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Each participant draws six random eligible units using the standard crew selection method.

**Result** — Use the normal board setup for the chosen format. Determine the initial hidden host before normal deployment.

**Exceptions and limits**

- Page 396 refers to the ordinary deployment procedure. The zones in that reference describe two opposing sides; it does not assign additional zones to a third or later participant.

| Field | Value |
| --- | --- |
| random crew size per participant | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Draw a crew](06-encounters.md#m.crew_sample) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Privately identify the initial host](06-encounters.md#m.transfer_initial_host)

`m.transfer_encounter_setup` · Source pp. 325, 326, 327, 396

<a id="m.transfer_initial_host"></a>

#### Privately identify the initial host

**When** — At the start of the battle, before deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Each participant rolls a D6. Resolve a tie for the lowest roll by rolling again among the tied participants. The unique lowest roller shuffles their own crew cards and draws one at random.

**Result** — Record the drawn unit as the concealed host. It has not yet acquired the manifested profile. Advance to the final-phase check for its first manifestation.

| Field | Value |
| --- | --- |
| initial die | D6 |
| winning roll | lowest |
| random hosts | 1 |


**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Reveal or transfer the host effect at a final phase](06-encounters.md#m.transfer_first_manifestation) · [Apply the transferable host profile](06-encounters.md#m.manifested_host_profile) · [Current host](appendix-a-glossary.md#r.current_host) · [Host effect](appendix-a-glossary.md#t.host_effect)

`m.transfer_initial_host` · Source pp. 10, 396

<a id="m.transfer_first_manifestation"></a>

#### Reveal or transfer the host effect at a final phase

**When** — During every final phase while the occupied unit still harbours the entity.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — The participant controlling the current host rolls D6. On 1–4 leave the state unchanged. On 5–6 apply the first manifestation, or transfer an already manifested effect.

**Result** — First manifestation applies the shared host profile in place without changing hosts or imposing instability. Later transfers choose the nearest eligible other standing unit and impose instability on the prior host. Resolve damage-triggered transfers and removal tests under the shared departure procedure.

**Exceptions and limits**

- The two-candidate distance tie and the absence of further tie or no-candidate procedures are retained in the shared transfer rule.

| Field | Value |
| --- | --- |
| threshold | 5 |
| first manifestation changes host | No |


**Related rules** — [Privately identify the initial host](06-encounters.md#m.transfer_initial_host) · [Apply the transferable host profile](06-encounters.md#m.manifested_host_profile) · [Transfer or remove an occupying entity](06-encounters.md#m.manifested_host_exit) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Current host](appendix-a-glossary.md#r.current_host) · [Host effect](appendix-a-glossary.md#t.host_effect)

`m.transfer_first_manifestation` · Source pp. 396

<a id="m.manifested_host_exit"></a>

#### Transfer or remove an occupying entity

**When** — At final phase or when the occupied unit is incapacitated or removed by a qualifying attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — At a final phase a manifested entity moves on 5+ on D6. For a qualifying incapacitation or removal from a contact-tagged item or finishing action, roll D6. On 5+ remove the entity, otherwise transfer it. A qualifying ranged outcome causes immediate transfer without that roll.

**Result** — On transfer choose the nearest other standing unit, and apply instability to the former host. Break an equal distance between two standing candidates with D6.

**Exceptions and limits**

- The source does not supply a destination when there is no other standing unit or a procedure for more than two equally nearest candidates.

| Field | Value |
| --- | --- |
| final phase transfer threshold | 5 |
| contact removal threshold | 5 |
| nearest tie die sides | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Apply the transferable host profile](06-encounters.md#m.manifested_host_profile) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Condition](appendix-a-glossary.md#t.condition) · [Current host](appendix-a-glossary.md#r.current_host) · [Host effect](appendix-a-glossary.md#t.host_effect)

`m.manifested_host_exit` · Source pp. 396

<a id="m.manifested_host_profile"></a>

#### Apply the transferable host profile

**When** — While the entity occupies a unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Improve strength, movement, attack count and resolve by three. The unit always passes composure checks, cannot be suppressed and cannot use carried ranged items. It gains unlicensed ability use and a once-per-activation ability producing a strength 2, damage 1 template attack with burning and no penetration modifier. Treat ability-risk totals 9–12 as the surge result.

| Field | Value |
| --- | --- |
| improved by | 3 |
| ability strength | 2 |
| ability damage | 1 |
| ability penetration | 0 |
| risk range for surge | 9, 12 |


**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve a control failure or surge](01-battle.md#m.ability_risk) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Strength](appendix-a-glossary.md#t.strength) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Resolve](appendix-a-glossary.md#t.resolve) · [Composure](appendix-a-glossary.md#t.composure) · [Burning condition](appendix-a-glossary.md#t.burning_condition) · [Current host](appendix-a-glossary.md#r.current_host) · [Host effect](appendix-a-glossary.md#t.host_effect)

`m.manifested_host_profile` · Source pp. 396

<a id="m.transfer_participant_score"></a>

#### Credit the controlling participant for enemy removals and credit removal of the entity

**When** — When a participant removes an enemy unit as a casualty or successfully removes the entity.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — For an ordinary enemy casualty, compare the credited participant with the current entity controller and the victim’s side. For successful entity removal, identify the participant responsible.

**Result** — Add one objective point for each qualifying enemy casualty to the controlling participant. Add six points to the participant whose qualifying removal test expels the entity. Keep separate credit for each qualifying event.

**Exceptions and limits**

- The casualty clause names the controlling participant. It does not require the host itself to cause the casualty. A change of host may change the scoring participant.

| Field | Value |
| --- | --- |
| controller enemy casualty | 1 |
| successful entity removal | 6 |


**Related rules** — [Objective points](appendix-a-glossary.md#t.mission_score) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Transfer or remove an occupying entity](06-encounters.md#m.manifested_host_exit) · [Reveal or transfer the host effect at a final phase](06-encounters.md#m.transfer_first_manifestation)

`m.transfer_participant_score` · Source pp. 396

<a id="m.transfer_result"></a>

#### Close the battle and break point ties by board presence

**When** — Immediately on the qualifying entity-removal ending, or at round end on side depletion.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Compare objective scores at battle end. Among the sides tied for highest, compare their remaining unit counts.

**Result** — Award victory to the highest scorer or, among equal highest scorers, to the one with more units still present. Removal of the entity ends the battle independently of remaining unit counts.

**Exceptions and limits**

- No further resolution is specified for equal remaining counts among tied scoring leaders. The round-end clause uses two-side wording in a multiplayer encounter. The immediate ending says the removal procedure was performed, while a failed test causes a transfer; it does not expressly say whether such an unsuccessful attempt ends play.

| Field | Value |
| --- | --- |
| first rank | objective points |
| tiebreak | remaining units among tied sides |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Objective points](appendix-a-glossary.md#t.mission_score) · [Credit the controlling participant for enemy removals and credit removal of the entity](06-encounters.md#m.transfer_participant_score) · [Transfer or remove an occupying entity](06-encounters.md#m.manifested_host_exit)

`m.transfer_result` · Source pp. 396, 397

<a id="m.transfer_experience"></a>

#### Pay individual host-encounter experience

**When** — During campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D3 for a unit that is possessed and still on the board at battle end. Roll D6 for the unit that destroyed the entity.

**Result** — Grant one experience for participation and add each separately earned roll. Use the shared late-phase ration and optional victory salvage rule and the shared victory-standing rule for side awards.

**Exceptions and limits**

- Earlier possession alone does not satisfy the printed present-tense possession condition. A transferred-away host instead has the prior-host condition.

| Field | Value |
| --- | --- |
| participation | 1 |
| current host remaining | D3 |
| entity destroyer | D6 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Close the battle and break point ties by board presence](06-encounters.md#m.transfer_result) · [Transfer or remove an occupying entity](06-encounters.md#m.manifested_host_exit) · [Settle late-phase casualty rations and optional victory salvage](06-encounters.md#m.offering_resources) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing)

`m.transfer_experience` · Source pp. 397

<a id="m.temporary_arms_setup"></a>

#### Set up the board and draw cards for low-rated crews

**When** — In pre-battle setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the chosen board format’s ordinary setup and deployment.

**Choice** — Each side may draw two random cards. Every side tied for the lowest total crew rating may draw one further random card.

**Result** — Compare the sum for each selected crew as a separate side, including all sides in a multiplayer game.

**Exceptions and limits**

- The extra draw is a single card, independent of the size of the gap. If all ratings tie, every side qualifies. Ordinary deployment on p327 principally describes two sides; p398 supplies no separate placement geometry for extra sides. The p394 moderator guidance permits balancing arrangements.

| Field | Value |
| --- | --- |
| base random max | 2 |
| extra random per lowest | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Build the tactical deck](06-encounters.md#m.card_deck) · [Select the three least expensive eligible units](06-encounters.md#m.temporary_arms_crew)

`m.temporary_arms_setup` · Source pp. 325, 327, 394, 398

<a id="m.temporary_arms_crew"></a>

#### Select the three least expensive eligible units

**When** — When selecting the starting crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the ordinary chosen-crew procedure, with three slots.

**Choice** — Choose the three members of lowest cost. If several units tie at the cutoff, select enough tied units to fill the crew after including all cheaper ones.

**Check** — Compare eligible individual costs when the crew is selected, before storing its normal equipment.

**Result** — Use exactly three qualifying eligible members for this side.

**Exceptions and limits**

- Normal ineligible members cannot be selected. The encounter supplies no replacement rule when fewer than three eligible members exist.

| Field | Value |
| --- | --- |
| chosen crew size | 3 |


**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Store normal equipment and temporarily grant three skills](06-encounters.md#m.temporary_arms_kit)

`m.temporary_arms_crew` · Source pp. 326, 398

<a id="m.temporary_arms_kit"></a>

#### Store normal equipment and temporarily grant three skills

**When** — Before the battle and for its duration.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — All participating units are subject to the encounter setup.

**Result** — Keep each unit’s normal weapons and other equipment safe in the roster stash. Begin on the board with none of them. Permit use of retrieved equipment regardless of the unit’s ordinary access restrictions. Grant the reduced-injury-pool, unarmed-resistance and pre-recovery skills where missing.

**Exceptions and limits**

- The temporary grants do not duplicate an existing skill. p91 grants two extra resistance only against unarmed enemy contact attacks. p92 handles a one-damage injury roll separately, and the recovery preparation depends on whether the unit already has minor injuries.

| Field | Value |
| --- | --- |
| temporary skills | [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool), [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense), [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) |


**Related rules** — [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Roster](appendix-a-glossary.md#t.roster) · [Unit](appendix-a-glossary.md#t.unit)

`m.temporary_arms_kit` · Source pp. 91, 92, 398

<a id="m.temporary_arms_sites"></a>

#### Alternate placement of two equipment sites per participant

**When** — After crew deployment and before round one.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The priority holder makes the first placement.

**Choice** — Take turns placing one unopened site until every participant has placed two.

**Check** — A proposed position must be more than ten inches from every unit and more than four inches from every previously placed site.

**Result** — Add a marker or container representing one random retrieval, with the same restrictions for each participant’s second placement.

**Exceptions and limits**

- Only the first participant is named for ordering. For more than two participants supply the subsequent turn order used at the table. Distances exactly ten and four fail the respective exclusions.

| Field | Value |
| --- | --- |
| per side | 2 |
| unit exclusion inches | 10 |
| other site exclusion inches | 4 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Use a once-per-activation action to collect an item](06-encounters.md#m.temporary_arms_pickup)

`m.temporary_arms_sites` · Source pp. 398

<a id="m.temporary_arms_pickup"></a>

#### Use a once-per-activation action to collect an item

**When** — During an eligible unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The active unit touches a qualifying site or recorded drop and can take the once-per-activation collection action.

**Choice** — Take the once-per-activation action to collect the item.

**Check** — Roll two D6 only for an unopened site.

**Result** — Remove an unopened site and give the unit one item from the table. A dropped marker instead gives the unit the item previously recorded there, without another generation roll.

**Exceptions and limits**

- Other units may collect dropped items. Nothing in the pickup rule restores depleted supply.

| Field | Value |
| --- | --- |
| basic action cost | 1 |


**Related rules** — [Determine a retrieved item and its allowed profiles](06-encounters.md#m.temporary_arms_table) · [Leave a recorded item where its carrier is removed](06-encounters.md#m.temporary_arms_drop) · [Action](appendix-a-glossary.md#t.action) · [Objective container](appendix-a-glossary.md#t.objective_container)

`m.temporary_arms_pickup` · Source pp. 398

<a id="m.temporary_arms_drop"></a>

#### Leave a recorded item where its carrier is removed

**When** — When a carrier becomes a casualty.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The carrier has a retrieved item.

**Result** — Record its item and place a marker at the carrier’s casualty position so another unit can pick up the same item. Preserve the recorded item data and existing supply state.

**Exceptions and limits**

- A carrier without a retrieved item leaves no equipment marker. The text describes a single carried weapon and does not prescribe the arrangement of drops if a unit has acquired several. The source’s suggestion of using physical models does not alter the rules.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Use a once-per-activation action to collect an item](06-encounters.md#m.temporary_arms_pickup) · [Apply automatic supply failure after using retrieved equipment](06-encounters.md#m.temporary_arms_supply) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.temporary_arms_drop` · Source pp. 398

<a id="m.temporary_arms_supply"></a>

#### Apply automatic supply failure after using retrieved equipment

**When** — After the retrieved item has been used.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The item was acquired under the encounter rules.

**Result** — Record a failed supply check after use without regard to the supply die, including when it did not show an alert. For an item with a supply characteristic use the normal depletion and reload procedures.

**Exceptions and limits**

- The clause includes every scavenged item by wording. Table totals eight through twelve are contact-only items with no supply value. How to reload or otherwise continue using these after the stated failure is not explained. Total five provides one item with two modes; ordinary shared-supply rules remain relevant.

| Field | Value |
| --- | --- |
| contact only totals | 8, 9, 10, 11, 12 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Determine a retrieved item and its allowed profiles](06-encounters.md#m.temporary_arms_table) · [Test item supply](01-battle.md#m.supply_check) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Roll the supply die](01-battle.md#m.shot_supply)

`m.temporary_arms_supply` · Source pp. 9, 20, 44, 398

<a id="m.temporary_arms_result"></a>

#### Determine the last side present or apply campaign affiliation

**When** — At the end of a round, then when scoring the concluded battle.  
**Actor** — [Scenario](appendix-a-glossary.md#t.scenario)

**Applies when** — Track on-board unit counts for all participating sides.

**Check** — The ordinary end condition is exactly one side still on the board.

**Result** — Award the sole remaining side victory. If play ended by some other means with multiple sides still present, the changing-resource campaign uses current affiliation advantage; otherwise the result is a draw. With no remaining side, draw if play has otherwise concluded.

**Exceptions and limits**

- The victory fallback does not introduce a second automatic ending. The rule names a single advantaged winner and gives no procedure for multiple qualifying sides or a uniquely advantaged side already eliminated.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Round](appendix-a-glossary.md#t.round) · [Side](appendix-a-glossary.md#t.side)

`m.temporary_arms_result` · Source pp. 398, 399

<a id="m.temporary_arms_table"></a>

#### Determine a retrieved item and its allowed profiles

**When** — When first collecting an unopened equipment site.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The two dice are standard D6.

**Check** — Add both dice and look up the resulting integer from two to twelve inclusive.

**Result** — Grant one item using the profile or profiles under its table total in the parameters. Total five provides a single item with two ammunition modes. Ranged profile pairs give short then long values. Contact profiles give a modifier to the bearer’s strength; the entry with no strength or damage uses the linked injury substitution.

**Exceptions and limits**

- Use the base profile on the listed page, except for the two modes expressly included at total five. Totals six and seven link to contact selection because those ranged items allow one contact attack. A zero accuracy modifier, penetration, or strength addition represents an unmodified value. The total-ten item adds one to its contact accuracy roll.

**table by total**

| Entry | Profile page | Profiles |
| --- | --- | --- |
| 2 | 61 | (range inches = 20, 40 · accuracy modifiers = 0, -1 · strength = 4 · penetration = -1 · damage = 1 · supply target = 4 · traits = [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · max variable hit dice = 2) |
| 3 | 59 | (range = taper · accuracy modifiers = —, — · strength = 4 · penetration = -1 · damage = 1 · supply target = 5 · traits = [Place a tapered effect](01-battle.md#m.area_taper_place), [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply)) |
| 4 | 57 | (range inches = 8, 24 · accuracy modifiers = 1, 0 · strength = 3 · penetration = 0 · damage = 1 · supply target = 4 · traits = [Determine variable hit count](01-battle.md#m.shot_variable_hits) · max variable hit dice = 1) |
| 5 | 58 | (range inches = 8, 16 · accuracy modifiers = 1, 0 · strength = 4 · penetration = 0 · damage = 2 · supply target = 4 · traits = [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait)), (range inches = 4, 8 · accuracy modifiers = 2, 0 · strength = 2 · penetration = 0 · damage = 1 · supply target = 4 · traits = [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count)) |
| 6 | 55 | (range inches = 4, 12 · accuracy modifiers = 1, 0 · strength = 3 · penetration = 0 · damage = 1 · supply target = 4 · traits = [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Select contact attacks](01-battle.md#m.contact_select) · max variable hit dice = 1) |
| 7 | 56 | (range inches = 6, 12 · accuracy modifiers = 2, 0 · strength = 3 · penetration = 0 · damage = 1 · supply target = 4 · traits = [Restore supply without testing](01-battle.md#m.automatic_reload), [Select contact attacks](01-battle.md#m.contact_select)) |
| 8 | 64 | (range = contact · accuracy modifier = 0 · strength add = 1 · penetration = 0 · damage = 1 · supply target = — · traits = [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait)) |
| 9 | 65 | (range = contact · accuracy modifier = 0 · strength add = — · penetration = 0 · damage = — · supply target = — · traits = [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury)) |
| 10 | 65 | (range = contact · accuracy modifier = 1 · strength add = 0 · penetration = -1 · damage = 1 · supply target = — · traits = [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait)) |
| 11 | 64 | (range = contact · accuracy modifier = 0 · strength add = 2 · penetration = -2 · damage = 1 · supply target = — · traits = [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit)) |
| 12 | 64 | (range = contact · accuracy modifier = 0 · strength add = 4 · penetration = -4 · damage = 3 · supply target = — · traits = [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)) |


**Related rules** — [Place a tapered effect](01-battle.md#m.area_taper_place) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Select contact attacks](01-battle.md#m.contact_select) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply automatic supply failure after using retrieved equipment](06-encounters.md#m.temporary_arms_supply) · [Use a once-per-activation action to collect an item](06-encounters.md#m.temporary_arms_pickup)

`m.temporary_arms_table` · Source pp. 55, 56, 57, 58, 59, 61, 64, 65, 398

<a id="m.temporary_arms_sale"></a>

#### Sell the temporary items as one campaign reward

**When** — After the battle when settling eligible campaign currency.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side won in an ordinary campaign or the early phase of the changing-resource campaign.

**Choice** — The winning participant may sell the retrieved equipment.

**Check** — If the winner elects the sale, roll two D6 once for the entire sale.

**Result** — Add ten times the sum to the winner’s currency immediately. The temporary equipment is lost if it is not sold.

**Exceptions and limits**

- The original equipment remained in the stash. Late-phase resource awards instead give each side one ration per credited enemy casualty and offer the winner one salvage roll. No per-item sale payments are listed.

| Field | Value |
| --- | --- |
| sale d6 | 2 |
| multiplier | 10 |


**Related rules** — [Store normal equipment and temporarily grant three skills](06-encounters.md#m.temporary_arms_kit) · [Settle late-phase casualty rations and optional victory salvage](06-encounters.md#m.offering_resources) · [Currency](appendix-a-glossary.md#t.currency) · [Determine the last side present or apply campaign affiliation](06-encounters.md#m.temporary_arms_result)

`m.temporary_arms_sale` · Source pp. 399

<a id="m.temporary_arms_experience"></a>

#### Award experience for participation and end presence

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Evaluate each individual.

**Result** — Award one experience for participating and one further experience for remaining on the board at battle end.

**Exceptions and limits**

- The extra experience requires presence, not a win. The shared standing rule gives the victor D3 and subtracts one for every side whose collective morale failed.

| Field | Value |
| --- | --- |
| participation | 1 |
| present at end | 1 |


**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Determine the last side present or apply campaign affiliation](06-encounters.md#m.temporary_arms_result) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing)

`m.temporary_arms_experience` · Source pp. 399

<a id="m.collapse_setup"></a>

#### Place the shared structure and select six per side

**When** — During ordinary board setup and deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The structure-collapse encounter applies.

**Choice** — Use a large central terrain piece. On a walled board a structural support can represent it. Each side chooses six crew members and may select two cards.

**Result** — Each participant tied for the lowest total crew rating may draw one extra random card. The structure starts with resistance nine and ten reserve points.

**Related rules** — [Attack the central structure](06-encounters.md#m.structure_damage) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Central objective structure](appendix-a-glossary.md#t.mission_structure)

`m.collapse_setup` · Source pp. 400

<a id="m.structure_damage"></a>

#### Attack the central structure

**When** — When selecting a target in the expanding-collapse scenario.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The central structure remains on the board.

**Choice** — Select the structure as a contact or ranged target.

**Check** — Contact attacks hit automatically. Ranged attacks use normal resolution and may be declared only within 12 inches.

**Result** — Resolve against resistance 9 and an initial reserve of 10. Track damage for each side. Remove the structure when its reserve reaches zero.

**Related rules** — [Central objective structure](appendix-a-glossary.md#t.mission_structure) · [Objective damage credit](appendix-a-glossary.md#r.objective_damage_credit) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Resistance](appendix-a-glossary.md#t.resistance)

`m.structure_damage` · Source pp. 400

<a id="m.collapse_expand"></a>

#### Advance the impassable area

**When** — In each final phase after the structure is destroyed.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The objective structure has been removed.

**Check** — Roll an injury die for every unit removed by the advancing area.

**Result** — The first radius is 6 inches from the board centre. Add 6 inches in each later final phase. Mark the area impassable and remove every unit it covers.

**Exceptions and limits**

- A unit may escape off any edge after destruction. This counts as a removal but requires no lasting-injury roll.

**Related rules** — [Attack the central structure](06-encounters.md#m.structure_damage) · [Round](appendix-a-glossary.md#t.round) · [Injury die](appendix-a-glossary.md#t.injury_die)

`m.collapse_expand` · Source pp. 400

<a id="m.collapse_escape"></a>

#### Allow edge escape after structural destruction

**When** — Once the central structure has been destroyed.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The structure-collapse encounter applies.

**Choice** — A unit may move off through any board edge.

**Result** — Credit one escape to its side. Count it as a casualty, but skip its lasting-injury roll. This differs from being removed by the expanding hazard.

**Related rules** — [Advance the impassable area](06-encounters.md#m.collapse_expand) · [Compare escape counts and damage](06-encounters.md#m.collapse_victory) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.collapse_escape` · Source pp. 400

<a id="m.structure_shock"></a>

#### Test all units after structural damage

**When** — Each time the central structure suffers damage.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is on the board.

**Check** — Test the unit’s reflex.

**Result** — On failure the unit becomes suppressed. On an unmodified 1 suppress it and resolve a strength-3 hit.

**Exceptions and limits**

- Check for falling when suppression occurs within 1 inch of a ledge.

**Related rules** — [Attack the central structure](06-encounters.md#m.structure_damage) · [Profile](appendix-a-glossary.md#t.profile) · [Suppressed](appendix-a-glossary.md#t.suppressed)

`m.structure_shock` · Source pp. 400

<a id="m.collapse_end"></a>

#### Stop the collapse scenario

**When** — On full terrain loss or at a round boundary.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The expanding area covers the whole board, or exactly one side still has units present at the start of a round.

**Result** — End the battle on the first applicable trigger.

**Related rules** — [Advance the impassable area](06-encounters.md#m.collapse_expand) · [Round](appendix-a-glossary.md#t.round)

`m.collapse_end` · Source pp. 400

<a id="m.collapse_victory"></a>

#### Compare escape counts and damage

**When** — When the expanding-collapse scenario ends.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The scenario has ended.

**Result** — A side with the most escapes wins provided it dealt at least 1 damage to the structure. Tied escape counts use damage dealt as the next comparison. Award a draw if no winner is established.

**Exceptions and limits**

- The printed text gives no next-place promotion if a sole leader in escapes dealt zero damage.

**Related rules** — [Stop the collapse scenario](06-encounters.md#m.collapse_end) · [Objective damage credit](appendix-a-glossary.md#r.objective_damage_credit)

`m.collapse_victory` · Source pp. 400

<a id="m.collapse_experience"></a>

#### Award individual damage and escape experience

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The structure-collapse encounter applies.

**Result** — Grant one experience for participation, one for dealing any damage to the structure and one for a successful escape. Each criterion contributes once.

**Related rules** — [Attack the central structure](06-encounters.md#m.structure_damage) · [Allow edge escape after structural destruction](06-encounters.md#m.collapse_escape) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.collapse_experience` · Source pp. 400

<a id="m.collapse_standing"></a>

#### Combine victory, escape and morale standing changes

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The structure-collapse encounter applies.

**Check** — Roll D3 if this side won.

**Result** — A victory adds the D3. At least one successful escape earns another point for the side. Failed collective morale costs one point.

**Related rules** — [Compare escape counts and damage](06-encounters.md#m.collapse_victory) · [Allow edge escape after structural destruction](06-encounters.md#m.collapse_escape) · [Test collective morale](01-battle.md#m.side_morale_test) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.collapse_standing` · Source pp. 400

<a id="m.single_scout_cards"></a>

#### Allocate scout encounter cards by lowest crew rating

**When** — After selecting the starting crews.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each participant may choose two tactical cards. Each participant tied for the lowest total crew rating may draw one extra at random.

**Result** — Compare all participating crews together. Award eligibility for exactly one extra random draw to each minimum, including every participant if all values match.

| Field | Value |
| --- | --- |
| base choices | 2 |
| minimum value random max | 1 |


**Related rules** — [Allocate tactical cards](06-encounters.md#m.card_hand) · [Choose one eligible scout and hold the rest in reserve](06-encounters.md#m.single_scout_setup) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.single_scout_cards` · Source pp. 401

<a id="m.single_scout_setup"></a>

#### Choose one eligible scout and hold the rest in reserve

**When** — Before the multiplayer scout encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose one available roster member and its configuration.

**Result** — Use ordinary battlefield setup. The scout cannot be a commander or deputy and its reserve-points characteristic cannot exceed one. Keep the remaining available units as reinforcements. No crew unit deploys before the battle starts.

| Field | Value |
| --- | --- |
| crew size | 1 |
| max reserve rating | 1 |


**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Place and optionally activate a scout](06-encounters.md#m.single_scout_entry)

`m.single_scout_setup` · Source pp. 325, 326, 401

<a id="m.single_scout_entry"></a>

#### Place and optionally activate a scout

**When** — In the first turn after play has begun.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Starting with the priority holder, participants take turns placing their one scout. After placement the participant may immediately activate it for one repeatable or once-per-activation action.

**Result** — Place the scout anywhere outside base contact with every other unit and out of sight of every enemy. Give it readiness on placement. Declining the special immediate activation leaves it ready.

**Exceptions and limits**

- The special immediate activation permits a single action and excludes two-slot actions. The printed text fixes the first participant but supplies no distinct seat-order tiebreak for those who follow.

| Field | Value |
| --- | --- |
| max immediate actions | 1 |
| first actor | priority holder |


**Related rules** — [Choose one eligible scout and hold the rest in reserve](06-encounters.md#m.single_scout_setup) · [Determine visibility](01-battle.md#m.shot_sight) · [Restore activation eligibility](01-battle.md#m.ready_board) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Readiness](appendix-a-glossary.md#t.readiness)

`m.single_scout_entry` · Source pp. 401

<a id="m.single_scout_reserve"></a>

#### Bring a reinforcement to a concealed friendly position

**When** — At final-phase end in round two and every later round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Draw one eligible unit at random from the participant’s remaining pool. Use the ordinary D6 to determine who places it.

**Result** — Deploy within 2 inches of a friendly unit and outside every enemy’s line of sight. A side without a friendly on-board anchor or an available concealed position cannot deploy the drawn unit.

**Exceptions and limits**

- The text does not say whether an undeployable draw is returned to the reserve deck or lost. Use its explicit ban on visible locations to resolve the following sentence’s double negative. The encounter replaces the ordinary reserve location with its friendly-anchor placement.

| Field | Value |
| --- | --- |
| first round | 2 |
| arrivals per side | 1 |
| friend radius in | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose one eligible scout and hold the rest in reserve](06-encounters.md#m.single_scout_setup) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy) · [Determine visibility](01-battle.md#m.shot_sight) · [Measure a distance](01-battle.md#m.distance)

`m.single_scout_reserve` · Source pp. 327, 401

<a id="m.single_scout_end"></a>

#### Finish the tenth round or stop for sole presence and compare sides

**When** — At the end of each round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — Compare the number of on-board units for each side. Break a tie for most units by comparing the number of distinct enemy units each tied side incapacitated or removed as casualties.

**Result** — At round end with exactly one side present, or at the end of round ten regardless of presence, end the battle. The highest primary count wins, subject to the stated tiebreak.

**Exceptions and limits**

- A target incapacitated and later removed is one enemy unit for that side’s secondary count. If the tied sides still match, the text supplies no further tiebreak. All sides absent before round ten fails the sole-side test.
- During campaign settlement use the shared participation award, winning D3 standing and failed-morale penalty. In the late scarcity phase use the shared enemy-casualty ration and optional winner salvage rewards.

| Field | Value |
| --- | --- |
| last round | 10 |
| early remaining sides | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Bring a reinforcement to a concealed friendly position](06-encounters.md#m.single_scout_reserve) · [Award participation experience in either campaign mode](06-encounters.md#m.guided_experience) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing) · [Settle late-phase casualty rations and optional victory salvage](06-encounters.md#m.offering_resources) · [Battle](appendix-a-glossary.md#t.battle) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.single_scout_end` · Source pp. 401

<a id="m.final_transport_setup"></a>

#### Prepare crews, board and cards for the departing transport

**When** — During pre-battle setup.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Each participant chooses ten eligible units and two tactical cards. Use the ordinary board setup and deployment appropriate to the board type.

**Check** — Compare starting crew values for extra random draws.

**Result** — The lower starting crew value allows one additional random card for every full 100 currency difference from the opposing crew. Use the own-side deck and its normal selected configurations.

**Exceptions and limits**

- This multiplayer scenario refers to one opponent without picking a benchmark for three or more unequal values. Retain the ambiguity unless the participants specify opposing comparison values. Ordinary deployment uses opposing regions and provides no additional multiplayer partition here.

| Field | Value |
| --- | --- |
| crew size | 10 |
| base cards | 2 |
| crew value step | 100 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.final_transport_setup` · Source pp. 325, 326, 327, 402

<a id="m.final_transport_round"></a>

#### Apply cumulative round hazards and temporary bonuses

**When** — At the beginning of every round.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Each on-board unit makes a resolve check. From round four, roll a separate D6 for each unit suffering instability after these checks.

**Result** — Give instability on a failed check. Starting in round four, improve one rating for this round: on 1 strength by two; on 2 movement by two inches; on 3 attack count by one; on 4 reflex by one; on 5 resistance by two; on 6 attack count by three. From round seven also enable the burst from removed casualties.

**Exceptions and limits**

- The check still occurs in rounds four and seven onward. A successful check does not remove preexisting instability. Temporary bonuses are recalculated for the new round.

| Field | Value |
| --- | --- |
| bonus first round | 4 |
| burst first round | 7 |
| bonus faces | (strength, 2), (movement, 2), (attack count, 1), (reflex, 1), (resistance, 2), (attack count, 3) |


**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Apply the fixed host effect around a casualty](06-encounters.md#m.final_transport_burst) · [Resolve](appendix-a-glossary.md#t.resolve) · [Strength](appendix-a-glossary.md#t.strength) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Reflex](appendix-a-glossary.md#t.reflex) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Resistance](appendix-a-glossary.md#t.resistance)

`m.final_transport_round` · Source pp. 7, 22, 402

<a id="m.final_transport_burst"></a>

#### Apply the fixed host effect around a casualty

**When** — From round seven when an on-board unit becomes a casualty.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Before removing the casualty, centre a five-inch circular marker on it. Apply the manifested host effect to every unit whose base the marker touches. The encounter-specific host remains fixed to that unit.

**Exceptions and limits**

- The source does not resolve what happens if a touched unit is already occupied. Preserve the pre-removal placement sequence.

| Field | Value |
| --- | --- |
| diameter in | 5 |
| first round | 7 |
| host transfer | No |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Apply cumulative round hazards and temporary bonuses](06-encounters.md#m.final_transport_round) · [Keep each host effect fixed until removed](06-encounters.md#m.final_transport_host) · [Apply the transferable host profile](06-encounters.md#m.manifested_host_profile) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.final_transport_burst` · Source pp. 396, 402

<a id="m.final_transport_host"></a>

#### Keep each host effect fixed until removed

**When** — While a host effect from the transport encounter exists.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — For qualifying incapacitation or removal by a contact-tagged item or finishing action, roll D6 to test entity removal. A 5+ succeeds.

**Result** — Use the ordinary manifested host profile. End the effect when the entity is removed or the battle ends. Every transfer normally called for by the host rules is suppressed, including final-phase transfer and ranged-triggered transfer.

**Exceptions and limits**

- If the host itself has left the board without successful entity removal, the source gives no new destination. Do not award entity-removal credit for moving or removing the host alone.

| Field | Value |
| --- | --- |
| removal d6 min | 5 |
| transfers allowed | No |


**Related rules** — [Apply the transferable host profile](06-encounters.md#m.manifested_host_profile) · [Transfer or remove an occupying entity](06-encounters.md#m.manifested_host_exit) · [Apply the fixed host effect around a casualty](06-encounters.md#m.final_transport_burst) · [Award transport arrival and entity-removal experience](06-encounters.md#m.final_transport_experience) · [Current host](appendix-a-glossary.md#r.current_host) · [Host effect](appendix-a-glossary.md#t.host_effect)

`m.final_transport_host` · Source pp. 396, 402

<a id="m.final_transport_arrive"></a>

#### Test for arrival and position the transport entrance

**When** — In the final phase of round three and each later round until arrival.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Roll one D6. On 5+ place the entrance at board centre, roll a direction die and shift it 12 inches along the indicated direction.

**Result** — Use a marker or representative model for the same entrance. Adjust it to avoid touching impassable terrain. Its final position governs boarding and disembarking.

**Exceptions and limits**

- The source specifies clearance but no particular direction or distance for a necessary final adjustment.

| Field | Value |
| --- | --- |
| first round | 3 |
| arrival d6 min | 5 |
| scatter in | 12 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Embark or disembark a unit in contact with the entrance](06-encounters.md#m.final_transport_transfer) · [Measure a distance](01-battle.md#m.distance) · [Extraction transport](appendix-a-glossary.md#t.extraction_transport) · [Position](appendix-a-glossary.md#t.position)

`m.final_transport_arrive` · Source pp. 402

<a id="m.final_transport_transfer"></a>

#### Embark or disembark a unit in contact with the entrance

**When** — At the end of a unit’s movement for embarkation or the start of a round for disembarkation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The unit may embark when it ends movement touching the entrance. An embarked unit may disembark by being placed in contact at round start.

**Result** — An embarking unit leaves the battlefield and joins its side’s transport count. A disembarking unit returns to the board. Record movement between the locations so a unit cannot embark and disembark in the same round.

| Field | Value |
| --- | --- |
| same round return | No |


**Related rules** — [Test for arrival and position the transport entrance](06-encounters.md#m.final_transport_arrive) · [Determine who controls the departure choice](06-encounters.md#m.final_transport_control) · [Extraction transport](appendix-a-glossary.md#t.extraction_transport) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.final_transport_transfer` · Source pp. 402

<a id="m.final_transport_depart"></a>

#### Attempt launch with one passenger

**When** — During the final phase after settling control.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The controller may stay grounded or nominate one of its embarked units to attempt departure.

**Check** — The nominated unit makes a reasoning check.

**Result** — If the attempt succeeds, the transport leaves and the battle ends. A declined or failed attempt leaves the transport on the board. At most one unit attempts the check in that phase.

| Field | Value |
| --- | --- |
| attempts per final phase | 1 |


**Related rules** — [Determine who controls the departure choice](06-encounters.md#m.final_transport_control) · [End for departure or one side left on the board](06-encounters.md#m.final_transport_end) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Reasoning](appendix-a-glossary.md#t.reasoning)

`m.final_transport_depart` · Source pp. 7, 402

<a id="m.final_transport_control"></a>

#### Determine who controls the departure choice

**When** — In a final phase when at least one unit is embarked.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — If several participants have passengers, each rolls D6 and adds its own passenger count. Reroll tied totals with fresh D6 and the same counts.

**Result** — The highest adjusted result controls whether to try to launch or stay this round. When only one side has passengers no control contest is needed. A passenger-free side does not roll.

| Field | Value |
| --- | --- |
| control die sides | 6 |
| modifier per own passenger | 1 |


**Related rules** — [Embark or disembark a unit in contact with the entrance](06-encounters.md#m.final_transport_transfer) · [Attempt launch with one passenger](06-encounters.md#m.final_transport_depart) · [Participant](appendix-a-glossary.md#t.participant) · [Extraction transport](appendix-a-glossary.md#t.extraction_transport)

`m.final_transport_control` · Source pp. 402

<a id="m.final_transport_end"></a>

#### End for departure or one side left on the board

**When** — Immediately upon departure, or at round start with only one side represented on the battlefield.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Check** — On departure compare passenger counts. If multiple sides share the highest passenger count, compare their surviving units still on the battlefield.

**Result** — The highest passenger count wins, subject to the stated tiebreak. Embarked units are absent from the battlefield. Ending on round-start sole presence satisfies the termination rule even before the transport leaves.

**Exceptions and limits**

- The victory paragraph phrases the comparison at departure and gives no distinct winner for the pre-departure ending. It gives no further resolution after tied on-board survivor counts.

| Field | Value |
| --- | --- |
| sole side boundary | round start |
| tie metric | units surviving on board |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Attempt launch with one passenger](06-encounters.md#m.final_transport_depart) · [Embark or disembark a unit in contact with the entrance](06-encounters.md#m.final_transport_transfer) · [Battle](appendix-a-glossary.md#t.battle) · [Settle late-phase casualty rations and optional victory salvage](06-encounters.md#m.offering_resources)

`m.final_transport_end` · Source pp. 402, 403

<a id="m.final_transport_experience"></a>

#### Award transport arrival and entity-removal experience

**When** — At campaign settlement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D3 for a unit that made it to the transport. If it destroyed an occupying entity, roll a further D3 for the qualifying award.

**Result** — Add the applicable dice to that unit’s experience. A unit can collect both awards. No general participation experience is listed. The transport criterion measures reaching it rather than remaining aboard at the end.

**Exceptions and limits**

- The source awards D3 to a unit that destroys an entity and does not explicitly resolve repeated entity removals by the same unit.

| Field | Value |
| --- | --- |
| reaching die sides | 3 |
| removal die sides | 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Keep each host effect fixed until removed](06-encounters.md#m.final_transport_host) · [Embark or disembark a unit in contact with the entrance](06-encounters.md#m.final_transport_transfer) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.final_transport_experience` · Source pp. 403

<a id="m.final_transport_standing"></a>

#### Award standing for victory and transport presence

**When** — At campaign settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D6 for the victor and independently D3 for each side with any passengers aboard at battle end.

**Result** — Credit the applicable rolls to each side. Multiple passengers on the same side give one D3, and the victorious side can receive both components.

**Exceptions and limits**

- This encounter lists no loss for failed collective morale. Late scarcity rewards follow the shared enemy-casualty ration and optional victory salvage rule.

| Field | Value |
| --- | --- |
| victory die sides | 6 |
| passenger presence die sides | 3 |


**Related rules** — [End for departure or one side left on the board](06-encounters.md#m.final_transport_end) · [Settle late-phase casualty rations and optional victory salvage](06-encounters.md#m.offering_resources) · [Extraction transport](appendix-a-glossary.md#t.extraction_transport) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.final_transport_standing` · Source pp. 403

**Procedures specified elsewhere**

[Award participation experience in either campaign mode](06-encounters.md#m.guided_experience) · [Award victory standing and apply the morale penalty](06-encounters.md#m.witness_standing) · [Settle late-phase casualty rations and optional victory salvage](06-encounters.md#m.offering_resources)

<a id="topic-404"></a>

## Campaign-exit encounter

A departing roster faces a final encounter with its own exit and deadline. Track arrivals, access to transport and the moment the outcome becomes final.

| Encounter sequence | Source pp. | How play is decided |
| --- | --- | --- |
| [Roster retirement](appendix-c-encounters.md#roster-retirement) | 404–405 | The entire retiring roster attempts to reach a transport behind two locked gates. The first boarding starts a three-token deadline. A launch carrying any attacker wins. Either verdict ends the roster’s campaign. |

### Specification

<a id="m.exit_layout"></a>

#### Build an enclosed transport area across a twelve-inch approach

**When** — On an open board before deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the retiring-roster encounter.

**Choice** — Place a wall across the board twelve inches from the approach edge. Crossing requires one of its two initially locked gates. Put a control on each side of each gate. Ladders inside may reach the wall top.

**Result** — The defender places the transport over six inches from every edge and over twelve inches from the wall. Alternate other terrain. Only small obstacles may occupy the approach, and keep large structures outside twelve inches of the transport.

**Related rules** — [Set and operate the transport gates](06-encounters.md#m.exit_gates) · [Board](appendix-a-glossary.md#t.board) · [Extraction transport](appendix-a-glossary.md#t.extraction_transport)

`m.exit_layout` · Source pp. 404

<a id="m.exit_setup"></a>

#### Build the retirement encounter crews

**When** — At setup of the final campaign-exit encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The retiring side attacks. One or more participants or the campaign organizer may defend.

**Choice** — Use the entire attacking roster, including support members and those marked absent for injury.

**Result** — In two-player play the defender randomly draws ten units. In multiplayer play each defender randomly draws five. Reserve the remainder. Defenders deploy more than 12 inches from the approach and more than 3 inches from already deployed units. Attackers deploy within 3 inches of the approach edge.

**Exceptions and limits**

- From round 3 onward D3 defending reserves arrive each round until exhausted. The defending controller places them.

**Related rules** — [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Support member](appendix-a-glossary.md#t.support_member) · [Draw a crew](06-encounters.md#m.crew_sample) · [Bring reserves onto an edge](06-encounters.md#m.reserve_deploy)

`m.exit_setup` · Source pp. 404

<a id="m.exit_deployment"></a>

#### Place defending observers before the retiring crew

**When** — After choosing crews.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the retiring-roster encounter.

**Choice** — Place all initially deployed defenders first, then deploy the entire attacking roster.

**Result** — Keep each defender more than twelve inches from the approach road and more than three inches from all previously placed units. Attackers must start within three inches of the approach-side board edge. The attacking player may choose up to two cards.

**Related rules** — [Build the retirement encounter crews](06-encounters.md#m.exit_setup) · [Build an enclosed transport area across a twelve-inch approach](06-encounters.md#m.exit_layout) · [Tactical card](appendix-a-glossary.md#t.tactical_card)

`m.exit_deployment` · Source pp. 404

<a id="m.exit_gates"></a>

#### Set and operate the transport gates

**When** — During transport board setup and when attackers use a control.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Two separate gates begin locked, each with controls on both sides. Their wall is otherwise uncrossable.

**Choice** — Place the transport more than 6 inches from the edge and more than 12 inches from those walls. Only small obstacles may appear on the approach, and no large structure may be within 12 inches of the transport.

**Check** — Spend a once-per-activation action at the linked control and roll a D6 to open its gate.

**Result** — On 2+ open that gate without a reasoning check. On 1 that code fails permanently. Opening that gate now requires the once-per-activation action to force a locked passage.

**Exceptions and limits**

- The code result applies to the particular gate. Ladders may reach the wall top from the inside.

**Related rules** — [Extraction transport](appendix-a-glossary.md#t.extraction_transport) · [Access point](appendix-a-glossary.md#t.access_point) · [Access a door remotely](01-battle.md#m.door_remote) · [Force a locked passage](01-battle.md#m.door_force) · [Reasoning](appendix-a-glossary.md#t.reasoning)

`m.exit_gates` · Source pp. 404

<a id="m.exit_final_result"></a>

#### Close the retirement campaign

**When** — Immediately on departure, or at round end if either side has no units left on the board.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The retirement encounter is in play.

**Result** — A departure carrying at least one attacker gives the retiring side victory. Otherwise the defending side wins. End the retiring roster’s campaign in either case.

**Exceptions and limits**

- Defenders automatically pass their side morale tests. With allied defending rosters the terminal text uses two sides without defining a per-roster elimination check.

**Related rules** — [Advance the closure deadline](06-encounters.md#m.exit_deadline) · [Attempt launch authorization](06-encounters.md#m.exit_start_transport) · [Test collective morale](01-battle.md#m.side_morale_test) · [Roster](appendix-a-glossary.md#t.roster)

`m.exit_final_result` · Source pp. 404, 405

<a id="m.exit_arrivals"></a>

#### Bring defender reserves on from round three

**When** — At the end of the final phase of round three and each subsequent round while defenders remain in reserve.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the retiring-roster encounter.

**Check** — Roll D3 for the number of arrivals.

**Result** — Draw that many remaining defenders at random, or all that remain if fewer. The defending controller places them on a board edge more than six inches from enemy units. Stop when the reserve is exhausted.

**Related rules** — [Build the retirement encounter crews](06-encounters.md#m.exit_setup) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool)

`m.exit_arrivals` · Source pp. 327, 404

<a id="m.exit_board"></a>

#### Add a unit to the transport manifest

**When** — At the start of a final phase in the retirement encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An attacking unit is within 1 inch of the transport.

**Choice** — Its controller may board it, including an incapacitated unit.

**Result** — Move the unit to the boarded list. The first boarding starts the closure procedure.

**Related rules** — [Transport manifest](appendix-a-glossary.md#r.transport_manifest) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit)

`m.exit_board` · Source pp. 405

<a id="m.exit_start_transport"></a>

#### Attempt launch authorization

**When** — At the start of a round in the retirement encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An attacking unit is aboard.

**Choice** — The defender may pick one boarded attacker for the test.

**Check** — Make that unit’s reasoning check at −5. Add 1 for each full group of three additional friendly boarded units.

**Result** — On success power up the transport and schedule departure in this round’s final phase.

**Related rules** — [Transport manifest](appendix-a-glossary.md#r.transport_manifest) · [Add a unit to the transport manifest](06-encounters.md#m.exit_board) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.exit_start_transport` · Source pp. 405

<a id="m.exit_deadline"></a>

#### Advance the closure deadline

**When** — In each final phase from the first boarding onward, including that same round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The closure procedure has begun.

**Result** — Add one closure token. On the third, prohibit launch and redeploy all boarded attackers within 2 inches of the transport.

**Exceptions and limits**

- A scheduled launch and the third token can be due in the same final phase. The source gives no priority between them.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Add a unit to the transport manifest](06-encounters.md#m.exit_board) · [Attempt launch authorization](06-encounters.md#m.exit_start_transport) · [Transport manifest](appendix-a-glossary.md#r.transport_manifest)

`m.exit_deadline` · Source pp. 405

<a id="m.exit_defender_options"></a>

#### Assemble the defending side against a retiring roster

**When** — Before selecting the defending crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the retiring-roster encounter.

**Choice** — Field any number of allied defending rosters, or build one guard roster using an available roster list. The moderator or other players may control the defence.

**Result** — The retiring roster attacks regardless of how many defenders take part. The single-roster option can be assembled by the moderator or the defending players. The defender automatically succeeds at collective morale tests.

**Related rules** — [Build the retirement encounter crews](06-encounters.md#m.exit_setup) · [Close the retirement campaign](06-encounters.md#m.exit_final_result) · [Test collective morale](01-battle.md#m.side_morale_test) · [Roster](appendix-a-glossary.md#t.roster)

`m.exit_defender_options` · Source pp. 404, 405
