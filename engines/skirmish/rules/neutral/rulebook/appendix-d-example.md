# Appendix D · Worked battle

[Contents](README.md)

A playable instance of the board-presence scenario. Coordinates, decisions and dice below are original example inputs. Use the cited procedures with other legal choices and fresh rolls to play another battle.

## Set up the board and crews

| Field | Value |
| --- | --- |
| pages | 6, 57, 66, 87, 101, 102, 325, 326, 327, 337, 419 |
| rosters | Each side fields ten eligible ordinary line members from an already formed roster. The commander stays off-board. The example begins at crew selection; funding and recruitment are a separate procedure. |
| sides | A, B |
| unit numbers | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |


**unit profile**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 4 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 8 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 7 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 7 |


| Field | Value |
| --- | --- |
| unit value | 55 |
| crew value per side | 550 |
| loadout | [Select the printed example or worked battle profile](01-battle.md#m.item_mode_example), [Apply the sample protective profile](01-battle.md#m.sample_defense) |
| status | All enter upright and free with full supply, one reserve point and no panic. |


**board**

| Field | Value |
| --- | --- |
| width in | 48 |
| depth in | 48 |
| divider x in | 24 |
| base diameter in | 1 |
| base center x in | A = 10 · B = 39 |
| base center y in for unit numbers | 3.75, 8.25, 12.75, 17.25, 21.75, 26.25, 30.75, 35.25, 39.75, 44.25 |
| facing | A = positive x · B = negative x |
| objective container centers in | (24, 10.5), (24, 37.5) |
| geometry | Players stop adding optional structures and obstacles. Both containers fit between firing lanes, each with a footprint one inch across. The paired pieces in each row see one another. |


| Field | Value |
| --- | --- |
| cards per side | [Grant a temporary extra action](08-tactical-cards.md#m.card_extra_action), [Deplete the equipment used](08-tactical-cards.md#m.card_empty_weapon) |
| chosen card copies | card.p419.r03, card.p419.r01 |
| card choices | Both sides select these eligible general cards and keep them unplayed. Equal crew values give no extra draws. |


## Play sequence

1. Assemble two equally valued crews and deploy them. [Set up the board-presence scenario](06-encounters.md#m.presence_setup) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Place default containers](06-encounters.md#m.default_containers) · [Choose a crew](06-encounters.md#m.crew_choose) · [Build the tactical deck](06-encounters.md#m.card_deck) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves)

2. Roll for first side and mark every unit on the board ready. [Advance the round](01-battle.md#m.round_order) · [Determine first side](01-battle.md#m.priority_duel) · [Restore activation eligibility](01-battle.md#m.ready_board)

3. Before any unit activates, resolve flight for sides whose morale failed. [Test collective morale](01-battle.md#m.side_morale_test) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Pass flight checks by example](01-battle.md#m.flight_command)

4. Alternate units. Spend their available slots and obey their posture. [Select and spend an activation](01-battle.md#m.alternate) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Set facing](01-battle.md#m.turn_facing) · [Move along a path](01-battle.md#m.ordinary_move) · [Measure a distance](01-battle.md#m.distance) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Stand from suppression](01-battle.md#m.suppressed_stand) · [Move while prone](01-battle.md#m.prone_crawl) · [Attack while suppressed](01-battle.md#m.suppressed_fire)

5. Declare a target, apply visibility and range, resolve supply, hit and protection; record injury and local panic. [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Determine visibility](01-battle.md#m.shot_sight) · [Classify three-dimensional cover](01-battle.md#m.shot_cover) · [Exclude a prone unit in cover](01-battle.md#m.shot_hidden) · [Select the target by priority](01-battle.md#m.shot_priority) · [Determine range band](01-battle.md#m.shot_range) · [Prepare an aimed shot](01-battle.md#m.shot_aim) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Check an otherwise impossible ranged hit](01-battle.md#m.shot_unlikely) · [Roll the supply die](01-battle.md#m.shot_supply) · [Test item supply](01-battle.md#m.supply_check) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger)

6. For an engagement use attack allocation and permit each eligible remaining opponent to respond. [Close into contact](01-battle.md#m.charge_in) · [Stand on enemy contact](01-battle.md#m.suppressed_contact) · [Select contact attacks](01-battle.md#m.contact_select) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Take a free contact follow-up](01-battle.md#m.contact_followup) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Attempt withdrawal from contact](01-battle.md#m.break_contact)

7. Test collective morale before recovery. Resolve rally after recovery. [Test collective morale](01-battle.md#m.side_morale_test) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome) · [Rally an individual unit](01-battle.md#m.panic_rally)

8. Apply objective points when departures occur. After closure test presence, then repeat or decide the result. [Credit ranked enemy departures](06-encounters.md#m.presence_points) · [Test for an empty side](06-encounters.md#m.presence_end) · [Determine the survivor result](06-encounters.md#m.presence_result)

## Worked play

The dice and decisions below are fixed example inputs. For a new game, participants make their own legal choices and roll at each indicated check.

### Setup

A wins the deployment roll-off and places first, using the indicated halves.

**Dice**

| Field | Value |
| --- | --- |
| A | 5 |
| B | 2 |


All bases clear the dividing line by at least 12 inches. Opposing footprints in the same lane are 28 inches apart.

[Resolve a roll-off](01-battle.md#m.rolloff) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Set up the board-presence scenario](06-encounters.md#m.presence_setup)

### Round 1, priority

Both roll for priority.

**Dice**

| Field | Value |
| --- | --- |
| A | 5 |
| B | 3 |


A holds priority. All twenty units are ready; neither side starts with a morale failure.

[Determine first side](01-battle.md#m.priority_duel) · [Restore activation eligibility](01-battle.md#m.ready_board) · [Resolve individual flight](01-battle.md#m.flight_checks)

### Round 1, first five A activations

A1 through A5 each move 5 inches toward its matching B unit. Each then declares a shot at that unit. B alternates using B10, B9, B8, B7 and B6, choosing zero actions each time.

**Dice**

| Entry | Supply | Hit | Wound | Save | B1 | B2 | B3 | B4 | B5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| per shot | 2 | 4 | 4 | 3 | · | · | · | · | · |
| injury by target | · | · | · | · | 6 | 6 | 6 | 6 | 3 |


Range now 23 inches, within the long band with no accuracy modifier. Each target is the closest eligible opponent to its attacker. All five are suppressed before wounding. Four leave as casualties; B5 remains prone and incapacitated at zero reserve. The nearest ally is 3.5 inches away edge-to-edge, outside local panic range. A has four points.

[Select and spend an activation](01-battle.md#m.alternate) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Move along a path](01-battle.md#m.ordinary_move) · [Measure a distance](01-battle.md#m.distance) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Select the target by priority](01-battle.md#m.shot_priority) · [Determine range band](01-battle.md#m.shot_range) · [Roll the supply die](01-battle.md#m.shot_supply) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Credit ranked enemy departures](06-encounters.md#m.presence_points)

### Round 1, remaining activations

A6 spends no actions. B5, still ready and incapacitated, chooses no action. A7 through A10 then finish with zero actions.

Both sides exhaust readiness. Six B units and all ten A units remain.

[Select and spend an activation](01-battle.md#m.alternate) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Move while prone](01-battle.md#m.prone_crawl)

### Round 1, closure

B tests side morale and then rolls recovery for B5. No ally can assist.

**Dice**

| Field | Value |
| --- | --- |
| B_morale | 6 |
| B5_recovery | 2 |


6 + 4 removals + 1 incapacitation = 11, above the initial crew of 10. B fails. B5 loses one resistance (3 to 2) and becomes suppressed with zero reserve. No unit needs rally. Both sides are present, so play continues.

[Test collective morale](01-battle.md#m.side_morale_test) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome) · [Test for an empty side](06-encounters.md#m.presence_end)

### Round 2, priority and flight

The sides tie. B tests all six remaining units before any activation.

**Dice**

| Field | Value |
| --- | --- |
| priority | A = 3 · B = 3 |
| B_flight_2d6 | (2, 3), (1, 4), (2, 4), (3, 4), (2, 2), (3, 3) |


The priority marker passes from A to B. All six B units fail composure 8 and flee, including suppressed B5. Each flight scores one for A. The board is empty on B’s side during the action phase.

[Determine first side](01-battle.md#m.priority_duel) · [Restore activation eligibility](01-battle.md#m.ready_board) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Credit ranked enemy departures](06-encounters.md#m.presence_points)

### Round 2, closure and verdict

A activates its ten units without actions. Complete the end phase and apply the scenario check.

**Dice**

| Field | Value |
| --- | --- |
| B_end_morale_if_retested | 3 |


A has ten on the board and B has zero. No eligible recovery or rally remains. A wins at round end. Objective points are A 10 and B 0.

[Select and spend an activation](01-battle.md#m.alternate) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Advance the round](01-battle.md#m.round_order) · [Test for an empty side](06-encounters.md#m.presence_end) · [Determine the survivor result](06-encounters.md#m.presence_result)

## Boundary examples

A side has one incapacitated unit on the board. Count it as present. Continue if its opponent also has a unit. [Test for an empty side](06-encounters.md#m.presence_end)

Both sides have zero units when closure is complete, with unequal objective scores. The board result is a draw. [Credit ranked enemy departures](06-encounters.md#m.presence_points) · [Test for an empty side](06-encounters.md#m.presence_end) · [Determine the survivor result](06-encounters.md#m.presence_result)

Two units oppose an ability; an eligible responder ties the user’s successful non-extreme total. The effect stands. The responder must exceed that total except for the special double-six result. [Activate a rated ability](01-battle.md#m.ability_attempt) · [Contest an ability roll](01-battle.md#m.ability_react)
