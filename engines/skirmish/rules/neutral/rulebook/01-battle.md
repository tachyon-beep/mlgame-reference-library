# Chapter I · Battle rules

[Contents](README.md)

[Play one round](#play-one-round) · [Unit characteristics, checks and unit records](#topic-6) · [Equipment profile and dice conventions](#topic-9) · [Visibility, cover and measurement](#topic-11) · [Posture, engagement and conditions](#topic-15) · [Board formats and terrain classification](#topic-17) · [Round structure, priority and activation economy](#topic-19) · [Ordinary actions by posture](#topic-21) · [Conditional and equipment-specific actions](#topic-23) · [Movement, climbing, obstacles and falls](#topic-27) · [Interactive terrain and tile hazards](#topic-30) · [Environmental scenery and optional hazards](#topic-36) · [Ranged attacks and templates](#topic-43) · [Contact attacks and reactions](#topic-45) · [Damage, protection, injury and nearby morale](#topic-47) · [End-of-round tests and withdrawal](#topic-49) · [Special ability checks, opposed use and failure](#topic-50) · [Special ability effects](#topic-52) · [Short-range attack profiles, variants and components](#topic-55) · [Ranged equipment profiles and variants](#topic-56) · [Accessory eligibility and effects](#topic-62) · [Consumables, traps and contact profiles](#topic-63) · [Protection and field effects](#topic-66) · [Shared supply, protective underlayer and unidentified equipment](#topic-70) · [Personal and shared equipment](#topic-71) · [Equipment modifiers, inventory use and persistent profile selection](#topic-74) · [Random device identification and transfer](#topic-78) · [Consumable use, effects and persistence](#topic-79) · [Attribute replacement equipment](#topic-82) · [Prestige goods and attached support markers](#topic-83) · [Attack traits](#topic-85) · [Skill groups](#topic-90)

<a id="play-one-round"></a>

## Play one round

Set up the terrain, crews and objectives using the selected encounter. Keep each unit’s current resistance, wound reserve, posture and ready marker visible. A unit can have zero reserve and still be on the board.

1. **Determine priority and ready units.** In a two-side game, each side rolls a D6. Reroll a first-round tie. On a later tie the previous holder hands priority over. Use the multiplayer procedure for three or more sides. Give units on the board ready markers, including prone units, subject to scenario overrides and a missed grant after disruption. [Two-side priority](#m.priority_duel "Book page") · [Multiplayer priority](#m.priority_multiple "Book page") · [Readiness](#m.ready_board "Book page"). Source pp. 19–20.
2. **Test flight.** If a side has already failed collective morale, resolve flight before anyone activates. Start with the priority side. A passing commander can cover allies within 12 inches, and a passing deputy can cover lower-ranked allies within 6 inches. Remove units that fail. [Flight checks](#m.flight_checks "Book page"). Source pp. 19–20, 49.
3. **Alternate activations.** Starting with the priority side, select a ready unit and spend its marker. Normally it gets two action slots. An upright, unengaged unit can declare a move, measure and resolve it, then declare a shot before measuring range. A charge spends both slots and can grant a contact attack on reaching an opponent. When only one side has ready units left, it completes those activations. [Action allowance](#m.action_budget "Book page") · [Action menu](#topic-21 "Book page"). Source pp. 20–22.
4. **Resolve the end phase.** For each side with incapacitated units or casualties, roll D6 plus their combined count. A total above the starting crew size causes collective morale failure. Then resolve recovery for each incapacitated unit on the board, followed by rally attempts for panicked units. [End phase](#topic-49 "Book page"). Source p. 49.
5. **Check the encounter.** Apply ending and victory rules at their stated time. In the worked encounter, check presence after the end phase. An incapacitated unit counts until it leaves the board. If either side has no units left there, the battle ends. [Board-presence ending](06-encounters.md#m.presence_end "Book page") · [Worked battle](appendix-d-example.md "Book page"). Source p. 337.

<a id="topic-6"></a>

## Unit characteristics, checks and unit records

Read the unit’s twelve ratings in order. For example, the profile on Source p. 6 moves 5 inches, hits on 4+ in contact or at range, and has strength 3, resistance 3 and one wound reserve. Its reflex is 4+, it rolls one base contact attack die, and its command, composure, resolve and reasoning targets are 6+, 7+, 7+ and 7+. If that unit tests composure, a 3 and a 4 pass. [Rating definitions and checks, Source pp. 6–7](#m.characteristic_check)

### Specification

<a id="m.characteristic_check"></a>

#### Test a unit rating

`m.characteristic_check` · Source pp. 6–7

**When** — When a rule names a characteristic test.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — For contact accuracy, ranged accuracy or reflex roll D6 at or above the target. For command, composure, resolve or reasoning sum 2D6 at or above the target. For physical strength or resistance roll D6 at or below the rating.

**Result** — Return success or failure. For a numeric rating, add the signed rating modifier directly. For a target printed with a plus sign, a positive rating improvement reduces the required target by that amount. For example, improving a 4+ target by one makes it 3+.

| Field | Value |
| --- | --- |
| d6 at least | [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy), [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy), [Reflex](appendix-a-glossary.md#t.reflex) |
| sum 2d6 at least | [Command](appendix-a-glossary.md#t.command), [Composure](appendix-a-glossary.md#t.composure), [Resolve](appendix-a-glossary.md#t.resolve), [Reasoning](appendix-a-glossary.md#t.reasoning) |
| d6 at most | [Strength](appendix-a-glossary.md#t.strength), [Resistance](appendix-a-glossary.md#t.resistance) |


**Related rules** — [Unit stats](appendix-a-glossary.md#r.unit_stats) · [Profile](appendix-a-glossary.md#t.profile) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Reflex](appendix-a-glossary.md#t.reflex) · [Command](appendix-a-glossary.md#t.command) · [Composure](appendix-a-glossary.md#t.composure) · [Resolve](appendix-a-glossary.md#t.resolve) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Unit rating vector](appendix-a-glossary.md#r.unit_rating_vector)

<a id="m.unit_reference_card"></a>

#### Record the unit represented by a piece

`m.unit_reference_card` · Source p. 8

**When** — When preparing the reference card for a unit.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Associate the unit’s board piece with a card. Record its name, its command office if it is a commander or deputy, its value in currency, its ratings, the items it uses for attacks, its skills and its other carried equipment including protection.

**Exceptions and limits**

- The value field is used only when the advanced rules apply.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit) · [Unit rank](appendix-a-glossary.md#t.unit_rank) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Currency](appendix-a-glossary.md#t.currency) · [Unit rating vector](appendix-a-glossary.md#r.unit_rating_vector) · [Protection item](appendix-a-glossary.md#t.protection_item) · [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set)

<a id="m.settle_rule_dispute"></a>

#### Resolve an unclear ruling between participants

`m.settle_rule_dispute` · Source pp. 8, 10

**When** — When the participants are uncertain how play should proceed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Discuss the available interpretations and seek agreement.

**Result** — Apply the agreed interpretation. If the participants cannot agree, resolve their disagreement by the ordinary roll-off.

**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Classify three-dimensional cover](01-battle.md#m.shot_cover) · [Determine visibility](01-battle.md#m.shot_sight)

<a id="topic-9"></a>

## Equipment profile and dice conventions

Choose the equipment mode before reading its profile. Range bands, accuracy adjustments and the supply target belong to that mode. When rolling several dice, keep individual faces visible until every rule that reads them has resolved.

### Specification

<a id="m.item_mode_example"></a>

#### Select the printed example or worked battle profile

`m.item_mode_example` · Source pp. 9, 57

The printed example on Source p. 9 uses **short 8 inches, long 24 inches**, +1/0 accuracy, strength 3, penetration 0, damage 1, supply 4+ and one variable-hit die. At 10 inches it already uses the long-band modifier. [Full repeating profile](#m.profile_catalogue_long_burst_options)

The worked battle instead equips the following profile on Source p. 57. At the same 10 inches it still receives +1.

**When** — When resolving a shot with one of the two illustrated profiles.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Use the standard repeating mode for the illustration on Source p. 9 or the readily supplied standard mode for the worked battle.

**Result** — Both reach 24 inches, with strength 3, penetration 0 and damage 1. The printed illustration has a +1 hit bonus through 8 inches, a 4+ supply target and one variable-hit die. The worked battle grants +1 through 18 inches, uses a 2+ supply target and reloads automatically. Both use a zero hit modifier beyond their short band.

**Exceptions and limits**

- The illustration on Source p. 9 uses the standard repeating profile instead. At 10 inches it uses long-range accuracy, while the worked battle’s item still uses its short-range bonus.

| Field | Value |
| --- | --- |
| short max in | 18 |
| long max in | 24 |
| short accuracy | 1 |
| long accuracy | 0 |
| strength | 3 |
| penetration | 0 |
| damage | 1 |
| supply target | 2 |
| reload rule | [Restore supply without testing](01-battle.md#m.automatic_reload) |
| source profiles | worked battle = Source p. = 57 · catalogue = [Readily replenished long-range profile with a penetration upgrade](01-battle.md#m.profile_catalogue_long_easy_supply) · mode = standard · printed example = Source p. = 9 · catalogue = [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) · mode = standard |


**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Trait](appendix-a-glossary.md#t.trait) · [Penetration](appendix-a-glossary.md#t.penetration) · [Damage](appendix-a-glossary.md#t.damage) · [Range band](appendix-a-glossary.md#t.range_band) · [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) · [Readily replenished long-range profile with a penetration upgrade](01-battle.md#m.profile_catalogue_long_easy_supply) · [Determine variable hit count](01-battle.md#m.shot_variable_hits)

<a id="m.shot_range"></a>

#### Determine range band

`m.shot_range` · Source pp. 9, 14, 43, 44

**When** — After declaration and before the hit check  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Measure in inches between the closest base points, using a prone base as if upright. Compare with the declared profile’s bounds.

**Result** — At or below short range apply the short adjustment. Above short range through the long limit use the long adjustment. Beyond long range the attack misses automatically.

**Exceptions and limits**

- Even an automatic range miss triggers the ordinary supply die on a rated profile.
- On a walled board, walls block measurement. On an open board, solid terrain, including solid floors and ceilings, blocks measurement. A specific rule may allow an exception.

**Related rules** — [Declared ranged attack](appendix-a-glossary.md#t.shot) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Roll the supply die](01-battle.md#m.shot_supply)

<a id="m.profile_extended_contact"></a>

#### Use extended contact range during activation

`m.profile_extended_contact` · Source pp. 9, 15, 89

**When** — During the activation of a unit carrying an extended-contact profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Choose an enemy whose base is within the profile’s long limit.

**Result** — The user may engage and make contact attacks against the chosen enemy from within the numerical long range without touching bases. Treat that enemy as engaged for the attack.

**Exceptions and limits**

- A target outside ordinary base contact may lack a reaction attack. It must itself be able to engage the user at that distance with an appropriate extended-contact profile to respond in this way.
- The range extension has no effect outside its user’s activation.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Engagement](appendix-a-glossary.md#t.contact) · [Activation](appendix-a-glossary.md#t.activation) · [Select contact attacks](01-battle.md#m.contact_select) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Interpret special range entries](01-battle.md#m.profile_range_encoding)

<a id="m.profile_range_encoding"></a>

#### Interpret special range entries

`m.profile_range_encoding` · Source p. 9

**When** — When reading the range entries of an attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Read numerical bounds in inches. An engagement entry requires the target to be engaged with the user at that range. A template entry calls for the tapered footprint. Profiles with an engagement or template entry normally give only a long-range entry.

**Exceptions and limits**

- An extended-contact profile may combine engagement as the short entry with a numerical long limit.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Range band](appendix-a-glossary.md#t.range_band) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Engagement](appendix-a-glossary.md#t.contact) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Determine range band](01-battle.md#m.shot_range) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_attack_strength"></a>

#### Resolve the strength entry of an attack profile

`m.profile_attack_strength` · Source p. 9

**When** — When determining which strength to use for the wound check of a hit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Use a fixed number as written. If the profile refers to the user’s strength, read that rating from the unit and apply any signed adjustment in the entry. Compare the resulting attack strength with the recipient’s resistance in the wound procedure.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Impact recipient](appendix-a-glossary.md#r.impact_recipient)

<a id="m.impact_save"></a>

#### Resolve one protection check

`m.impact_save` · Source pp. 9, 47, 68

**When** — After a successful wound check or before a direct injury roll  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recipient has an applicable save or a positive modifier that creates one.

**Choice** — Select at most one available protection source per hit.

**Check** — For ordinary protection, roll D6 against its save threshold using the profile’s penetration and applicable positive modifiers. A chosen field instead uses its own check and timing.

**Result** — A successful save cancels the wound or direct injury. An unsaved result proceeds to damage or direct injury.

**Exceptions and limits**

- If the required result exceeds 6 after modification, no save is possible.
- A profile may forbid saves. A positive bonus can improve ordinary protection, or create a save from a baseline of 7+ for an unarmoured target. It cannot improve a field-type save.

**Related rules** — [Hit](appendix-a-glossary.md#t.impact) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Apply a direct injury](01-battle.md#m.impact_direct_injury) · [Choose alternate field protection](01-battle.md#m.field_select) · [Add area cover to ordinary protection](01-battle.md#m.area_cover_save)

<a id="m.shot_supply"></a>

#### Roll the supply die

`m.shot_supply` · Source pp. 9, 10, 44, 88, 89

**When** — Alongside the hit roll, including when the hit roll is skipped  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Using a ranged item with a supply rating.

**Check** — Roll D6. A 1 signals a supply check and carries one hit symbol. Rolls of 2–3 carry one symbol, 4–5 carry two, and 6 carries three.

**Result** — Request a supply check on the marked face. Ignore the number of hit symbols unless a profile explicitly uses them.

**Exceptions and limits**

- Applies when a compatible sidearm profile is used in contact combat.
- A profile with no supply rating ordinarily omits this roll.
- A single-use profile has a separate depletion rule.

**Related rules** — [Supply die](appendix-a-glossary.md#t.supply_die) · [Test item supply](01-battle.md#m.supply_check) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.supply_check"></a>

#### Test item supply

`m.supply_check` · Source pp. 9, 44, 85, 88

**When** — When an attack rolls a supply alert  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6 against the supply target of the profile being used.

**Result** — On a result below target, mark the entire item depleted. A pass leaves its availability unchanged. Finish the current attack in either case.

**Exceptions and limits**

- All profiles of one item share depletion. If the failed profile has restricted or expendable stock, that profile is unavailable for the rest of this battle.
- An item with independently supplied components tracks each component separately.

**Related rules** — [Item modes](appendix-a-glossary.md#r.item_modes) · [Depleted item](appendix-a-glossary.md#t.depleted) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Track two independent supplies](01-battle.md#m.profile_independent_supply) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock)

<a id="m.area_circle_declare"></a>

#### Declare a circular effect

`m.area_circle_declare` · Source pp. 9, 43, 85

**When** — Instead of declaring an ordinary ranged target  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The profile specifies a circular marker size.

**Choice** — An attacker may target a visible board point. Place the marker centre on that point.

**Result** — If the centre exceeds long range, draw it straight back toward the attacker until it reaches the limit. Make the usual hit check.

**Exceptions and limits**

- A marker may later end beyond range or outside sight after scattering.
- The compilation’s optional interpretation waives ordinary target priority and cover penalties to the hit roll when aiming at a point; a prone unit in cover can be hit by the resulting area. Resolve area cover saves normally.

**Related rules** — [Area marker](appendix-a-glossary.md#t.area_marker) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter)

<a id="m.area_taper_place"></a>

#### Place a tapered effect

`m.area_taper_place` · Source pp. 9, 44, 89

**When** — Instead of nominating a target for this profile  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Place the narrow end against the attacker’s base with the whole template in its forward arc.

**Result** — Automatically hit every covered base that has a clear path to the attacker, including friendly bases.

**Exceptions and limits**

- Walls and solid features between a potential recipient and the attacker block the effect.

**Compilation interpretation** — The marked interpretation permits this area attack to affect a prone target hidden by cover. Placing the template bypasses ordinary target priority and the cover penalty to hit. Ordinary cover bonuses on protection rolls are a separate step.

**Related rules** — [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Add area cover to ordinary protection](01-battle.md#m.area_cover_save)

<a id="m.dice_read_expression"></a>

#### Read separate or summed six-sided dice

`m.dice_read_expression` · Source p. 10

**When** — When a rule calls for one or more ordinary six-sided dice.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — A D6 returns one integer from 1 through 6. An instruction to roll several separate D6 returns that many individual results, rolled together. In the sum notation, such as 2D6, add the specified number of results and return their total.

**Related rules** — [Replace a permitted roll](01-battle.md#m.reroll) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Read a two-place table key](01-battle.md#m.paired_dice_index)

<a id="m.dice_three"></a>

#### Generate a three-value result

`m.dice_three` · Source p. 10

**When** — When a rule calls for D3.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Divide the result of one D6 by two and round up. Faces 1–2 produce 1, faces 3–4 produce 2 and faces 5–6 produce 3.

**Related rules** — [Read separate or summed six-sided dice](01-battle.md#m.dice_read_expression) · [Apply arithmetic to a roll](01-battle.md#m.dice_modify_result)

<a id="m.paired_dice_index"></a>

#### Read a two-place table key

`m.paired_dice_index` · Source p. 10

**When** — When a table asks for a two-place die index.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Roll two D6 in order.

**Result** — Use ten times the first die plus the second as the table key. Possible values have digits from 1 through 6.

**Related rules** — [Profile](appendix-a-glossary.md#t.profile) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

<a id="m.dice_modify_result"></a>

#### Apply arithmetic to a roll

`m.dice_modify_result` · Source p. 10

**When** — When a rule instructs a participant to modify a rolled result.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Apply the stated modifier to the result. When the instruction divides a result and the quotient is fractional, round it upward.

**Exceptions and limits**

- An explicit rounding instruction overrides this default.

**Related rules** — [Read separate or summed six-sided dice](01-battle.md#m.dice_read_expression) · [Generate a three-value result](01-battle.md#m.dice_three) · [Read the unmodified die face](01-battle.md#m.dice_natural_face)

<a id="m.dice_direction"></a>

#### Read a directional die

`m.dice_direction` · Source p. 10

**When** — When a procedure requests a directional die.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Roll a six-sided die with four ordinary arrow faces and two marked faces. Each marked face also has a small arrow. Preserve both the face category and its indicated direction for the invoking procedure.

**Related rules** — [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Resolve a displacement field](01-battle.md#m.field_displace) · [Determine patrol movement control](06-encounters.md#m.patrol_move)

<a id="m.reroll"></a>

#### Replace a permitted roll

`m.reroll` · Source p. 10

**When** — When granted a reroll.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The die has not already been rerolled.

**Choice** — For independent single dice choose which eligible dice to reroll.

**Result** — Replace the values and accept the new results. A summed roll requires rerolling all its dice.

**Related rules** — [Profile](appendix-a-glossary.md#t.profile)

<a id="m.rolloff"></a>

#### Resolve a roll-off

`m.rolloff` · Source p. 10

**When** — When an order or decision calls for a roll-off.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Each participant rolls one D6. Repeat tied results unless the invoking procedure supplies its own tiebreak.

**Result** — The highest roller wins the decision.

**Qualified ruling · exceptions and limits**

- When only some participants tie for highest in a winner-only decision, choose whether all participants roll again or just the tied leaders.

**Related rules** — [Determine first side](01-battle.md#m.priority_duel) · [Order three or more sides](01-battle.md#m.priority_multiple)

<a id="m.dice_natural_face"></a>

#### Read the unmodified die face

`m.dice_natural_face` · Source p. 10

**When** — When a rule depends on a natural die result.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Use the face showing before any modifier. If the applicable rule makes a natural 1 an automatic failure, the attempt fails on that face regardless of its modified result.

**Related rules** — [Read separate or summed six-sided dice](01-battle.md#m.dice_read_expression) · [Apply arithmetic to a roll](01-battle.md#m.dice_modify_result) · [Scale supply rerolls with available support](03-campaigns.md#m.support_supply_rerolls)

**Procedures specified elsewhere**

[Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options)

<a id="topic-11"></a>

## Visibility, cover and measurement

On three-dimensional terrain, look from the attacker and ignore the target’s base and small decorative projections. If any substantial part can be seen, check the attacker’s forward 90-degree arc for ordinary targeting. At exactly half obscured the target gets full cover. On a flat tile use centre-to-base lines instead. Here exactly half of the target base reachable gives partial cover. [Three-dimensional cover, Source pp. 11–12](#m.shot_cover) · [Flat-tile cover, Source p. 13](#m.shot_cover_tile)

Declare the action and the units involved before measuring its range. Use the nearest base edges, including the upright footprint of a prone base. [Measurement, Source p. 14](#m.distance)

### Specification

<a id="m.shot_sight"></a>

#### Determine visibility

`m.shot_sight` · Source pp. 10, 11, 13, 15, 43

**When** — At any time to check sight, including during target selection.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The board uses three-dimensional terrain, whether it represents walled passages or an open battlefield.

**Check** — Look from the observer. Terrain and intervening units can hide the target. Ignore its base and incidental projections when deciding whether any part is visible.

**Result** — Allow sight if a substantive part can be seen. For ordinary ranged targeting also require the target in the forward 90-degree arc originating at the centre of the base.

**Exceptions and limits**

- Unless a rule permits sight through them, walls on a walled board and solid features on an open board block sight. Solid floors and ceilings between levels count.
- Prone units normally do not obstruct sight.
- Players roll off to settle an unresolved line-of-sight dispute.
- A prone unit normally has no facing or forward arc. An action that grants an arc, such as suppressed fire, can override this.

**Compilation interpretation** — For vertical visibility, the annotation gives the unit a 180-degree span in front of it, extending upward and downward.

**Related rules** — [Declared ranged attack](appendix-a-glossary.md#t.shot) · [Unit](appendix-a-glossary.md#t.unit) · [Trace sight on flat tiles](01-battle.md#m.shot_sight_tile) · [Forward arc](appendix-a-glossary.md#t.facing_arc) · [Prone](appendix-a-glossary.md#t.prone)

<a id="m.shot_cover"></a>

#### Classify three-dimensional cover

`m.shot_cover` · Source pp. 10, 12, 13

**When** — When assessing a visible target  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The board uses three-dimensional terrain, whether it represents walled passages or an open battlefield.

**Check** — From the attacker’s viewpoint, determine how much of the target is hidden by terrain or other units. Ignore the target’s base and incidental projections, and disregard allies whose bases touch the attacker.

**Result** — No obstruction gives open status. A positive obscured fraction below one half gives partial cover. One half or more gives full cover.

**Exceptions and limits**

- If the participants disagree and cannot resolve it, roll off.
- Use the flat-tile geometry where applicable.
- Restore the position and facing of any temporarily displaced friendly unit after resolving the shot.

**Related rules** — [View cover](appendix-a-glossary.md#r.view_cover) · [Classify cover on flat tiles](01-battle.md#m.shot_cover_tile) · [Partial cover](appendix-a-glossary.md#t.partial_cover) · [Full cover](appendix-a-glossary.md#t.full_cover)

<a id="m.shot_sight_tile"></a>

#### Trace sight on flat tiles

`m.shot_sight_tile` · Source pp. 11, 13

**When** — Whenever a participant wants to check sight, including before declaring an action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The walled battlefield is represented by two-dimensional card tiles. Use the three-dimensional procedure when that battlefield is built with modeled terrain.

**Check** — Trace a straight segment from the observer base centre to any point of the other base.

**Result** — Sight exists if at least one segment avoids walls and shut doors.

**Exceptions and limits**

- Other units and obstacles do not obstruct sight with this method.

**Related rules** — [Declared ranged attack](appendix-a-glossary.md#t.shot) · [Classify cover on flat tiles](01-battle.md#m.shot_cover_tile)

<a id="m.shot_cover_tile"></a>

#### Classify cover on flat tiles

`m.shot_cover_tile` · Source p. 13

**When** — When assessing cover  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The walled battlefield is represented by two-dimensional card tiles. Use the three-dimensional procedure when that battlefield is built with modeled terrain.

**Check** — Trace segments from the observer base centre to the target base, testing obstruction by terrain or another base. Disregard allies touching the observer and obstacles within 1 inch of the observer.

**Result** — All of the base reachable gives open status. At least half but less than all reachable gives partial cover. Less than half reachable gives full cover.

**Related rules** — [View cover](appendix-a-glossary.md#r.view_cover) · [Trace sight on flat tiles](01-battle.md#m.shot_sight_tile)

<a id="m.distance"></a>

#### Measure a distance

`m.distance` · Source pp. 14, 17

**When** — When a rule calls for measurement.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — For an action, declare it and identify every other unit involved before checking its distance.

**Result** — Measure in inches between the closest points of the bases. For an unbased object use its nearest point. Treat a prone unit’s base as standing. After any die roll, or after measuring the range of a declared action, all decisions made up to that point are binding.

**Exceptions and limits**

- On a walled board, walls block measurement. On an open board, solid terrain, including solid floors and ceilings, blocks measurement. A specific rule may allow an exception.
- A closed door blocks measurement on either board.

**Related rules** — [Board](appendix-a-glossary.md#t.board) · [Unit](appendix-a-glossary.md#t.unit) · [Position](appendix-a-glossary.md#t.position) · [Set a passage state](01-battle.md#m.door_state)

<a id="topic-15"></a>

## Posture, engagement and conditions

Record posture separately from injuries and other conditions. Posture controls which actions a unit can declare. A unit lying on the board can still matter for objectives and for other pieces moving nearby.

### Specification

<a id="m.standing_contact_state"></a>

#### Determine ordinary upright engagement

`m.standing_contact_state` · Source pp. 15, 28

**When** — Whenever engagement must be determined for an upright unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Check whether its base touches the base of an opponent or a specific rule establishes engagement.

**Result** — An upright unit with an opposing engagement uses the engaged action menu, ordinarily contact attacks or withdrawal. Without an opposing engagement it uses the free upright menu, the default posture.

**Exceptions and limits**

- Special actions can extend the menu. An explicit ranged-contact permission can establish engagement without touching bases.
- The separate compilation-marked community convention for contact across a barricade applies only when using that interpretation.

**Related rules** — [Contact pair](appendix-a-glossary.md#r.contact_pair) · [Posture options](appendix-a-glossary.md#r.posture_options) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Select contact attacks](01-battle.md#m.contact_select) · [Attempt withdrawal from contact](01-battle.md#m.break_contact) · [Resolve contact across a barricade](01-battle.md#m.barricade_contact) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.suppressed_contact"></a>

#### Stand on enemy contact

`m.suppressed_contact` · Source p. 15

**When** — Immediately on contact between bases  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Suppressed and touched by the base of an enemy.

**Result** — Become upright and engaged without spending an action.

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed)

<a id="m.suppressed_stand"></a>

#### Stand from suppression

`m.suppressed_stand` · Source pp. 15, 20, 22

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Prone and suppressed.

**Choice** — Spend one once-per-activation action and select facing.

**Result** — Become upright and free of contact.

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed) · [Action](appendix-a-glossary.md#t.action)

<a id="m.attach_marked_effect"></a>

#### Attach concurrent conditions to their subjects

`m.attach_marked_effect` · Source pp. 15–16

**When** — When an effect places a marker on a deployed unit or explicitly marks one of its items.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Identify the subject named by the effect.

**Result** — Treat a marker placed on a unit by a game effect as a condition even if its name is absent from the common list. Track the condition alongside the unit’s single posture; other conditions may apply at the same time. Place the reminder beside the unit or on its record.

**Exceptions and limits**

- An item-specific condition belongs to the affected item. Supply depletion follows the item and profile rules.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Posture options](appendix-a-glossary.md#r.posture_options) · [Depleted item](appendix-a-glossary.md#t.depleted) · [Test item supply](01-battle.md#m.supply_check) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Resolve sensory disruption](01-battle.md#m.flash_effect)

<a id="m.panic_move"></a>

#### Make a compulsory cover move

`m.panic_move` · Source pp. 16, 20, 22, 48

**When** — On acquiring panic or each subsequent activation while panicked  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Panicked and able to move.

**Check** — If upright and free to move, roll 2D6 for movement in inches. A prone unit uses half its movement rating.

**Result** — This action consumes two slots. Seek an endpoint more than 3 inches from enemies first, then outside enemy sight, then in cover, then as far from enemies as possible.

**Exceptions and limits**

- If engaged, first resolve escape. Panicked units can only make reaction attacks while engaged and apply −2 to those rolls.

**Related rules** — [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Resolve compelled escape from contact](01-battle.md#m.panic_escape)

<a id="m.burn_condition_apply"></a>

#### Test for a persistent burning condition

`m.burn_condition_apply` · Source pp. 16, 85, 87

**When** — After the attack with the relevant property has been resolved.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recipient was hit and was not removed by the attack.

**Check** — Roll one D6.

**Result** — On 4–6 apply the burning condition; on 1–3 do not apply it.

**Exceptions and limits**

- The compilation marks immunity of inorganic targets such as doors as a community interpretation (YAQ).
- A unit under the flammable-coating condition catches fire on 2+ from this attack, ending that condition if it catches fire.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Door](appendix-a-glossary.md#t.passage) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Resolve movement into a burned storage footprint](01-battle.md#m.terrain_fuel_storage_afterburn) · [Burning condition](appendix-a-glossary.md#t.burning_condition)

<a id="m.burn_condition_clear"></a>

#### Test to clear the burning marker

`m.burn_condition_clear` · Source pp. 16, 85

**When** — During the attempt to clear burning in the affected unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6, adding one for each other friendly upright free unit within 1 inch. Add two if the affected unit is suppressed or incapacitated when making the check.

**Result** — On a total of 6 or greater remove the marker. Otherwise keep the condition.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Measure a distance](01-battle.md#m.distance) · [Burning condition](appendix-a-glossary.md#t.burning_condition)

<a id="m.flash_effect"></a>

#### Resolve sensory disruption

`m.flash_effect` · Source pp. 7, 16, 86

**When** — On a hit carrying the sensory-disruption property  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test the recipient’s reflex rating on D6 in place of a wound check.

**Result** — A successful test avoids disruption. On failure, remove the unit’s ready marker if present. If it had none, omit its next round-start readiness grant. Until the affected unit next activates, only reaction attacks are allowed, and those hit only on a natural 6.

**Related rules** — [Hit](appendix-a-glossary.md#t.impact) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve a field with a local reaction](01-battle.md#m.field_flash)

<a id="m.temporary_reflex_reduction"></a>

#### Worsen the reflex threshold for this round

`m.temporary_reflex_reduction` · Source pp. 16, 85

**When** — When a unit is hit by a profile carrying this effect.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Worsen its reflex rating by two steps, stopping at 6+. The change lasts through the end of the current round.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Reflex](appendix-a-glossary.md#t.reflex) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Round](appendix-a-glossary.md#t.round)

<a id="m.holding_impose_impairment"></a>

#### Impose an encounter-long penalty through a controlled asset

`m.holding_impose_impairment` · Source pp. 16, 156

**When** — At the start of the battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side controls the relevant asset and qualifies for its enhanced affiliation benefit.

**Choice** — It may nominate three enemy units.

**Result** — Place an impairment marker on each chosen unit. Apply −1 to all its tests and checks for the remainder of this battle.

**Exceptions and limits**

- This enhanced option replaces the ordinary benefit for this affiliation. The asset entry specifies its own penalty for this marker source.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Condition](appendix-a-glossary.md#t.condition) · [Unit](appendix-a-glossary.md#t.unit) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.binding_hit"></a>

#### Bind a recipient after a successful wound check

`m.binding_hit` · Source pp. 16, 89

**When** — After a successful wound check for a hit with the binding property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Skip the actual wound, protection roll and injury roll. Apply the binding condition and treat the recipient as incapacitated. It cannot move or act while bound, and it makes an end-phase recovery test.

**Exceptions and limits**

- The movement-triggered binding terrain entry explicitly allows an unmodified protection roll; see its separate source qualification.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Move while prone](01-battle.md#m.prone_crawl) · [Resolve a movement-triggered snaring hit](01-battle.md#m.terrain_snare_contact) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Binding condition](appendix-a-glossary.md#t.binding_condition)

**Procedures specified elsewhere**

[Determine visibility](01-battle.md#m.shot_sight) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Restore activation eligibility](01-battle.md#m.ready_board) · [Select and spend an activation](01-battle.md#m.alternate) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Test item supply](01-battle.md#m.supply_check) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="topic-17"></a>

## Board formats and terrain classification

Agree on the board format and identify the terrain before deploying. A feature’s classification determines which movement and interaction rules to consult when a piece reaches it.

### Specification

<a id="m.designate_impassable"></a>

#### Assign an impassable terrain property

`m.designate_impassable` · Source pp. 17, 18, 28, 325

**When** — During battlefield setup, before testing movement, sight or measurement.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — On the open board the participants agree which terrain pieces are impassable. Such a designation can apply regardless of a feature's size.

**Result** — Open-board terrain designated impassable also blocks sight and measurement. Walls on a walled board and closed doors on either board block movement, sight and measurement. An independently designated solid feature blocks sight and measurement. Determine its movement restrictions separately.

**Exceptions and limits**

- A connector can provide a specific crossing. An opened door no longer blocks passage as a closed door.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Pay terrain costs](01-battle.md#m.rough_move) · [Determine visibility](01-battle.md#m.shot_sight) · [Measure a distance](01-battle.md#m.distance) · [Set a passage state](01-battle.md#m.door_state) · [Traverse a narrow connector](01-battle.md#m.traverse_connector)

<a id="m.door_state"></a>

#### Set a passage state

`m.door_state` · Source pp. 17, 21

**When** — As a repeatable action during an eligible activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit is upright and free. Within 1 inch of a door.

**Choice** — Open it if closed or close it if open.

**Result** — A closed door blocks movement, sight and measurement. Doors begin closed unless setup says otherwise. Place doors during pre-battle setup. Doors of every size use this procedure and can appear on either board type.

**Qualified ruling · exceptions and limits**

- A terminal marks a locked door. Only a defending side in an attacker/defender scenario has routine access to a lock. Successful terminal access or forcing opens it and clears the lock for the battle.
- The text explicitly clears a lock for the rest of the battle after forcing or unlocking by terminal. It gives defenders routine access codes without stating whether using those codes also clears the lock. Resolve that choice if later lock state matters.

**Related rules** — [Door](appendix-a-glossary.md#t.passage) · [Measure a distance](01-battle.md#m.distance) · [Force a locked passage](01-battle.md#m.door_force) · [Access a door remotely](01-battle.md#m.door_remote) · [Resolve a closing doorway](01-battle.md#m.door_collision) · [Remove a destructible barrier](01-battle.md#m.passage_attack) · [Place paired controls for a lockable passage](06-encounters.md#m.site_access_controls)

<a id="m.passage_attack"></a>

#### Remove a destructible barrier

`m.passage_attack` · Source p. 17

**When** — When a closed door is attacked.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Hits are automatic. Resolve against resistance 5 with 4 reserve points. Remove the door at zero.

**Related rules** — [Door](appendix-a-glossary.md#t.passage) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

<a id="m.restricted_access"></a>

#### Apply a reinforced access profile

`m.restricted_access` · Source pp. 17, 21, 41, 47

**When** — When setting up or interacting with the reinforced room  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The scenario uses the reinforced room feature.

**Result** — Install its door at the entrance and a control on the exterior. Use resistance 8 and four reserve points for the door. To open it, forcing requires 11+ and terminal access applies −4 to the reasoning check. Closing it by terminal uses the ordinary −2. A closed door is hit automatically and removed at zero reserve points.

**Exceptions and limits**

- A traversable wall duct cannot lead into this room. In a three-dimensional layout the secured doorway can lead to a second, smaller board representing the interior.

**Related rules** — [Access point](appendix-a-glossary.md#t.access_point) · [Door](appendix-a-glossary.md#t.passage) · [Force a locked passage](01-battle.md#m.door_force) · [Access a door remotely](01-battle.md#m.door_remote) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Site a narrow terrain connector](01-battle.md#m.site_connector) · [Remove a destructible barrier](01-battle.md#m.passage_attack) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

<a id="m.door_force"></a>

#### Force a locked passage

`m.door_force` · Source pp. 17, 21

**When** — During a once-per-activation action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit is upright and free. In base contact with the locked door.

**Check** — D6 + strength + 2 per other friendly unit touching this door.

**Result** — On 9 or greater open the door and clear the lock.

**Related rules** — [Door](appendix-a-glossary.md#t.passage) · [Set a passage state](01-battle.md#m.door_state)

<a id="m.door_collision"></a>

#### Resolve a closing doorway

`m.door_collision` · Source p. 17

**When** — When a door closes on a unit standing in the opening.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — On a successful reflex check choose a displacement of up to 2 inches. Its endpoint cannot be within 1 inch of any enemy.

**Check** — Test reflex.

**Result** — If the unit fails or cannot clear the doorway, make an injury roll with damage 3. Move a survivor the minimum distance out of the opening.

**Exceptions and limits**

- For a survivor directly between the two sides choose a side at random. End within 1 inch of an enemy only if unavoidable.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Door](appendix-a-glossary.md#t.passage) · [Injury die](appendix-a-glossary.md#t.injury_die)

<a id="m.rough_move"></a>

#### Pay terrain costs

`m.rough_move` · Source pp. 18, 28

**When** — As a path crosses designated terrain.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — For the low-obstacle rule, the feature is freestanding, at most 2 inches tall and at most 2 inches across. Its length may exceed 2 inches.

**Result** — Spend 2 inches of movement per inch of difficult or dangerous ground. Dangerous ground also requires the hazardous-crossing check. For a low obstacle deduct its height from the allowance to cross; do not finish on top. Impassable terrain blocks ordinary traversal.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Low obstacle](appendix-a-glossary.md#t.obstacle) · [Move along a path](01-battle.md#m.ordinary_move) · [Test a hazardous crossing](01-battle.md#m.danger_cross)

**Procedures specified elsewhere**

[Classify three-dimensional cover](01-battle.md#m.shot_cover) · [Determine visibility](01-battle.md#m.shot_sight) · [Measure a distance](01-battle.md#m.distance) · [Place paired controls for a lockable passage](06-encounters.md#m.site_access_controls)

<a id="topic-19"></a>

## Round structure, priority and activation economy

Determine which side acts first, mark eligible units ready, then alternate activations. Selecting a unit spends its readiness. Within that activation, spend action slots in order and resolve any consequences before choosing a later action.

### Specification

<a id="m.round_order"></a>

#### Advance the round

`m.round_order` · Source pp. 19, 49

**When** — At battle start and after each nonterminal round.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Result** — Determine priority and ready units. Resolve any flight checks, then activations. Test side morale, recover injured units, then rally. Evaluate the scenario at its specified time.

**Related rules** — [Determine first side](01-battle.md#m.priority_duel) · [Restore activation eligibility](01-battle.md#m.ready_board) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Select and spend an activation](01-battle.md#m.alternate) · [Test collective morale](01-battle.md#m.side_morale_test) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Test for an empty side](06-encounters.md#m.presence_end) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Scenario instance](appendix-a-glossary.md#r.scenario_instance) · [Battle rounds](appendix-a-glossary.md#r.battle_rounds)

<a id="m.priority_duel"></a>

#### Determine first side

`m.priority_duel` · Source p. 19

**When** — At the start of a round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Exactly two participants.

**Check** — Each rolls D6. Highest takes priority.

**Result** — Record the holder for this round. On a first-round tie repeat the roll. On later ties transfer the marker from its previous holder to the opponent.

**Related rules** — [Priority marker](appendix-a-glossary.md#t.order_marker) · [Round](appendix-a-glossary.md#t.round) · [Participant](appendix-a-glossary.md#t.participant) · [Control](appendix-a-glossary.md#r.control)

<a id="m.ready_board"></a>

#### Restore activation eligibility

`m.ready_board` · Source pp. 19, 86, 327

**When** — After priority is determined.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Give a ready marker to each friendly unit on the board, including prone or otherwise affected units.

**Exceptions and limits**

- A scenario can override the readiness step for designated units.
- A unit disrupted while already lacking a ready marker skips this grant once. Its attack restriction lasts until its next activation.

**Related rules** — [Readiness](appendix-a-glossary.md#t.readiness) · [Turn owner](appendix-a-glossary.md#r.turn_owner) · [Form the patrol pool](06-encounters.md#m.patrol_pool) · [Resolve sensory disruption](01-battle.md#m.flash_effect)

<a id="m.flight_checks"></a>

#### Resolve individual flight

`m.flight_checks` · Source pp. 19, 20, 49

**When** — At the start of the action phase before any unit activates.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side has failed collective morale.

**Check** — Test composure for each deployed unit, regardless of its state. Resolve sides starting with the priority holder.

**Result** — Immediately remove each unit that fails. For scenario purposes count these as removed casualties unless the scenario specifies another treatment.

**Related rules** — [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Pass flight checks by example](01-battle.md#m.flight_command) · [Flight](appendix-a-glossary.md#t.flight) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Presence transition](appendix-a-glossary.md#r.presence_transition)

<a id="m.alternate"></a>

#### Select and spend an activation

`m.alternate` · Source pp. 19, 20, 49

**When** — During the action phase after flight checks.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — At least one unit is ready.

**Choice** — Starting with the priority holder, select a friendly ready unit on each turn.

**Result** — Consume its marker and resolve its activation. Alternate sides while possible. A side with remaining ready units finishes them in its chosen order. End this phase when none remain.

**Qualified ruling · exceptions and limits**

- Explicit special effects may grant another activation.
- The final-phase introduction describes the transition in terms of units wishing to activate. The detailed activation sequence requires selecting remaining ready units, which may take zero actions when none are compulsory.

**Related rules** — [Priority marker](appendix-a-glossary.md#t.order_marker) · [Turn owner](appendix-a-glossary.md#r.turn_owner) · [Spend the activation allowance](01-battle.md#m.action_budget)

<a id="m.side_morale_test"></a>

#### Test collective morale

`m.side_morale_test` · Source pp. 19, 49

**When** — At the start of the end phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — At least one unit is currently incapacitated or removed as casualties.

**Check** — Roll D6 plus the number of units currently incapacitated or removed as casualties. Compare against starting crew size.

**Result** — A total strictly above the starting size flags the side as having failed its side morale test for this battle. This enables flight checks during subsequent action phases.

**Related rules** — [Starting baseline](appendix-a-glossary.md#r.starting_baseline) · [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

<a id="m.recovery_roll"></a>

#### Roll for end-of-round recovery

`m.recovery_roll` · Source pp. 19, 49

**When** — After the side-level morale step and before rally  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — For each controlled unit still on the board that is prone and incapacitated.

**Check** — Roll one injury die, plus dice from assistance or other applicable effects.

**Result** — Select one rolled die to resolve and discard all remaining dice.

**Related rules** — [Recovery roles](appendix-a-glossary.md#r.recovery_roles) · [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome)

<a id="m.panic_rally"></a>

#### Rally an individual unit

`m.panic_rally` · Source pp. 7, 19, 49

**When** — After end-phase recovery  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A controlled unit is panicked.

**Choice** — Attempt a rally for that unit.

**Check** — Roll 2D6 against the unit’s composure, adding 1 per other friendly unit within 3 inches that is neither panicked nor incapacitated.

**Result** — Success clears panic. Failure leaves it in place.

**Related rules** — [Composure](appendix-a-glossary.md#t.composure) · [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll)

<a id="m.priority_multiple"></a>

#### Order three or more sides

`m.priority_multiple` · Source p. 19

**When** — At round start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — More than two participants.

**Check** — Each rolls D6; tied participants roll off within their tied group.

**Result** — Play in descending result order, keeping all untied ranks fixed.

**Related rules** — [Priority marker](appendix-a-glossary.md#t.order_marker) · [Determine first side](01-battle.md#m.priority_duel)

<a id="m.flight_command"></a>

#### Pass flight checks by example

`m.flight_command` · Source pp. 20, 49

**When** — When a commander or deputy passes its own flight check.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — When a commander passes, count all friendly units within 12 inches as passing. When a deputy passes, count friendly units within 6 inches as passing, excluding commanders and other deputies. Account for solid barriers when measuring either distance.

| Field | Value |
| --- | --- |
| allies in | commander = 12 · deputy = 6 |
| deputy excludes | [Commander](appendix-a-glossary.md#t.commander), [Deputy](appendix-a-glossary.md#t.deputy) |


**Related rules** — [Unit rank](appendix-a-glossary.md#t.unit_rank) · [Measure a distance](01-battle.md#m.distance) · [Resolve individual flight](01-battle.md#m.flight_checks)

<a id="m.action_budget"></a>

#### Spend the activation allowance

`m.action_budget` · Source pp. 20, 91

**When** — When selected to act.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — A unit may take up to two actions. If its first action takes one slot, its controller may wait until that action resolves to declare the second. With no compulsory action the unit may take none.

**Result** — A repeatable action costs one slot each time. Each distinct once-per-activation action costs one slot. A double action requires and consumes two slots.

**Exceptions and limits**

- Posture, engagement and marked conditions restrict the menu. Extra and free actions require a specific rule.
- A unit with the repeat-contact skill can spend a second slot on another ordinary contact attack if still eligible after the first.

**Related rules** — [Action](appendix-a-glossary.md#t.action) · [Activation](appendix-a-glossary.md#t.activation) · [Double action](appendix-a-glossary.md#t.double_action) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Action slot](appendix-a-glossary.md#t.slot) · [Condition](appendix-a-glossary.md#t.condition) · [Posture options](appendix-a-glossary.md#r.posture_options) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact)

<a id="m.group_nominate"></a>

#### Nominate a command group

`m.group_nominate` · Source p. 20

**When** — When selecting a ranked ready unit.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The initiator has the appropriate command rank.

**Choice** — Before resolving any activation, identify the initiator and the chosen friendly ready units within 3 inches of it. A commander may add up to two units and a deputy up to one.

**Result** — Resolve each nominee and the initiator one at a time in any chosen order before passing play.

**Exceptions and limits**

- A commander or deputy activated as a nominee cannot initiate another group activation.

| Field | Value |
| --- | --- |
| radius in | 3 |
| additional units | commander = 2 · deputy = 1 |


**Related rules** — [Command group](appendix-a-glossary.md#r.command_group) · [Select and spend an activation](01-battle.md#m.alternate)

**Procedures specified elsewhere**

[Make a compulsory cover move](01-battle.md#m.panic_move) · [Measure a distance](01-battle.md#m.distance)

<a id="topic-21"></a>

## Ordinary actions by posture

**Panicked at activation.** If the unit can move, spend both slots on the compulsory [cover move](#m.panic_move). Posture determines distance and the procedure for escaping contact.

Otherwise use the unit’s posture when it declares each action. An upright unit may choose its facing before its first action. Resolve the action completely before choosing the next.

| Posture at declaration | One slot · repeatable | One slot · each once per activation | Two slots |
| --- | --- | --- | --- |
| Upright, free | Move or reload | Aim, shoot or take cover | Charge |
| Upright, engaged | — | Fight or attempt to withdraw. Under the compilation ruling, resolve opponents’ replies after a successful withdrawal check and before moving. | — |
| Prone, suppressed | Reload | [Stand up](#m.suppressed_stand) and choose facing. Use the new posture for the remaining action. | Crawl up to half movement, or fire in any direction with a −2 hit modifier. |
| Prone, incapacitated | — | — | Crawl up to half movement. |

Nearby doors, connectors, containers and incapacitated opponents can enable interactions. Skills, equipment, conditions and encounter rules can change the available actions. Source pp. 20–22.

### Specification

<a id="m.ordinary_move"></a>

#### Move along a path

`m.ordinary_move` · Source pp. 21, 27

**When** — During an activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright, free of engagement and eligible to take ordinary actions.

**Choice** — Declare a repeatable move and a path up to the movement rating.

**Result** — Move along the path, counting bends and traversal costs. If measurement reveals the declared destination is too far away, go as far as possible in its direction. Set facing on completion.

**Related rules** — [Spend the activation allowance](01-battle.md#m.action_budget) · [Measure a distance](01-battle.md#m.distance) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance)

<a id="m.cross_gap"></a>

#### Cross a gap

`m.cross_gap` · Source pp. 21, 28

**When** — When movement reaches a gap.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Enough movement remains to cross.

**Choice** — Choose whether to attempt the crossing with the movement remaining.

**Check** — If wider than the moving base, stop at the edge and test reflex.

**Result** — A base-width or smaller gap can be crossed normally. Success on a larger gap permits continued movement; failure drops the unit to the next level directly below.

**Related rules** — [Resolve a fall](01-battle.md#m.fall) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.charge_in"></a>

#### Close into contact

`m.charge_in` · Source pp. 21, 27

**When** — During an activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Standing and free of engagement with two actions available.

**Choice** — Declare a charge by the shortest available path.

**Check** — Add D3 inches (halve D6, rounding up) to the movement allowance.

**Result** — Take the shortest available route. A charge may enter the one-inch clearance of multiple enemies if the unit ends in base contact with at least one enemy. If it falls short of contact, move its full available distance subject to the one-inch stop. A unit that finishes engaged may immediately fight for free.

**Exceptions and limits**

- If ending within 1 inch of a prone incapacitated enemy and free of engagement, the free follow-up may remove an eligible injured enemy instead.

**Related rules** — [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Select contact attacks](01-battle.md#m.contact_select) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Nominate a command group](01-battle.md#m.group_nominate)

<a id="m.traverse_connector"></a>

#### Traverse a narrow connector

`m.traverse_connector` · Source pp. 21, 28

**When** — As a double action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright and free, within 1 inch of a connector entrance.

**Choice** — Select a position within 1 inch of the far end.

**Result** — Place the unit there only if it is not within 1 inch of any enemy and its base overlaps neither a friendly base nor an obstacle. The connector can bridge otherwise impassable terrain.

**Related rules** — [Spend the activation allowance](01-battle.md#m.action_budget) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Low obstacle](appendix-a-glossary.md#t.obstacle)

<a id="m.move_to_cover"></a>

#### Move into a suppressed posture

`m.move_to_cover` · Source p. 21

**When** — When taking this once-per-activation action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright and free.

**Choice** — Move up to half the movement allowance.

**Result** — Finish prone and suppressed. Movement and any resulting edge effects use their ordinary rules.

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Check a fall from an edge](01-battle.md#m.edge_test) · [Spend the activation allowance](01-battle.md#m.action_budget)

<a id="m.shot_declare"></a>

#### Declare an ordinary ranged attack

`m.shot_declare` · Source pp. 14, 20, 21, 43, 44, 89

**When** — When choosing an action  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright and free of contact. The unit can pay for a one-slot, once-per-activation action.

**Choice** — Select a carried, usable ranged item, an available profile and an eligible opposing unit.

**Result** — Declare the action, item, profile and recipient before measuring range. The choice is binding once a distance has been measured or a die rolled.

**Exceptions and limits**

- A profile or ability can change the cost or allow an attack at a different time.
- A profile that targets an area uses its own declaration procedure.

**Related rules** — [Shot participants](appendix-a-glossary.md#r.shot_participants) · [Select the target by priority](01-battle.md#m.shot_priority) · [Determine range band](01-battle.md#m.shot_range) · [Measure a distance](01-battle.md#m.distance) · [Spend the activation allowance](01-battle.md#m.action_budget)

<a id="m.shot_aim"></a>

#### Prepare an aimed shot

`m.shot_aim` · Source pp. 20–21

**When** — During activation before the attack  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright and free of contact.

**Choice** — Spend one once-per-activation action preparing the next ordinary shooting action in this activation.

**Result** — Add 1 to the hit rolls for the subsequent shooting action.

**Related rules** — [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

<a id="m.attack_connector"></a>

#### Attack across a narrow connector

`m.attack_connector` · Source pp. 21, 43

**When** — As a once-per-activation action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright and free, within 1 inch of the near end.

**Choice** — For the ordinary direct attack, select an opposing unit within 1 inch of the far end.

**Check** — Hit on D6 of 5 or 6, independent of ranged accuracy and hit modifiers.

**Result** — Apply the usual hit consequences on success. A tapered area attack instead automatically hits every unit within 2 inches of the far end.

**Qualified ruling · exceptions and limits**

- The compilation’s separate circular-marker interpretation permits a unit or board point within 1 inch of the far end as its centre. A D6 of 5+ keeps the marker there; otherwise use ordinary scatter. The base connector action does not specify a circular-marker procedure.

**Compilation interpretation** — For a circular area marker choose a fighter within 1 inch of the far opening and centre on it, or choose a board point within that radius. Roll D6: on 5 or 6 the marker stays there; otherwise apply ordinary scatter.

**Related rules** — [Roll the supply die](01-battle.md#m.shot_supply) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Resolve the exceptional scatter pair](01-battle.md#m.area_circle_misfire)

<a id="m.supply_reload"></a>

#### Restore a depleted item

`m.supply_reload` · Source pp. 20, 21, 22, 44, 85, 86, 88

**When** — During the carrier’s activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright and free of contact, or prone and suppressed. A carried item is depleted and has a reloadable profile.

**Choice** — Spend one repeatable action and select an available profile of the depleted item.

**Check** — Roll D6 against the selected profile’s supply target.

**Result** — Meeting the target clears depletion. On failure the item stays depleted.

**Exceptions and limits**

- An unavailable profile cannot be selected. A failed supply check with a restricted-stock mode makes that mode unavailable for the rest of the battle. A different available mode on the item can still be used for the reload. Clearing depletion leaves the failed restricted mode unavailable.
- An item with independently supplied components tracks each component separately.

**Related rules** — [Item modes](appendix-a-glossary.md#r.item_modes) · [Depleted item](appendix-a-glossary.md#t.depleted) · [Track two independent supplies](01-battle.md#m.profile_independent_supply) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Draw on a board cache](01-battle.md#m.supply_cache_use) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.finish_injured"></a>

#### Remove an incapacitated opponent

`m.finish_injured` · Source pp. 21, 94

**When** — During an activation or permitted free follow-up.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright, free of engagement, and an incapacitated enemy within 1 inch and in arc.

**Choice** — Choose one such enemy for a repeatable action.

**Result** — Remove the target immediately.

**Exceptions and limits**

- The post-finisher skill permits an optional move of up to two inches after the finishing action. For an end-of-contact consolidation, apply any applicable distance modifier.

**Related rules** — [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Take a free contact follow-up](01-battle.md#m.contact_followup) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher)

<a id="m.door_remote"></a>

#### Access a door remotely

`m.door_remote` · Source pp. 17, 21

**When** — When spending a once-per-activation action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit is upright and free. Within 1 inch of the linked terminal.

**Check** — Test reasoning with -2 to the roll.

**Result** — On success operate its door for free at any distance from the door.

**Related rules** — [Access binding](appendix-a-glossary.md#r.access_binding) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Set a passage state](01-battle.md#m.door_state)

<a id="m.break_contact"></a>

#### Attempt withdrawal from contact

`m.break_contact` · Source pp. 21–22

**When** — When spending a once-per-activation action while engaged.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test reflex; on success roll D6 for the maximum move distance. Each engaged enemy may also test reflex to make reaction attacks.

**Result** — Success permits withdrawal up to the distance rolled.

**Qualified ruling · exceptions and limits**

- The compilation’s community interpretation puts reactions before movement. A withdrawing unit incapacitated by those reactions still moves using the standing withdrawal allowance. The action entry gives each engaged enemy a reaction check without saying explicitly whether that opportunity survives a failed withdrawal check.

**Compilation interpretation** — Resolve the qualifying enemy reactions before moving. If those reactions seriously injure the withdrawing unit, it still moves as upright for this withdrawal. Ordinary voluntary withdrawal permits up to the rolled D6 inches. The separate compulsory escape uses its 2D6-inch upright distance.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Return contact attacks](01-battle.md#m.contact_reaction)

<a id="m.panic_escape"></a>

#### Resolve compelled escape from contact

`m.panic_escape` · Source pp. 7, 22, 48

**When** — When an upright engaged panicked unit activates  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6 against the escaping unit’s reflex target. On success, each engaging opponent checks its own reflex target on D6.

**Result** — Failure by the panicked unit ends the activation in contact. On success, allow each successful opponent to make reaction attacks before moving the panicked unit.

**Compilation interpretation** — After a successful compulsory escape check, resolve reaction attacks before moving the panicked unit. If those reactions incapacitate it, still use the upright escape distance of 2D6 inches for this move.

**Related rules** — [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Make a compulsory cover move](01-battle.md#m.panic_move)

<a id="m.hunger_relief"></a>

#### Clear hunger through an interaction

`m.hunger_relief` · Source pp. 22, 202, 206

**When** — When a hungry unit may make a contact attack or finish an incapacitated unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The target is prone and incapacitated.

**Check** — Roll on the persistent injury table for the target. Treat result 11 as the 12–26 outcome.

**Result** — Use this one-slot, once-per-activation action in place of the contact attack or finishing action. Apply the table result and clear hunger on the acting unit. On 61–66 remove the target as a casualty. Otherwise it stays on the board and may be selected again.

**Exceptions and limits**

- A hungry unit must substitute this action whenever it has a finishing opportunity.

**Related rules** — [Allocate supplies before selection](03-campaigns.md#m.campaign_ration) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury)

<a id="m.prone_crawl"></a>

#### Move while prone

`m.prone_crawl` · Source pp. 20, 22

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Prone and either suppressed or incapacitated.

**Choice** — Spend both action slots to move up to half the movement rating.

**Result** — Move the unit along the chosen legal route, remaining prone.

**Exceptions and limits**

- For ordinary actions an incapacitated unit is limited to this move. A panic condition can impose a compulsory move.

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Make a compulsory cover move](01-battle.md#m.panic_move)

<a id="m.suppressed_fire"></a>

#### Attack while suppressed

`m.suppressed_fire` · Source pp. 20, 22

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Prone and suppressed.

**Choice** — Spend both action slots on a ranged attack.

**Result** — Use a 360-degree arc. Apply −2 to hit and retain the prone posture.

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed) · [Select the target by priority](01-battle.md#m.shot_priority) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

<a id="m.unstable_activation"></a>

#### Resolve unstable control

`m.unstable_activation` · Source p. 22

**When** — At activation with the unstable-behavior condition.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6.

**Result** — 1–2: mark panicked, or flee if already panicked. 3–4: an opponent may treat this unit as its own for this activation only. 5–6: act normally and test resolve at activation end to clear the condition on success.

**Exceptions and limits**

- In a multi-side battle the other participants roll off for temporary control.
- The 1–2 result removes an already panicked unit even if its side has not failed collective morale.

**Related rules** — [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve a roll-off](01-battle.md#m.rolloff)

<a id="m.turn_facing"></a>

#### Set facing

`m.turn_facing` · Source pp. 15, 22, 27

**When** — At activation before either action, or after moving.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is upright. An ordinary prone unit has no facing or forward arc.

**Choice** — Choose the direction.

**Result** — Set the upright unit’s facing for its forward arc. Standing up from suppression also allows a new facing.

**Related rules** — [Activation](appendix-a-glossary.md#t.activation) · [Unit](appendix-a-glossary.md#t.unit) · [Forward arc](appendix-a-glossary.md#t.facing_arc) · [Prone](appendix-a-glossary.md#t.prone)

**Procedures specified elsewhere**

[Bypass a container lock](06-encounters.md#m.container_open_access) · [Change elevation](01-battle.md#m.climb) · [Determine ordinary upright engagement](01-battle.md#m.standing_contact_state) · [Force a locked passage](01-battle.md#m.door_force) · [Force an objective container](06-encounters.md#m.container_open_force) · [Jump to a lower level](01-battle.md#m.jump_down) · [Make a compulsory cover move](01-battle.md#m.panic_move) · [Move with a portable objective](06-encounters.md#m.container_carry) · [Resolve a contact attack and its replies in order](01-battle.md#m.contact_sequence) · [Set a passage state](01-battle.md#m.door_state) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Stand from suppression](01-battle.md#m.suppressed_stand)

<a id="topic-23"></a>

## Conditional and equipment-specific actions

A nearby control, a carried item, a skill or an encounter objective can open an additional action. First check who has access. Then check position, cost and timing just as for an ordinary action.

### Specification

<a id="m.panel_use"></a>

#### Control a terrain mechanism

`m.panel_use` · Source pp. 23, 30, 31

**When** — As a once-per-activation action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The terrain module is in use. Before play the participants identify which visible control belongs to the feature. The control may be built in or a separate piece beside the feature, such as an adjacent passage terminal. The upright unit is within 1 inch of the control.

**Choice** — On success the operator may immediately trigger one effect of the associated feature. Examples include creating a fuel slick, starting a smoke emission or dropping a suspended hook. Alternatively, shut down the mechanism or restart it if already shut down.

**Check** — Test reasoning with -2 to the roll.

**Result** — During shutdown suspend the feature’s extra rules until the next round’s end phase or earlier reactivation.

*Optional rule.*

**Related rules** — [Select an interactive terrain module](01-battle.md#m.terrain_module) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Check for a leak and slipping movement](01-battle.md#m.terrain_fuel_slick) · [Activate a smoke-emitting fixture](01-battle.md#m.terrain_smoke_vent) · [Select a lower-level target for a lifting hook](01-battle.md#m.terrain_lift_strike)

<a id="m.terrain_platform_charge"></a>

#### Activate a charging platform

`m.terrain_platform_charge` · Source pp. 23, 31, 88

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is upright, free of engagement and within 1 inch of the linked control.

**Choice** — Spend a once-per-activation action.

**Check** — Test reasoning.

**Result** — On success, all attack items carried by any unit standing at least partly on the platform gain the property that a natural 6 to hit wounds automatically. The grant lasts until battle end. On failure, suppress each standing occupant and resolve D6 hits against that unit at strength 2, penetration 0, damage 1 with the same property.

**Exceptions and limits**

- On an open board with no platform or equivalent surface, use units within 3 inches of the feature as the recipients. An adjacent control can substitute for a missing console.
- The failure roll counts hits already awarded. Its face is not a hit roll, so even a 6 does not automatically wound.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit)

<a id="m.terrain_lift_cargo"></a>

#### Change the elevation of a unit or carried object with a hook

`m.terrain_lift_cargo` · Source pp. 23, 31, 32

**When** — When operating a lifting hook during activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — For the direct action the standing operator is within 3 inches of the hook.

**Choice** — Spend one repeatable action and choose an incapacitated unit, a loot container or another comparable portable object.

**Result** — Lift or lower it to a point within 3 inches of the hook that has room for the piece.

**Qualified ruling · exceptions and limits**

- A successful linked panel operation may trigger a hook effect immediately. Source p. 23 also states the operator-to-hook range in its panel listing. The interaction does not explicitly say whether remote triggering waives that range. A shut-down feature grants no special hook effects.
- No numerical pickup radius or requirement that the unit belong to the operator’s side is stated. The 3-inch destination limit is measured from the hook.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Control a terrain mechanism](01-battle.md#m.panel_use)

<a id="m.terrain_lift_strike"></a>

#### Select a lower-level target for a lifting hook

`m.terrain_lift_strike` · Source pp. 23, 31, 32

**When** — When operating a lifting hook during activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — For the direct action the unit is standing and within 3 inches of the hook.

**Choice** — Spend a once-per-activation action to choose an enemy on a lower level than the user and within 3 inches of the vertical running from the hook or its attachment down to ground level.

**Check** — The target tests reflexes.

**Result** — On failure resolve one strength-5, damage-1 hit. On success the target avoids the hit.

**Qualified ruling · exceptions and limits**

- A successful linked panel operation within 1 inch of the panel may trigger the hook effect immediately. Source p. 23 also states the operator’s 3-inch distance from the hook in the panel listing. The source does not specify whether panel use waives that operator-to-hook limit. The target must still be below the operator and within 3 inches of the vertical line. A shut-down feature supplies no hook effects until reactivated.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Reflex](appendix-a-glossary.md#t.reflex) · [Control a terrain mechanism](01-battle.md#m.panel_use) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

<a id="m.terrain_generator_switch"></a>

#### Temporarily disable paired generators

`m.terrain_generator_switch` · Source pp. 23, 32, 88

**When** — During activation at the control of this terrain feature.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The standing operator is within 1 inch of the control.

**Choice** — Spend a once-per-activation action.

**Check** — Test reasoning.

**Result** — A pass disables the generators until this round ends. While active, moving between two generators or ending an action within 1 inch of one suppresses the affected unit, ends its activation and inflicts D3 hits at strength 4, penetration 0 and damage 1, using the automatic-wound-on-hit property. This hazard gives hits directly, so no hit roll can trigger that property. The generators on the tile obstruct sight. The recommended open-board layout groups generators in pairs. There is no maximum number.

**Exceptions and limits**

- On an open board an adjacent control can substitute for a missing console.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Generate a three-value result](01-battle.md#m.dice_three) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit)

<a id="m.terrain_compactor_cycle"></a>

#### Activate a compactor from outside its hazard area

`m.terrain_compactor_cycle` · Source pp. 23, 35

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is upright, free of engagement, outside the compactor and within 1 inch of its control.

**Choice** — Spend a once-per-activation action.

**Check** — Test reasoning.

**Result** — On success remove every unit inside the compactor as a casualty. In a campaign assign the critical persistent-injury outcome directly to each casualty, without rolling.

**Qualified ruling · exceptions and limits**

- The summary prints 61–62. The feature description explicitly identifies 61–65 as the critical outcome. No numerical injury roll is made.
- For open-board setup an adjacent access terminal may substitute when this feature lacks a control console.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve critical care](03-campaigns.md#m.injury_critical_care)

<a id="m.terrain_hatch_cover"></a>

#### Take temporary partial cover at a hatch

`m.terrain_hatch_cover` · Source pp. 23, 34

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The standing unit is within 1 inch of an eligible hatch.

**Choice** — Spend one repeatable action.

**Result** — A unit in contact with the hatch can angle it between itself and an attacker for cover. The repeatable action grants partial cover from within 1 inch. Any movement of the user, including involuntary movement, removes this benefit.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Partial cover](appendix-a-glossary.md#t.partial_cover) · [Classify three-dimensional cover](01-battle.md#m.shot_cover)

<a id="m.terrain_mobile_lift"></a>

#### Operate a movable lifting device

`m.terrain_mobile_lift` · Source pp. 23, 32, 36

**When** — During an activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit’s base touches the lifting device.

**Choice** — A standing operator may spend both action slots to operate the device.

**Check** — Test the unit’s reasoning.

**Result** — On success move the terrain piece up to 10 inches. The operator may accompany it. A hauler can travel on ramps but cannot climb ladders. If it goes off a ledge, resolve damage to it and to affected units as for a falling unit.

**Exceptions and limits**

- Instead of moving the device, a successful operator may use its claw if fitted. Use the claw procedure on Source p. 32.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Double action](appendix-a-glossary.md#t.double_action) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve a fall](01-battle.md#m.fall)

<a id="m.timed_hazard_reduce"></a>

#### Remove one timer counter

`m.timed_hazard_reduce` · Source pp. 7, 23, 37

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Upright, free of contact and within 3 inches of a timed hazard.

**Choice** — Spend both action slots and choose reasoning or composure.

**Check** — Meet the selected rating on 2D6.

**Result** — On success remove one counter from that object.

**Related rules** — [Increment a terrain timer](01-battle.md#m.timed_hazard_tick) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Double action](appendix-a-glossary.md#t.double_action)

<a id="m.field_cache_search"></a>

#### Search for a container during a cache event

`m.field_cache_search` · Source pp. 23, 313

**When** — During activation while the specified cache event applies.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit is standing.

**Choice** — Spend both action slots.

**Check** — Roll D6 and add one for each other friendly unit within 6 inches.

**Result** — On a total of 6 or more, place a loot container touching the user’s base.

**Exceptions and limits**

- The abandoned-factory environment lowers the threshold to 4. In the environment with destabilizing mental effects, an unsuccessful search requires a resolve check, with failure giving the user the unstable condition.

*Optional rule.*

**Related rules** — [Battlefield event](appendix-a-glossary.md#t.environment_event) · [Double action](appendix-a-glossary.md#t.double_action) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Resolve](appendix-a-glossary.md#t.resolve) · [Unstable control](appendix-a-glossary.md#t.unstable) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.signal_arc"></a>

#### Signal a wider viewing arc

`m.signal_arc` · Source pp. 7, 23, 93

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The signalling unit is upright, free of engagement and has the designated communication skill.

**Choice** — Spend both action slots and select an ally within 6 inches.

**Check** — The recipient may immediately attempt a composure check on 2D6.

**Result** — On success the recipient sees in a 360-degree arc until this round’s final phase.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Forward arc](appendix-a-glossary.md#t.facing_arc) · [Composure](appendix-a-glossary.md#t.composure) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Upright and free](appendix-a-glossary.md#t.upright_free)

<a id="m.direct_actions"></a>

#### Give an ally an immediate action allowance

`m.direct_actions` · Source pp. 23, 93

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit is upright, free of engagement and has the command-action skill.

**Choice** — Spend both action slots to designate a friendly unit within 6 inches.

**Result** — The recipient may immediately perform two actions as if activating. Readiness is not required. An existing ready marker stays on the recipient.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Readiness](appendix-a-glossary.md#t.readiness) · [Double action](appendix-a-glossary.md#t.double_action) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Upright and free](appendix-a-glossary.md#t.upright_free)

<a id="m.skill_record_restraint"></a>

#### Record a restraint in place of a finishing action

`m.skill_record_restraint` · Source pp. 21, 23, 93

**When** — When a unit with the restraint skill could perform its finishing action against an enemy.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Meet the finishing action’s normal eligibility.

**Choice** — Use the repeatable restraint action in its place.

**Result** — Record the restrained enemy. At battle wrap-up add one to the roll to determine enemy capture for each enemy restrained.

**Exceptions and limits**

- The restraint record grants a roll modifier. The action does not specify immediate capture, removal or a separate immobilization effect.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Check for a captive](03-campaigns.md#m.custody_check)

<a id="m.skill_mobile_shot"></a>

#### Move twice the movement allowance and then attack

`m.skill_mobile_shot` · Source pp. 23, 95

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has the designated skill, is upright and is free of engagement.

**Choice** — Spend both action slots. Move up to twice the unit’s movement allowance, then make a ranged attack with an eligible item.

**Result** — Apply an additional −1 to the hit roll for the attack.

**Exceptions and limits**

- A cumbersome attack item cannot be used for this action.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Double action](appendix-a-glossary.md#t.double_action) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

<a id="m.equipment_escape_restraint"></a>

#### Escape a movement-restricting attachment

`m.equipment_escape_restraint` · Source pp. 23, 74

**When** — When an affected unit activates.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — An equipped enemy may first attempt to apply the attachment to a target in base contact using a once-per-activation attack. A failed reflex check by the target attaches it.

**Choice** — A standing, restrained unit may spend both action slots to attempt release.

**Check** — Sum 2D6. For this test add 2 to the trapped unit’s strength for each friendly unit in base contact with it.

**Result** — A total at most the adjusted strength frees the target. Otherwise it remains trapped. While trapped it cannot move or attack at range; apply −2 to its contact hit rolls.

**Qualified ruling · exceptions and limits**

- The Source p. 23 heading calls the escape a once-per-activation action, but the instruction beneath it and the equipment description both require a double action.

**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Strength](appendix-a-glossary.md#t.strength) · [Reflex](appendix-a-glossary.md#t.reflex) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Read separate or summed six-sided dice](01-battle.md#m.dice_read_expression)

<a id="m.equipment_single_use_area_table"></a>

#### Resolve a single-use area-effect item

`m.equipment_single_use_area_table` · Source pp. 24, 77

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The standing unit has the unused item.

**Choice** — Spend a once-per-activation action and expend the item.

**Check** — Roll D6.

**Result** — On 1 roll an injury die for the user. On 2–3 place a 5-inch circular marker within D6 inches of the user and roll an injury die per model under it. On 4–5 place the first marker in the same way, then two more 5-inch markers each touching the first; roll one injury die per model under any marker. On 6 roll an injury die for every enemy on the board, converting casualty-removal results to incapacitation.

**Exceptions and limits**

- Remove the spent item from the unit record and from side inventory.

**Related rules** — [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Injury die](appendix-a-glossary.md#t.injury_die) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.equipment_incapacitated_radius"></a>

#### Test incapacitated units near an activated device

`m.equipment_incapacitated_radius` · Source pp. 24, 74

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The standing unit carries the relevant device and can activate it.

**Choice** — Spend both action slots.

**Check** — Each incapacitated unit within 12 inches tests its own resistance.

**Result** — Remove each unit that fails as a casualty. The recipient set includes units from any side.

**Exceptions and limits**

- A later recipient of a transferred device must pass a reasoning check on first attempting activation. Failure postpones the next attempt until its next game.

**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Resistance](appendix-a-glossary.md#t.resistance) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.equipment_terrain_cutter"></a>

#### Apply an automatic hit to a nearby damageable feature

`m.equipment_terrain_cutter` · Source pp. 24, 70

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The standing unit carries the cutting device.

**Choice** — Spend both action slots and pick a door, loot container or other damageable terrain within 1 inch.

**Result** — Apply one automatic strength-8, damage-3 hit to the chosen feature.

**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Hit](appendix-a-glossary.md#t.impact)

<a id="m.straight_transit"></a>

#### Use direct movement equipment

`m.straight_transit` · Source pp. 24, 73

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit is upright, free of engagement and equipped with the direct-movement device.

**Choice** — Spend both action slots and move up to 12 inches along one straight segment in any direction.

**Result** — Set the unit at the chosen endpoint. The route may join different elevations but may not pass through terrain.

**Related rules** — [Position](appendix-a-glossary.md#t.position) · [Double action](appendix-a-glossary.md#t.double_action) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Upright and free](appendix-a-glossary.md#t.upright_free)

<a id="m.equipment_scan_enemy"></a>

#### Mark an enemy with a viewing device

`m.equipment_scan_enemy` · Source pp. 24, 70

**When** — During activation of the equipped unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The standing unit carries this viewing device.

**Choice** — Spend one repeatable action and choose an enemy within 18 inches.

**Result** — Place a revealed marker on that enemy. If the device bearer serves as a patrol guard, roll D6 when the guard activates; on 6 raise the alarm immediately.

**Exceptions and limits**

- The guard roll is a separate effect and does not require a previous scan of that enemy.

**Related rules** — [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Low-light concealment](appendix-a-glossary.md#t.concealment_marker) · [Patrol unit](appendix-a-glossary.md#t.patrol_guard) · [Alarm state](appendix-a-glossary.md#t.alarm_state) · [Check low-light target eligibility](06-encounters.md#m.dark_range)

<a id="m.dose_movement_table"></a>

#### Use the accumulating movement-impairment dose

`m.dose_movement_table` · Source pp. 16, 24, 76

**When** — On taking the repeatable action provided by the first dose item, and while its markers apply.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit carries the eligible item.

**Choice** — A standing bearer may spend one repeatable action to use the item.

**Check** — Roll D6 after use. On 1–3 discard the item.

**Result** — Each use adds one impairment marker until battle end and clears one minor injury if present, including the use that empties the item. Apply the row for the current count. At one, modify ranged hit rolls by −1 and composure checks by +1. At two, use −2 and +2 respectively; when the unit completes a second consecutive move action, failure of a reflex check makes it prone. At three or more, use −3 on ranged hits, −1 on contact hits and +3 on composure. For each ordinary move at that tier, replace the movement rating with D6 inches in the direction shown by the directional die.

**Exceptions and limits**

- The other dose item has its own table despite using the same marker name.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Composure](appendix-a-glossary.md#t.composure) · [Reflex](appendix-a-glossary.md#t.reflex) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Move along a path](01-battle.md#m.ordinary_move) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

<a id="m.dose_target_table"></a>

#### Use the accumulating target-selection dose

`m.dose_target_table` · Source pp. 16, 24, 77

**When** — On taking the repeatable action provided by the second dose item, and while its markers apply.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit carries the eligible item.

**Choice** — A standing bearer may spend one repeatable action to use the item.

**Check** — Roll D6 after use. On 1–2 discard the item.

**Result** — Each use adds one impairment marker until battle end and clears one minor injury if present, even when the item runs out. Apply the row for the current count. At one, modify ranged hit rolls by −1 and composure checks by +2. At two, use −1 and +3 respectively; after choosing a ranged target, randomize the actual target among it and all pieces of either side within 6 inches of it. At three or more, modify ranged hit rolls by −2 and automatically pass composure checks.

**Exceptions and limits**

- The first dose item has a different depletion threshold and modifier table.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Composure](appendix-a-glossary.md#t.composure) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Measure a distance](01-battle.md#m.distance)

<a id="m.equipment_ability_accumulator"></a>

#### Spend stored ability uses or suffer an overload

`m.equipment_ability_accumulator` · Source pp. 24, 75

**When** — After resolving an ability used by or targeting the item bearer, and when the bearer attempts to manifest an ability.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has the accumulating item.

**Choice** — After an ability resolves, add one counter if the bearer used it or was its target. With at least one counter, a standing bearer manifesting an ability may spend a once-per-activation action to trigger the item.

**Check** — For this action roll D6 against the counter total.

**Result** — If the roll is at most the total, remove all counters and immediately use a known ability without testing resolve. Otherwise there is no effect. If the total ever reaches six, immediately remove the item and all counters and roll one injury die for the bearer.

**Related rules** — [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Ability user](appendix-a-glossary.md#t.ability_user) · [Injury die](appendix-a-glossary.md#t.injury_die) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.consumable_use"></a>

#### Apply one temporary effect

`m.consumable_use` · Source pp. 24, 79

**When** — Before the battle or during the user’s activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has an unspent charge.

**Choice** — The user may take the dose before play. During its activation a standing bearer may instead spend a repeatable action to apply the dose to itself.

**Result** — Consume a charge. Apply its listed effect and side effects for this battle unless the specific entry sets another duration.

**Related rules** — [Consumable charge](appendix-a-glossary.md#t.consumable_charge) · [Test overlapping temporary effects](01-battle.md#m.consumable_overlap)

<a id="m.equipment_limit_nearby_actions"></a>

#### Restrict the action allowance of other nearby units

`m.equipment_limit_nearby_actions` · Source pp. 24, 74

**When** — During activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The standing unit carries the relevant device and can activate it.

**Choice** — Spend both action slots.

**Result** — Each other unit within 6 inches may take only a single action during its activation.

**Qualified ruling · exceptions and limits**

- Duration and the effect of subsequent movement on eligibility are unspecified. After a transfer, the new bearer makes the usual reasoning check on first use. Failure defers that bearer’s next attempt until their next battle.

**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Activation](appendix-a-glossary.md#t.activation) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.card_place_carried_hazard"></a>

#### Set the hazard assigned by a tactical card

`m.card_place_carried_hazard` · Source pp. 24, 420, 422, 430

**When** — At battle setup, then during the designated carrier’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The side plays one of the three hazard cards at setup and assigns it to a unit. When using the action the carrier is upright and free of engagement.

**Choice** — Once this game spend both action slots. Place the matching marker within 1 inch of the carrier, then optionally move the carrier up to D6 inches.

**Result** — Leave that marker on the board. If the carrier is removed as a casualty before setting it, roll D6. On 1 resolve the triggered hazard centred on its base. On 2–3 place its marker where the carrier stood. On 4–6 discard the card.

**Qualified ruling · exceptions and limits**

- Two card setup lines use the first variant’s item name. Their titles, action and outcome consistently identify each card’s own marker.

| Field | Value |
| --- | --- |
| marker profile by kind | area impact = [Five-inch displacement marker profile](01-battle.md#m.profile_catalogue_marker_displacement) · area thermal = [Five-inch high-penetration marker profile](01-battle.md#m.profile_catalogue_marker_short_property) · area gas = [Five-inch direct-injury marker profile](01-battle.md#m.profile_catalogue_marker_gas) |


**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Double action](appendix-a-glossary.md#t.double_action) · [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity) · [Five-inch displacement marker profile](01-battle.md#m.profile_catalogue_marker_displacement) · [Five-inch high-penetration marker profile](01-battle.md#m.profile_catalogue_marker_short_property) · [Five-inch direct-injury marker profile](01-battle.md#m.profile_catalogue_marker_gas)

<a id="m.mission_visit_counter"></a>

#### Count repeated actions in an enemy zone

`m.mission_visit_counter` · Source pp. 24, 181, 182

**When** — While holding a repeat-action classified objective.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has reached the opponent’s deployment zone.

**Choice** — A standing unit may spend a once-per-activation action on the task for its assigned profile.

**Result** — Record each use for the side. The first profile lets the side claim one standing after two uses. The tiered profile describes its objective as claimed after two uses, for one standing. At four uses it allows a claim worth two standing in total. Both profiles belong to classification two and use one D6 for an opposing-classification claim.

**Qualified ruling · exceptions and limits**

- For these profiles, a nonstandard opposing deployment zone permits discarding the card and drawing another.
- The general claim procedure permits a declaration once the criteria are met and makes that declaration binding. The tiered profile does not explain how its four-use reward interacts with a claim already declared at two uses.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 1 · classification = 2 · conflict d6 = 1 · Source p. = 182), (suit = diamonds · rank = 2 · classification = 2 · conflict d6 = 1 · Source p. = 182) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Standing score](appendix-a-glossary.md#t.standing_score)

<a id="m.mission_centre_charge"></a>

#### Complete a carrier-specific objective at the board centre

`m.mission_centre_charge` · Source pp. 24, 182

**When** — When holding the private centre-placement objective, then during play and at battle end.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Assign one crew member as carrier.

**Choice** — The standing carrier may spend both action slots within 6 inches of the centre to plant the charge.

**Result** — After a successful placement it discharges at battle end. Remove every unit within 6 inches of the board centre as a casualty and allow the side to claim four standing. Use the opposing-classification 3D6 test when applicable.

**Exceptions and limits**

- If the carrier is removed as a casualty before planting, replace that piece with the fragmentation hazard marker.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 4 · classification = 2 · conflict d6 = 3 · Source p. = 182) |


**Related rules** — [Double action](appendix-a-glossary.md#t.double_action) · [Objective points](appendix-a-glossary.md#t.mission_score) · [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test the nearby hazard](06-encounters.md#m.proximity_trigger)

<a id="m.setup_objective_sites"></a>

#### Select three eligible objective sites

`m.setup_objective_sites` · Source pp. 25, 184

**When** — When using the three-site interaction assignment  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side holds the matching hidden assignment.

**Choice** — Designate three terrain pieces or door controls.

**Result** — Every site must lie at least 6 inches from the side’s deployment zone. Each pair of sites must be at least 8 inches apart.

**Related rules** — [Private objective](appendix-a-glossary.md#t.hidden_assignment) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Access point](appendix-a-glossary.md#t.access_point) · [Accumulate successful site interactions](01-battle.md#m.site_interact) · [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Map an ordinary playing-card deck to classed assignments](03-campaigns.md#m.mission_deck_key)

<a id="m.site_interact"></a>

#### Accumulate successful site interactions

`m.site_interact` · Source pp. 7, 25, 184

**When** — During activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is upright, unengaged, on the assigned side and within 1 inch of a designated site.

**Choice** — Spend both action slots.

**Check** — Test reasoning on 2D6.

**Result** — A successful check adds one to the side’s count. At three successes it may claim 150 currency. The card belongs to classification two. A claim by the opposite classification uses a base of 2D6 for its classification check.

**Qualified ruling · exceptions and limits**

- The text sets a total of three successes and names three sites, without expressly requiring a different site on each success.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 13 · classification = 2 · conflict d6 = 2 · Source p. = 184) |


**Related rules** — [Select three eligible objective sites](01-battle.md#m.setup_objective_sites) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Double action](appendix-a-glossary.md#t.double_action) · [Private objective](appendix-a-glossary.md#t.hidden_assignment) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Currency](appendix-a-glossary.md#t.currency) · [Deal classified side objectives](03-campaigns.md#m.mission_deal)

<a id="m.mission_shadow_target"></a>

#### Follow a designated opponent

`m.mission_shadow_target` · Source pp. 25, 185

**When** — Choose the subject during the readiness step of any priority phase. During the remaining battle the assignment enables the following action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The side holds the tracking assignment. Randomly select the subject from the opposing crew. A follower must be within 12 inches of that subject.

**Choice** — A standing follower may spend both action slots to start tracking the selected subject.

**Result** — The follower takes no other action this turn. When the subject moves, move the follower to keep within 12 inches, stopping if impassable terrain or an enemy obstructs it. At battle end the side may claim if one of its units is still tracking an opposing unit.

**Exceptions and limits**

- The card grants 50 currency and one chosen concealment-group skill for a friendly member who participated in this battle. A conflicting claim uses three dice.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 8 · classification = 1 · conflict d6 = 3 · Source p. = 185) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Private objective](appendix-a-glossary.md#t.hidden_assignment) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Currency](appendix-a-glossary.md#t.currency) · [Double action](appendix-a-glossary.md#t.double_action)

<a id="m.mission_record_commander"></a>

#### Record an opposing commander and extract the recorder

`m.mission_record_commander` · Source pp. 25, 186

**When** — At the start of an activation, then at the start of a later activation of the same unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The side holds the commander-recording assignment. The first activation begins within 6 inches of the opposing commander.

**Choice** — A standing unit may spend both action slots to record the commander.

**Result** — If this unit starts a later activation within 1 inch of any board edge, it may leave with the record. This exit causes no casualty. After this extraction the side may claim at battle end for two standing.

**Exceptions and limits**

- The mismatched-classification test for this assignment uses one D6.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 10 · classification = 1 · conflict d6 = 1 · Source p. = 186) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Commander](appendix-a-glossary.md#t.commander) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Double action](appendix-a-glossary.md#t.double_action)

<a id="m.scenario_scale_wall"></a>

#### Ascend a scenario wall in two activations

`m.scenario_scale_wall` · Source pp. 23, 26, 466

**When** — At the start of the attacker’s activation in the settlement-assault encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The linked historical settlement-assault encounter is enabled with three-dimensional open terrain. The attacker begins its activation touching the wall.

**Choice** — A standing attacker may spend both action slots to scale the wall.

**Result** — Place that attacker on top after its second consecutive scaling action. It must satisfy the starting-contact condition for each action.

**Exceptions and limits**

- The walled-tile version offers locked doors or a passage-creating card to bypass the barrier. The open-board version also permits a breach through the gateway.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Double action](appendix-a-glossary.md#t.double_action) · [Activation](appendix-a-glossary.md#t.activation) · [Walled tile](appendix-a-glossary.md#t.board_tile) · [Door](appendix-a-glossary.md#t.passage)

<a id="m.skill_contact_impact"></a>

#### Resolve a skill-based contact impact

`m.skill_contact_impact` · Source pp. 26, 91, 251

**When** — During activation with the counter-risk contact skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The actor is upright and engaged.

**Choice** — Spend a once-per-activation action and pick an engaged enemy.

**Check** — Roll two D6 separately against the target’s resistance.

**Result** — If either die reaches or exceeds resistance, apply one hit to the target with the actor’s strength increased by 2 and damage 2. If both dice fall short, the actor instead suffers one hit at its own strength and damage 1.

**Related rules** — [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Resistance](appendix-a-glossary.md#t.resistance) · [Strength](appendix-a-glossary.md#t.strength) · [Hit](appendix-a-glossary.md#t.impact)

<a id="m.equipment_apply_restraint"></a>

#### Restrain a contacted opponent

`m.equipment_apply_restraint` · Source pp. 26, 74

**When** — During the equipped unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The actor is standing and engaged, carries the restraint item, and touches the enemy’s base.

**Choice** — Take a once-per-activation action to apply the item.

**Check** — The target tests reflex.

**Result** — A pass prevents restraint. On failure the target stays in place, cannot move or attack at range, and suffers −2 to hit with contact attacks. It may try the item’s release action later.

**Related rules** — [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Reflex](appendix-a-glossary.md#t.reflex) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy)

<a id="m.mission_place_evidence"></a>

#### Record a claim beside a disabled opponent

`m.mission_place_evidence` · Source pp. 21, 26, 184

**When** — During the unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The side holds the evidence assignment. The acting unit is standing within 1 inch of an incapacitated enemy.

**Choice** — Substitute a once-per-activation action for the ordinary finishing action.

**Result** — Record one use for the side. After two uses the side may claim 100 currency. A mismatched classification uses a 2D6 test.

**Qualified ruling · exceptions and limits**

- The action list groups this entry under standing units in contact. The card itself calls for a standing actor and an incapacitated enemy within 1 inch. The ordinary finishing action requires freedom from engagement and a target within the forward arc. The texts do not settle all eligibility interactions.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 1 · classification = 1 · conflict d6 = 2 · Source p. = 184) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Currency](appendix-a-glossary.md#t.currency)

<a id="m.mission_contact_collection"></a>

#### Claim a contact objective in place of attacking

`m.mission_contact_collection` · Source pp. 26, 183

**When** — During the unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The side holds the collection assignment and this standing unit is engaged with an enemy.

**Choice** — Use a double action in place of the ordinary contact attack.

**Result** — One use enables the side to claim 100 currency. A mismatched classification uses a single D6.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 7 · classification = 2 · conflict d6 = 1 · Source p. = 183) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Double action](appendix-a-glossary.md#t.double_action) · [Currency](appendix-a-glossary.md#t.currency)

<a id="m.ability_attempt"></a>

#### Activate a rated ability

`m.ability_attempt` · Source pp. 26, 50, 51

**When** — When an eligible unit takes a known ability action.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Choice** — During a normal activation, choose one or more known abilities within the available action allowance. Each profile specifies a repeatable, once-per-activation or double action.

**Check** — Test resolve on 2D6.

**Result** — On success resolve its effect immediately unless countered. A failed check spends the action.

**Exceptions and limits**

- Failed double 1 adds a risk-table roll. Successful double 6 applies the effect without a counter attempt and adds a risk-table roll.

**Related rules** — [Ability effect](appendix-a-glossary.md#t.ability_effect) · [Contest an ability roll](01-battle.md#m.ability_react) · [Resolve a control failure or surge](01-battle.md#m.ability_risk) · [Ability user](appendix-a-glossary.md#t.ability_user) · [Spend the activation allowance](01-battle.md#m.action_budget)

<a id="m.ability_risk"></a>

#### Resolve a control failure or surge

`m.ability_risk` · Source pp. 26, 50, 51

**When** — On a qualifying extreme pair when activating an ability or attempting to counter.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Check** — Sum 2D6.

**Result** — 2–3: Each unit touched by a 5-inch circle centred on the user tests resolve and loses one reserve point on failure. Then remove the user as a casualty. 4–5: Redirect the power to its user regardless of range. For a beneficial power, cancel its normal effects, suppress the user and inflict a strength-6, damage-2 hit that ignores armour saves. 6–8: Give the user the unstable condition and apply its activation procedure. 9–10: The user may immediately attempt the same power again at no action cost, or one of its own powers if responding to the opposing power. After resolving the power, suppress the user and apply a strength-4, damage-1 hit that ignores armour saves. 11–12: Increase movement, strength, resistance and attack count by 3 each. Set contact accuracy to 2+ and unarmed attacks to damage 2 and penetration −1. Remove the user as a casualty during the following round’s final phase or immediately if it gets this result again.

**Qualified ruling · exceptions and limits**

- A free attempt from the 9–10 result may trigger another risk roll.
- For a power check, the detailed activation rule specifies a failed double 1 or a successful double 6. The risk table introduction lists either extreme pair without stating that condition. The source leaves a modified check with the opposite outcome unresolved.

**Related rules** — [Ability effect](appendix-a-glossary.md#t.ability_effect) · [Contest an ability roll](01-battle.md#m.ability_react) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Unstable control](appendix-a-glossary.md#t.unstable)

<a id="m.ability_maintain"></a>

#### Maintain a continuous effect

`m.ability_maintain` · Source pp. 26, 50

**When** — At the start of the originating unit’s next activation.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The unit has a continuous effect active.

**Choice** — Use the first action for repeatable maintenance or allow the effect to expire.

**Check** — Test resolve with +3.

**Result** — Successful maintenance extends the effect another round. A unit can maintain only one continuous effect. Incapacitation or removal of the originator ends it immediately.

**Related rules** — [Ability effect](appendix-a-glossary.md#t.ability_effect) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Contest an ability roll](01-battle.md#m.ability_react)

<a id="m.ability_prepare"></a>

#### Prepare a resolve check

`m.ability_prepare` · Source pp. 26, 50

**When** — As a once-per-activation action before another action.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Result** — Add 1 to the resolve roll if the subsequent action uses such a check.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve](appendix-a-glossary.md#t.resolve)

**Procedures specified elsewhere**

[Advance or trigger an armed raid marker](06-encounters.md#m.scenario_raid_timer_check) · [Arm a marked raid objective](06-encounters.md#m.scenario_arm_timer) · [Collect a resource from a deposit](06-encounters.md#m.scenario_harvest_deposit) · [Cross the scenario river on floating terrain](06-encounters.md#m.scenario_debris_crossing) · [Deactivate an armed raid objective](06-encounters.md#m.scenario_disarm_timer) · [Disable an opposing local bonus](06-encounters.md#m.border_objective) · [Free an adjacent detainee](06-encounters.md#m.rescue_assisted) · [Get onto or leave a scenario transport](06-encounters.md#m.scenario_board_transport) · [Leave a removed unit available as an objective](06-encounters.md#m.scenario_retain_casualty) · [Move a retained casualty with the acting unit](06-encounters.md#m.scenario_drag_casualty) · [Open the extraction route](06-encounters.md#m.device_door) · [Recruit or turn an unaffiliated scenario unit](06-encounters.md#m.scenario_convert_bystander) · [Score from contact with a retained casualty](06-encounters.md#m.scenario_score_casualty) · [Take cargo from a moving objective](06-encounters.md#m.scenario_collect_transport_cargo) · [Take temporary control of an inactive device](06-encounters.md#m.device_start)

<a id="topic-27"></a>

## Movement, climbing, obstacles and falls

Declare the intended move before measuring. Follow the route in inches, paying for each bend and any difficult or vertical section. Ordinary moves may bend. A charge takes the shortest possible route. If the allowance falls short, move as far as permitted toward the destination. A charge that cannot reach contact stops at least 1 inch from the enemy. [Movement, Source pp. 21, 27–29](#m.ordinary_move)

### Specification

<a id="m.enemy_spacing"></a>

#### Keep clearance from enemies

`m.enemy_spacing` · Source pp. 21, 27

**When** — During movement in an activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Keep at least 1 inch clear of enemies. A charging unit may enter the clearance of one or more enemies if it finishes touching at least one enemy base. If it falls short of contact, stop 1 inch away.

**Exceptions and limits**

- A prone incapacitated opponent does not impose the ordinary exclusion. For involuntary entry resolve the forced move and all its effects first. Unless either unit is prone and incapacitated, move the displaced unit by the shortest route until it is 1 inch from the enemy.

**Related rules** — [Engagement](appendix-a-glossary.md#t.contact) · [Close into contact](01-battle.md#m.charge_in)

<a id="m.directed_move"></a>

#### Move directly toward or away

`m.directed_move` · Source p. 27

**When** — When an effect specifies a direct line relative to another unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Trace the straight line through the two base centers. Follow that line toward or away for the required distance. A wall, impassable feature or closed door stops the move at contact.

**Related rules** — [Measure a distance](01-battle.md#m.distance) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Position](appendix-a-glossary.md#t.position)

<a id="m.danger_cross"></a>

#### Test a hazardous crossing

`m.danger_cross` · Source pp. 7, 28, 48

**When** — On crossing dangerous ground.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Make a reflex check.

**Result** — Pass to cross. Failure removes the piece and triggers the lasting-injury roll in campaign play.

**Related rules** — [Pay terrain costs](01-battle.md#m.rough_move) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

<a id="m.climb"></a>

#### Change elevation

`m.climb` · Source p. 28

**When** — When reaching a vertical surface.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A flat surface with space for the base is reachable by the end of this activation.

**Choice** — Choose the ascent or descent.

**Result** — Spend double the vertical distance on an ordinary climb. A ladder or stairs uses ordinary movement. An upward step of at most half an inch costs no extra.

**Exceptions and limits**

- An overhang beyond 1 inch blocks the climb. A move may end mid-climb only if the next action immediately finishes it. If the activation cannot reach a landing, stay at the declaration point.

**Related rules** — [Structure](appendix-a-glossary.md#t.structure) · [Move along a path](01-battle.md#m.ordinary_move) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance)

<a id="m.barricade_contact"></a>

#### Resolve contact across a barricade

`m.barricade_contact` · Source p. 28

**When** — When deciding contact eligibility across a barricade or resolving a contact attack across it.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The participants use the compilation's community interpretation for barricades. Two opposing bases touch opposite sides of the same barricade and are no more than half an inch apart.

**Result** — Count the two units as engaged with one another across the barrier. Subtract one from each contact hit roll made across it in this way.

| Field | Value |
| --- | --- |
| maximum base separation in | 0.5 |
| across barrier hit modifier | -1 |


*Optional rule.*

**Related rules** — [Engagement](appendix-a-glossary.md#t.contact) · [Position](appendix-a-glossary.md#t.position) · [Select contact attacks](01-battle.md#m.contact_select) · [Resolve a contact hit](01-battle.md#m.contact_hit)

<a id="m.site_connector"></a>

#### Site a narrow terrain connector

`m.site_connector` · Source pp. 28, 325

**When** — When the battlefield setup permits placement of a narrow passage.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose a wall two inches wide or another otherwise impassable terrain feature for the connector to cross.

**Check** — The passage itself may be at most two inches long.

**Result** — Establish an entrance on each side. Units may use the specific two-slot traversal action to cross there.

| Field | Value |
| --- | --- |
| maximum connector length in | 2 |
| specified wall width in | 2 |


**Related rules** — [Place obstacles and connecting passages](06-encounters.md#m.tile_place_obstacles) · [Traverse a narrow connector](01-battle.md#m.traverse_connector) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Double action](appendix-a-glossary.md#t.double_action)

<a id="m.jump_down"></a>

#### Jump to a lower level

`m.jump_down` · Source p. 28

**When** — During movement to a lower level.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Attempt the descent.

**Check** — Test reflex with no penalty through 2 inches, then subtract one per further 2 inches or fraction.

**Result** — On failure resolve a fall.

**Related rules** — [Resolve a fall](01-battle.md#m.fall) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.edge_test"></a>

#### Check a fall from an edge

`m.edge_test` · Source p. 29

**When** — On changing from standing to prone.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is within half an inch of a level or platform edge, or within half an inch of a pit.

**Check** — Test reflex. For the platform-edge test add 1 if a railing or similar barrier at least half an inch high borders the nearest edge. On either test an unmodified 1 fails.

**Result** — Failure causes a fall. A fall into a pit immediately removes the unit and causes one persistent-injury roll in a campaign.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve a fall](01-battle.md#m.fall)

<a id="m.fall"></a>

#### Resolve a fall

`m.fall` · Source pp. 29, 48

**When** — After a fall starts.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Suppress the falling unit and end its activation. For a fall of at least 3 inches round height upward to whole inches. Height bands 3–5, 6–7, 8–9 and 10+ inflict one hit of (strength, penetration, damage) (3,0,1), (5,-1,1), (7,-2,2) and (9,-3,3) respectively.

**Exceptions and limits**

- A unit underneath is suppressed and takes the same hit. Move the faller just far enough to clear the other base. After resolving hits, if that other unit is an enemy and neither is prone and incapacitated, move the faller by the shortest route until it is 1 inch from the enemy. Landing within half an inch of another edge requires a further reflex check to avoid falling again.

| Field | Value |
| --- | --- |
| minimum height in | 3 |
| round height | up |
| hits by height | (from in = 3 · strength = 3 · penetration = 0 · damage = 1), (from in = 6 · strength = 5 · penetration = -1 · damage = 1), (from in = 8 · strength = 7 · penetration = -2 · damage = 2), (from in = 10 · strength = 9 · penetration = -3 · damage = 3) |


**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Structure](appendix-a-glossary.md#t.structure) · [Check a fall from an edge](01-battle.md#m.edge_test)

<a id="m.cross_pit"></a>

#### Cross an open pit

`m.cross_pit` · Source pp. 21, 28, 29, 40

**When** — When a moving unit attempts to cross a pit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has enough movement left to span the opening.

**Choice** — Use the ordinary gap procedure to cross the opening.

**Check** — Compare the opening with the width of the base. Only a wider opening requires the gap-crossing reflex check.

**Result** — Continue movement on a successful crossing. If the unit falls into the pit, remove it as a casualty immediately. In a campaign, resolve one persistent-injury roll for it.

**Exceptions and limits**

- Changing from standing to prone within half an inch of a pit requires the separate edge check. A failed check or an unmodified 1 makes the unit fall into the pit. The fragile-floor effect can also displace a unit into it.
- A collapsed-section tile contains one or more openings using this pit procedure.

**Related rules** — [Cross a gap](01-battle.md#m.cross_gap) · [Check a fall from an edge](01-battle.md#m.edge_test) · [Test a fragile floor area](01-battle.md#m.pit_floor_shift) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Casualty removal](appendix-a-glossary.md#t.casualty)

<a id="m.pit_floor_shift"></a>

#### Test a fragile floor area

`m.pit_floor_shift` · Source p. 29

**When** — When an attack item with the circular-blast property leaves its marker centre on a tile with the collapse property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is on that tile.

**Check** — Roll D6 separately for each unit on the tile. The entry calls for a failed test but gives no passing result.

**Result · qualified ruling** — For a failed test move the unit D3 inches toward the nearest pit. Entry into the pit removes it. Record the missing threshold before using this optional feature.

**Related rules** — [Check a fall from an edge](01-battle.md#m.edge_test) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Cross an open pit](01-battle.md#m.cross_pit) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

**Procedures specified elsewhere**

[Assign an impassable terrain property](01-battle.md#m.designate_impassable) · [Close into contact](01-battle.md#m.charge_in) · [Cross a gap](01-battle.md#m.cross_gap) · [Move along a path](01-battle.md#m.ordinary_move) · [Pay terrain costs](01-battle.md#m.rough_move) · [Set facing](01-battle.md#m.turn_facing) · [Traverse a narrow connector](01-battle.md#m.traverse_connector)

<a id="topic-30"></a>

## Interactive terrain and tile hazards

Some features can be operated. Identify the control, its linked feature and every affected occupant before rolling. Opening a passage or moving a platform can change what the next unit can do.

### Specification

<a id="m.terrain_module"></a>

#### Select an interactive terrain module

`m.terrain_module` · Source p. 30

**When** — When selecting the scenario or preparing terrain.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Participants agree to the module, or the moderator selects it in moderated play.

**Result** — Before play, agree which terrain pieces use each additional rule.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

<a id="m.terrain_hazard_target"></a>

#### Resolve an attack on a hazardous fixture

`m.terrain_hazard_target` · Source pp. 31, 44

**When** — On declaring a contact or ranged attack, or after a ranged attack misses a unit screened by this fixture.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The selected fixture is designated as a dangerous attackable feature.

**Choice** — For a deliberate attack select a point on the fixture and target it as an opposing unit.

**Check** — For a miss against a unit using it as cover, apply the stray-shot procedure to the fixture.

**Result** — For a stray hit use the point on the fixture nearest the originally targeted unit. On any hit skip wound and protection checks against the fixture and resolve its listed effect.

**Exceptions and limits**

- The fixture rule calls for a stray check when it grants cover. The ordinary stray procedure checks intervening pieces in a one-inch corridor or engaging the target. The terrain text does not specify how to reconcile a covering fixture outside that set.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Classify three-dimensional cover](01-battle.md#m.shot_cover) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.terrain_furnace_crossing"></a>

#### Apply a heated pit’s fall and sight modifiers

`m.terrain_furnace_crossing` · Source p. 32

**When** — When a unit falls into a heated pit or makes a ranged attack across it.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The feature is designated as a heated pit.

**Result** — Use ordinary pit rules. For a campaign fall, assign the critical persistent injury result (61–65) directly. Apply an additional −1 to hit to every ranged attack made across the feature.

*Optional rule.*

**Related rules** — [Cross an open pit](01-battle.md#m.cross_pit) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Classify three-dimensional cover](01-battle.md#m.shot_cover)

<a id="m.terrain_hazard_geometry"></a>

#### Define the playable geometry of an adapted tile feature

`m.terrain_hazard_geometry` · Source pp. 32, 33, 34, 35, 37, 38, 40, 41, 42

**When** — During board setup, when adapting a tile feature to three-dimensional terrain.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participants choose to use a feature away from its printed tile geometry.

**Choice** — A heated pit, open current, trapping vat or compaction pit may be elevated, with ordinary platforms or walkways above it. A suction fixture may sit upright in a wall at any level. Flood water may occupy a pool or the entire ground level. Select the actual hazard areas when placing these features.

**Result** — Use a clearly defined fuel-storage footprint for the area that later burns, identifiable boundaries for the spore area, and identifiable individual nest locations from which to measure proximity. On the open board, darkness can be assigned to selected areas even when other areas are lit.

**Exceptions and limits**

- The examples permit alternative geometry. They supply no universal fixture size or elevation. An optional layout can consist entirely of elevated walkways with no ground level; the setup example gives no new damage schedule.

*Optional rule.*

**Related rules** — [Select an interactive terrain module](01-battle.md#m.terrain_module) · [Escape a trapping vat or a compaction pit](01-battle.md#m.terrain_trap_pit_escape) · [Resolve movement into a burned storage footprint](01-battle.md#m.terrain_fuel_storage_afterburn) · [Resolve exposure beside a spore patch](01-battle.md#m.terrain_spore_exposure) · [Test the end of an activation near a burst feature](01-battle.md#m.hazard_contact_burst) · [Apply darkness to a designated area](01-battle.md#m.terrain_local_darkness) · [Board](appendix-a-glossary.md#t.board) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

<a id="m.terrain_claw_climb"></a>

#### Use a suspended lifting point to climb

`m.terrain_claw_climb` · Source pp. 28, 31, 32

**When** — During an activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The feature is active. The unit is within 3 inches of the vertical segment from the fitting, or its attachment to the structure, down to ground level.

**Choice** — Spend a repeatable action to climb up or down.

**Result** — Resolve the climb using the ordinary elevation procedure.

**Exceptions and limits**

- Use ordinary climb costs and landing conditions. The fixture supplies access and gives no separate movement rate. A shut-down feature grants no special climb access.

*Optional rule.*

**Related rules** — [Change elevation](01-battle.md#m.climb) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Control a terrain mechanism](01-battle.md#m.panel_use)

<a id="m.terrain_energy_pipe_breach"></a>

#### Resolve a breach of a high-energy conduit

`m.terrain_energy_pipe_breach` · Source pp. 31, 33, 43, 63

**When** — After a ranged or contact attack hits the designated pipe or generator.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The fixture is classed as dangerous industrial terrain.

**Check** — Roll D6 plus the attack profile’s strength. On 9 or more, centre a 5-inch circular marker on the point hit.

**Result** — Each unit touched by that marker tests reflex. On failure it receives a hit from the cited energy-grenade profile (strength 5, penetration −1, damage 2).

**Exceptions and limits**

- The fixture’s 5-inch marker selects recipients; the grenade profile lists its own 3-inch marker for ordinary grenade use.
- A shut-down conduit cannot rupture. The fixture says each touched unit tests. The ordinary circular marker excludes bases screened from its centre by a wall or solid feature. The fixture text does not state which condition takes precedence for a screened but touched base.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Reflex](appendix-a-glossary.md#t.reflex) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Resolve an attack on a hazardous fixture](01-battle.md#m.terrain_hazard_target) · [Control a terrain mechanism](01-battle.md#m.panel_use) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Thrown three-inch profile with a supply-alert check](01-battle.md#m.profile_catalogue_throw_overheat)

<a id="m.terrain_energy_pipe_light"></a>

#### Apply conduit illumination and optical interference

`m.terrain_energy_pipe_light` · Source p. 33

**When** — When resolving visibility in darkness or targeting a unit near the fixture.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The fixture is an energised pipe or its matching generator.

**Result** — In a darkness scenario the fixture illuminates everything within 6 inches. In any battle, the two specified optical aids (the sight and wearable low-light optics) give no targeting benefit against a unit within 3 inches of the fixture.

*Optional rule.*

**Related rules** — [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Check low-light target eligibility](06-encounters.md#m.dark_range) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles)

<a id="m.terrain_energy_canister"></a>

#### Use or move a portable energy supply canister

`m.terrain_energy_canister` · Source pp. 21, 33, 63, 86, 89, 328

**When** — When using a cache, moving a load, or declaring an improvised attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The designated canister is on the board.

**Choice** — Use it as a cache for the matching energy-profile family, move it as a portable objective container, or use it as a thrown attack while in base contact.

**Result** — For the thrown attack apply −2 to the hit roll, resolve the cited grenade profile and remove the used canister. The profile has long range of three times user strength, strength 5, penetration −1, damage 2, supply target 4+, a 3-inch circular marker and the thrown and unstable properties.

**Exceptions and limits**

- The supply benefit includes combined items with a matching energy component.
- The restricted cache names the matching sidearm, longarm, heavy item and combination item. Use the ordinary cache and carry procedures for their own range, eligibility and exhaustion. A used board token is removed regardless of whether its attack hits.
- The ordinary thrown procedure rolls no supply die during the attack. The linked instability property requires the supply symbol on that die; the printed entries supply no substitute trigger.

*Optional rule.*

**Related rules** — [Draw on a board cache](01-battle.md#m.supply_cache_use) · [Move with a portable objective](06-encounters.md#m.container_carry) · [Supply cache](appendix-a-glossary.md#t.supply_cache) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Thrown three-inch profile with a supply-alert check](01-battle.md#m.profile_catalogue_throw_overheat)

<a id="m.terrain_fuel_pipe_breach"></a>

#### Resolve sensory or burning effects from a breached fuel conduit

`m.terrain_fuel_pipe_breach` · Source pp. 31, 33, 43, 85, 86

**When** — After a ranged or contact attack hits the designated pipe or reservoir.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The fixture is classed as dangerous industrial terrain.

**Check** — Roll D6 plus attacking profile strength. On 9 or more, centre a 5-inch circular marker on the point hit. Each touched unit tests reflex.

**Result** — On failure apply sensory disruption. If the triggering profile had the burning property, apply a hit from the fixture’s strength-4, penetration −1, damage-1 burning template profile instead.

**Qualified ruling · exceptions and limits**

- A disabled fixture cannot trigger. The fixture says every touched unit tests, while the ordinary circular marker excludes bases screened by a wall or solid feature. The fixture gives no explicit precedence for an overlapped but screened base.
- Use the single reflex check for the selected branch. A failed check gives either the sensory condition or one hit using the specified profile. Do not place another template.

*Optional rule.*

**Related rules** — [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Reflex](appendix-a-glossary.md#t.reflex) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Control a terrain mechanism](01-battle.md#m.panel_use) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Resolve an attack on a hazardous fixture](01-battle.md#m.terrain_hazard_target)

<a id="m.terrain_fuel_slick"></a>

#### Check for a leak and slipping movement

`m.terrain_fuel_slick` · Source pp. 31, 33, 305

**When** — In each final phase or immediately after successful use of an associated control, then after a qualifying movement.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use each enabled fuel pipe length or reservoir separately.

**Choice** — An operator who succeeds at the associated panel may select the leak as its immediate effect.

**Check** — For automatic activation, roll D6 per fixture. A 6 causes a leak, or 4+ in the designated industrial environment. Panel activation uses the panel’s own reasoning check. When an ordinary repeatable move or double-action rush takes a unit within 3 inches of the leaking fixture, test reflex after completing that move.

**Result** — On failure the unit becomes prone and suppressed. For a failed rush, end the movement 1 inch away from opposing units, without entering contact.

**Qualified ruling · exceptions and limits**

- The source gives no duration or clearance rule for a slick and does not specify how a subsequent activation roll affects an earlier slick.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Reflex](appendix-a-glossary.md#t.reflex) · [Prone](appendix-a-glossary.md#t.prone) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Move along a path](01-battle.md#m.ordinary_move) · [Double action](appendix-a-glossary.md#t.double_action) · [Apply the industrial setup and rewards](04-moderated-play.md#m.field_environment_industrial) · [Control a terrain mechanism](01-battle.md#m.panel_use)

<a id="m.terrain_fuel_supply"></a>

#### Modify ammunition availability near a fuel fixture

`m.terrain_fuel_supply` · Source pp. 31, 33, 87, 88

**When** — While the carrier is within 3 inches of the pipe or reservoir.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack profile’s supply and burning properties determine the benefit. The fixture’s additional rules are active.

**Result** — A burning profile that ordinarily forbids reloading loses that restriction while in range. A qualifying profile without the restriction instead gains automatic reload, with the normal reload action cost.

**Qualified ruling · exceptions and limits**

- The second sentence says a profile without the restriction gains the automatic reload property; it does not repeat the first sentence’s burning qualifier. The source leaves its application to unrelated profiles unclear.

*Optional rule.*

**Related rules** — [Restore supply without testing](01-battle.md#m.automatic_reload) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Control a terrain mechanism](01-battle.md#m.panel_use)

<a id="m.terrain_drain_current"></a>

#### Test footing in a fast current

`m.terrain_drain_current` · Source p. 33

**When** — Upon moving into the channel for any reason or on starting an activation within it.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit enters or starts inside the channel.

**Check** — Roll D6 plus the unit’s strength. A total of 7 or more maintains footing.

**Result** — On a lower total the unit becomes prone and suppressed. The text also directs immediate casualty removal for a unit that began its activation already prone and suppressed in the channel, with exactly one persistent-injury roll during campaign play.

**Qualified ruling · exceptions and limits**

- The removal clause follows the failed-check sentence without expressly saying whether an already-suppressed starter can resist removal with a successful test.

*Optional rule.*

**Related rules** — [Strength](appendix-a-glossary.md#t.strength) · [Prone](appendix-a-glossary.md#t.prone) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

<a id="m.terrain_trap_pit_escape"></a>

#### Escape a trapping vat or a compaction pit

`m.terrain_trap_pit_escape` · Source pp. 29, 34, 35

**When** — On falling into the pit and on the trapped unit’s next activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The vat or compaction pit uses the ordinary pit rules with a replacement fall result.

**Result** — After the fall, leave the unit in the fixture prone and suppressed and end its activation immediately. At its next activation it must spend two repeatable moves to climb out. At the end of that activation place it prone and suppressed at the edge.

**Exceptions and limits**

- The vats printed on the flat tile are below floor level and leave sight lines open.
- The escape text gives no alternative for a unit unable to take both required moves or for a blocked edge placement. Apply the separate salvage procedure only to the vat.

*Optional rule.*

**Related rules** — [Cross an open pit](01-battle.md#m.cross_pit) · [Prone](appendix-a-glossary.md#t.prone) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Move along a path](01-battle.md#m.ordinary_move) · [Determine visibility](01-battle.md#m.shot_sight) · [Check a fall from an edge](01-battle.md#m.edge_test) · [Credit salvage when a unit climbs out of a vat](01-battle.md#m.terrain_vat_salvage)

<a id="m.terrain_vat_salvage"></a>

#### Credit salvage when a unit climbs out of a vat

`m.terrain_vat_salvage` · Source p. 34

**When** — Determine the amount when a unit falls into the designated vat; credit it immediately after the unit climbs out.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The fall occurred in the salvage-bearing vat.

**Check** — Roll two D3 and multiply the results.

**Result** — Add that amount of currency to the unit’s side inventory upon exit.

*Optional rule.*

**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Cross an open pit](01-battle.md#m.cross_pit) · [Escape a trapping vat or a compaction pit](01-battle.md#m.terrain_trap_pit_escape)

<a id="m.terrain_hatch_transit"></a>

#### Travel between service hatches

`m.terrain_hatch_transit` · Source p. 34

**When** — At the end of an ordinary repeatable move, then in the following round’s final phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit ends that move within 1 inch of a designated hatch.

**Choice** — The controller may remove the unit from the board to travel.

**Check** — Test the absent unit’s reasoning in the following round’s final phase.

**Result** — On success the controller must place the unit upright within 1 inch of another hatch, more than 1 inch from opponents and without overlapping a friendly base or obstacle. On failure the opponent may place it within 1 inch of any hatch, including the entry hatch, or keep it off-board. If the opponent leaves the unit off-board, it must test again in the next final phase. A successful retry permits the controller to place the unit using the same successful-exit restrictions.

**Qualified ruling · exceptions and limits**

- The failed-test placement does not restate the posture, enemy-distance and overlap restrictions. No fallback is given for a success when there is no legal exit.
- The first success requires placement. Placement after a successful retry is optional. The source gives no further disposition or timing if the retry fails or the controller declines placement after it succeeds.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Move along a path](01-battle.md#m.ordinary_move) · [Position](appendix-a-glossary.md#t.position) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.terrain_hatch_hide"></a>

#### Hide and re-emerge at a service hatch

`m.terrain_hatch_hide` · Source p. 34

**When** — At the end of movement, while hidden, or during any final phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit ends movement within 1 inch of a hatch.

**Choice** — The controller may remove the unit and mark the hatch where it hides. In any final phase the unit may voluntarily emerge from that marked hatch if placement is legal.

**Result** — A hidden unit cannot act. Ranged attacks may target it only from at most 3 inches. An opponent moving or rushing into base contact with the marked hiding place can engage it; place the hidden unit in contact with the opponent and resolve combat. For voluntary emergence, place clear of friendly bases and obstacles and more than 1 inch from opponents.

**Qualified ruling · exceptions and limits**

- The text gives no numeric maximum distance from the hatch for voluntary emergence.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Action](appendix-a-glossary.md#t.action) · [Engagement](appendix-a-glossary.md#t.contact) · [Position](appendix-a-glossary.md#t.position) · [Select contact attacks](01-battle.md#m.contact_select) · [Travel between service hatches](01-battle.md#m.terrain_hatch_transit)

<a id="m.terrain_smoke_vent"></a>

#### Activate a smoke-emitting fixture

`m.terrain_smoke_vent` · Source pp. 31, 34, 62, 75, 305, 367

**When** — In each final phase or immediately after successful use of an associated control.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Check each enabled stack separately. A shut-down stack does not emit.

**Choice** — An operator who succeeds at the associated panel may select smoke emission as its immediate effect.

**Check** — Check each enabled stack separately using one D6. The ordinary threshold is 6. The specified industrial environment replaces it with 4+ and the three-site encounter replaces it with 3+. The linked panel uses its reasoning check and, on success, can trigger emission immediately.

**Result** — Treat the area within 6 inches of an activated stack as sight-blocking terrain until the following round’s final phase.

**Exceptions and limits**

- The text gives no order if shutdown expiry coincides with an automatic check. It prevents new emission during shutdown without expressly settling whether smoke already emitted continues to block sight.
- The vent creates sight-blocking terrain. The items that permit attacks through smoke clouds do not expressly name this terrain. Resolve that distinction at the table where relevant.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Determine visibility](01-battle.md#m.shot_sight) · [Apply the industrial setup and rewards](04-moderated-play.md#m.field_environment_industrial) · [Control a terrain mechanism](01-battle.md#m.panel_use) · [Limit ordinary movement near an active vent](01-battle.md#m.terrain_smoke_vent_move) · [Modify burning hits near an active vent](01-battle.md#m.terrain_smoke_vent_hits) · [Lower the activation threshold of working terrain](06-encounters.md#m.three_site_terrain) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles)

<a id="m.terrain_smoke_vent_move"></a>

#### Limit ordinary movement near an active vent

`m.terrain_smoke_vent_move` · Source pp. 34, 74

**When** — During the unit’s turn.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The fixture is emitting smoke and the affected unit is within 6 inches.

**Result** — While within 6 inches of an active vent the unit may take at most one ordinary repeatable move in its turn.

**Exceptions and limits**

- The named breathing apparatus exempts its wearer. A unit using the advanced apparatus’s active reserve may also ignore air-quality effects.
- The text gives no timing for a second ordinary move that begins outside the radius and enters it during the move.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Move along a path](01-battle.md#m.ordinary_move) · [Protection item](appendix-a-glossary.md#t.protection_item) · [Activate the advanced item’s temporary protection](01-battle.md#m.equipment_breathing_reserve)

<a id="m.terrain_smoke_vent_hits"></a>

#### Modify burning hits near an active vent

`m.terrain_smoke_vent_hits` · Source p. 34

**When** — When the target is hit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The fixture is emitting smoke. The attack has the burning property and the target is within 6 inches of the fixture.

**Result** — Increase the strength of the hit by 1.

**Exceptions and limits**

- The text describes one stack. It does not specify whether multiple qualifying stacks give cumulative increases.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Strength](appendix-a-glossary.md#t.strength) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

<a id="m.terrain_turbine_pull"></a>

#### Resolve suction and entry into a turbine

`m.terrain_turbine_pull` · Source p. 35

**When** — At the end of an activation within 6 inches of the turbine, or whenever a unit moves into the turbine.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The turbine fixture is in use.

**Check** — At activation end roll D6 plus the unit’s strength. A total of 7 or more resists the pull.

**Result** — On a lower total move the unit D3 inches toward the turbine centre. Any unit that moves into the turbine is immediately removed as a casualty. In a campaign roll D3 times for persistent injury.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Strength](appendix-a-glossary.md#t.strength) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

<a id="m.terrain_turbine_scatter"></a>

#### Redirect a scattering area marker toward a turbine

`m.terrain_turbine_scatter` · Source p. 35

**When** — When an area marker scatters.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The circular marker’s centre is within 6 inches of the turbine.

**Result** — Use the direction from the marker centre toward the turbine centre instead of rolling the scatter direction die.

**Exceptions and limits**

- The fixture changes the direction only. It supplies no replacement scatter distance.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter)

**Procedures specified elsewhere**

[Activate a charging platform](01-battle.md#m.terrain_platform_charge) · [Activate a compactor from outside its hazard area](01-battle.md#m.terrain_compactor_cycle) · [Change the elevation of a unit or carried object with a hook](01-battle.md#m.terrain_lift_cargo) · [Control a terrain mechanism](01-battle.md#m.panel_use) · [Select a lower-level target for a lifting hook](01-battle.md#m.terrain_lift_strike) · [Take temporary partial cover at a hatch](01-battle.md#m.terrain_hatch_cover) · [Temporarily disable paired generators](01-battle.md#m.terrain_generator_switch)

<a id="topic-36"></a>

## Environmental scenery and optional hazards

Agree which pieces use these optional rules while setting up. A feature can offer a second objective. For example, either side can drag the agreed prize to its own deployment area and claim it in the end phase for D6 standing and 2D6 × 10 currency. For a hazard, mark its footprint and note the exact trigger before moving units near it. [Prize, Source p. 36](#m.terrain_bonus_delivery)

### Specification

<a id="m.terrain_bonus_delivery"></a>

#### Bring an optional prize to deployment

`m.terrain_bonus_delivery` · Source pp. 36, 355, 356

**When** — Place the prize before battle and check for delivery in the final phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Participants choose a terrain piece as an additional objective open to both sides.

**Choice** — The suggested placement is the centre of the board or a point equidistant from the two deployment areas.

**Result** — Units may drag the prize using the portable-container procedure. A side that brings it to its own deployment area may claim it in the final phase, gaining D6 standing and 2D6 × 10 currency.

**Exceptions and limits**

- As an optional scenario adaptation, the piece can replace the protected individual in the extraction encounter or the injured member in the retrieval encounter. The note gives no substitute unit profile or conversion for scenario-specific actions.

*Optional rule.*

**Related rules** — [Select an interactive terrain module](01-battle.md#m.terrain_module) · [Move with a portable objective](06-encounters.md#m.container_carry) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Currency](appendix-a-glossary.md#t.currency) · [Scenario](appendix-a-glossary.md#t.scenario) · [Assign the protected member its profile and equipment](06-encounters.md#m.protected_profile) · [Place the injured objective and suspend ordinary recovery](06-encounters.md#m.injured_search_state)

<a id="m.terrain_resolve_landmark"></a>

#### Modify resolve near a landmark

`m.terrain_resolve_landmark` · Source p. 36

**When** — When the unit makes a resolve check.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The landmark rule is enabled and the unit is within 6 inches of the feature.

**Result** — Add 2 to the roll. For a unit opposed to the faction represented by the landmark, subtract 2 instead.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Resolve](appendix-a-glossary.md#t.resolve) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.terrain_uncontested_salvage"></a>

#### Collect uncontested salvage at battle end

`m.terrain_uncontested_salvage` · Source p. 36

**When** — When the battle finishes.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — At least one of this side’s units is within 1 inch of the salvage feature. No opposing unit is within that distance.

**Result** — Add D6 × 10 currency to this side’s other scenario rewards.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Side](appendix-a-glossary.md#t.side) · [Currency](appendix-a-glossary.md#t.currency)

<a id="m.terrain_single_use_terminal"></a>

#### Access a one-use information terminal

`m.terrain_single_use_terminal` · Source p. 36

**When** — During an activation, before the terminal has been used.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is within 1 inch of the terminal.

**Choice** — Spend a double action to attempt access.

**Check** — Apply −2 to the unit’s reasoning check. If it passes, roll a D6 for the reward.

**Result** — On 1–2 the side gains D6 standing. On 3–4 the side gains D6 × 10 currency. On 5–6 the acting unit gains D6 experience. A successful reasoning check rolled as a double also awards 2D6 × 10 currency. Retire the terminal after the attempt, including a failed attempt.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Double action](appendix-a-glossary.md#t.double_action) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Currency](appendix-a-glossary.md#t.currency) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.station_recovery"></a>

#### Substitute a station check for recovery

`m.station_recovery` · Source pp. 7, 36, 47, 49

**When** — When an incapacitated unit would attempt final-phase recovery  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit lies within 3 inches of a recovery station.

**Choice** — Use the station instead of the ordinary recovery test.

**Check** — Test reasoning on 2D6.

**Result** — On success use the minor recovery result. On failure use the removal result. Apply the usual effects of that result.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Recovery attempt](appendix-a-glossary.md#t.recovery_attempt) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome)

<a id="m.relay_group_range"></a>

#### Extend eligibility for group activation

`m.relay_group_range` · Source pp. 20, 36

**When** — When a commander or deputy nominates a group  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The potential group member is within 3 inches of a relay feature.

**Result** — Ignore the distance from this member to the group leader when nominating it. Keep the leader’s normal group-size limit and other ordinary requirements.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Nominate a command group](01-battle.md#m.group_nominate) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy)

<a id="m.terrain_field_gate"></a>

#### Use a field between paired posts

`m.terrain_field_gate` · Source pp. 36, 68

**When** — When a ranged attack crosses the working pair of posts and hits a unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The feature consists of two working posts. Their usual placement flanks a corridor or doorway.

**Check** — The recipient counts as having the burnout-type field for this hit. Use its usual protection choice, save and burnout rolls.

**Result** — If the borrowed field burns out, disable the pair for the rest of the battle. No unit can gain its benefit from that pair again.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Field device](appendix-a-glossary.md#t.field_device) · [Choose alternate field protection](01-battle.md#m.field_select) · [Resolve a field with a burnout risk](01-battle.md#m.field_burnout)

<a id="m.timed_hazard_resolve"></a>

#### Resolve an expired terrain timer

`m.timed_hazard_resolve` · Source pp. 7, 37, 47

**When** — In the final phase from round 3, after incrementing this object  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — A timed hazard remains on the board.

**Check** — Roll D6. The effect triggers only when the die is strictly below the current counter total.

**Result** — On a trigger roll one injury die per unit within 6 inches, with no armour save. Every unit on the battlefield also tests reflexes and is suppressed on failure. Remove the object.

**Related rules** — [Increment a terrain timer](01-battle.md#m.timed_hazard_tick) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Suppressed](appendix-a-glossary.md#t.suppressed)

<a id="m.timed_hazard_tick"></a>

#### Increment a terrain timer

`m.timed_hazard_tick` · Source p. 37

**When** — In the final phase from round 2 onward  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The optional timed hazard is in use.

**Result** — Add one counter to the object. From round 3 onward resolve the threshold test after adding the counter.

**Exceptions and limits**

- Setup guidance suggests one or two such pieces within 12 inches of the board centre.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Round](appendix-a-glossary.md#t.round) · [Resolve an expired terrain timer](01-battle.md#m.timed_hazard_resolve)

<a id="m.terrain_volatile_stack"></a>

#### Resolve a hit on a volatile stack

`m.terrain_volatile_stack` · Source pp. 31, 37, 63, 87

**When** — When a ranged or contact attack hits an eligible stack.  
**Actor** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

**Applies when** — The selected object uses the fuel-drum or ammunition-crate terrain rule.

**Check** — Roll D6 and add the attack’s strength.

**Result** — At 7 or more resolve the fragmentation-grenade effect at the object and then remove the object. Use a 3-inch-diameter circular area, strength 3, damage 1, no penetration modifier and the displacement property. Below 7 the hit does not trigger this effect. The object can also provide cover; use the cover procedure for the board format to determine the grade.

**Qualified ruling · exceptions and limits**

- Use the attackable-fixture procedure for deliberate and stray hits. The larger fuel-storage tile has a separate profile.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Resolve an attack on a hazardous fixture](01-battle.md#m.terrain_hazard_target) · [Strength](appendix-a-glossary.md#t.strength) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Classify three-dimensional cover](01-battle.md#m.shot_cover) · [Classify cover on flat tiles](01-battle.md#m.shot_cover_tile) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait)

<a id="m.terrain_fixed_cargo"></a>

#### Loot a fixed container repeatedly

`m.terrain_fixed_cargo` · Source pp. 21, 37, 328, 336

**When** — After a fixed cargo container has been opened.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The terrain piece uses the fixed-container variant.

**Choice** — Loot this open container at most once per turn.

**Check** — Make a fresh roll on the ordinary contents table each time it is looted.

**Result** — Apply the rolled content effect. Use the normal container rules subject to the repeated-looting and immobility exceptions.

**Qualified ruling · exceptions and limits**

- The terrain piece cannot be moved. The text uses “turn” and does not grant one loot per activation.
- When rolling contents for a forced opening, subtract 1, to a minimum of 1. The ordinary hazard and supply-cache outcomes replace the container; the source does not explain placement alongside the repeated-looting rule. For a preassigned guarded scenario objective, reveal its assigned contents instead.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Bypass a container lock](06-encounters.md#m.container_open_access) · [Force an objective container](06-encounters.md#m.container_open_force) · [Determine the open container’s contents](06-encounters.md#m.container_open_result) · [Reveal predetermined contents](06-encounters.md#m.container_fixed)

<a id="m.terrain_rare_chest"></a>

#### Determine a rare chest’s contents

`m.terrain_rare_chest` · Source pp. 21, 37, 47, 83, 228, 328, 336

**When** — When this special container opens.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the ordinary rules for accessing the container.

**Check** — Roll on the replacement D6 table. For a forced opening subtract 1, to a minimum of 1.

**Result** — On 1 the opener resolves one injury die with no save. On 2–3 the looter gains the prestige garment that yields D3 × 10 currency at the income step while its bearer is outside campaign recovery. On 4–5 the looter immediately gains one personal-equipment item from the market, chosen by the controlling participant.

**Qualified ruling · exceptions and limits**

- The printed replacement table has no entry for 6. No outcome is specified for that face.
- For a preassigned guarded scenario objective, reveal its assigned contents instead.

*Optional rule.*

**Related rules** — [Objective container](appendix-a-glossary.md#t.objective_container) · [Injury die](appendix-a-glossary.md#t.injury_die) · [Market entry](appendix-a-glossary.md#t.market_offer) · [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Currency](appendix-a-glossary.md#t.currency) · [Bypass a container lock](06-encounters.md#m.container_open_access) · [Force an objective container](06-encounters.md#m.container_open_force) · [Add income for an available wearer](01-battle.md#m.status_item_income) · [Look up standard market offers on Source p. 228](03-campaigns.md#m.market_list_228) · [Reveal predetermined contents](06-encounters.md#m.container_fixed)

<a id="m.terrain_fuel_storage_breach"></a>

#### Test a hit against a fuel-storage feature

`m.terrain_fuel_storage_breach` · Source pp. 37, 44, 85

**When** — When the stored-fuel tile’s vessel or barrels are hit.  
**Actor** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

**Applies when** — The storage feature has not already detonated.

**Choice** — A ranged attacker may select the vessels as targets using ordinary unit targeting. Area effects and stray shots can also hit them.

**Check** — Roll D6 and subtract the attack profile’s penetration value. A result of 4 or higher deflects the hit. At 3 or lower the storage feature detonates.

**Result** — Immediately suppress every unit within 3 inches of a barrel or the vessel. Each takes one strength-5, damage-2 hit with no penetration modifier and the burning property. The vessels can no longer receive hits.

**Exceptions and limits**

- Measure the immediate effect from any storage piece. A unit in more than one qualifying radius takes one hit. After this single tile-wide event, the former storage regions and spilled area carry the persistent movement-entry effect until battle end.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Penetration](appendix-a-glossary.md#t.penetration) · [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Hit](appendix-a-glossary.md#t.impact) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Resolve movement into a burned storage footprint](01-battle.md#m.terrain_fuel_storage_afterburn)

<a id="m.terrain_fuel_storage_afterburn"></a>

#### Resolve movement into a burned storage footprint

`m.terrain_fuel_storage_afterburn` · Source pp. 37, 85, 87

**When** — Whenever a unit moves into the burning area after the storage feature has detonated.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The burning footprint persists for the rest of the battle.

**Result** — Resolve a strength-5, damage-2 hit with no penetration modifier and the burning property. The area covers the former barrel and vessel locations and the spilled-fuel area. After resolving the hit, a surviving recipient becomes burning on 4+ on D6, or 2+ if coated. Entry itself does not automatically suppress the mover.

**Exceptions and limits**

- On three-dimensional terrain define the storage footprint clearly. The rule triggers on entry and does not add an automatic end-phase hit.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Position](appendix-a-glossary.md#t.position) · [Hit](appendix-a-glossary.md#t.impact) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Condition](appendix-a-glossary.md#t.condition) · [Test a hit against a fuel-storage feature](01-battle.md#m.terrain_fuel_storage_breach) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition)

<a id="m.terrain_snare_contact"></a>

#### Resolve a movement-triggered snaring hit

`m.terrain_snare_contact` · Source pp. 38, 89

**When** — After the mover completes a path that came within 3 inches of the snaring vegetation’s branches.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Make a reflex check. On failure the unit receives one strength-3, damage-1 hit with the binding property.

**Result** — The terrain permits an unmodified armour roll. On an unprevented successful wound, apply binding instead of reserve loss or an injury roll. Treat the target as incapacitated for the binding recovery procedure. Record the hit for the feature’s separate final-phase check.

**Qualified ruling · exceptions and limits**

- The generic binding property says that a successful wound allows no save. The terrain paragraph expressly allows ordinary unmodified armour rolls. The interaction does not specify the save’s ordering.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Reflex](appendix-a-glossary.md#t.reflex) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) · [Resolve recovery while bound](01-battle.md#m.binding_recovery) · [Resolve binding at battle end](01-battle.md#m.binding_wrap) · [Check strength after exposure to snaring vegetation](01-battle.md#m.terrain_snare_attrition)

<a id="m.terrain_snare_attrition"></a>

#### Check strength after exposure to snaring vegetation

`m.terrain_snare_attrition` · Source pp. 7, 38

**When** — In the final phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has suffered at least one hit from this vegetation.

**Check** — Test the affected unit’s strength.

**Result** — Failure lowers its strength by one. At strength zero remove it from play as a casualty.

**Exceptions and limits**

- The exposure condition refers to having taken a hit. The source gives no reset of that condition after a single check.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Strength](appendix-a-glossary.md#t.strength) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Resolve a movement-triggered snaring hit](01-battle.md#m.terrain_snare_contact)

<a id="m.pursuing_feature_move"></a>

#### Move a pursuing terrain feature

`m.pursuing_feature_move` · Source p. 38

**When** — During every final phase  
**Actor** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

**Applies when** — This terrain type has a movement step.

**Check** — Roll 2D6 separately for each section of this moving terrain to determine its distance in inches.

**Result** — Move toward the closest unit even without sight. Avoid impassable features, ignore other terrain penalties and stop upon coming within 1 inch of another model.

**Exceptions and limits**

- The passage specifies neither a tie-break for equally near units nor a route for a blocked approach. Its stop condition describes coming within range and does not separately address a section that starts there.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Position](appendix-a-glossary.md#t.position) · [Unit](appendix-a-glossary.md#t.unit) · [Resolve the mobile grove’s attack after movement](01-battle.md#m.terrain_pursuer_attack)

<a id="m.terrain_pursuer_attack"></a>

#### Resolve the mobile grove’s attack after movement

`m.terrain_pursuer_attack` · Source pp. 38, 64, 86

**When** — In each final phase after this grove has moved.  
**Actor** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

**Applies when** — One or more models lie within 3 inches of its branches.

**Check** — Resolve the grove’s single contact attack using the specified entangling profile. The terrain rule gives strength 4 and contact accuracy 3+.

**Result** — Add 1 to the contact hit roll. Use strength 4, one damage and no penetration adjustment. Hits cannot be deflected. A natural 6 gives the target −2 on any reaction attack it otherwise makes. The grove does not engage the target.

**Qualified ruling · exceptions and limits**

- Where several models qualify, the text does not specify whether to select one or attack each once, or how to choose a recipient.

*Optional rule.*

**Related rules** — [Move a pursuing terrain feature](01-battle.md#m.pursuing_feature_move) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Hit](appendix-a-glossary.md#t.impact) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Prevent deflection and penalize a restrained reaction](01-battle.md#m.property_entangle_response)

<a id="m.terrain_spore_exposure"></a>

#### Resolve exposure beside a spore patch

`m.terrain_spore_exposure` · Source pp. 38, 86

**When** — When the unit ends its activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Its final position is within 2 inches of this patch.

**Result** — Apply one hit with the direct-injury gas property. Equipment that protects against that property still applies.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Activation](appendix-a-glossary.md#t.activation) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Protection item](appendix-a-glossary.md#t.protection_item) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Increase resistance for a gas check with a disposable item](01-battle.md#m.equipment_disposable_gas_protection)

<a id="m.terrain_spore_detection"></a>

#### Increase the detection roll near a luminous patch

`m.terrain_spore_detection` · Source pp. 38, 327

**When** — When a sentry checks for an attacker in the infiltration procedure.  
**Actor** — [Patrol unit](appendix-a-glossary.md#t.patrol_guard)

**Applies when** — The attacker is within 2 inches of the spore patch.

**Result** — Add 1 to the sentry’s 2D6 detection result for that attacker.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Patrol unit](appendix-a-glossary.md#t.patrol_guard) · [Test detection after patrol movement](06-encounters.md#m.patrol_detect)

<a id="m.passing_hazard_hit"></a>

#### Check movement through a hazard vicinity

`m.passing_hazard_hit` · Source pp. 7, 39

**When** — After the unit finishes its move  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Some part of the path came within 3 inches of this hazard’s protrusions.

**Check** — Test reflexes on D6.

**Result** — On failure resolve one strength-2 hit with penetration modifier −3 and damage 1.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Reflex](appendix-a-glossary.md#t.reflex) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply numeric damage](01-battle.md#m.impact_damage)

<a id="m.terrain_grove_ranged_burst"></a>

#### Resolve a stationary grove’s end-phase volley

`m.terrain_grove_ranged_burst` · Source pp. 39, 55, 88

**When** — In the final phase of each round.  
**Actor** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

**Applies when** — A stationary spine grove is in use.

**Check** — Roll one D6 per grove. At 4 or more it fires at the closest unit within 12 inches, using ranged accuracy 4+.

**Result** — Use the variable-hit sidearm profile: short range 4 inches with +1 accuracy, long range 12 inches with no adjustment, strength 3, damage 1, no penetration adjustment and one variable-hit die. Keep the first hit on the primary target. Before wound rolls, spread further hits across as many eligible figures as possible. A secondary must be within 3 inches of the primary, in range and sight, and no harder to hit. This attack cannot deplete its ammunition.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Distribute variable hits](01-battle.md#m.shot_split) · [Depleted item](appendix-a-glossary.md#t.depleted)

<a id="m.terrain_grove_clearance"></a>

#### Optionally remove a damaged grove

`m.terrain_grove_clearance` · Source pp. 39, 86

**When** — After a qualifying hit on carnivorous vegetation.  
**Actor** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

**Applies when** — By default these groves cannot be destroyed. Both participants may enable their removal.

**Check** — Only a hit from a tapered-template weapon whose profile also has the burning or gas property qualifies. Roll D6 for each such hit.

**Result** — On 1–2 add no damage counters. On 3–5 add one. On 6 add two. Remove the grove when its counters reach five.

**Qualified ruling · exceptions and limits**

- An anti-vegetation profile separately assigns D3 damage immediately. Its text does not convert that damage into these destruction counters.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Trait](appendix-a-glossary.md#t.trait) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Removed](appendix-a-glossary.md#t.removed) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage)

<a id="m.zone_instability"></a>

#### Apply a local instability check

`m.zone_instability` · Source pp. 7, 22, 40

**When** — When a unit finishes its activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Its position is within 6 inches of the designated instability feature.

**Check** — Test resolve on 2D6.

**Result** — On a failure apply the unstable condition immediately.

**Exceptions and limits**

- During open-board setup, a suitable agreed piece of scenery may stand in for the marked feature. Measure the existing 6-inch range from that feature.

**Related rules** — [Unstable control](appendix-a-glossary.md#t.unstable) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

<a id="m.water_casualty"></a>

#### Test an incapacitated unit in water

`m.water_casualty` · Source pp. 41, 48, 49

**When** — At the end of each final phase, after its ordinary recovery step.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit remains prone and incapacitated inside the specified water area.

**Check** — Roll D6 separately for each such unit.

**Result** — On 1 remove that unit from action. In campaign play resolve a single persistent injury roll for it.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Lasting injury result](appendix-a-glossary.md#t.persistent_outcome) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

<a id="m.terrain_local_darkness"></a>

#### Apply darkness to a designated area

`m.terrain_local_darkness` · Source pp. 42, 328

**When** — When using designated unlit board sections.  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — The board includes one or more designated unlit sections.

**Result** — Apply the darkness rules to each designated section and to units within it.

*Optional rule.*

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Check low-light target eligibility](06-encounters.md#m.dark_range) · [Expose the acting unit](06-encounters.md#m.dark_reveal) · [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Expire temporary exposure](06-encounters.md#m.dark_restore)

<a id="m.hazard_contact_burst"></a>

#### Test the end of an activation near a burst feature

`m.hazard_contact_burst` · Source pp. 42, 47, 88

**When** — When a unit finishes its activation  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — It ends within 1 inch of this feature.

**Check** — Roll D6. On 1–3 roll a further D6 for the number of hits.

**Result** — On a trigger the unit becomes prone and suppressed immediately. Resolve each hit at strength 1 with no penetration modifier and damage 1. Each unmodified 6 on a wound check adds one damage to that hit.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

**Procedures specified elsewhere**

[Apply a reinforced access profile](01-battle.md#m.restricted_access) · [Cross an open pit](01-battle.md#m.cross_pit) · [Define the playable geometry of an adapted tile feature](01-battle.md#m.terrain_hazard_geometry) · [Operate a movable lifting device](01-battle.md#m.terrain_mobile_lift) · [Remove one timer counter](01-battle.md#m.timed_hazard_reduce) · [Select an interactive terrain module](01-battle.md#m.terrain_module)

<a id="topic-43"></a>

## Ranged attacks and templates

For a shot, choose the target and weapon mode, check visibility and range, then resolve accuracy and the consequences of a hit. An area or template can bring additional pieces into the same attack.

### Specification

<a id="m.ranged_sequence"></a>

#### Resolve a ranged attack in order

`m.ranged_sequence` · Source pp. 43, 44, 47, 63, 86, 88, 92, 95

**When** — When an ordinary action, another rule or a granted opportunity calls for a ranged attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack has been authorized by its action, card, skill or other rule.

**Choice** — Declare the item, its profile when applicable and the eligible target before checking range.

**Result** — After declaration, measure range and resolve accuracy. Include the supply roll for a rated profile even if accuracy is skipped. For each resulting hit, resolve suppression first, then resolve that hit against its recipient.

**Exceptions and limits**

- A circular area effect can select a point and then uses scatter on a miss. A tapered area effect places its footprint instead of declaring an enemy and automatically hits eligible covered units. In both cases the attacker chooses the order in which to resolve the affected units.
- When a rule grants an attack outside the usual activation or replaces a step, use that permission and the applicable replacement procedure.
- A thrown profile skips the ordinary supply die. Settle its supply once after the whole attack, including on a miss. A single-use thrown profile depletes automatically.
- For a sight-blocking cloud, place the obstruction at the resolved impact point. Units there suffer neither a hit nor its suppression or injury effects.
- A reflex-disruption hit replaces its wound roll with a reflex test. A direct-injury hit also skips suppression and protection. If panic replaces injury, apply it only after a successful direct-injury check.
- A recipient with the injury-pool skill modifies its injury dice during hit resolution.
- Apply a qualifying critical damage multiplier and any ordinary-armour prohibition separately to each hit. For variable hits, only the first hit gains the critical damage increase.

**Related rules** — [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Select the target by priority](01-battle.md#m.shot_priority) · [Determine range band](01-battle.md#m.shot_range) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Roll the supply die](01-battle.md#m.shot_supply) · [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Attack across a narrow connector](01-battle.md#m.attack_connector) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save)

<a id="m.shot_priority"></a>

#### Select the target by priority

`m.shot_priority` · Source pp. 7, 43, 95

**When** — At ordinary shot declaration  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The opponent is in arc and sight and can be targeted.

**Choice** — Use the nearest eligible enemy, or nominate a more distant one.

**Check** — To bypass the nearest eligible enemy, reach the attacker’s composure target on 2D6 unless an exemption applies.

**Result** — A passing check permits the more distant choice. Without permission the nearest eligible target retains priority.

**Exceptions and limits**

- The nearest may be skipped without a check if incapacitated or harder to hit than a farther candidate.
- Engagement with an ally of the attacker does not by itself make the enemy ineligible.
- A unit with the target-priority exemption skill may select any eligible opponent without testing composure.

**Related rules** — [Composure](appendix-a-glossary.md#t.composure) · [Determine visibility](01-battle.md#m.shot_sight) · [Exclude a prone unit in cover](01-battle.md#m.shot_hidden) · [Use any eligible target without a priority check](01-battle.md#m.skill_ignore_target_priority)

<a id="m.shot_hidden"></a>

#### Exclude a prone unit in cover

`m.shot_hidden` · Source p. 43

**When** — When selecting a recipient  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Target is prone, whether suppressed or incapacitated. It has partial or full cover against this observer.

**Result** — Remove that unit from the eligible targets of an ordinary direct shot.

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Cover grade](appendix-a-glossary.md#t.cover_grade) · [Select the target by priority](01-battle.md#m.shot_priority) · [Prone](appendix-a-glossary.md#t.prone)

<a id="m.shot_roll"></a>

#### Check an ordinary ranged hit

`m.shot_roll` · Source pp. 7, 9, 43, 44, 62, 95

**When** — After an in-range eligible target is confirmed  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6 plus the active range adjustment and all applicable modifiers against the ranged accuracy target. Partial cover gives −1 and full cover gives −2. Apply −1 for an upright engaged target, and −1 for a prone target at long range.

**Result** — A total meeting or exceeding the target scores a hit. On failure test any eligible intervening recipients.

**Exceptions and limits**

- If the modified target is impossible on D6, use the exceptional hit check.
- Preparation, prone fire and paired profiles modify the hit roll when used.
- A qualifying optic or the cover-accuracy skill removes the partial-cover penalty and sets the full-cover penalty to −1. The skill also removes the upright engaged-target penalty. The optional accessory clarification applies the cover replacement once when both are present.

**Related rules** — [Declared ranged attack](appendix-a-glossary.md#t.shot) · [Hit](appendix-a-glossary.md#t.impact) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Check an otherwise impossible ranged hit](01-battle.md#m.shot_unlikely) · [Roll the supply die](01-battle.md#m.shot_supply) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Range band](appendix-a-glossary.md#t.range_band) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Replace engagement and cover penalties](01-battle.md#m.skill_cover_accuracy)

<a id="m.shot_pair"></a>

#### Use two eligible sidearms

`m.shot_pair` · Source pp. 43, 44, 95

**When** — When declaring the ordinary ranged action  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker carries two items with the sidearm property.

**Choice** — Select both in the same action against the same target.

**Result** — Resolve the two attacks completely in sequence. Apply −1 to each hit check.

**Exceptions and limits**

- With the paired-sidearm skill, both attacks lose the pairing penalty and may have different eligible recipients.

**Related rules** — [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms)

<a id="m.shot_unlikely"></a>

#### Check an otherwise impossible ranged hit

`m.shot_unlikely` · Source p. 43

**When** — Instead of the normal hit roll  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Accumulated modifiers make success impossible on D6.

**Check** — Roll D6. Only a 6 permits a second D6 check against the unit’s unmodified ranged accuracy.

**Result** — Score a hit only if both checks succeed.

**Related rules** — [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Hit](appendix-a-glossary.md#t.impact)

<a id="m.shot_pin"></a>

#### Suppress an upright free unit

`m.shot_pin` · Source pp. 15, 43, 86

**When** — Immediately on a ranged hit, before resolving injury  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recipient is upright and free of enemy contact.

**Result** — Place the recipient prone and suppressed, even if no wound follows.

**Exceptions and limits**

- An upright engaged recipient cannot become suppressed this way.
- A profile may explicitly prevent suppression even on a ranged hit.

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Check a fall from an edge](01-battle.md#m.edge_test) · [Upright and free](appendix-a-glossary.md#t.upright_free)

<a id="m.area_circle_scatter"></a>

#### Locate a missed circular effect

`m.area_circle_scatter` · Source pp. 10, 43, 313

**When** — After the circular effect’s hit check  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — A successful hit leaves the centre where placed. On a miss roll the direction die and D6 distance in inches. Use the small arrow even on a direction die face marked as a hit.

**Result** — Move the centre that distance along the arrow, stopping if the centre reaches a wall, structure or impassable terrain.

**Exceptions and limits**

- A marked-hit direction face paired with distance 1 triggers the misfire procedure.
- When the cache event applies in the unstable-structure environment, a thrown item misfires on any marked direction face, regardless of distance.

**Related rules** — [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve the exceptional scatter pair](01-battle.md#m.area_circle_misfire) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Search for containers and preserve ammunition](04-moderated-play.md#m.field_event_cache)

<a id="m.area_recipients"></a>

#### Resolve marker recipients

`m.area_recipients` · Source pp. 43–44

**When** — When the final marker position is known  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The attacking participant chooses the resolution order.

**Result** — Each covered base, friendly or hostile, receives a hit unless screened by a wall or solid feature. Resolve ranged suppression then the hit for each recipient. For a circular effect test blockage from its centre. For a tapered effect test from the attacker.

**Related rules** — [Area recipients](appendix-a-glossary.md#r.area_recipients) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Add area cover to ordinary protection](01-battle.md#m.area_cover_save)

<a id="m.area_circle_misfire"></a>

#### Resolve the exceptional scatter pair

`m.area_circle_misfire` · Source p. 43

**When** — On a scatter showing the marked-hit direction face and distance 1  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6.

**Result** — On 2–6 remove the marker and end this attack. On 1 centre it on the attacker and resolve the resulting area.

**Related rules** — [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Resolve marker recipients](01-battle.md#m.area_recipients)

<a id="m.area_cover_save"></a>

#### Add area cover to ordinary protection

`m.area_cover_save` · Source pp. 44, 47

**When** — At protection against an area hit  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Recipient has cover relative to the circular centre or the tapered effect’s originator.

**Result** — Partial cover gives +1 and full cover gives +2 to the ordinary save. Use 7+ as the initial target when the unit lacks armour and apply the attack profile’s penetration modifier.

**Exceptions and limits**

- Alternate field checks cannot receive this bonus.
- If the profile forbids all saves, cover cannot restore an ordinary or field check.

**Related rules** — [Cover grade](appendix-a-glossary.md#t.cover_grade) · [Resolve one protection check](01-battle.md#m.impact_save) · [Choose alternate field protection](01-battle.md#m.field_select)

<a id="m.shot_stray"></a>

#### Resolve an intervening recipient

`m.shot_stray` · Source p. 44

**When** — After a ranged attack misses  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Another unit of either side is engaging the target or is within 1 inch of the segment used to measure range.

**Check** — For each potential hit, check at-risk units nearest the attacker first. On D6 1–3 that unit receives the hit. On 4–6 try the next unit.

**Result** — Stop checking that potential hit at its first recipient or after all at-risk units are missed.

**Related rules** — [Shot impacts](appendix-a-glossary.md#r.shot_impacts) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

<a id="m.profile_expendable_stock"></a>

#### Remove a failed special supply profile

`m.profile_expendable_stock` · Source pp. 44, 87

**When** — When a purchased expendable mode fails its supply check  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Delete the selected mode from the unit record and apply ordinary depletion to the item. To use that mode again, buy replacement stock at the primary market. Remaining modes can support an ordinary reload.

**Compilation interpretation** — When the purchased supply type is deleted, subtract its cost from the fighter’s value. Each fighter may carry at most one dose of the same supply type at a time.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Test item supply](01-battle.md#m.supply_check) · [Restore a depleted item](01-battle.md#m.supply_reload)

**Procedures specified elsewhere**

[Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Determine range band](01-battle.md#m.shot_range) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Resolve one protection check](01-battle.md#m.impact_save) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Roll the supply die](01-battle.md#m.shot_supply) · [Test item supply](01-battle.md#m.supply_check)

<a id="topic-45"></a>

## Contact attacks and reactions

In contact, identify the opponents, available attacks and selected items. Allocate attacks before resolving them. Work through the reaction and any permitted follow-up while the pieces are still in their resulting positions.

### Specification

<a id="m.contact_sequence"></a>

#### Resolve a contact attack and its replies in order

`m.contact_sequence` · Source pp. 45, 46, 47, 48, 86, 92, 419

**When** — When a contact action, charge follow-up, reaction or explicit special rule grants contact attacks.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — For an ordinary contact action the initiator is upright and engaged with an enemy.

**Choice** — Decide whether to turn, select the equipment, determine the attack dice and their allocation, then declare the engaged enemies in arc and distribute the attacks before rolling.

**Result** — Resolve accuracy and hits for the declared attacks. After those hits, each enemy still upright and engaged with the initiator may react. Only after the replies resolve can the original attacker take an eligible free finishing action or move.

**Exceptions and limits**

- A reaction uses only the steps from optional turning through hit resolution. It generates neither a fresh reaction step nor its own follow-up. A skill or card may grant a contact attack outside the ordinary action sequence.
- An engaged panicked unit ordinarily makes only replies, with −2 to hit. Turning adds its own penalty. A specific card may compel the unit to attack outside its activation.
- While reflex disruption lasts, the unit may only attack in reaction. Resolve each such hit die on its unmodified face: six hits.
- A recipient with the injury-pool skill modifies its injury dice during hit resolution.

**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Take a free contact follow-up](01-battle.md#m.contact_followup) · [Close into contact](01-battle.md#m.charge_in) · [Make a compulsory cover move](01-battle.md#m.panic_move) · [Force a withdrawing unit to attack](08-tactical-cards.md#m.card_panic_attack) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool)

<a id="m.contact_hit"></a>

#### Resolve a contact hit

`m.contact_hit` · Source pp. 45, 46, 86, 91

**When** — For each assigned attack die.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test contact accuracy on D6. Add one for each eligible assist the attacker elects to claim. A helper must engage the target and no other unit of the target’s side. Subtract one per enemy other than the target engaging the attacker and no other unit of the attacker’s side. Include any facing penalty.

**Result** — Score one hit per success. Keep separate items and targets identifiable and resolve each hit.

**Exceptions and limits**

- While reflex disruption lasts, the unit may only attack in reaction. Resolve each such hit die on its unmodified face: six hits.
- An attacker with the crowd skill ignores interference. A helper with this skill can assist against its engaged target despite other engagements.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd)

<a id="m.contact_select"></a>

#### Select contact attacks

`m.contact_select` · Source pp. 45, 86, 87, 88, 89, 91

**When** — At the start of a contact exchange.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Attacking in contact or granted a contact attack.

**Choice** — The attacker may turn now, applying −1 to each hit roll. Choose up to two items that carry the contact or sidearm property, or use unarmed attacks.

**Result** — Use no more than one item if using a cumbersome one. An unarmed hit uses the user’s unmodified strength, penetration zero and damage one.

**Exceptions and limits**

- The one-handed-use skill permits a second eligible item alongside a cumbersome one. Each cumbersome item still uses two carrying slots.
- If the opposing attack triggered the unarmed-reaction restriction, use the unarmed profile for reactions in this combat. The carried items stay on the roster.

**Related rules** — [Contact pair](appendix-a-glossary.md#r.contact_pair) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Change wielding capacity for a cumbersome item](01-battle.md#m.skill_heavy_grip) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items)

<a id="m.contact_dice"></a>

#### Allocate attack dice

`m.contact_dice` · Source pp. 44, 45, 87, 88, 91, 92

**When** — After selecting contact equipment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Split across two selected items as evenly as possible; choose the recipient of an odd die. Nominate engaged enemies in arc and distribute attacks before rolling.

**Result** — Use the attack rating, +1 for two qualifying items, +1 for charging. A sidearm accepts at most one die; put extras on a contact weapon or resolve them unarmed if none is available.

**Exceptions and limits**

- Ignore sidearm range accuracy in contact.
- Resolve supply separately for each sidearm used, regardless of its hit result. Apply the selected profile’s normal supply and single-use rules.
- A paired profile supplies the two-item bonus and doubles the attack rating on a charge. The charge-die skill adds one further die when resolving the charge attack.
- A skilled reacting unit can gain one die per opposing attack that ultimately missed, including a hit lost to deflection. Follow the linked skill for misses against multiple recipients.

**Related rules** — [Contact pair](appendix-a-glossary.md#r.contact_pair) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Apply paired contact equipment to attack count](01-battle.md#m.profile_paired_contact_rating) · [Roll the supply die](01-battle.md#m.shot_supply) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses)

<a id="m.contact_reaction"></a>

#### Return contact attacks

`m.contact_reaction` · Source p. 45

**When** — After the initiator resolves hits.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Enemy is still upright and engaged with the initiator.

**Choice** — Each eligible enemy may react.

**Result** — Resolve facing, equipment, dice, targets, hit rolls and their effects for the reaction. This reply ends after resolving hits.

**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Engagement](appendix-a-glossary.md#t.contact) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Reaction attack](appendix-a-glossary.md#t.reaction)

<a id="m.contact_followup"></a>

#### Take a free contact follow-up

`m.contact_followup` · Source pp. 21, 45, 92, 94

**When** — After contact attacks and reactions.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — When all original opponents are now incapacitated, an upright, unengaged initiator may finish one of them within 1 inch and in its forward arc. Alternatively, a surviving initiator may move up to 2 inches when every original opponent is incapacitated or removed as a casualty.

**Result** — Apply the chosen follow-up once.

**Exceptions and limits**

- The extended follow-up skill raises the end-of-contact movement limit to four inches. The post-finisher skill permits a consolidation after a successful finishing action.

**Related rules** — [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Removed](appendix-a-glossary.md#t.removed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher)

<a id="m.contact_finish_panic"></a>

#### Combine panic checks for an immediate contact finish under the optional ruling

`m.contact_finish_panic` · Source pp. 45, 48

**When** — When contact attacks incapacitate a unit and the free finishing action immediately removes it.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The group uses the compilation’s community ruling. The observer qualifies for the ordinary nearby-ally panic test.

**Check** — Resolve one ordinary nearby panic test for each eligible observer for these paired events.

**Result** — Treat the immediate incapacitation and finishing removal of that same ally as a single trigger for that observer.

**Qualified ruling · exceptions and limits**

- Under the underlying rule each event independently triggers its own nearby panic test. The optional combination is limited to this immediate finishing sequence.

**Related rules** — [Take a free contact follow-up](01-battle.md#m.contact_followup) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger)

<a id="topic-47"></a>

## Damage, protection, injury and nearby morale

After a hit, compare attack strength with the target’s current resistance and roll to wound. On a wound, allow one applicable save. Unsaved damage spends wound reserve. For example, a unit with one reserve left that suffers two damage rolls two injury dice. Apply **both** faces. A minor injury lowers resistance by one. A severe injury puts the unit face-down and incapacitated. A removal face takes it off the board. Resistance falling to zero also removes it. [Damage and injury, Source p. 47](#m.impact_damage)

When a unit becomes incapacitated or is removed as a casualty, check each ally within 3 inches for panic, using the ordinary measurement restrictions. This test depends on distance. On a failure the ally panics, immediately moves toward cover and loses its ready marker if it has one. [Nearby panic, Source p. 48](#m.panic_nearby)

### Specification

<a id="m.impact_damage"></a>

#### Apply numeric damage

`m.impact_damage` · Source pp. 47, 48, 92

**When** — After an unsaved wound  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Spend one reserve point per damage point while points remain. Roll one injury die for the point that reaches zero and another for every unabsorbed point. If already at zero, every damage point produces a die. Apply each injury result.

**Exceptions and limits**

- A nonnumeric damage profile that causes direct injury bypasses reserve loss.
- After determining the ordinary injury pool, apply the defender’s injury-dice skill when present. For a damage-one attack its controller chooses which of two dice to retain. Otherwise reduce the injury pool by one.

**Related rules** — [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Injury die](appendix-a-glossary.md#t.injury_die) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Damage](appendix-a-glossary.md#t.damage) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool)

<a id="m.impact_wound"></a>

#### Compare impact strength and resistance

`m.impact_wound` · Source pp. 47–48

**When** — For each hit before protection  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — An ordinary hit requires a wound check.

**Check** — Roll D6. When strength is at least twice resistance require 2+. When above resistance but below double require 3+. Equality requires 4+. When below resistance but above half require 5+. At half or less require 6+.

**Result** — A success proceeds to the protection step. A failure ends this hit’s damage resolution.

**Exceptions and limits**

- A special profile can replace the wound check.

**Related rules** — [Impact recipient](appendix-a-glossary.md#r.impact_recipient) · [Resistance](appendix-a-glossary.md#t.resistance) · [Resolve one protection check](01-battle.md#m.impact_save) · [Wounding hit](appendix-a-glossary.md#t.wounding_hit) · [Strength](appendix-a-glossary.md#t.strength)

<a id="m.field_select"></a>

#### Choose alternate field protection

`m.field_select` · Source pp. 44, 47, 68, 95

**When** — When the equipped wearer is hit  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Use the field or the ordinary protection option.

**Result** — Use the field’s own trigger and target if selected. Its target is unaffected by the attack’s penetration modifier and by positive save bonuses. A successful field check ignores the hit and applies the device-specific consequence.

**Qualified ruling · exceptions and limits**

- Do not also check ordinary protection for the same hit. A profile that forbids a save overrides protection.
- Source p. 47 counts saves per hit while the field introduction on Source p. 68 uses an attack as its unit. They leave the field-check count for a multi-hit attack unresolved.
- A restriction specific to ordinary armour disables that choice. Under the distinction on Source p. 68, the separate field choice remains available unless the effect also prohibits it.

**Related rules** — [Field device](appendix-a-glossary.md#t.field_device) · [Protection choice](appendix-a-glossary.md#r.protection_choice) · [Resolve one protection check](01-battle.md#m.impact_save) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save)

<a id="m.equipment_draw_armour_layer"></a>

#### Improve existing protection or grant a basic save

`m.equipment_draw_armour_layer` · Source pp. 47, 70

**When** — When resolving the wearer’s protection.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the protective underlayer.

**Result** — Improve the wearer’s ordinary armour save by one. If the wearer has no ordinary armour save, the layer grants a 6+ ordinary save.

**Exceptions and limits**

- A protection field uses its own unmodified save.

**Related rules** — [Resolve one protection check](01-battle.md#m.impact_save) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer)

<a id="m.injury_outcome"></a>

#### Resolve each injury face

`m.injury_outcome` · Source pp. 47–49

**When** — When an effect calls for the ordinary injury-die outcomes.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Use D6 1–2 for minor injury, 3–5 for severe injury and 6 for removal.

**Result** — Each minor face reduces resistance by one. Remove the unit if resistance reaches zero. A severe face sets the unit prone and incapacitated. A removal face takes the unit off the board immediately.

**Exceptions and limits**

- For ordinary injury pools, resolve every face. For a recovery pool, select one face and use the recovery-specific posture and removal rules.
- Incapacitation inflicted in contact can allow a finishing action if that action’s requirements are met.
- Removal by injury in a campaign triggers the persistent injury procedure.

**Related rules** — [Injury die](appendix-a-glossary.md#t.injury_die) · [Resistance](appendix-a-glossary.md#t.resistance) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured)

<a id="m.impact_direct_injury"></a>

#### Apply a direct injury

`m.impact_direct_injury` · Source pp. 47–48

**When** — When a nonnumeric damage profile calls for injury  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack effect directs injury without removing reserve points.

**Result** — Keep the reserve unchanged and apply the requested injury result or results.

**Exceptions and limits**

- Resolve any permitted protection check before rolling the injury dice.

**Related rules** — [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Resolve one protection check](01-battle.md#m.impact_save) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.injury_persistent_roll"></a>

#### Roll for each removal result

`m.injury_persistent_roll` · Source pp. 48, 145, 171, 206

**When** — Immediately upon any casualty removal in a campaign battle, regardless of cause.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The battle uses campaign lasting injuries.

**Check** — The opposing participant rolls D6 twice in order. The first face supplies the tens digit and the second the units digit.

**Result** — Resolve each resulting injury code. In both the asset-control and two-market campaigns, roll separately for each removal face produced by an injury roll and apply every outcome.

**Related rules** — [Injury recipient](appendix-a-glossary.md#r.injury_recipient) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Read a two-place table key](01-battle.md#m.paired_dice_index) · [Two-market campaign](appendix-a-glossary.md#t.classification_series)

<a id="m.injury_persistent_table"></a>

#### Apply a lasting injury result

`m.injury_persistent_table` · Source pp. 48, 145, 171, 206

**When** — On resolving one lasting injury roll  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use only numbers whose digits both range from 1 to 6.

**Result** — 11: mark absence and add D3 experience. 12–26: miss the remainder of the current battle only. 31–45: mark absence. 46: mark absence and worsen command and composure by one each. 51: mark absence and worsen reasoning and resolve by one each. 52, 53, 54, 55, 56: mark absence and worsen ranged accuracy, contact accuracy, movement allowance, strength or resistance respectively by one. 61–65: mark critical and require successful care to survive. 66: remove permanently.

**Exceptions and limits**

- On 12–26 the unit may act in the current post-battle sequence. If an attack action produced the 66 result, add one experience to the unit that made the attack.

**Related rules** — [Apply permanent statistic floors](03-campaigns.md#m.injury_persistent_bounds) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Apply the injury floors without loss of unit value](03-campaigns.md#m.market_injury_floors)

<a id="m.panic_nearby"></a>

#### Test individual morale after a nearby casualty

`m.panic_nearby` · Source pp. 7, 48

**When** — When a friendly unit becomes incapacitated or is removed as a casualty  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The observer is within 3 inches of the affected ally.

**Check** — Roll 2D6 against the observer’s composure. Add 1 for each other friendly unit within 3 inches of the observer that is neither panicked nor incapacitated.

**Result** — On failure mark the observer panicked. On success make no change.

**Exceptions and limits**

- All observer postures are eligible unless a specific immunity applies.
- Visibility is not required. Use the ordinary restrictions on measuring the 3-inch distance.

**Related rules** — [Panic neighbours](appendix-a-glossary.md#r.panic_neighbours) · [Composure](appendix-a-glossary.md#t.composure) · [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger) · [Measure a distance](01-battle.md#m.distance)

<a id="m.panic_trigger"></a>

#### Interrupt for newly acquired panic

`m.panic_trigger` · Source pp. 22, 48

**When** — Immediately on acquiring panic  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Make the compulsory two-slot cover move immediately. Remove any readiness marker.

**Qualified ruling · exceptions and limits**

- The compulsory action refers to the escape procedure when engaged. Its detailed timing on Source p. 22 specifies activation, leaving the exact sequence for a newly panicked unit outside its activation implicit.

**Related rules** — [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Make a compulsory cover move](01-battle.md#m.panic_move) · [Resolve compelled escape from contact](01-battle.md#m.panic_escape)

**Procedures specified elsewhere**

[Make a compulsory cover move](01-battle.md#m.panic_move) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Resolve a fall](01-battle.md#m.fall) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="topic-49"></a>

## End-of-round tests and withdrawal

Test collective morale before recovery changes the casualty count. For example, with a starting crew of six, one incapacitated unit, one casualty and a morale die of 4, the total is six and the side holds. A die of 5 would cause the side to fail. Its remaining units face flight checks at the start of later action phases. [Collective morale](#m.side_morale_test) · [Individual flight](#m.flight_checks)

Now roll recovery for each incapacitated unit still on the board. One eligible helper within 1 inch can add a die. Choose just one recovery face even if several dice were rolled. Finally attempt to rally panicked units. Each qualifying friend within 3 inches adds one to that unit’s composure roll. [Recovery](#m.recovery_roll) · [Assistance](#m.recovery_assist) · [Rally, Source p. 49](#m.panic_rally)

### Specification

<a id="m.recovery_outcome"></a>

#### Apply the selected recovery face

`m.recovery_outcome` · Source pp. 47–49

**When** — After selecting one recovery die  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Read D6 1–2 as minor, 3–5 as severe and 6 as removal.

**Result** — Minor reduces resistance by one and changes incapacitated to suppressed if the unit survives. Severe preserves its current incapacitated posture. Removal takes the unit off the board.

**Exceptions and limits**

- Zero resistance removes a unit even when the chosen result is minor.
- During a campaign injury removal also triggers the persistent injury procedure.

**Related rules** — [Injury die](appendix-a-glossary.md#t.injury_die) · [Resistance](appendix-a-glossary.md#t.resistance) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Posture options](appendix-a-glossary.md#r.posture_options)

<a id="m.recovery_assist"></a>

#### Assist a nearby recovery

`m.recovery_assist` · Source p. 49

**When** — Before rolling for one patient  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Helper is friendly, upright, free of enemy contact and within 1 inch of the patient. Helper has not already assisted in this end phase.

**Choice** — One eligible helper may assist this patient.

**Result** — Add one die to this recovery pool and record the helper as used through this end phase.

**Exceptions and limits**

- Only one unit can assist a given attempt. Other effects may supply more dice.

**Related rules** — [Recovery roles](appendix-a-glossary.md#r.recovery_roles) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Improve assisted recovery](01-battle.md#m.recovery_kit)

**Procedures specified elsewhere**

[Advance the round](01-battle.md#m.round_order) · [Pass flight checks by example](01-battle.md#m.flight_command) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Resolve individual flight](01-battle.md#m.flight_checks) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Test collective morale](01-battle.md#m.side_morale_test)

<a id="topic-50"></a>

## Special ability checks, opposed use and failure

Spend the ability’s listed action cost and test resolve. On a pass, check whether an opposing ability user within 18 inches is eligible to counter it. A higher 2D6 counter total ordinarily cancels it. On an ordinary tie, the ability works. If the user succeeds with double six, apply the ability immediately, skip opposition and roll for the danger to its user. A failed double one also triggers danger. The counter itself has special double results. [Use and opposition, Source pp. 50–51](#m.ability_react)

### Specification

<a id="m.ability_react"></a>

#### Contest an ability roll

`m.ability_react` · Source p. 50

**When** — Immediately after an opposing ability or its maintenance passes the resolve check.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The responding ability user opposes the originator and lies within 18 inches of it. The responder is upright and free of engagement, or prone and suppressed. The successful effect is open to a counter.

**Choice** — The eligible unit may attempt to cancel the effect.

**Check** — Roll 2D6 against the successful resolve-check total.

**Result** — A higher total cancels the effect. A tie or lower result leaves it in force.

**Exceptions and limits**

- Double 6 cancels and gives the responder a risk roll. Double 1 fails and gives the responder a risk roll. Engaged or incapacitated units cannot attempt this.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Resolve a control failure or surge](01-battle.md#m.ability_risk)

<a id="m.ability_user_profile_status"></a>

#### Record an ability user’s status on its profile

`m.ability_user_profile_status` · Source p. 51

**When** — When recording the ability user’s profile.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Result** — Every ability user has one of two status skills, independent of which abilities it knows. The first status permits the once-per-battle resolve retry. The other status makes the user eligible for the removal bounty and special captive valuation.

**Related rules** — [Profile](appendix-a-glossary.md#t.profile) · [Repeat a failed resolve check](01-battle.md#m.ability_resolve_retry) · [Award a profile bounty](01-battle.md#m.ability_user_bounty) · [Value a captured ability user](01-battle.md#m.ability_user_sale)

<a id="m.ability_resolve_retry"></a>

#### Repeat a failed resolve check

`m.ability_resolve_retry` · Source p. 51

**When** — After failing any resolve check.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has the profile permitting this retry and has yet to use it in this battle.

**Choice** — Choose whether to use the retry.

**Result** — Roll the failed check again. Spend this permission for the battle.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve](appendix-a-glossary.md#t.resolve)

<a id="m.ability_user_bounty"></a>

#### Award a profile bounty

`m.ability_user_bounty` · Source p. 51

**When** — At battle end.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — A unit with the bounty-bearing ability profile was removed as a casualty.

**Check** — Roll D3.

**Result** — Credit the opposing side with ten currency units per point rolled.

**Related rules** — [Casualty removal](appendix-a-glossary.md#t.casualty) · [Generate a three-value result](01-battle.md#m.dice_three)

<a id="m.ability_user_sale"></a>

#### Value a captured ability user

`m.ability_user_sale` · Source p. 51

**When** — When selling a captured unit.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The captive has the bounty-bearing ability profile and is sold to the designated buyer.

**Result** — Use the full unit value as the sale price. A captured hired unit may be sold immediately without first attempting the rescue scenario.

**Related rules** — [Check for a captive](03-campaigns.md#m.custody_check)

**Procedures specified elsewhere**

[Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Prepare a resolve check](01-battle.md#m.ability_prepare) · [Resolve a control failure or surge](01-battle.md#m.ability_risk)

<a id="topic-52"></a>

## Special ability effects

Read the selected ability as a complete profile. Similar effects can differ in range, target, action cost or duration. A maintained benefit also depends on the conditions for keeping it active.

### Specification

<a id="m.ability_contact_profile"></a>

#### Gain a temporary contact item

`m.ability_contact_profile` · Source pp. 52, 87

**When** — After resolving this one-slot, once-per-activation continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user knows the ability.

**Result** — While maintained treat the user as carrying an engagement-only contact profile with strength equal to the user’s strength plus 2, penetration −1 and damage 2. It can upgrade an injury die. Neither an accuracy modifier nor a supply target is listed.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Strength](appendix-a-glossary.md#t.strength)

<a id="m.ability_improve_mobility"></a>

#### Increase movement and improve three checks

`m.ability_improve_mobility` · Source pp. 52, 80, 352

**When** — On resolving a one-slot, once-per-activation continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Result** — While maintained, add 3 inches to movement. Improve the user’s contact accuracy, ranged accuracy and reflex targets by one step each, to a best target of 2+.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Reflex](appendix-a-glossary.md#t.reflex) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy)

<a id="m.ability_enhance_contact"></a>

#### Increase strength and contact damage

`m.ability_enhance_contact` · Source p. 52

**When** — On resolving a one-slot, repeatable continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Result** — While maintained, add 2 to the user’s strength and 1 to the damage of each contact attack it makes.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Strength](appendix-a-glossary.md#t.strength) · [Damage](appendix-a-glossary.md#t.damage)

<a id="m.ability_nearby_action_cap"></a>

#### Limit nearby units to one action

`m.ability_nearby_action_cap` · Source p. 52

**When** — On resolving a two-slot ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Result** — In the following round, a unit within 6 inches of the user when activated may take only one action. Apply this to units from any side.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Activation](appendix-a-glossary.md#t.activation)

<a id="m.ability_add_burning_trait"></a>

#### Temporarily add a condition property to one item

`m.ability_add_burning_trait` · Source p. 52

**When** — On resolving a one-slot, once-per-activation continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Choice** — Select one carried item with the contact-attack trait.

**Result** — While maintained, the selected item gains the property that can apply the burning condition.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Trait](appendix-a-glossary.md#t.trait)

<a id="m.ability_template_profile"></a>

#### Gain a temporary template item

`m.ability_template_profile` · Source p. 52

**When** — After resolving this one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user knows the ability.

**Result · qualified ruling** — Treat the user as carrying a tapered-template profile while the effect is maintained. Its strength is 2 and damage is 1, with the burning property. No accuracy adjustment, penetration or supply target is listed.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply)

<a id="m.ability_force_supply_check"></a>

#### Require an immediate supply check

`m.ability_force_supply_check` · Source pp. 52, 80, 352

**When** — On resolving a one-slot, repeatable ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Choice** — Choose an enemy within 18 inches and one of its weapons.

**Result** — The chosen enemy immediately makes a supply check for that weapon.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Test item supply](01-battle.md#m.supply_check)

<a id="m.ability_displace_single"></a>

#### Displace the target of a successful hit

`m.ability_displace_single` · Source p. 52

**When** — On resolving a one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Choice** — Choose a visible enemy within 12 inches.

**Check** — Make a ranged attack.

**Result** — On a hit move the target D3 inches in any direction. An initially upright target becomes prone and suppressed after moving. Stop on touching terrain or an upright unit and apply a strength 3, damage 1 hit to the moving target. Any other unit contacted takes the same hit and becomes prone and suppressed.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Determine visibility](01-battle.md#m.shot_sight) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Generate a three-value result](01-battle.md#m.dice_three)

<a id="m.area_defense_buff"></a>

#### Grant temporary nearby protection

`m.area_defense_buff` · Source pp. 47, 52

**When** — On resolving this repeatable protective ability.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Until the end phase of the current round, the user and other units from its side within 3 inches receive +1 to save rolls. A unit without a save gains a 6+ save.

**Qualified ruling · exceptions and limits**

- The general saving rule excludes field protection from positive modifiers.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve one protection check](01-battle.md#m.impact_save) · [Choose alternate field protection](01-battle.md#m.field_select)

<a id="m.ability_radial_push"></a>

#### Displace nearby enemies away from the user

`m.ability_radial_push` · Source p. 53

**When** — On resolving a one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Result** — Push each enemy within 3 inches directly away by D3+1 inches. If the push would carry a unit off a platform or into a pit, stop at the edge and test reflex. Success leaves the target prone at the edge. Failure makes it fall. A wall or other impassable obstruction instead suppresses the unit and causes a hit with strength equal to the rolled push distance.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve a fall](01-battle.md#m.fall) · [Cross an open pit](01-battle.md#m.cross_pit) · [Generate a three-value result](01-battle.md#m.dice_three)

<a id="m.ability_ignore_elevation"></a>

#### Bypass ordinary elevation costs

`m.ability_ignore_elevation` · Source p. 53

**When** — On resolving a one-slot, once-per-activation continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Result** — While maintained, add 3 inches to movement. Ignore traversable terrain and change levels freely. The user cannot fall or become suppressed.

**Exceptions and limits**

- Walls and impassable features still block movement. The final base position cannot overlap an obstacle or another unit. Use ordinary sight and cover.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Change elevation](01-battle.md#m.climb) · [Determine visibility](01-battle.md#m.shot_sight) · [Classify three-dimensional cover](01-battle.md#m.shot_cover)

<a id="m.ability_ranged_profile"></a>

#### Resolve a ranged ability profile

`m.ability_ranged_profile` · Source pp. 53, 85, 87, 88

**When** — When resolving this one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user knows the ability.

**Result · qualified ruling** — Use short reach 12 inches with +1 accuracy and long reach 24 inches with no accuracy adjustment. The profile has strength 4, penetration −1, damage 2 and no listed supply target. Apply random visible targeting, temporary reflex reduction on a hit and the injury-die upgrade property.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Randomize the attack recipient](01-battle.md#m.random_visible_recipient) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face)

<a id="m.single_move_limit"></a>

#### Limit an opponent’s next activation

`m.single_move_limit` · Source p. 53

**When** — When using this once-per-activation control ability.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The enemy is within 9 inches and visible, and has yet to activate this round.

**Choice** — Select an eligible enemy.

**Check** — Resolve the ability check.

**Result** — When the target activates this round it may make only one ordinary move and may take no other action.

**Related rules** — [Move along a path](01-battle.md#m.ordinary_move) · [Activate a rated ability](01-battle.md#m.ability_attempt)

<a id="m.ability_proximity_instability"></a>

#### Trigger instability near the user

`m.ability_proximity_instability` · Source p. 53

**When** — On resolving a one-slot, once-per-activation continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Check** — Each enemy ending its turn within 3 inches checks resolve.

**Result** — Apply this check until the end phase of the current round. On a failed check the enemy gains the unstable condition.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Resolve](appendix-a-glossary.md#t.resolve)

<a id="m.ability_compel_shot"></a>

#### Compel a unit to make an immediate ranged attack

`m.ability_compel_shot` · Source p. 53

**When** — On resolving a one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Choice** — Choose an enemy within 9 inches. Choose an eligible target from that enemy’s side.

**Result** — The selected enemy immediately performs an ordinary shooting action against that target, even if it has activated this round.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Determine range band](01-battle.md#m.shot_range)

<a id="m.ability_block_activation"></a>

#### Prevent individual and group activation

`m.ability_block_activation` · Source p. 53

**When** — On resolving a one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Choice** — Choose an enemy within 18 inches that has yet to activate this round.

**Result** — Until the end of the round the target cannot activate, including as a participant in group activation.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Nominate a command group](01-battle.md#m.group_nominate) · [Select and spend an activation](01-battle.md#m.alternate)

<a id="m.ability_protected_save"></a>

#### Grant a protection check unaffected by penetration

`m.ability_protected_save` · Source p. 53

**When** — On resolving a one-slot, repeatable continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Result** — While maintained the user has a 4+ save. The attack’s penetration does not modify this save.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Resolve one protection check](01-battle.md#m.impact_save) · [Penetration](appendix-a-glossary.md#t.penetration)

<a id="m.ability_resolve_impact"></a>

#### Resolve a mental check and suppression

`m.ability_resolve_impact` · Source p. 53

**When** — On resolving a one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Choice** — Choose one enemy within 18 inches.

**Check** — The target immediately tests resolve.

**Result** — Suppress the target on either outcome. On failure also subtract one reserve point. If this reduces reserve to zero, apply one injury die.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Resolve](appendix-a-glossary.md#t.resolve)

<a id="m.ability_area_panic"></a>

#### Test nearby enemies for panic

`m.ability_area_panic` · Source p. 53

**When** — On resolving a one-slot, once-per-activation ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user has this ability.

**Check** — Each enemy within 3 inches immediately makes a panic test with −1 on its roll.

**Result** — Each failing unit gains panic and immediately makes the compulsory move toward shelter.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Make a compulsory cover move](01-battle.md#m.panic_move) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger)

<a id="m.ability_induce_panic"></a>

#### Force a penalized panic test

`m.ability_induce_panic` · Source pp. 54, 80, 352

**When** — On resolving this two-slot ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Choice** — Choose one enemy within 18 inches.

**Check** — Subtract 3 from the target’s panic test roll.

**Result** — On failure the target gains panic.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger)

<a id="m.ability_share_ratings"></a>

#### Share mental ratings with nearby allies

`m.ability_share_ratings` · Source p. 54

**When** — While this once-per-activation continuous ability is active.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — Another unit from the user’s side within 9 inches makes a panic or resolve test.

**Result** — Use the ability user’s corresponding characteristic value for that unit’s test.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Resolve](appendix-a-glossary.md#t.resolve) · [Composure](appendix-a-glossary.md#t.composure)

<a id="m.ability_contact_reroll"></a>

#### Repeat selected contact hit rolls

`m.ability_contact_reroll` · Source p. 54

**When** — While this two-slot continuous ability is active.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — Another unit from the user’s side within 9 inches makes a contact attack action or a charge.

**Choice** — Once per turn, choose whether to reroll any hit dice showing 1 for the qualifying action.

**Result** — Replace the selected hit rolls with their rerolls.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Close into contact](01-battle.md#m.charge_in) · [Resolve a contact hit](01-battle.md#m.contact_hit)

<a id="topic-55"></a>

## Short-range attack profiles, variants and components

Choose a single row for the equipped item and mode. “Source row” counts attack profiles on that PDF page, in reading order. A dash marks an unlisted value. A centred dot in a column shared by several rows marks an inapplicable field. Each band gives a distance and its hit modifier in parentheses. A supply target such as 4+ is the minimum passing face on D6. The properties table repeats the mode and source row. Use a linked property wherever the profile gives a special result.

For example, row 2 on Source p. 55 uses +1 accuracy through 4 inches and +0 beyond 4 through 12 inches. Its 4+ supply check uses the same target in both bands. Row 3 also has these bands but gives penetration −1 and consumes its purchased stock on a failed supply check. [Repeating profile and variants](#m.profile_catalogue_burst)

### Specification

<a id="m.profile_catalogue_unique_injector"></a>

#### Unique injector profile

`m.profile_catalogue_unique_injector` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | 4″ (+2) | 9″ (+0) | — | -1 | — | 4+ |

**Source p. 55**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 1 | [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_burst"></a>

#### Short-range repeating profile and ammunition options

`m.profile_catalogue_burst` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 2 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Penetration | 3 | 4″ (+1) | 12″ (+0) | 3 | -1 | 1 | 4+ |
| Strength | 4 | 4″ (+1) | 12″ (+0) | 4 | 0 | 1 | 4+ |
| Illumination | 5 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Vegetation | 6 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Additional injury | 7 | 4″ (+0) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Electrical | 8 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Instability | 9 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |

**Source p. 55**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 2 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Penetration | 3 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Strength | 4 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Illumination | 5 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Vegetation | 6 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Additional injury | 7 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Electrical | 8 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Instability | 9 | [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_marker"></a>

#### Attached marker’s compact profile

`m.profile_catalogue_marker` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 10 | 4″ (+1) | 12″ (+0) | 2 | 0 | 1 | 4+ |

**Source p. 55**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 10 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Resolve an attached marker’s independent shot at the owner’s target](01-battle.md#m.status_item_marker_shot) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_high_damage"></a>

#### Two-damage sidearm and ammunition options

`m.profile_catalogue_high_damage` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 11 | 6″ (+1) | 12″ (+0) | 4 | -1 | 2 | 6+ |
| Area condition | 12 | 6″ (+1) | 12″ (+0) | 4 | 0 | 1 | 6+ |
| Coating | 13 | 6″ (+0) | 12″ (+0) | 4 | -1 | 2 | 6+ |
| Fragment area | 14 | 6″ (+1) | 12″ (+0) | 3 | -1 | 1 | 6+ |

**Source p. 55**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 11 | [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | · |
| Area condition | 12 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | 3 |
| Coating | 13 | [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | · |
| Fragment area | 14 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition)

<a id="m.profile_catalogue_dual"></a>

#### Primary and secondary profiles for combined equipment

`m.profile_catalogue_dual` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Primary repeating | 15 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Primary high damage | 16 | 6″ (+1) | 12″ (+0) | 4 | -1 | 2 | 6+ |
| Primary plentiful | 17 | 6″ (+2) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Secondary template | 18 | — (+0) | template (+0) | 3 | 0 | 1 | 5+ |
| Secondary high strength | 19 | 6″ (+2) | 12″ (+0) | 5 | -1 | 2 | 5+ |

**Source p. 55**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Primary repeating | 15 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Primary high damage | 16 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | · |
| Primary plentiful | 17 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Restore supply without testing](01-battle.md#m.automatic_reload), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | · |
| Secondary template | 18 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Place a tapered effect](01-battle.md#m.area_taper_place), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | · |
| Secondary high strength | 19 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Track two independent supplies](01-battle.md#m.profile_independent_supply) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_silent"></a>

#### Two-mode silent repeating profile

`m.profile_catalogue_silent` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Solid | 20 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Direct injury | 21 | 4″ (+0) | 12″ (+0) | — | 0 | — | 6+ |

**Source p. 55**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Solid | 20 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) | 1 |
| Direct injury | 21 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_burning"></a>

#### Handheld tapered-area profile

`m.profile_catalogue_burning` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 22 | — (+0) | template (+0) | 3 | 0 | 1 | 5+ |

**Source p. 55**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 22 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Place a tapered effect](01-battle.md#m.area_taper_place)

<a id="m.profile_catalogue_close_damage"></a>

#### Short-band high-strength profile

`m.profile_catalogue_close_damage` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 23 | 6″ (+0) | 9″ (+0) | 8 | -3 | 2 | 6+ |

**Source p. 55**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 23 | [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_supply"></a>

#### Readily replenished sidearm and penetration upgrade

`m.profile_catalogue_supply` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 24 | 8″ (+1) | 12″ (+0) | 3 | 0 | 1 | 2+ |
| Penetration upgrade | 25 | 8″ (+1) | 12″ (+0) | 3 | -2 | 1 | 3+ |

**Source p. 55**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 24 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) |
| Penetration upgrade | 25 | [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_repeating_supply"></a>

#### Readily replenished repeating profile and penetration upgrade

`m.profile_catalogue_repeating_supply` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 26 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Penetration upgrade | 27 | 4″ (+1) | 12″ (+0) | 3 | -2 | 1 | 5+ |

**Source p. 55**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 26 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Penetration upgrade | 27 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_injection"></a>

#### Injection profile and payload-delivery option

`m.profile_catalogue_injection` · Source p. 55

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 55**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 28 | 4″ (+2) | 9″ (+0) | 4 | -1 | — | 6+ |
| Payload delivery | 29 | 4″ (+2) | 9″ (+0) | — | 0 | — | 6+ |

**Source p. 55**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 28 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |
| Payload delivery | 29 | [Apply a carried consumable effect on a qualifying hit](01-battle.md#m.property_deliver_consumable), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Apply a carried consumable effect on a qualifying hit](01-battle.md#m.property_deliver_consumable) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="topic-56"></a>

## Ranged equipment profiles and variants

For a ranged attack, find the equipped item and its selected load or mode. Use the band containing the measured distance. Keep the same row for strength, penetration, damage and any linked procedure.

### Specification

<a id="m.profile_catalogue_sidearm_variable_output"></a>

#### Two power settings for a high-damage sidearm

`m.profile_catalogue_sidearm_variable_output` · Source p. 56

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 56**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lower output | 1 | 6″ (+2) | 12″ (+0) | 5 | -1 | 2 | 5+ |
| Higher output | 2 | 6″ (+1) | 12″ (+0) | 7 | -2 | 3 | 5+ |

**Source p. 56**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Lower output | 1 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) |
| Higher output | 2 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_sidearm_reduced_supply_burst"></a>

#### Repeating sidearm with reduced supply

`m.profile_catalogue_sidearm_reduced_supply_burst` · Source p. 56

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 56**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 3 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 5+ |
| Illumination | 4 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 5+ |
| Vegetation | 5 | 4″ (+1) | 12″ (+0) | 3 | 0 | 1 | 5+ |
| Additional injury | 6 | 4″ (+0) | 12″ (+0) | 3 | 0 | 1 | 5+ |

**Source p. 56**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 3 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Illumination | 4 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Vegetation | 5 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |
| Additional injury | 6 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_sidearm_variable_strength"></a>

#### Replenishable sidearm with a shorter, stronger option

`m.profile_catalogue_sidearm_variable_strength` · Source p. 56

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 56**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 7 | 6″ (+2) | 12″ (+0) | 3 | 0 | 1 | 4+ |
| Increased strength | 8 | 5″ (+1) | 10″ (+0) | 4 | 0 | 1 | 4+ |

**Source p. 56**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 7 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) |
| Increased strength | 8 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock)

<a id="m.profile_catalogue_sidearm_silent_binding"></a>

#### Quiet binding template profile

`m.profile_catalogue_sidearm_silent_binding` · Source p. 56

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 56**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 9 | — (+0) | template (+0) | 4 | 0 | — | 6+ |

**Source p. 56**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 9 | [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Place a tapered effect](01-battle.md#m.area_taper_place), [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_companion_binding_template"></a>

#### Companion’s lower-strength binding template

`m.profile_catalogue_companion_binding_template` · Source p. 56

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 56**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 10 | — (+0) | template (+0) | 2 | 0 | — | 6+ |

**Source p. 56**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 10 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Place a tapered effect](01-battle.md#m.area_taper_place), [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_sidearm_silent_close_injury"></a>

#### Quiet sidearm with short-band and direct-injury properties

`m.profile_catalogue_sidearm_silent_close_injury` · Source p. 56

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 56**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 11 | 6″ (+0) | 9″ (+0) | 3 | 0 | 1 | 6+ |

**Source p. 56**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 11 | [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_long_burst_options"></a>

#### Long-range repeating profile with six ammunition modes

`m.profile_catalogue_long_burst_options` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Exceptions and limits**

- Source p. 9 illustrates the standard mode. The complete list of selectable modes is on Source p. 57.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 4+ |
| Illumination | 2 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 4+ |
| Vegetation | 3 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 4+ |
| Additional injury | 4 | 8″ (+0) | 24″ (+0) | 3 | 0 | 1 | 4+ |
| Electrical | 5 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 4+ |
| Instability | 6 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 4+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 1 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Illumination | 2 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |
| Vegetation | 3 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |
| Additional injury | 4 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |
| Electrical | 5 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Instability | 6 | [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_long_electrical_burst"></a>

#### Repeating electrical profile with a burning check

`m.profile_catalogue_long_electrical_burst` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 7 | 9″ (+2) | 24″ (-1) | 5 | 0 | 1 | 6+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 7 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit)

<a id="m.profile_catalogue_long_high_damage_options"></a>

#### Two-damage repeating profile with three alternate modes

`m.profile_catalogue_long_high_damage_options` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 8 | 12″ (+1) | 24″ (+0) | 4 | -1 | 2 | 6+ |
| Coating | 9 | 12″ (+0) | 24″ (-1) | 4 | 0 | 1 | 5+ |
| Area condition | 10 | 12″ (+1) | 24″ (+0) | 4 | 0 | 1 | 6+ |
| Fragment area | 11 | 12″ (+1) | 24″ (+0) | 3 | -1 | 1 | 6+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice | Diameter (inches) |
| --- | --- | --- | --- | --- |
| Standard | 8 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 | · |
| Coating | 9 | [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | · | · |
| Area condition | 10 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | · | 3 |
| Fragment area | 11 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | · | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_mixed_area_eight_modes"></a>

#### Eight-mode profile with taper, circle and repeating attacks

`m.profile_catalogue_mixed_area_eight_modes` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Burning | 12 | — (+0) | template (+0) | 5 | -1 | 1 | 6+ |
| Area condition | 13 | 4″ (+1) | 18″ (+0) | 4 | 0 | 1 | 6+ |
| Illumination | 14 | — (+0) | template (+0) | 2 | 0 | 1 | 4+ |
| Vegetation | 15 | — (+0) | template (+0) | 2 | 0 | 1 | 4+ |
| Additional injury | 16 | — (+0) | template (+0) | 2 | 0 | 1 | 4+ |
| Repeating displacement | 17 | 4″ (+1) | 12″ (+0) | 4 | 0 | 2 | 4+ |
| Fragment area | 18 | 4″ (+1) | 18″ (+0) | 3 | -1 | 1 | 5+ |
| Variable wound template | 19 | — (+0) | template (+0) | 2 | 0 | 1 | 4+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice | Diameter (inches) |
| --- | --- | --- | --- | --- |
| Burning | 12 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Place a tapered effect](01-battle.md#m.area_taper_place) | · | · |
| Area condition | 13 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | · | 3 |
| Illumination | 14 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count), [Place a tapered effect](01-battle.md#m.area_taper_place) | · | · |
| Vegetation | 15 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count), [Place a tapered effect](01-battle.md#m.area_taper_place) | · | · |
| Additional injury | 16 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count), [Place a tapered effect](01-battle.md#m.area_taper_place) | · | · |
| Repeating displacement | 17 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 | · |
| Fragment area | 18 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | · | 3 |
| Variable wound template | 19 | [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count), [Place a tapered effect](01-battle.md#m.area_taper_place) | · | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_patrol_long_high_damage"></a>

#### Patrol repeating profile with a penetration option

`m.profile_catalogue_patrol_long_high_damage` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 20 | 12″ (+1) | 24″ (+0) | 4 | -1 | 2 | 4+ |
| Penetration upgrade | 21 | 12″ (+1) | 24″ (+0) | 4 | -2 | 2 | 4+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 20 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Penetration upgrade | 21 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_patrol_mixed_area"></a>

#### Patrol profile with displacement and tapered modes

`m.profile_catalogue_patrol_mixed_area` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repeating displacement | 22 | 4″ (+1) | 12″ (+0) | 4 | 0 | 2 | 4+ |
| Variable wound template | 23 | — (+0) | template (+0) | 2 | 0 | 1 | 4+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Repeating displacement | 22 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Variable wound template | 23 | [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count), [Place a tapered effect](01-battle.md#m.area_taper_place) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Place a tapered effect](01-battle.md#m.area_taper_place)

<a id="m.profile_catalogue_long_contact_disarm"></a>

#### Displacement profile with an extended-contact option

`m.profile_catalogue_long_contact_disarm` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, attack ratings, supply targets and linked properties for the selected entry. An engagement short range uses the contact rule; a strength modifier adds to the user’s own strength.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ranged | 24 | 12″ (+1) | 24″ (+0) | 4 | 0 | 1 | 4+ |
| Extended contact | 25 | engagement (+0) | 2″ (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 57**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Ranged | 24 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Restore supply without testing](01-battle.md#m.automatic_reload) |
| Extended contact | 25 | [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Select contact attacks](01-battle.md#m.contact_select), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength)

<a id="m.profile_catalogue_long_easy_supply"></a>

#### Readily replenished long-range profile with a penetration upgrade

`m.profile_catalogue_long_easy_supply` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 26 | 18″ (+1) | 24″ (+0) | 3 | 0 | 1 | 2+ |
| Penetration upgrade | 27 | 18″ (+1) | 24″ (+0) | 3 | -2 | 1 | 3+ |

**Source p. 57**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 26 | [Restore supply without testing](01-battle.md#m.automatic_reload) |
| Penetration upgrade | 27 | [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Select the printed example or worked battle profile](01-battle.md#m.item_mode_example) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_mid_easy_supply_repeat"></a>

#### Readily replenished repeating profile with a ten-inch short band

`m.profile_catalogue_mid_easy_supply_repeat` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 28 | 10″ (+1) | 24″ (+0) | 3 | 0 | 1 | 4+ |
| Penetration upgrade | 29 | 10″ (+1) | 24″ (+0) | 3 | -2 | 1 | 5+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 28 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Penetration upgrade | 29 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_contact_burst_pair"></a>

#### Long-reach contact and repeating ranged profiles

`m.profile_catalogue_contact_burst_pair` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, attack ratings, supply targets and linked properties for the selected entry. An engagement short range uses the contact rule; a strength modifier adds to the user’s own strength.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Extended contact | 30 | engagement (-1) | 2″ (+0) | Bearer +1 | 0 | 1 | — |
| Repeating | 31 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 5+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Extended contact | 30 | [Select contact attacks](01-battle.md#m.contact_select), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) | · |
| Repeating | 31 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Determine variable hit count](01-battle.md#m.shot_variable_hits)

<a id="m.profile_catalogue_contact_area_pair"></a>

#### Long-reach contact profile with three ranged options

`m.profile_catalogue_contact_area_pair` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, attack ratings, supply targets and linked properties for the selected entry. An engagement short range uses the contact rule; a strength modifier adds to the user’s own strength. A template range uses the tapered footprint.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Extended contact | 32 | engagement (-1) | 2″ (+0) | Bearer +1 | 0 | 1 | — |
| Variable wound template | 33 | — (+0) | template (+0) | 2 | 0 | 1 | 6+ |
| Burning template | 34 | — (+0) | template (+0) | 3 | 0 | 1 | 6+ |
| Displacement injury | 35 | 8″ (+0) | 12″ (-1) | 4 | -1 | 2 | 4+ |

**Source p. 57**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Extended contact | 32 | [Select contact attacks](01-battle.md#m.contact_select), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |
| Variable wound template | 33 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Place a tapered effect](01-battle.md#m.area_taper_place), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) |
| Burning template | 34 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Place a tapered effect](01-battle.md#m.area_taper_place), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) |
| Displacement injury | 35 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_long_double_burst_injury"></a>

#### Two-die repeating profile with direct injury

`m.profile_catalogue_long_double_burst_injury` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 36 | 6″ (+0) | 20″ (-1) | 3 | -2 | 1 | 6+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 36 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) | 2 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury)

<a id="m.profile_catalogue_long_reduced_supply_burst"></a>

#### Repeating long-range profile with reduced supply

`m.profile_catalogue_long_reduced_supply_burst` · Source p. 57

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the range bands, hit modifiers, ratings and linked properties for that entry. Where strength or damage is unlisted, resolve the applicable special property. A template range uses the placement procedure.

**Source p. 57**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 37 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 5+ |
| Illumination | 38 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 5+ |
| Vegetation | 39 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 5+ |
| Additional injury | 40 | 8″ (+0) | 24″ (+0) | 3 | 0 | 1 | 5+ |

**Source p. 57**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 37 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Illumination | 38 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Vegetation | 39 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |
| Additional injury | 40 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury)

<a id="m.profile_catalogue_compact_multi_hit"></a>

#### Compact multi-hit profile and five alternate supplies

`m.profile_catalogue_compact_multi_hit` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | 4″ (+2) | 8″ (+0) | 3 | 0 | 1 | 6+ |
| Area condition | 2 | 4″ (+1) | 8″ (+0) | 3 | 0 | 1 | 6+ |
| Illumination | 3 | 4″ (+2) | 8″ (+0) | 3 | 0 | 1 | 2+ |
| Vegetation | 4 | 4″ (+2) | 8″ (+0) | 3 | 0 | 1 | 2+ |
| Additional injury | 5 | 4″ (+1) | 8″ (+0) | 3 | 0 | 1 | 2+ |
| Fragment area | 6 | 4″ (+1) | 8″ (+0) | 3 | -1 | 1 | 5+ |

**Source p. 58**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 1 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Area condition | 2 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | 3 |
| Illumination | 3 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Vegetation | 4 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Additional injury | 5 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Fragment area | 6 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_mixed_spread_supply"></a>

#### Multi-hit and displacement profiles with ten supply options

`m.profile_catalogue_mixed_spread_supply` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Burning spread | 7 | 4″ (+1) | 8″ (+0) | 3 | -1 | 1 | 5+ |
| Long-band displacement | 8 | 4″ (-1) | 16″ (+1) | 4 | -2 | 2 | 6+ |
| Area condition | 9 | 4″ (+1) | 18″ (+0) | 4 | 0 | 1 | 6+ |
| Burning damage | 10 | 4″ (+1) | 16″ (+0) | 4 | 0 | 2 | 5+ |
| Illumination | 11 | 4″ (+2) | 8″ (+0) | 2 | 0 | 1 | 4+ |
| Vegetation | 12 | 4″ (+2) | 8″ (+0) | 2 | 0 | 1 | 4+ |
| Additional injury | 13 | 4″ (+1) | 8″ (+0) | 2 | 0 | 1 | 4+ |
| Spread | 14 | 4″ (+2) | 8″ (+0) | 2 | 0 | 1 | 4+ |
| Fragment area | 15 | 4″ (+1) | 18″ (+0) | 3 | -1 | 1 | 5+ |
| Solid | 16 | 8″ (+1) | 16″ (+0) | 4 | 0 | 2 | 4+ |

**Source p. 58**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Burning spread | 7 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Long-band displacement | 8 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | · |
| Area condition | 9 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | 3 |
| Burning damage | 10 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | · |
| Illumination | 11 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Vegetation | 12 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Additional injury | 13 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Spread | 14 | [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) | · |
| Fragment area | 15 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |
| Solid | 16 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_short_burst_penetration"></a>

#### Short repeating profile with enhanced penetration

`m.profile_catalogue_short_burst_penetration` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 17 | 6″ (+2) | 12″ (+0) | 4 | -2 | 1 | 5+ |

**Source p. 58**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 17 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_anti_ability_silent"></a>

#### Silent profile with a bonus against ability users

`m.profile_catalogue_anti_ability_silent` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 18 | 5″ (+1) | 15″ (+0) | 3 | 0 | 1 | 4+ |

**Source p. 58**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 18 | [Bypass ability-granted saves and double damage against ability users](01-battle.md#m.profile_ability_defense_bypass), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Bypass ability-granted saves and double damage against ability users](01-battle.md#m.profile_ability_defense_bypass) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_nine_inch_displacement"></a>

#### Nine-inch short-band displacement profile and alternate supplies

`m.profile_catalogue_nine_inch_displacement` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 19 | 9″ (+0) | 18″ (+0) | 5 | 0 | 1 | 3+ |
| Electrical | 20 | 9″ (+0) | 18″ (+0) | 5 | 0 | 1 | 3+ |
| Instability | 21 | 9″ (+0) | 18″ (+0) | 5 | 0 | 1 | 3+ |

**Source p. 58**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 19 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) |
| Electrical | 20 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) |
| Instability | 21 | [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_seven_projected_areas"></a>

#### Seven projected-area and direct-hit options

`m.profile_catalogue_seven_projected_areas` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Qualified ruling · exceptions and limits**

- The final option alone lists the thrown-item property. The ordinary property describes strength-based range for a thrown item, whereas this projected profile supplies fixed range bands. The table does not resolve that conflict. Keep the printed bands and the property visible.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Area condition | 22 | 6″ (-1) | 24″ (+0) | — | 0 | — | 5+ |
| Displacement area | 23 | 6″ (-1) | 24″ (+0) | 3 | 0 | 1 | 6+ |
| Direct penetration | 24 | 6″ (-1) | 24″ (+0) | 6 | -2 | 2 | 6+ |
| Sensory area | 25 | 6″ (+0) | 24″ (+0) | — | 0 | — | 5+ |
| Panic area | 26 | 6″ (-1) | 24″ (+0) | — | 0 | — | 6+ |
| Obscuring area | 27 | 6″ (-1) | 24″ (+0) | — | 0 | — | 4+ |
| Reflex reduction | 28 | 6″ (+0) | 24″ (+0) | 2 | -1 | 1 | 4+ |

**Source p. 58**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Area condition | 22 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |
| Displacement area | 23 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) | 3 |
| Direct penetration | 24 | ∅ | · |
| Sensory area | 25 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve sensory disruption](01-battle.md#m.flash_effect) | 5 |
| Panic area | 26 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |
| Obscuring area | 27 | [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud) | · |
| Reflex reduction | 28 | [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury) · [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_mixed_supply_bands"></a>

#### Three profiles for spread or displacement

`m.profile_catalogue_mixed_supply_bands` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Spread | 29 | 4″ (+2) | 8″ (+0) | 2 | 0 | 1 | 4+ |
| Displacement | 30 | 8″ (+1) | 16″ (+0) | 4 | 0 | 2 | 4+ |
| Penetrating displacement | 31 | 8″ (+1) | 16″ (+0) | 4 | -2 | 2 | 5+ |

**Source p. 58**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Spread | 29 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) |
| Displacement | 30 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Restore supply without testing](01-battle.md#m.automatic_reload) |
| Penetrating displacement | 31 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_strength_scaled_direct_injury"></a>

#### Direct-injury profile with strength-scaled range bands

`m.profile_catalogue_strength_scaled_direct_injury` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Exceptions and limits**

- Multiply the user’s strength by two for the short range and four for the long range. No fixed strength or damage rating is printed for the attack.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 32 | 2 × strength (+0) | 4 × strength (-1) | — | -1 | — | 5+ |

**Source p. 58**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 32 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_unstable_control_burst"></a>

#### Repeating profile with the unstable-control property

`m.profile_catalogue_unstable_control_burst` · Source p. 58

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Qualified ruling · exceptions and limits**

- The property label in this row abbreviates the established repeat-hit property to one word with a value of one. Its link to the one-die repeat-hit procedure is an interpretation.

**Source p. 58**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 33 | 12″ (+1) | 24″ (+0) | 4 | -1 | 2 | 6+ |

**Source p. 58**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 33 | [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_unstable_control_template"></a>

#### Tapered-area profile with two condition effects

`m.profile_catalogue_unstable_control_template` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | — (+0) | template (+0) | 4 | -1 | 2 | 5+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 1 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Place a tapered effect](01-battle.md#m.area_taper_place)

<a id="m.profile_catalogue_companion_circle"></a>

#### Companion’s circular-area profile without a supply target

`m.profile_catalogue_companion_circle` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 2 | 6″ (+1) | 12″ (+0) | 3 | -1 | 1 | — |

**Source p. 59**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 2 | [Declare a circular effect](01-battle.md#m.area_circle_declare) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare)

<a id="m.profile_catalogue_long_combined_components"></a>

#### Three primary and five secondary combined-item profiles

`m.profile_catalogue_long_combined_components` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Qualified ruling · exceptions and limits**

- The second primary row misspells the repeat-hit property; the one-die repeat-hit link is an interpretation.
- The secondary displacement-area row prints a special supply value and the single-use property. It omits the independent-supply property listed on the other components; there is no numerical supply target for this row.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Primary repeating | 3 | 8″ (+1) | 24″ (+0) | 3 | 0 | 1 | 4+ |
| Primary high damage | 4 | 12″ (+1) | 24″ (+0) | 4 | -1 | 2 | 6+ |
| Primary plentiful | 5 | 18″ (+1) | 24″ (+0) | 3 | 0 | 1 | 2+ |
| Secondary template | 6 | — (+0) | template (+0) | 4 | -1 | 1 | 5+ |
| Secondary displacement area | 7 | 6″ (-1) | 24″ (+0) | 3 | 0 | 1 | special |
| Secondary short-band removal | 8 | 6″ (+1) | 12″ (+0) | 8 | -4 | 3 | 4+ |
| Secondary direct injury | 9 | 9″ (+1) | 18″ (+0) | — | -1 | — | 6+ |
| Secondary repeating | 10 | 12″ (+2) | 24″ (+0) | 5 | -1 | 2 | 5+ |

**Source p. 59**

| Mode | Source row | Properties and rulings | Variable-hit dice | Diameter (inches) |
| --- | --- | --- | --- | --- |
| Primary repeating | 3 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 | · |
| Primary high damage | 4 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 1 | · |
| Primary plentiful | 5 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Restore supply without testing](01-battle.md#m.automatic_reload) | · | · |
| Secondary template | 6 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Place a tapered effect](01-battle.md#m.area_taper_place), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | · | · |
| Secondary displacement area | 7 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | · | 3 |
| Secondary short-band removal | 8 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | · | · |
| Secondary direct injury | 9 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) | · | · |
| Secondary repeating | 10 | [Track two independent supplies](01-battle.md#m.profile_independent_supply), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Track two independent supplies](01-battle.md#m.profile_independent_supply) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_reflex_reduction_circle"></a>

#### Circular profile with reflex reduction and forced suppression

`m.profile_catalogue_reflex_reduction_circle` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 11 | 9″ (+1) | 18″ (+0) | 3 | -1 | 1 | 4+ |

**Source p. 59**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 11 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression)

<a id="m.profile_catalogue_strength_four_template"></a>

#### Strength-four tapered-area profile

`m.profile_catalogue_strength_four_template` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 12 | — (+0) | template (+0) | 4 | -1 | 1 | 5+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 12 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Place a tapered effect](01-battle.md#m.area_taper_place)

<a id="m.profile_catalogue_companion_direct_template"></a>

#### Companion’s tapered direct-injury profile

`m.profile_catalogue_companion_direct_template` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 13 | — (+0) | template (+0) | — | 0 | — | — |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 13 | [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Place a tapered effect](01-battle.md#m.area_taper_place)

<a id="m.profile_catalogue_slow_area_special_strength"></a>

#### Circular profile with a recipient strength check

`m.profile_catalogue_slow_area_special_strength` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Exceptions and limits**

- The strength asterisk points to the area property’s recipient strength check instead of an ordinary wound roll. It is not a numeric attack strength.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 14 | 9″ (+1) | 18″ (+0) | special | -1 | 2 | 5+ |

**Source p. 59**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 14 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction), [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area)

<a id="m.profile_catalogue_nine_projected_areas"></a>

#### Nine projected-area and direct-hit options

`m.profile_catalogue_nine_projected_areas` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Vegetation | 15 | 6″ (-1) | 24″ (+0) | — | 0 | — | 4+ |
| Illumination | 16 | 6″ (-1) | 24″ (+0) | — | 0 | — | 4+ |
| Displacement area | 17 | 6″ (-1) | 24″ (+0) | 3 | 0 | 1 | 6+ |
| Direct penetration | 18 | 6″ (-1) | 24″ (+0) | 6 | -2 | 2 | 6+ |
| Area condition | 19 | 6″ (-1) | 24″ (+0) | — | 0 | — | 5+ |
| Sensory area | 20 | 6″ (+0) | 24″ (+0) | — | 0 | — | 5+ |
| Overheating area | 21 | 6″ (-1) | 24″ (+0) | 5 | -1 | 2 | 6+ |
| Panic area | 22 | 6″ (-1) | 24″ (+0) | — | 0 | — | 6+ |
| Obscuring area | 23 | 6″ (-1) | 24″ (+0) | — | 0 | — | 4+ |

**Source p. 59**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Vegetation | 15 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) | 3 |
| Illumination | 16 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Place and expire an illumination area](06-encounters.md#m.dark_light_area) | 3 |
| Displacement area | 17 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) | 3 |
| Direct penetration | 18 | ∅ | · |
| Area condition | 19 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |
| Sensory area | 20 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve sensory disruption](01-battle.md#m.flash_effect) | 5 |
| Overheating area | 21 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | 3 |
| Panic area | 22 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |
| Obscuring area | 23 | [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury) · [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud)

<a id="m.profile_catalogue_repeating_high_output"></a>

#### Repeating and high-output profiles

`m.profile_catalogue_repeating_high_output` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repeating | 24 | 9″ (+0) | 18″ (+0) | 6 | -1 | 2 | 5+ |
| High output | 25 | 12″ (+1) | 24″ (+0) | 8 | -2 | 3 | 5+ |

**Source p. 59**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Repeating | 24 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |
| High output | 25 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_line_injury_upgrade"></a>

#### Line-continuation profile with injury upgrading

`m.profile_catalogue_line_injury_upgrade` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 26 | 6″ (+0) | 18″ (+0) | 3 | -3 | 1 | 3+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 26 | [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_long_replenished_accuracy"></a>

#### Long-band accuracy profile with two supply options

`m.profile_catalogue_long_replenished_accuracy` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 27 | 18″ (+0) | 36″ (+1) | 4 | 0 | 1 | 2+ |
| Penetration | 28 | 18″ (+0) | 36″ (+1) | 4 | -2 | 1 | 3+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 27 | [Restore supply without testing](01-battle.md#m.automatic_reload) |
| Penetration | 28 | [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_long_displacement_accuracy"></a>

#### Long-band displacement profile with three supply options

`m.profile_catalogue_long_displacement_accuracy` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 29 | 24″ (+0) | 48″ (+1) | 4 | -1 | 1 | 4+ |
| Electrical | 30 | 24″ (+0) | 48″ (+1) | 4 | -1 | 1 | 4+ |
| Instability | 31 | 24″ (+0) | 48″ (+1) | 4 | -1 | 1 | 4+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 29 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) |
| Electrical | 30 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) |
| Instability | 31 | [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_three_damage_short_removal"></a>

#### Three-damage profile with short-band casualty conversion

`m.profile_catalogue_three_damage_short_removal` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 32 | 6″ (+1) | 12″ (+0) | 8 | -4 | 3 | 4+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 32 | [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_alternate_reach_removal"></a>

#### Ranged and extended-contact casualty-conversion profiles

`m.profile_catalogue_alternate_reach_removal` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Exceptions and limits**

- The contact option uses engagement as its short range and 3 inches for its long range. Its unmodified strength is the printed fixed rating of 3, and its supply cell is blank of a numerical target. Both modes have the short-band version of casualty conversion.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ranged | 33 | 6″ (+0) | 12″ (-1) | 6 | -1 | 3 | 6+ |
| Contact | 34 | engagement (+1) | 3″ (+0) | 3 | 0 | 3 | — |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Ranged | 33 | [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) |
| Contact | 34 | [Select contact attacks](01-battle.md#m.contact_select), [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_long_direct_injury"></a>

#### Long-band silent direct-injury profile

`m.profile_catalogue_long_direct_injury` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 35 | 24″ (+0) | 48″ (+1) | — | -2 | — | 6+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 35 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_nine_inch_direct_injury"></a>

#### Nine-inch short-band direct-injury or delivery profile

`m.profile_catalogue_nine_inch_direct_injury` · Source p. 59

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the selected mode’s range, hit modifiers, ratings, supply and linked properties. An unlisted rating supplies no numerical value. Resolve any linked special procedure that replaces an ordinary check.

**Source p. 59**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Direct injury | 36 | 9″ (+2) | 18″ (+0) | — | -2 | — | 6+ |
| Delivery | 37 | 9″ (+2) | 18″ (+0) | — | 0 | — | 6+ |

**Source p. 59**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Direct injury | 36 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |
| Delivery | 37 | [Apply a carried consumable effect on a qualifying hit](01-battle.md#m.property_deliver_consumable), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Apply a carried consumable effect on a qualifying hit](01-battle.md#m.property_deliver_consumable) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_disruptive_templates"></a>

#### Tapered profiles with panic and readiness effects

`m.profile_catalogue_disruptive_templates` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Qualified ruling · exceptions and limits**

- Both modes print one further property with no matching definition under its printed name. A similarly named defined property reduces reflex on a hit, but the list does not confirm this equivalence. The full mode also lists two properties that replace the normal wound check without stating which replacement takes priority.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Short effect | 1 | — (+0) | template (+0) | — | 0 | — | 4+ |
| Full effect | 2 | — (+0) | template (+0) | — | 0 | — | 6+ |

**Source p. 60**

| Mode | Source row | Properties and rulings | Unresolved properties |
| --- | --- | --- | --- |
| Short effect | 1 | [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury), [Resolve sensory disruption](01-battle.md#m.flash_effect), [Place a tapered effect](01-battle.md#m.area_taper_place) | 1 |
| Full effect | 2 | [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury), [Resolve sensory disruption](01-battle.md#m.flash_effect), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Place a tapered effect](01-battle.md#m.area_taper_place) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face)

<a id="m.profile_catalogue_quiet_resistance_template"></a>

#### Quiet tapered profile with a resistance check

`m.profile_catalogue_quiet_resistance_template` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 3 | — (+0) | template (+0) | — | 0 | — | 5+ |

**Source p. 60**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 3 | [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_repeat_or_surge"></a>

#### Mid-range profile with repeating and higher-strength modes

`m.profile_catalogue_repeat_or_surge` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repeating | 4 | 12″ (+2) | 24″ (+0) | 5 | -1 | 2 | 5+ |
| Higher strength | 5 | 12″ (+1) | 24″ (+0) | 7 | -2 | 3 | 5+ |

**Source p. 60**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Repeating | 4 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 1 |
| Higher strength | 5 | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_minor_injury_template"></a>

#### Tapered profile with the extra minor-injury property

`m.profile_catalogue_minor_injury_template` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 6 | — (+0) | template (+0) | 2 | -2 | 1 | 4+ |

**Source p. 60**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 6 | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Place a tapered effect](01-battle.md#m.area_taper_place)

<a id="m.profile_catalogue_distant_displacement"></a>

#### Long-band accuracy profile with displacement and extra damage

`m.profile_catalogue_distant_displacement` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 7 | 24″ (+0) | 48″ (+1) | 4 | -1 | 1 | 4+ |

**Source p. 60**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 7 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_compact_double_burst"></a>

#### Two-die repeating mid-range profile

`m.profile_catalogue_compact_double_burst` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 8 | 12″ (+1) | 24″ (+0) | 4 | -1 | 2 | 6+ |

**Source p. 60**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 8 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 2 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_quiet_binding_template"></a>

#### Quiet tapered binding profile

`m.profile_catalogue_quiet_binding_template` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 9 | — (+0) | template (+0) | 5 | 0 | — | 5+ |

**Source p. 60**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 9 | [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Place a tapered effect](01-battle.md#m.area_taper_place), [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

<a id="m.profile_catalogue_short_multi_hit"></a>

#### Three-die short-range profile with variable wound count

`m.profile_catalogue_short_multi_hit` · Source p. 60

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 60**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 10 | 3″ (+2) | 6″ (+0) | 2 | -1 | 1 | 3+ |

**Source p. 60**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 10 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_long_repeat_variants"></a>

#### Long repeating profile with an unstable alternate mode

`m.profile_catalogue_long_repeat_variants` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | 20″ (+0) | 40″ (-1) | 4 | -1 | 1 | 4+ |
| Unstable | 2 | 20″ (+0) | 40″ (-2) | 4 | -2 | 2 | 5+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 1 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |
| Unstable | 2 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_displacing_repeater"></a>

#### Long repeating profile with strength seven and displacement

`m.profile_catalogue_displacing_repeater` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 3 | 24″ (+0) | 48″ (+0) | 7 | -2 | 2 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 3 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_short_line_penetration"></a>

#### Short-range high-penetration profile with hit continuation

`m.profile_catalogue_short_line_penetration` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 4 | 3″ (+2) | 9″ (+0) | 7 | -4 | 2 | 6+ |

**Source p. 61**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 4 | [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_extended_strength_area"></a>

#### Extended circular-area profile using the target’s strength

`m.profile_catalogue_extended_strength_area` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Exceptions and limits**

- The special strength cell invokes the target-strength area property instead of giving an attack strength rating. Its linked entry records the source limitation in interpreting the strength test.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 5 | 20″ (-1) | 80″ (+1) | special | -1 | 2 | 5+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 5 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction), [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 5 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_pull_through_target"></a>

#### Pulling profile with hit continuation

`m.profile_catalogue_pull_through_target` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 6 | 6″ (+2) | 18″ (+0) | 5 | -3 | 1 | 5+ |

**Source p. 61**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 6 | [Pull a surviving recipient after resolving an attack](01-battle.md#m.property_pull_after_hit), [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Pull a surviving recipient after resolving an attack](01-battle.md#m.property_pull_after_hit) · [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_repeat_coating"></a>

#### Two-die repeating profile with a coating option

`m.profile_catalogue_repeat_coating` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 7 | 18″ (+1) | 36″ (+0) | 5 | -2 | 2 | 6+ |
| Coating | 8 | 18″ (+0) | 36″ (+0) | 5 | -2 | 2 | 6+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 7 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |
| Coating | 8 | [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition)

<a id="m.profile_catalogue_suppress_and_displace"></a>

#### Suppression and displacement profile with reflex reduction

`m.profile_catalogue_suppress_and_displace` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 9 | 15″ (+1) | 30″ (+0) | 4 | -1 | 1 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 9 | [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression)

<a id="m.profile_catalogue_double_band_area_choice"></a>

#### Thirty-inch profile with area and penetrating alternatives

`m.profile_catalogue_double_band_area_choice` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Area | 10 | 15″ (+0) | 30″ (-1) | 4 | 0 | 1 | 4+ |
| Penetrating | 11 | 15″ (+0) | 30″ (-1) | 6 | -2 | 2 | 6+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Area | 10 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 5 |
| Penetrating | 11 | [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_strong_burning_template"></a>

#### Cumbersome tapered burning profile

`m.profile_catalogue_strong_burning_template` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 12 | — (+0) | template (+0) | 5 | -2 | 1 | 5+ |

**Source p. 61**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 12 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Place a tapered effect](01-battle.md#m.area_taper_place), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_long_repeater_options"></a>

#### Long repeating profile and five special supply options

`m.profile_catalogue_long_repeater_options` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 13 | 20″ (+0) | 40″ (-1) | 4 | -1 | 1 | 4+ |
| Illumination | 14 | 20″ (+0) | 40″ (-1) | 4 | -1 | 1 | 4+ |
| Vegetation | 15 | 20″ (+0) | 40″ (-1) | 4 | -1 | 1 | 4+ |
| Additional injury | 16 | 20″ (+0) | 40″ (-1) | 4 | -1 | 1 | 4+ |
| Electrical | 17 | 20″ (+0) | 40″ (+0) | 4 | -1 | 1 | 4+ |
| Instability | 18 | 20″ (+0) | 40″ (+0) | 4 | -1 | 1 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 13 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |
| Illumination | 14 | [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |
| Vegetation | 15 | [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |
| Additional injury | 16 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |
| Electrical | 17 | [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |
| Instability | 18 | [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Bypass a directional shield and weaken field protection](01-battle.md#m.profile_shield_disruption) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_short_critical_modes"></a>

#### Short-range extra-damage profile with repeating and burning modes

`m.profile_catalogue_short_critical_modes` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repeating | 19 | 3″ (+2) | 9″ (+0) | 4 | -1 | 2 | 3+ |
| Burning | 20 | 3″ (+2) | 9″ (+0) | 6 | -2 | 2 | 3+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Repeating | 19 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) | 1 |
| Burning | 20 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply)

<a id="m.profile_catalogue_maximum_strength_displacement"></a>

#### Strength-ten profile with displacement

`m.profile_catalogue_maximum_strength_displacement` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 21 | 24″ (+0) | 48″ (+1) | 10 | -3 | 3 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 21 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_penetrating_long_rating"></a>

#### Strength-nine high-penetration profile

`m.profile_catalogue_penetrating_long_rating` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 22 | 18″ (+0) | 24″ (-1) | 9 | -3 | 3 | 3+ |

**Source p. 61**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 22 | [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_long_area_choice"></a>

#### Long-range profile with area and penetrating alternatives

`m.profile_catalogue_long_area_choice` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Area | 23 | 24″ (+1) | 48″ (+0) | 4 | -1 | 1 | 6+ |
| Penetrating | 24 | 24″ (+1) | 48″ (+0) | 6 | -2 | 3 | 6+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Area | 23 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 5 |
| Penetrating | 24 | [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | · |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_delayed_reflex_area"></a>

#### Delayed circular profile with reflex reduction

`m.profile_catalogue_delayed_reflex_area` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 25 | 20″ (-1) | 60″ (+0) | 6 | -2 | 1 | 5+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 25 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Place and resolve an out-of-sight delayed circular attack](01-battle.md#m.property_delayed_area), [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Place and resolve an out-of-sight delayed circular attack](01-battle.md#m.property_delayed_area) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_near_removal_area"></a>

#### Circular-area profile with a close-range removal effect

`m.profile_catalogue_near_removal_area` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 26 | 12″ (+1) | 24″ (+0) | 8 | -4 | 3 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 26 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_repeat_or_area_surge"></a>

#### Long repeating profile with an unstable circular alternative

`m.profile_catalogue_repeat_or_area_surge` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Repeating | 27 | 18″ (+1) | 36″ (+0) | 6 | -1 | 2 | 5+ |
| Unstable area | 28 | 18″ (+1) | 36″ (+0) | 8 | -2 | 3 | 5+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice | Diameter (inches) |
| --- | --- | --- | --- | --- |
| Repeating | 27 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 1 | · |
| Unstable area | 28 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | · | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_minor_injury_circle"></a>

#### Five-inch circular profile with an extra minor-injury effect

`m.profile_catalogue_minor_injury_circle` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 29 | 16″ (+0) | 32″ (-1) | 2 | -2 | 1 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Standard | 29 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 5 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_repeating_suppression_modes"></a>

#### Displacing suppression profile with two repeating modes

`m.profile_catalogue_repeating_suppression_modes` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Single repeating die | 30 | 12″ (+0) | 24″ (-1) | 6 | -1 | 2 | 5+ |
| Two repeating dice | 31 | 12″ (-1) | 24″ (+0) | 3 | 0 | 1 | 5+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Single repeating die | 30 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 1 |
| Two repeating dice | 31 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 2 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_contact_auxiliary_area"></a>

#### Extended-contact profile with two auxiliary area options

`m.profile_catalogue_contact_auxiliary_area` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Contact | 32 | engagement (+0) | 2″ (+0) | Bearer +2 | -1 | 2 | — |
| Auxiliary condition area | 33 | 6″ (-1) | 24″ (+0) | — | 0 | — | 5+ |
| Auxiliary displacement area | 34 | 6″ (-1) | 24″ (+0) | 3 | 0 | 1 | 6+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Contact | 32 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) | · |
| Auxiliary condition area | 33 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) | 3 |
| Auxiliary displacement area | 34 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock)

<a id="m.profile_catalogue_platform_replenished_repeat"></a>

#### Platform profile with three repeating dice and replenished supply

`m.profile_catalogue_platform_replenished_repeat` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option. The table identifies the equipment platform for this entry in the source locator.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 35 | 15″ (+1) | 30″ (+0) | 4 | 0 | 1 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 35 | [Restore supply without testing](01-battle.md#m.automatic_reload), [Determine variable hit count](01-battle.md#m.shot_variable_hits) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Determine variable hit count](01-battle.md#m.shot_variable_hits)

<a id="m.profile_catalogue_platform_double_damage_repeat"></a>

#### Platform profile with three repeating dice and two damage

`m.profile_catalogue_platform_double_damage_repeat` · Source p. 61

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option. The table identifies the equipment platform for this entry in the source locator.

**Choice** — Use the mode corresponding to the equipped option.

**Result** — Apply this mode’s range bands, hit modifiers, strength, penetration, damage, ammunition target and properties.

**Source p. 61**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 36 | 20″ (+0) | 40″ (-1) | 4 | -1 | 2 | 4+ |

**Source p. 61**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 36 | [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="topic-62"></a>

## Accessory eligibility and effects

Check that the accessory fits the item and can coexist with its other fittings. Apply its benefit only to attacks or checks covered by its description.

### Specification

<a id="m.attachment_exclusion"></a>

#### Check accessory exclusivity

`m.attachment_exclusion` · Source p. 62

**When** — When fitting an accessory to an item  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The host belongs to a permitted category or matches a specific eligibility listing.

**Result** — Reject a second accessory from the mutually exclusive marked group on the same item. Retain the association between the selected accessory and its host.

**Exceptions and limits**

- The compilation separately labels additional eligibility guidance for individual profiles and sidearm subclasses as a community interpretation.

**Compilation interpretation** — The compilation excludes the thrown-blade item and any profile for which an attachment has no benefit or has a negative effect. With multiple profiles, at least one must qualify and ineligible profiles ignore the attachment. Classify a combined ranged item as standard/specialist and a pole-mounted item as contact/standard for this test. Sidearms must qualify under both sidearm and their second class. The six designated standard sidearms are the ordinary and reclaimed repeating models, the high-damage model, the replenishing model, its short repeating variant, and the basic stub model. Other sidearms use the specialist class.

**Related rules** — [Accessory host](appendix-a-glossary.md#r.accessory_host) · [Item classification](appendix-a-glossary.md#r.item_classification)

<a id="m.attachment_quiet"></a>

#### Fit an accessory that adds the silent attack property

`m.attachment_quiet` · Source p. 62

**When** — When fitting the accessory.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The host is a sidearm or standard ranged item.

**Result** — Add the silent property to the host. With this item, firing skips the sentry alarm roll and leaves a hidden user concealed under the darkness rules.

**Related rules** — [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) · [Check accessory exclusivity](01-battle.md#m.attachment_exclusion) · [Check for alarm after a ranged attack](06-encounters.md#m.alarm_noise) · [Expose the acting unit](06-encounters.md#m.dark_reveal)

<a id="m.attachment_pack"></a>

#### Exchange replenishment for higher fixed ratings

`m.attachment_pack` · Source p. 62

**When** — When fitting the replacement supply.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Only the standard readily replenished rifle and its ordinary sidearm version can use the upgrade. The carbine, short repeating carbine and suppression variants are excluded.

**Result** — Set strength to 4, penetration to −1 and the supply check target to 4+. Remove the reliable replenishment property.

**Related rules** — [Check accessory exclusivity](01-battle.md#m.attachment_exclusion) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply)

<a id="m.attachment_cover_optic"></a>

#### Apply an obscuration optic

`m.attachment_cover_optic` · Source pp. 62, 88, 328

**When** — When using a compatible fitted item  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Host is a sidearm, standard, specialist or heavy item. A variable-hit profile or a circular area item cannot take this optic.

**Result** — Ignore the partial-cover hit penalty. Replace the full-cover penalty with −1. The equipped item can also attack through screening smoke.

**Exceptions and limits**

- Apply the low-light targeting limit of 12 inches when darkness is active.

**Compilation interpretation** — The cover adjustment from the fitted optic cannot be combined with the cover adjustment from the corresponding accuracy skill.

**Related rules** — [Accessory host](appendix-a-glossary.md#r.accessory_host) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Check low-light target eligibility](06-encounters.md#m.dark_range)

<a id="m.attachment_short_bonus"></a>

#### Improve short-band accuracy

`m.attachment_short_bonus` · Source p. 62

**When** — When selecting the short band of a fitted item  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The selected attachment fits a sidearm, standard item or specialist item.

**Result** — Add 1 to the short-band profile adjustment, including an adjustment of zero or a negative value.

**Related rules** — [Accessory host](appendix-a-glossary.md#r.accessory_host) · [Determine range band](01-battle.md#m.shot_range) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

<a id="m.attachment_aim_bonus"></a>

#### Increase the preparation bonus

`m.attachment_aim_bonus` · Source p. 62

**When** — When a prepared shot uses the fitted item  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Host is a standard, specialist or heavy item.

**Result** — Use a hit bonus of 2 in place of the ordinary preparation bonus of 1.

**Related rules** — [Accessory host](appendix-a-glossary.md#r.accessory_host) · [Prepare an aimed shot](01-battle.md#m.shot_aim)

<a id="m.attachment_cost_reduction"></a>

#### Reduce a heavy item’s action cost

`m.attachment_cost_reduction` · Source pp. 62, 89

**When** — When firing the equipped heavy item  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The item has the two-slot firing restriction and the compatible support attachment.

**Result** — Treat firing as a one-slot, once-per-activation action.

**Related rules** — [Accessory host](appendix-a-glossary.md#r.accessory_host) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare)

<a id="m.attachment_range_substitute"></a>

#### Substitute a range adjustment

`m.attachment_range_substitute` · Source p. 62

**When** — When a prepared shot uses the fitted item  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Host is a sidearm, standard item or specialist item.

**Result** — Use the short-band accuracy modifier even for a target in the long band. The profile’s outer range limit stays in force.

**Related rules** — [Accessory host](appendix-a-glossary.md#r.accessory_host) · [Determine range band](01-battle.md#m.shot_range) · [Prepare an aimed shot](01-battle.md#m.shot_aim)

<a id="m.attachment_attachment_market"></a>

#### Use the market listing to identify three mutually exclusive attachments

`m.attachment_attachment_market` · Source pp. 62, 226

**When** — On purchase and installation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — An attachment is being considered for a compatible host.

**Result** — The obscuration optic, improved aim optic and long-band substitution optic share the exclusivity mark. Only one of these can be attached to a given item. Check each host restriction separately.

| Entry | Credits | Rarity | Availability |
| --- | --- | --- | --- |
| silent attachment | 20 | 8 | · |
| replacement supply | 20 | · | common |
| obscuration optic | 40 | 8 | · |
| short-band improvement | 35 | 9 | · |
| aim optic | 35 | 9 | · |
| heavy support | 60 | 10 | · |
| range substitution | 25 | · | common |


**Related rules** — [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Increase the preparation bonus](01-battle.md#m.attachment_aim_bonus) · [Substitute a range adjustment](01-battle.md#m.attachment_range_substitute) · [Check accessory exclusivity](01-battle.md#m.attachment_exclusion)

<a id="topic-63"></a>

## Consumables, traps and contact profiles

These profiles cover items that are thrown, placed, consumed or used in contact. Establish how the item reaches its target before using the profile to settle its effect.

### Specification

<a id="m.profile_catalogue_throw_vegetation"></a>

#### Thrown area profile for vegetation

`m.profile_catalogue_throw_vegetation` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | — (+0) | 3 × strength (+0) | — | 0 | — | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 1 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 3 | thrown items | 1 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve the anti-vegetation profile against two special target types](01-battle.md#m.property_special_target_damage) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_large_displacement"></a>

#### Thrown five-inch displacement profile

`m.profile_catalogue_throw_large_displacement` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 2 | — (+0) | 2 × strength (+0) | 5 | -1 | 2 | 5+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 2 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 5 | thrown items | 2 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_gas"></a>

#### Thrown three-inch direct-injury profile

`m.profile_catalogue_throw_gas` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 3 | — (+0) | 3 × strength (+0) | — | 0 | — | 5+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 3 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 3 | thrown items | 3 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_one_use_large_area"></a>

#### Single-use thrown profile with a five-inch area

`m.profile_catalogue_throw_one_use_large_area` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 4 | — (+0) | 2 × strength (+0) | 6 | -3 | 3 | special |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 4 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | 5 | thrown items | 4 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_throw_illumination"></a>

#### Thrown five-inch illumination profile

`m.profile_catalogue_throw_illumination` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 5 | — (+0) | 3 × strength (+0) | — | 0 | — | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 5 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Place and expire an illumination area](06-encounters.md#m.dark_light_area), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 5 | thrown items | 5 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_small_displacement"></a>

#### Thrown three-inch displacement profile

`m.profile_catalogue_throw_small_displacement` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 6 | — (+0) | 3 × strength (+0) | 3 | 0 | 1 | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 6 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) | 3 | thrown items | 6 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait)

<a id="m.profile_catalogue_throw_coating"></a>

#### Thrown three-inch coating profile

`m.profile_catalogue_throw_coating` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 7 | — (+0) | 2 × strength (+0) | 2 | 0 | — | 5+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 7 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition) | 3 | thrown items | 7 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Apply a temporary movement and ignition penalty](01-battle.md#m.profile_coating_condition)

<a id="m.profile_catalogue_throw_large_burning"></a>

#### Thrown five-inch burning profile

`m.profile_catalogue_throw_large_burning` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 8 | — (+0) | 3 × strength (+0) | 3 | 0 | 1 | 5+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 8 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 5 | thrown items | 8 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_contact_scenery"></a>

#### Thrown or scenery-contact profile with two damage

`m.profile_catalogue_throw_contact_scenery` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 9 | — (+0) | 3 × strength (-1) | 6 | -2 | 2 | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Source table | Table row |
| --- | --- | --- | --- | --- |
| Standard | 9 | [Use a thrown item for one contact attack against a scenery target](01-battle.md#m.property_contact_scenery_throw), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | thrown items | 9 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Use a thrown item for one contact attack against a scenery target](01-battle.md#m.property_contact_scenery_throw) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_contact_short_property"></a>

#### High-strength thrown profile with a short-band property

`m.profile_catalogue_throw_contact_short_property` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Qualified ruling · exceptions and limits**

- This profile carries a short-band property, but thrown attacks have no short band. The scenery-contact option specifies an automatic hit without assigning a range band.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 10 | — (+0) | 3 × strength (-1) | 8 | -4 | 3 | 6+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Source table | Table row |
| --- | --- | --- | --- | --- |
| Standard | 10 | [Use a thrown item for one contact attack against a scenery target](01-battle.md#m.property_contact_scenery_throw), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | thrown items | 10 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Use a thrown item for one contact attack against a scenery target](01-battle.md#m.property_contact_scenery_throw) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_throw_instability"></a>

#### Thrown five-inch instability profile

`m.profile_catalogue_throw_instability` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 11 | — (+0) | 3 × strength (+0) | 3 | -1 | 1 | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 11 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 5 | thrown items | 11 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_small_burning"></a>

#### Thrown three-inch burning profile

`m.profile_catalogue_throw_small_burning` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 12 | — (+0) | 3 × strength (-1) | 4 | -3 | 2 | 5+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 12 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) | 3 | thrown items | 12 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_throw_flash"></a>

#### Thrown five-inch sensory-disruption profile

`m.profile_catalogue_throw_flash` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 13 | — (+0) | 3 × strength (+0) | — | 0 | — | 5+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 13 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve sensory disruption](01-battle.md#m.flash_effect), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 5 | thrown items | 13 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_overheat"></a>

#### Thrown three-inch profile with a supply-alert check

`m.profile_catalogue_throw_overheat` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Qualified ruling · exceptions and limits**

- The overheat property needs a supply-alert face on the firepower die. The thrown-item procedure omits that die and requires a separate supply check after resolution. Neither entry supplies a substitute trigger.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 14 | — (+0) | 3 × strength (+0) | 5 | -1 | 2 | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 14 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) | 3 | thrown items | 14 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert)

<a id="m.profile_catalogue_throw_additional_injury"></a>

#### Thrown area profile with a post-hit injury check

`m.profile_catalogue_throw_additional_injury` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 15 | — (+0) | 3 × strength (+0) | 2 | -2 | 1 | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 15 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) | 3 | thrown items | 15 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury)

<a id="m.profile_catalogue_throw_gas_panic"></a>

#### Thrown area profile combining direct injury and panic

`m.profile_catalogue_throw_gas_panic` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 16 | — (+0) | 3 × strength (+0) | — | 0 | — | 6+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 16 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | 3 | thrown items | 16 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_instability_damage"></a>

#### Thrown instability profile with conditional extra damage

`m.profile_catalogue_throw_instability_damage` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 17 | — (+0) | 3 × strength (+0) | 2 | -2 | 1 | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 17 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) | 5 | thrown items | 17 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_throw_cloud"></a>

#### Thrown profile that creates a sight-blocking cloud

`m.profile_catalogue_throw_cloud` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 18 | — (+0) | 3 × strength (+0) | — | 0 | — | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Source table | Table row |
| --- | --- | --- | --- | --- |
| Standard | 18 | [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | thrown items | 18 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_throw_reflex"></a>

#### Thrown profile that worsens reflex

`m.profile_catalogue_throw_reflex` · Source p. 63

**When** — When resolving the selected tabletop attack profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit or its equipment has access to the listed profile and any selected option.

**Choice** — Use the table entry for the equipped option.

**Result** — Use the listed long band as a multiple of the user’s strength. Apply the printed accuracy, ratings, supply entry and linked properties of this tabletop item.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 19 | — (+0) | 3 × strength (+0) | 2 | -1 | 1 | 4+ |

**Source p. 63**

| Mode | Source row | Properties and rulings | Source table | Table row |
| --- | --- | --- | --- | --- |
| Standard | 19 | [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction), [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) | thrown items | 19 |


**Related rules** — [Determine range band](01-battle.md#m.shot_range) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.profile_catalogue_marker_displacement"></a>

#### Five-inch displacement marker profile

`m.profile_catalogue_marker_displacement` · Source p. 63

**When** — When the placed equipment marker triggers.  
**Actor** — [Board](appendix-a-glossary.md#t.board)

**Applies when** — The matching equipment marker is in play.

**Result** — Resolve the one-use circular effect at the token using its printed ratings and properties. The marker has no range or supply threshold.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 20 | — (+0) | — (+0) | 3 | 0 | 1 | — |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 20 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | 5 | board hazard markers | 1 |


**Related rules** — [Select the one-use area profile of an equipment hazard](01-battle.md#m.equipment_hazard_area_profiles) · [Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity) · [Resolve a ranged hit against an equipment hazard](01-battle.md#m.equipment_shoot_hazard_marker) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_marker_gas"></a>

#### Five-inch direct-injury marker profile

`m.profile_catalogue_marker_gas` · Source p. 63

**When** — When the placed equipment marker triggers.  
**Actor** — [Board](appendix-a-glossary.md#t.board)

**Applies when** — The matching equipment marker is in play.

**Result** — Resolve the one-use circular effect at the token using its printed ratings and properties. The marker has no range or supply threshold.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 21 | — (+0) | — (+0) | — | 0 | — | — |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 21 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | 5 | board hazard markers | 2 |


**Related rules** — [Select the one-use area profile of an equipment hazard](01-battle.md#m.equipment_hazard_area_profiles) · [Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity) · [Resolve a ranged hit against an equipment hazard](01-battle.md#m.equipment_shoot_hazard_marker) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_marker_short_property"></a>

#### Five-inch high-penetration marker profile

`m.profile_catalogue_marker_short_property` · Source p. 63

**When** — When the placed equipment marker triggers.  
**Actor** — [Board](appendix-a-glossary.md#t.board)

**Applies when** — The matching equipment marker is in play.

**Result** — Resolve the one-use circular effect at the token using its printed ratings and properties. The marker has no range or supply threshold.

**Qualified ruling · exceptions and limits**

- The printed property normally requires a short-band attack. The marker has no range entries; its triggering procedure supplies no equivalent band.

**Source p. 63**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 22 | — (+0) | — (+0) | 8 | -4 | 3 | — |

**Source p. 63**

| Mode | Source row | Properties and rulings | Diameter (inches) | Source table | Table row |
| --- | --- | --- | --- | --- | --- |
| Standard | 22 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) | 5 | board hazard markers | 3 |


**Related rules** — [Select the one-use area profile of an equipment hazard](01-battle.md#m.equipment_hazard_area_profiles) · [Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity) · [Resolve a ranged hit against an equipment hazard](01-battle.md#m.equipment_shoot_hazard_marker) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.profile_catalogue_companion_burning_contact"></a>

#### Companion’s three-damage burning contact profile

`m.profile_catalogue_companion_burning_contact` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | — (+0) | engagement (+0) | Bearer +2 | -3 | 3 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 1 | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_companion_strength_displacement"></a>

#### Companion’s strength-enhanced displacement profile

`m.profile_catalogue_companion_strength_displacement` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 2 | — (+0) | engagement (+0) | Bearer +1 | -1 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 2 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_strength_suppress_reaction"></a>

#### Contact profile with increased strength and restricted reactions

`m.profile_catalogue_strength_suppress_reaction` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 3 | — (+0) | engagement (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 3 | [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_companion_two_damage_rending"></a>

#### Companion’s two-damage contact profile with a wound bonus

`m.profile_catalogue_companion_two_damage_rending` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 4 | — (+0) | engagement (+0) | Bearer | -1 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 4 | [Select contact attacks](01-battle.md#m.contact_select), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_unique_two_inch_reach"></a>

#### Unique two-inch reach profile with a short-band accuracy penalty

`m.profile_catalogue_unique_two_inch_reach` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 5 | engagement (-1) | 2″ (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 5 | [Select contact attacks](01-battle.md#m.contact_select), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_two_damage_contact_deflect"></a>

#### Two-damage contact profile with deflection and a wound bonus

`m.profile_catalogue_two_damage_contact_deflect` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 6 | — (+0) | engagement (+0) | Bearer | -2 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 6 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_contact_penetration_disarm"></a>

#### Penetrating contact profile that restricts reactions

`m.profile_catalogue_contact_penetration_disarm` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 7 | — (+0) | engagement (+0) | Bearer | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 7 | [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_strength_wound_penetration"></a>

#### Two-damage profile with enhanced penetration on a wound result

`m.profile_catalogue_strength_wound_penetration` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 8 | — (+0) | engagement (+0) | Bearer +1 | -2 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 8 | [Select contact attacks](01-battle.md#m.contact_select), [Double penetration on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_penetration) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Double penetration on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_penetration)

<a id="m.profile_catalogue_contact_strength_penetration_disarm"></a>

#### Strength-enhanced penetrating profile that restricts reactions

`m.profile_catalogue_contact_strength_penetration_disarm` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 9 | — (+0) | engagement (+0) | Bearer +1 | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 9 | [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_companion_twohand_reach"></a>

#### Companion’s two-handed reach profile

`m.profile_catalogue_companion_twohand_reach` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 10 | engagement (-1) | 2″ (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 10 | [Select contact attacks](01-battle.md#m.contact_select), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_twohand_penetrating_reach"></a>

#### Two-handed penetrating reach profile

`m.profile_catalogue_twohand_penetrating_reach` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 11 | engagement (-1) | 2″ (+0) | Bearer +2 | -2 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 11 | [Select contact attacks](01-battle.md#m.contact_select), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_boosted_contact_deflect_disarm"></a>

#### Contact accuracy, deflection and reaction restriction

`m.profile_catalogue_boosted_contact_deflect_disarm` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 12 | — (+0) | engagement (+1) | Bearer +1 | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 12 | [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_boosted_contact_deflect_damage"></a>

#### Contact accuracy and deflection with a wound bonus

`m.profile_catalogue_boosted_contact_deflect_damage` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 13 | — (+0) | engagement (+1) | Bearer | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 13 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_powered_contact_delivery"></a>

#### Powered contact profile with delivery and direct injury

`m.profile_catalogue_powered_contact_delivery` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Qualified ruling · exceptions and limits**

- The short hit column shows +1 but there is no short range printed, and the long hit column shows no modifier. Retain the short-column value without moving the bonus to engagement; the table does not explain a use for it.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 14 | — (+1) | engagement (+0) | Bearer +2 | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 14 | [Apply a carried consumable effect on a qualifying hit](01-battle.md#m.property_deliver_consumable), [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Apply a carried consumable effect on a qualifying hit](01-battle.md#m.property_deliver_consumable) · [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury)

<a id="m.profile_catalogue_auxiliary_three_inch_reach"></a>

#### Auxiliary strength-one profile with three-inch reach

`m.profile_catalogue_auxiliary_three_inch_reach` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Exceptions and limits**

- The auxiliary option has fixed strength 1, extended reach of 3 inches and a listed supply target of 6+.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 15 | engagement (+0) | 3″ (+0) | 1 | 0 | 1 | 6+ |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 15 | [Use an auxiliary attack item and track its separate carrying limit](01-battle.md#m.property_auxiliary_item), [Select contact attacks](01-battle.md#m.contact_select), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Use an auxiliary attack item and track its separate carrying limit](01-battle.md#m.property_auxiliary_item) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_companion_wound_damage"></a>

#### Companion’s one-damage profile with a wound bonus

`m.profile_catalogue_companion_wound_damage` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 16 | — (+0) | engagement (+0) | Bearer | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 16 | [Select contact attacks](01-battle.md#m.contact_select), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_rear_contact_penetration"></a>

#### Penetrating contact profile with a rear-arc strength bonus

`m.profile_catalogue_rear_contact_penetration` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 17 | — (+0) | engagement (+0) | Bearer | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 17 | [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_boosted_reaction_penalty"></a>

#### Strength-enhanced profile that restricts deflection and reactions

`m.profile_catalogue_boosted_reaction_penalty` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 18 | — (+0) | engagement (+1) | Bearer +1 | 0 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 18 | [Prevent deflection and penalize a restrained reaction](01-battle.md#m.property_entangle_response), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Prevent deflection and penalize a restrained reaction](01-battle.md#m.property_entangle_response) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_single_contact_wound_bonus"></a>

#### One-damage penetrating contact profile with a wound bonus

`m.profile_catalogue_single_contact_wound_bonus` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 19 | — (+0) | engagement (+0) | Bearer | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 19 | [Select contact attacks](01-battle.md#m.contact_select), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_random_contact_high_strength"></a>

#### High-strength contact profile with random recipients

`m.profile_catalogue_random_contact_high_strength` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 20 | — (+0) | engagement (+0) | Bearer +3 | -1 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 20 | [Select contact attacks](01-battle.md#m.contact_select), [Randomize the attack recipient](01-battle.md#m.random_visible_recipient), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Randomize the attack recipient](01-battle.md#m.random_visible_recipient) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_reach_reaction_restriction"></a>

#### Two-inch reach profile that restricts reactions

`m.profile_catalogue_reach_reaction_restriction` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 21 | engagement (+0) | 2″ (+0) | Bearer | 0 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 21 | [Select contact attacks](01-battle.md#m.contact_select), [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_companion_contact_slow_area"></a>

#### Companion’s injury-upgrading contact and movement-restricting area profiles

`m.profile_catalogue_companion_contact_slow_area` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Exceptions and limits**

- Only the second mode uses a circular marker. Its strength asterisk refers to the recipient strength check instead of an ordinary wound roll.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Contact | 22 | — (+0) | engagement (+0) | Bearer | -1 | 2 | — |
| Ranged | 23 | 6″ (+1) | 12″ (+0) | special | -1 | 2 | 5+ |

**Source p. 64**

| Mode | Source row | Properties and rulings | Diameter (inches) |
| --- | --- | --- | --- |
| Contact | 22 | [Select contact attacks](01-battle.md#m.contact_select), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) | · |
| Ranged | 23 | [Declare a circular effect](01-battle.md#m.area_circle_declare), [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area), [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) | 3 |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Determine range band](01-battle.md#m.shot_range)

<a id="m.profile_catalogue_boosted_contact_zero_reserve"></a>

#### Two-damage contact profile with casualty conversion

`m.profile_catalogue_boosted_contact_zero_reserve` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Exceptions and limits**

- Use the unrestricted casualty-conversion variant when the hit reduces the recipient to zero reserve.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 24 | — (+0) | engagement (+1) | Bearer +2 | -2 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 24 | [Select contact attacks](01-battle.md#m.contact_select), [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty)

<a id="m.profile_catalogue_companion_flat_two_damage"></a>

#### Companion’s unmodified-strength two-damage profile

`m.profile_catalogue_companion_flat_two_damage` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 25 | — (+0) | engagement (+0) | Bearer | 0 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 25 | [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_twohand_high_penetration"></a>

#### Two-handed strength-plus-four contact profile

`m.profile_catalogue_twohand_high_penetration` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 26 | — (+0) | engagement (+0) | Bearer +4 | -4 | 3 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 26 | [Select contact attacks](01-battle.md#m.contact_select), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_twohand_contact_injury_upgrade"></a>

#### Two-handed contact profile with an injury upgrade

`m.profile_catalogue_twohand_contact_injury_upgrade` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 27 | — (+0) | engagement (+0) | Bearer +2 | -3 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 27 | [Select contact attacks](01-battle.md#m.contact_select), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_twohand_boosted_wound_damage"></a>

#### Two-handed contact profile with an accuracy and wound bonus

`m.profile_catalogue_twohand_boosted_wound_damage` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 28 | — (+0) | engagement (+1) | Bearer +3 | -3 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 28 | [Select contact attacks](01-battle.md#m.contact_select), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_contact_unstable_deflection"></a>

#### Deflecting contact profile that can cause unstable control

`m.profile_catalogue_contact_unstable_deflection` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 29 | — (+0) | engagement (+0) | Bearer +1 | -3 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 29 | [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait)

<a id="m.profile_catalogue_frontal_displacement_contact"></a>

#### Frontal protection and contact displacement profile

`m.profile_catalogue_frontal_displacement_contact` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Exceptions and limits**

- The frontal protection property applies its directional armour modifier in addition to this contact profile.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 30 | — (+0) | engagement (+0) | Bearer | 0 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 30 | [Modify armour protection against an attack from the front](01-battle.md#m.property_frontal_protection), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Modify armour protection against an attack from the front](01-battle.md#m.property_frontal_protection) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_fixed_strength_nine_reach"></a>

#### Fixed strength-nine contact profile with two-inch reach

`m.profile_catalogue_fixed_strength_nine_reach` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Exceptions and limits**

- The strength of 9 is fixed, reach is 2 inches, and the printed supply target is 6+.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 31 | engagement (+1) | 2″ (+0) | 9 | -3 | 2 | 6+ |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 31 | [Select contact attacks](01-battle.md#m.contact_select), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_user_strength_two_inch_reach"></a>

#### Unmodified user-strength profile with two-inch reach

`m.profile_catalogue_user_strength_two_inch_reach` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 32 | engagement (+0) | 2″ (+0) | Bearer | 0 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 32 | [Select contact attacks](01-battle.md#m.contact_select), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_powered_boosted_contact_deflection"></a>

#### Powered contact profile with deflection and a wound bonus

`m.profile_catalogue_powered_boosted_contact_deflection` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 33 | — (+0) | engagement (+1) | Bearer +1 | -2 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 33 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_positive_armour_contact"></a>

#### Two-damage contact profile with a positive armour modifier

`m.profile_catalogue_positive_armour_contact` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Exceptions and limits**

- The positive armour modifier improves the recipient’s ordinary protection roll by 1.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 34 | — (+0) | engagement (+0) | Bearer | +1 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 34 | [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_companion_reach_injury_upgrade"></a>

#### Companion’s displacement and injury-upgrading reach profile

`m.profile_catalogue_companion_reach_injury_upgrade` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 35 | engagement (+0) | 2″ (+0) | Bearer +1 | -2 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 35 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_companion_contact_displacement"></a>

#### Companion’s unmodified-strength contact displacement profile

`m.profile_catalogue_companion_contact_displacement` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 36 | — (+0) | engagement (+0) | Bearer | -1 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 36 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_paired_contact_wound_penetration"></a>

#### Paired contact profile with enhanced penetration on a wound result

`m.profile_catalogue_paired_contact_wound_penetration` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 37 | — (+0) | engagement (+0) | Bearer +1 | -2 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 37 | [Select contact attacks](01-battle.md#m.contact_select), [Apply paired contact equipment to attack count](01-battle.md#m.profile_paired_contact_rating), [Double penetration on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_penetration) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply paired contact equipment to attack count](01-battle.md#m.profile_paired_contact_rating) · [Double penetration on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_penetration)

<a id="m.profile_catalogue_paired_contact_zero_reserve"></a>

#### Paired contact profile with casualty conversion

`m.profile_catalogue_paired_contact_zero_reserve` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Exceptions and limits**

- Use the unrestricted casualty-conversion variant when the hit reduces the recipient to zero reserve.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 38 | — (+0) | engagement (+1) | Bearer +2 | -2 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 38 | [Select contact attacks](01-battle.md#m.contact_select), [Apply paired contact equipment to attack count](01-battle.md#m.profile_paired_contact_rating), [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply paired contact equipment to attack count](01-battle.md#m.profile_paired_contact_rating) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty)

<a id="m.profile_catalogue_powered_strength_disarm"></a>

#### Strength-enhanced powered profile that restricts reactions

`m.profile_catalogue_powered_strength_disarm` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 39 | — (+0) | engagement (+0) | Bearer +2 | -2 | 1 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 39 | [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit)

<a id="m.profile_catalogue_powered_twohand_injury_upgrade"></a>

#### Two-handed powered profile with an injury upgrade

`m.profile_catalogue_powered_twohand_injury_upgrade` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 40 | — (+0) | engagement (+0) | Bearer +3 | -3 | 3 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 40 | [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_powered_two_damage_contact"></a>

#### Strength-enhanced powered profile with two damage

`m.profile_catalogue_powered_two_damage_contact` · Source p. 64

**When** — When resolving an attack using the selected tabletop profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker has access to the listed equipment or unit profile.

**Choice** — Use the listed profile for the selected option.

**Result** — Use the listed bands, accuracy, strength, armour modifier, damage and supply with the associated properties. A strength modifier applies to the user’s rating; a fixed number is used directly.

**Source p. 64**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 41 | — (+0) | engagement (+0) | Bearer +1 | -1 | 2 | — |

**Source p. 64**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 41 | [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) |


**Related rules** — [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Resolve the strength entry of an attack profile](01-battle.md#m.profile_attack_strength) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit)

<a id="m.profile_catalogue_rear_power"></a>

#### Powered rear-attack item

`m.profile_catalogue_rear_power` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 1 | — (+0) | engagement (+0) | Bearer +1 | -2 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 1 | [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength), [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) |


**Related rules** — [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength) · [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit)

<a id="m.profile_catalogue_impact_power"></a>

#### Strength-enhanced powered item

`m.profile_catalogue_impact_power` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 2 | — (+0) | engagement (+0) | Bearer +2 | -1 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 2 | [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit)

<a id="m.profile_catalogue_injury_power"></a>

#### Powered injury-upgrade item

`m.profile_catalogue_injury_power` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 3 | — (+0) | engagement (+0) | Bearer +1 | -3 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 3 | [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face)

<a id="m.profile_catalogue_deflect_power"></a>

#### Powered defensive item

`m.profile_catalogue_deflect_power` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 4 | — (+0) | engagement (+0) | Bearer +1 | -2 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 4 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit)

<a id="m.profile_catalogue_innate_damage"></a>

#### Three-damage innate contact profile

`m.profile_catalogue_innate_damage` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 5 | — (+0) | engagement (+0) | Bearer +1 | -2 | 3 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 5 | [Select contact attacks](01-battle.md#m.contact_select), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage)

<a id="m.profile_catalogue_long_shred"></a>

#### Four-inch contact profile with variable penetration

`m.profile_catalogue_long_shred` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 6 | engagement (+0) | 4″ (-1) | Bearer +1 | -2 | 2 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 6 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select), [Double penetration on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_penetration), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select) · [Double penetration on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_penetration) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_large_upgrade"></a>

#### Cumbersome two-damage injury-upgrade item

`m.profile_catalogue_large_upgrade` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 7 | — (+0) | engagement (+0) | Bearer +2 | -1 | 2 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 7 | [Select contact attacks](01-battle.md#m.contact_select), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_innate_disarm"></a>

#### Innate reaction-disabling profile

`m.profile_catalogue_innate_disarm` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 8 | — (+0) | engagement (+0) | Bearer | -2 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 8 | [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_carried_push"></a>

#### Support unit displacement profile

`m.profile_catalogue_carried_push` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 9 | — (+0) | engagement (+0) | Bearer | -1 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 9 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_extended_arm"></a>

#### Extended contact profile with long-band accuracy

`m.profile_catalogue_extended_arm` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 10 | engagement (+0) | 3″ (+1) | Bearer | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 10 | [Select contact attacks](01-battle.md#m.contact_select), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_double_damage"></a>

#### Strength-enhanced two-damage contact item

`m.profile_catalogue_double_damage` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 11 | — (+0) | engagement (+0) | Bearer +2 | 0 | 2 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 11 | [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_deflect_auto"></a>

#### Defensive automatic-wound profile

`m.profile_catalogue_deflect_auto` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 12 | — (+0) | engagement (+0) | Bearer | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 12 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit)

<a id="m.profile_catalogue_extended_auto"></a>

#### Extended automatic-wound profile

`m.profile_catalogue_extended_auto` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 13 | engagement (+0) | 2″ (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 13 | [Select contact attacks](01-battle.md#m.contact_select), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_attached_auto"></a>

#### Companion’s extended automatic-wound profile

`m.profile_catalogue_attached_auto` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 14 | engagement (+0) | 2″ (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 14 | [Select contact attacks](01-battle.md#m.contact_select), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_long_auto"></a>

#### Three-inch automatic-wound profile

`m.profile_catalogue_long_auto` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 15 | engagement (-1) | 3″ (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 15 | [Select contact attacks](01-battle.md#m.contact_select), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_small_push"></a>

#### Strength-enhanced displacement item

`m.profile_catalogue_small_push` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 16 | — (+0) | engagement (+0) | Bearer +1 | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 16 | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_ordinary_staff"></a>

#### Command equipment with defensive contact profile

`m.profile_catalogue_ordinary_staff` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 17 | — (+0) | engagement (+0) | Bearer | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 17 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait)

<a id="m.profile_catalogue_direct_injury"></a>

#### Direct-injury contact item

`m.profile_catalogue_direct_injury` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 18 | — (+0) | engagement (+0) | — | 0 | — | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 18 | [Select contact attacks](01-battle.md#m.contact_select), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury)

<a id="m.profile_catalogue_defensive_injury"></a>

#### Defensive direct-injury contact item

`m.profile_catalogue_defensive_injury` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 19 | — (+0) | engagement (+0) | — | -1 | — | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 19 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury)

<a id="m.profile_catalogue_defensive_basic"></a>

#### Ordinary defensive contact item

`m.profile_catalogue_defensive_basic` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 20 | — (+0) | engagement (+1) | Bearer | -1 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 20 | [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait)

<a id="m.profile_catalogue_innate_upgrade"></a>

#### Innate injury-upgrade profile

`m.profile_catalogue_innate_upgrade` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 21 | — (+0) | engagement (+0) | Bearer | -1 | 2 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 21 | [Select contact attacks](01-battle.md#m.contact_select), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face)

<a id="m.profile_catalogue_extended_entangle"></a>

#### Extended powered restraint item

`m.profile_catalogue_extended_entangle` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 22 | engagement (+0) | 3″ (+0) | Bearer +3 | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 22 | [Prevent deflection and penalize a restrained reaction](01-battle.md#m.property_entangle_response), [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |


**Related rules** — [Prevent deflection and penalize a restrained reaction](01-battle.md#m.property_entangle_response) · [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.profile_catalogue_heavy_auto"></a>

#### Powered three-damage automatic-wound item

`m.profile_catalogue_heavy_auto` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 23 | — (+0) | engagement (+0) | Bearer +1 | -1 | 3 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 23 | [Select contact attacks](01-battle.md#m.contact_select), [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit)

<a id="m.profile_catalogue_twin_purpose"></a>

#### Automated unit’s contact and ranged modes

`m.profile_catalogue_twin_purpose` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Choice** — Use the profile for the chosen attack mode.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Contact | 24 | — (+0) | engagement (+0) | Bearer | -1 | 2 | — |
| Ranged | 25 | 4″ (+0) | 8″ (+0) | 6 | -2 | 2 | 5+ |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Contact | 24 | [Select contact attacks](01-battle.md#m.contact_select) |
| Ranged | 25 | [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty), [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

<a id="m.profile_catalogue_twohand_strong"></a>

#### Cumbersome strength-enhanced contact item

`m.profile_catalogue_twohand_strong` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 26 | — (+0) | engagement (-1) | Bearer +2 | 0 | 2 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 26 | [Select contact attacks](01-battle.md#m.contact_select), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_twohand_push"></a>

#### Cumbersome three-damage displacement item

`m.profile_catalogue_twohand_push` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 27 | — (+0) | engagement (-1) | Bearer +1 | 0 | 3 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 27 | [Select contact attacks](01-battle.md#m.contact_select), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.profile_catalogue_innate_direct"></a>

#### Companion’s direct-injury contact profile

`m.profile_catalogue_innate_direct` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 28 | — (+0) | engagement (+0) | — | 0 | — | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 28 | [Select contact attacks](01-battle.md#m.contact_select), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury)

<a id="m.profile_catalogue_shield_push"></a>

#### Frontal protection and displacement item

`m.profile_catalogue_shield_push` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 29 | — (+0) | engagement (+0) | Bearer | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 29 | [Modify armour protection against an attack from the front](01-battle.md#m.property_frontal_protection), [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select) |


**Related rules** — [Modify armour protection against an attack from the front](01-battle.md#m.property_frontal_protection) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.profile_catalogue_bind_rear"></a>

#### Rear-attack binding profile

`m.profile_catalogue_bind_rear` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 30 | — (+0) | engagement (+1) | 3 | 0 | — | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 30 | [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength), [Select contact attacks](01-battle.md#m.contact_select), [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) |


**Related rules** — [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength) · [Select contact attacks](01-battle.md#m.contact_select) · [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit)

<a id="m.profile_catalogue_multi_wound"></a>

#### Rear-attack profile with variable wound checks

`m.profile_catalogue_multi_wound` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result · qualified ruling** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 31 | — (+2) | engagement (+0) | Bearer | 0 | 1 | — |

**Source p. 65**

| Mode | Source row | Properties and rulings |
| --- | --- | --- |
| Standard | 31 | [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength), [Select contact attacks](01-battle.md#m.contact_select), [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count) |


**Related rules** — [Adjust attack strength from outside a target’s forward arc](01-battle.md#m.property_rear_strength) · [Select contact attacks](01-battle.md#m.contact_select) · [Generate a random number of wound checks from a hit](01-battle.md#m.profile_random_wound_count)

<a id="m.profile_catalogue_rapid_reach"></a>

#### Five-inch repeating contact profile

`m.profile_catalogue_rapid_reach` · Source p. 65

**When** — When resolving an attack using the selected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has access to this profile.

**Result** — Apply the printed band modifiers, ratings and linked properties for the selected mode. A relative strength entry uses the acting unit’s strength.

**Source p. 65**

| Mode | Source row | Short (hit) | Long (hit) | Strength | Save modifier | Damage | Supply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard | 32 | engagement (+1) | 5″ (+0) | 3 | 0 | 1 | 2+ |

**Source p. 65**

| Mode | Source row | Properties and rulings | Variable-hit dice |
| --- | --- | --- | --- |
| Standard | 32 | [Select contact attacks](01-battle.md#m.contact_select), [Restore supply without testing](01-battle.md#m.automatic_reload), [Determine variable hit count](01-battle.md#m.shot_variable_hits), [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) | 2 |


**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

**Procedures specified elsewhere**

[Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity)

<a id="topic-66"></a>

## Protection and field effects

Find the protection available against this particular hit. Direction, penetration and the kind of defence can change the result. Keep a field’s special response distinct from an ordinary armour roll.

### Specification

<a id="m.protection_equip"></a>

#### Select primary protection

`m.protection_equip` · Source pp. 47, 66, 68

**When** — When equipping a unit  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Equip at most one ordinary armour type.

**Result** — A permitted overlay can accompany primary protection or be used alone. A protection field may be worn with ordinary armour and has separate resolution.

**Exceptions and limits**

- Check explicit equipment-layer exceptions when assigning items. For a field and ordinary armour choose one defence. The general procedure counts saves per hit while the field introduction uses the attack as the unit; use the qualified field-selection procedure for multiple hits.

**Related rules** — [Protection choice](appendix-a-glossary.md#r.protection_choice) · [Choose alternate field protection](01-battle.md#m.field_select) · [Spend successive overlay bonuses](01-battle.md#m.protection_overlay)

<a id="m.protection_overlay"></a>

#### Spend successive overlay bonuses

`m.protection_overlay` · Source p. 66

**When** — On the first two occasions requiring a save during a battle  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Wearing a fresh overlay at the start of the battle.

**Result** — Improve the first ordinary save by 2 and the second by 1. A wearer with no other armour receives 5+ and then 6+. Thereafter the overlay gives no bonus during this battle. Keep it for subsequent battles.

**Qualified ruling · exceptions and limits**

- The text describes the triggers both as required saves and as hits. When these differ the source does not specify which wording takes precedence.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.protection_integrated_implant"></a>

#### Replace a lasting injury with an integrated implant

`m.protection_integrated_implant` · Source pp. 66, 82, 145

**When** — When resolving ordinary protection or a qualifying persistent injury.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the integrated protective frame.

**Result** — The frame supplies ordinary protection on 4+. For persistent-injury code 46 or 51–56, replace the injury effects with an implant appropriate to its location. Frame-granted implants give no characteristic increase and cannot be damaged or destroyed. Ignore an injury at an already replaced location.

**Exceptions and limits**

- Use the named location of the injury. The frame’s automatic replacement differs from elective purchase and ordinary repeat-injury checks for implants.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Compensating implant](appendix-a-glossary.md#t.repair_implant) · [Compensate for a persistent rating loss](01-battle.md#m.repair_implant_fit) · [Resolve a repeat injury at a replaced location](01-battle.md#m.repair_implant_repeat) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

<a id="m.protection_implant_count"></a>

#### Check instability and roster removal from integrated implants

`m.protection_implant_count` · Source p. 66

**When** — Check instability whenever the unit activates. Check permanent removal whenever its implant count reaches the limit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the integrated protective frame.

**Check** — Roll D6 on activation. A result strictly lower than the unit’s current number of implants causes the unstable condition.

**Result** — Immediately remove the unit from the roster if it ever has six or more implants.

**Exceptions and limits**

- Count all implants the unit currently has. The text does not limit the count to implants granted by this frame.

**Related rules** — [Compensating implant](appendix-a-glossary.md#t.repair_implant) · [Unstable control](appendix-a-glossary.md#t.unstable) · [Roster](appendix-a-glossary.md#t.roster) · [Resolve unstable control](01-battle.md#m.unstable_activation)

<a id="m.protection_armoured_underlayer"></a>

#### Combine a protective underlayer with eligible armour

`m.protection_armoured_underlayer` · Source pp. 66, 70, 88

**When** — At equipment assignment and when resolving protection.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has the fitted underlayer profile or the ordinary protective undersuit.

**Result** — Either layer improves the ordinary save roll by 1, providing 6+ alone. The fitted layer may accompany other armour but cannot be combined with the ordinary undersuit. The fitted-layer entry also exempts units of its named roster affiliation from the radiation property’s additional minor injury, unless another rule states otherwise.

**Exceptions and limits**

- Keep the affiliation-specific radiation rule distinct from the ordinary +1 granted to a wearer. It cancels that extra injury, not the originating hit.

**Related rules** — [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Protection item](appendix-a-glossary.md#t.protection_item) · [Select primary protection](01-battle.md#m.protection_equip) · [Resolve one protection check](01-battle.md#m.impact_save) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury)

<a id="m.protection_save_floor"></a>

#### Limit deterioration of an ordinary protection threshold

`m.protection_save_floor` · Source p. 66

**When** — When a permitted ordinary protection check is modified.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The bearer uses the woven profile with a minimum protection level.

**Result** — The ordinary threshold is 5+. Penetration or another adverse modifier cannot make the required face worse than 6+.

**Exceptions and limits**

- An attack that prohibits a save still bypasses this protection.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Penetration](appendix-a-glossary.md#t.penetration) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.protection_fixed_targets"></a>

#### Use the fixed protection threshold for a light rigid suit or mesh

`m.protection_fixed_targets` · Source pp. 66–67

**When** — When the wearer makes an ordinary save.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The wearer uses one of these fixed-threshold profiles.

**Result** — The light rigid suit grants 4+. The mesh suit grants 5+. Apply ordinary save modifiers where allowed.

**Exceptions and limits**

- The 4+ light rigid suit has no facing requirement.

**Related rules** — [Resolve one protection check](01-battle.md#m.impact_save) · [Select primary protection](01-battle.md#m.protection_equip) · [Protection item](appendix-a-glossary.md#t.protection_item)

<a id="m.protection_directional_plates"></a>

#### Select a directional plate threshold before suppression

`m.protection_directional_plates` · Source pp. 66–67

**When** — When determining the origin of an incoming attack, before the recipient can be made prone and suppressed by it.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recipient has one of the directional plate profiles.

**Check** — For a bearer with a facing, test the front 90-degree sector. If the origin is unclear, check the centre of the attacker’s base against that sector. For the heavy rigid and lighter directional profiles use the circular marker’s centre for a circular-area attack.

**Result** — Heavy rigid plates give 3+ from the front and 4+ otherwise. Lighter directional plates give 5+ from the front and 6+ otherwise. Use the ordinary threshold when these wearers lack a facing. The mail profile also gives 5+ from the front and 6+ otherwise, but always gives 5+ against a circular-area profile, irrespective of the bearing.

**Exceptions and limits**

- The mail profile uses the circular-area exception instead of locating the marker’s centre. A projected template is not included in that exception.

**Related rules** — [Resolve one protection check](01-battle.md#m.impact_save) · [Forward arc](appendix-a-glossary.md#t.facing_arc) · [Protection item](appendix-a-glossary.md#t.protection_item) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Suppress an upright free unit](01-battle.md#m.shot_pin)

<a id="m.protection_heavy_charge"></a>

#### Apply the heavy rigid suit’s mobility penalties

`m.protection_heavy_charge` · Source p. 66

**When** — When determining the heavy-suit wearer’s reflex and movement for a charge.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the heavy rigid subtype.

**Result** — The printed penalties worsen reflex by 1 and reduce movement by 1 inch for a charge.

**Qualified ruling · exceptions and limits**

- The sentence places the charge qualifier after both penalties. It does not separately state whether the reflex penalty also applies outside charges. No penalty to ordinary movement is stated.

**Related rules** — [Reflex](appendix-a-glossary.md#t.reflex) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Close into contact](01-battle.md#m.charge_in) · [Protection item](appendix-a-glossary.md#t.protection_item)

<a id="m.protection_sight_shield"></a>

#### Apply a shield according to attack origin and wearer posture

`m.protection_sight_shield` · Source pp. 66, 87

**When** — At action selection or when resolving an attack against the bearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit carries the heavy shield with a sight-based defence.

**Result** — The bearer’s ordinary move becomes a once-per-activation action. Add 2 to its ordinary save against an attack originating in its line of sight if the bearer is upright. When the origin is in the bearer’s line of sight, ignore the short-range property that converts injury dice to automatic removals.

**Exceptions and limits**

- The profile states the upright requirement for the +2 save. The separate property-immunity sentence conditions it on line of sight.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Move along a path](01-battle.md#m.ordinary_move) · [Determine visibility](01-battle.md#m.shot_sight) · [Resolve one protection check](01-battle.md#m.impact_save) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty)

<a id="m.protection_area_layers"></a>

#### Select base or area protection for reinforced light armour

`m.protection_area_layers` · Source pp. 66–67

**When** — When choosing a save target before modifiers.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The bearer uses a single-layer or layered area-resistant profile.

**Result** — Use the existing single-layer profile’s 6+ ordinary or 5+ area save. The layered subtype uses 5+ ordinary or 4+ against circular markers or projected flame templates. The hardened versions keep their respective subtype’s save thresholds.

**Exceptions and limits**

- The hardened subtypes add a separate ranged-penetration adjustment.

**Related rules** — [Apply the sample protective profile](01-battle.md#m.sample_defense) · [Resolve one protection check](01-battle.md#m.impact_save) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Protection item](appendix-a-glossary.md#t.protection_item)

<a id="m.sample_defense"></a>

#### Apply the sample protective profile

`m.sample_defense` · Source p. 66

**When** — When an equipped unit makes a save.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Use a 6+ save against ordinary hits. Against a circular or projected area marker use 5+ before further modifiers.

| Field | Value |
| --- | --- |
| ordinary target | 6 |
| area target | 5 |


**Related rules** — [Resolve one protection check](01-battle.md#m.impact_save) · [Profile](appendix-a-glossary.md#t.profile) · [Protection item](appendix-a-glossary.md#t.protection_item)

<a id="m.protection_environment_cloak"></a>

#### Improve an ordinary save against environmental damage

`m.protection_environment_cloak` · Source p. 67

**When** — When the wearer takes damage.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit uses the environment-resistant cloak.

**Result** — Use 6+ as the ordinary save target. Use 5+ against damage arising from a battlefield peril or environmental effect.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Battlefield event](appendix-a-glossary.md#t.environment_event) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.protection_ranged_penetration_limit"></a>

#### Apply the hardened armour modifier against an enemy ranged attack

`m.protection_ranged_penetration_limit` · Source p. 67

**When** — When an enemy makes a ranged attack against the wearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit uses either hardened area-resistant armour subtype.

**Result** — Reduce the strength of the incoming penetration modifier by one step, with the printed minimum of −1. The base save still comes from the worn subtype, including its area-attack adjustment.

**Qualified ruling · exceptions and limits**

- The two profiles use the same wording and provide no worked example for an already neutral penetration value. They grant no contact-attack adjustment.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Penetration](appendix-a-glossary.md#t.penetration) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply the sample protective profile](01-battle.md#m.sample_defense)

<a id="m.protection_hazard_suit"></a>

#### Apply hazard protection and a breathing equipment combination

`m.protection_hazard_suit` · Source pp. 67, 76

**When** — When the wearer would take an ordinary save or be affected by a listed profile property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the hazard-protection suit.

**Result** — The suit gives an ordinary 6+ save and immunity to the burning and post-hit radiation properties. Combined with the specified breathing apparatus it grants +3 resistance against gas-property attacks in place of the apparatus’s usual +2.

**Exceptions and limits**

- These are property immunities, so other effects of an attack are resolved normally. The gas resistance bonus requires the named equipment combination.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Resistance](appendix-a-glossary.md#t.resistance) · [Resolve one protection check](01-battle.md#m.impact_save) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition)

<a id="m.protection_ability_mantle"></a>

#### Protect one wearer from ability effects and test resolve at round end

`m.protection_ability_mantle` · Source p. 67

**When** — When the wearer takes an ordinary save, when an ability affects it, and in each round’s final phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the ability-resistant mantle.

**Check** — For an ability effect use an unmodifiable 4+ save. In each final phase test the wearer’s resolve.

**Result** — Ordinary protection is 5+. Success on the ability save makes this wearer immune to that ability’s effects; the ability itself still resolves. Failure on the final-phase resolve test gives the wearer the unstable condition.

**Related rules** — [Ability effect](appendix-a-glossary.md#t.ability_effect) · [Protection item](appendix-a-glossary.md#t.protection_item) · [Resolve](appendix-a-glossary.md#t.resolve) · [Unstable control](appendix-a-glossary.md#t.unstable) · [Resolve one protection check](01-battle.md#m.impact_save) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve unstable control](01-battle.md#m.unstable_activation)

<a id="m.protection_energy_shroud"></a>

#### Ignore penetration from three named energy-item families

`m.protection_energy_shroud` · Source p. 67

**When** — Before an ordinary protection check for the wearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the reflective shroud.

**Result** — Use a base protection target of 5+. Treat penetration as neutral against the listed light-beam, plasma-energy and fusion weapon families, whatever penetration their profiles show.

**Exceptions and limits**

- Use normal penetration for other weapon families.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Penetration](appendix-a-glossary.md#t.penetration) · [Resolve one protection check](01-battle.md#m.impact_save) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

<a id="m.protection_reaction_shield"></a>

#### Improve protection against reaction attacks while engaged

`m.protection_reaction_shield` · Source p. 67

**When** — During equipment assignment and when resolving a reaction attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has the supplementary shield.

**Result** — Allow the shield alongside a suit of armour. Add 1 to the bearer’s ordinary save against a reaction attack while the bearer is engaged.

**Exceptions and limits**

- The shield gives no protection against ranged attacks. The text grants no bonus against an ordinary initial contact attack.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Resolve one protection check](01-battle.md#m.impact_save) · [Select primary protection](01-battle.md#m.protection_equip)

<a id="m.field_flash"></a>

#### Resolve a field with a local reaction

`m.field_flash` · Source pp. 68, 86

**When** — When this field is selected at impact  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6. On 5+ ignore the incoming hit.

**Result** — On success, other units of either side within 3 inches count as hit by a sensory-disruption effect. The wearer is excluded.

**Related rules** — [Field device](appendix-a-glossary.md#t.field_device) · [Choose alternate field protection](01-battle.md#m.field_select) · [Resolve sensory disruption](01-battle.md#m.flash_effect)

<a id="m.field_displace"></a>

#### Resolve a displacement field

`m.field_displace` · Source p. 68

**When** — When the field is selected at impact  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack has a numerical strength.

**Check** — On D6 4+ ignore the hit. Roll the direction die and use the attack strength as displacement in inches.

**Result** — Move the wearer in that direction. If its base would overlap impassable terrain or another base, clear the overlap by the shortest available route.

**Exceptions and limits**

- The unit can finish within 1 inch of an enemy or become engaged. The hit stays ignored even if the new position is still beneath the original template.

**Related rules** — [Field device](appendix-a-glossary.md#t.field_device) · [Choose alternate field protection](01-battle.md#m.field_select) · [Test displacement hazards](01-battle.md#m.field_landing)

<a id="m.field_landing"></a>

#### Test displacement hazards

`m.field_landing` · Source pp. 7, 68

**When** — Immediately after a displacement field moves its wearer  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — If the base partly overhangs a hazard or platform edge, test reflexes on D6.

**Result** — A failed partial-overhang test causes a fall. A base fully over a hazard or unsupported space falls automatically. Displacement off the board removes the wearer from action.

**Related rules** — [Resolve a displacement field](01-battle.md#m.field_displace)

<a id="m.field_burnout"></a>

#### Resolve a field with a burnout risk

`m.field_burnout` · Source p. 68

**When** — When this field is selected at impact  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6. On 5+ ignore the hit and roll a further D6.

**Result** — A 1 on that second die destroys the field. Remove it from the unit record. Otherwise keep it for later hits.

**Related rules** — [Field device](appendix-a-glossary.md#t.field_device) · [Choose alternate field protection](01-battle.md#m.field_select)

<a id="m.variant_headgear_save"></a>

#### Apply a rank-specific save modifier or an alternative save

`m.variant_headgear_save` · Source pp. 47, 69

**When** — When resolving the equipped unit’s save.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears one of the four rank-specific headgear profiles.

**Choice** — For profile 4 choose the ordinary armour save or the independent save for this attack.

**Check** — Profiles 1–3 add one to the applicable save roll. Profile 4 supplies an independent 6+ save unaffected by penetration.

**Result** — Resolve the selected save. Profile 4 permits a single attempt per attack and cannot combine its save with armour.

**Exceptions and limits**

- For profiles 1–3, ordinary rules exclude positive modifiers from a field save. The armour and separate profile-4 save may not both be attempted for the same attack.

**Related rules** — [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.variant_headgear_recovery"></a>

#### Prevent a persistent attribute loss on two injury results

`m.variant_headgear_recovery` · Source p. 69

**When** — After rolling a persistent injury.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears any of the four rank-specific headgear profiles. The persistent injury code is 51 or 52.

**Check** — Roll one six-sided die.

**Result** — On 6, skip the attribute reduction but mark the unit absent for injury. On 1–5 resolve the original result.

**Related rules** — [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

<a id="m.variant_headgear_charge"></a>

#### Grant a pre-charge resolve check to equipment profile two

`m.variant_headgear_charge` · Source p. 69

**When** — Before an opponent moves for a charge.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The target wears headgear profile 2. The charge would produce a contact attack against the bearer.

**Check** — Test the charging unit’s resolve.

**Result** — On failure the charger stays in place and its activation ends. On success continue the charge.

**Related rules** — [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate)

<a id="m.variant_headgear_target"></a>

#### Check resolve before two basic attack actions

`m.variant_headgear_target` · Source p. 69

**When** — After naming the target of a basic contact or ranged attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The declared basic contact or shooting action targets an opposing wearer of headgear profile 3 or 4.

**Check** — Test the acting unit’s resolve.

**Result** — Failure spends and ends the declared action without resolving it. Success allows the action to proceed.

**Related rules** — [Resolve](appendix-a-glossary.md#t.resolve) · [Test a unit rating](01-battle.md#m.characteristic_check)

**Procedures specified elsewhere**

[Choose alternate field protection](01-battle.md#m.field_select)

<a id="topic-70"></a>

## Shared supply, protective underlayer and unidentified equipment

A shared supply or protection benefit may depend on who holds the item and who is nearby. If an item begins unidentified, establish when its identity becomes known and record the result.

### Specification

<a id="m.supply_cache_deploy"></a>

#### Deploy a purchased supply cache

`m.supply_cache_deploy` · Source p. 70

**When** — Immediately after the last unit in the crew is set up  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side holds one or more caches in reserve inventory.

**Choice** — Select caches to deploy.

**Check** — If this side is the defender in a scenario with attacker and defender, each cache is available only on D6 5–6.

**Result** — Place each deployed cache within 1 inch of a friendly unit and inside its deployment zone if defined. Delete each deployed cache from inventory.

**Related rules** — [Cache placement](appendix-a-glossary.md#r.cache_placement) · [Draw on a board cache](01-battle.md#m.supply_cache_use)

<a id="m.supply_cache_use"></a>

#### Draw on a board cache

`m.supply_cache_use` · Source pp. 70, 88, 328

**When** — Before a supply check  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is within 1 inch of the cache.

**Choice** — Declare use of the cache to add 2 to the supply check. A unit at the cache may also reload an item bearing the nonreloadable-supply property.

**Result** — Apply the benefit for this check. When using either benefit, an unmodified 6 exhausts the cache and removes it from the board.

**Related rules** — [Supply cache](appendix-a-glossary.md#t.supply_cache) · [Test item supply](01-battle.md#m.supply_check) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Supply use](appendix-a-glossary.md#r.supply_use) · [Determine the open container’s contents](06-encounters.md#m.container_open_result)

<a id="m.equipment_draw_identify"></a>

#### Identify an equipment profile after assigning its buyer’s unit

`m.equipment_draw_identify` · Source p. 70

**When** — On purchase and after any subsequent transfer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The team purchases an unidentified device from the ordinary trading venue.

**Choice** — Assign the item to one unit before rolling.

**Check** — Roll D6 to select the device’s profile. A later new operator tests reasoning on first attempted activation.

**Result** — On a successful transfer check that operator may use the device normally thereafter. Failure permits the next attempt in the next game. Use the rolled profile across transfers.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Mark an enemy with a viewing device](01-battle.md#m.equipment_scan_enemy) · [Apply an automatic hit to a nearby damageable feature](01-battle.md#m.equipment_terrain_cutter)

<a id="m.equipment_draw_failure"></a>

#### Apply an immediate loss on device profile 1

`m.equipment_draw_failure` · Source p. 70

**When** — When identifying equipment.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Identification die shows 1.

**Check** — Roll D6 for the number of hits.

**Result** — Apply that number of strength-2, damage-1 hits to the assigned unit and destroy the item.

**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Apply numeric damage](01-battle.md#m.impact_damage)

<a id="m.equipment_draw_action_profiles"></a>

#### Unlock the scan or terrain action from device profiles 2 and 3

`m.equipment_draw_action_profiles` · Source p. 70

**When** — When determining available actions for the assigned unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The device has been identified.

**Result** — On profile 2 grant the repeatable enemy scan action and the associated sentry alarm roll. On profile 3 grant the double action that automatically hits a nearby damageable terrain feature.

**Related rules** — [Mark an enemy with a viewing device](01-battle.md#m.equipment_scan_enemy) · [Apply an automatic hit to a nearby damageable feature](01-battle.md#m.equipment_terrain_cutter)

<a id="m.equipment_draw_free_elevation"></a>

#### Use free elevation changes on device profile 4

`m.equipment_draw_free_elevation` · Source p. 70

**When** — During a move or charge action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit has device profile 4.

**Result** — Ignore terrain and falling during the action and move freely between levels. Walls and impassable terrain still block movement. The final base position cannot overlap an obstacle or another unit’s base.

**Related rules** — [Assign an impassable terrain property](01-battle.md#m.designate_impassable)

<a id="m.equipment_draw_ranged_protection"></a>

#### Resolve temporary ranged protection from device profile 5

`m.equipment_draw_ranged_protection` · Source p. 70

**When** — When a qualifying shooting hit reaches the equipped unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The device has profile 5 and is functioning. The hit is from shooting and uses neither the template nor the circular-area trait.

**Check** — Save on D6 results 4–6 regardless of armour penetration.

**Result** — On the first failed save disable the item for the rest of this game. It offers no protection in contact attacks.

**Related rules** — [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.equipment_draw_secondary_attack"></a>

#### Assign a compact attack profile on device profile 6

`m.equipment_draw_secondary_attack` · Source p. 70

**When** — When identifying the second-stage profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The primary identification die shows 6.

**Check** — Roll another D6. Results 1–2 select the explosive-projectile rifle, 3 the flame template, 4 the thermal profile, 5 the plasma profile, and 6 the launcher with fragmentation ammunition.

**Result** — Use the ordinary equipment profile for the selected result with the additional sidearm property. All unit roles are eligible to use the item.

**Related rules** — [Trait](appendix-a-glossary.md#t.trait)

**Procedures specified elsewhere**

[Apply an automatic hit to a nearby damageable feature](01-battle.md#m.equipment_terrain_cutter) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) · [Improve existing protection or grant a basic save](01-battle.md#m.equipment_draw_armour_layer) · [Mark an enemy with a viewing device](01-battle.md#m.equipment_scan_enemy)

<a id="topic-71"></a>

## Personal and shared equipment

Record who carries or controls each item. Its rules determine whether it provides a continuing benefit, an action for its user or an effect available to nearby allies.

### Specification

<a id="m.injury_buffer"></a>

#### Reduce the first injury roll

`m.injury_buffer` · Source p. 71

**When** — On the first injury roll for the equipped unit in a battle  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — If the original pool has two or more dice, roll one fewer. For an original pool of one, roll two and let the unit’s controller discard one.

**Related rules** — [Injury die](appendix-a-glossary.md#t.injury_die) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.status_item_marker_sensor"></a>

#### Extend sentry detection and improve aim for the owner

`m.status_item_marker_sensor` · Source pp. 71, 84

**When** — When the owning unit acts as a sentry or aims.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit carries the detection scanner (Source p. 71), or owns the active tracking marker (Source p. 84). Either grants the sentry benefit. Only the tracking marker grants the aiming benefit.

**Check** — For sentry detection allow targets outside the forward arc and add 1 to the detection roll. A natural 1 still fails.

**Result · qualified ruling** — For the tracking marker’s owner, aiming grants +2 to later shooting hit rolls in this activation in place of the usual +1. Add bonuses from other equipment and skills as applicable. A unit carrying only the scanner uses the ordinary aim procedure.

**Related rules** — [Prepare an aimed shot](01-battle.md#m.shot_aim) · [Test detection after patrol movement](06-encounters.md#m.patrol_detect)

<a id="m.equipment_improve_avoidance"></a>

#### Grant an avoidance skill and adjust its threshold

`m.equipment_improve_avoidance` · Source p. 71

**When** — On equipping the item and when resolving the bearer’s avoidance check.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Use 6+ ordinarily, or 5+ if the bearer already has the skill independently. Against an attack generated by the interrupting-shot skill, use 4+ in either case.

**Result** — Grant the avoidance skill. Apply its ordinary result for the type of attack, including the alternate area-marker movement and coverage check.

**Related rules** — [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action)

<a id="m.equipment_deploy_mobile_token"></a>

#### Place a mobile profile token and resolve its first move

`m.equipment_deploy_mobile_token` · Source pp. 71, 86, 88, 313

**When** — During the equipped operator’s activation, at most once per turn.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The operator has the appropriate item and a carried thrown-item profile to assign.

**Choice** — Spend a once-per-activation action and select one carried thrown-item profile. Place the token in base contact with its operator.

**Check** — Make the ordinary supply check for the assigned profile. Test the operator’s reasoning to determine direction.

**Result** — On a pass the controller chooses direction; on failure use the scatter die. In either case move up to 6 inches, applying the token’s terrain and endpoint rules. The supply check can exhaust that kind of carried item independently of available tokens.

**Exceptions and limits**

- A failed ordinary check exhausts the assigned type for the battle. During the designated cache event it can instead be reloaded. A single-use type remains limited to one use. The token already placed still resolves normally.

**Related rules** — [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Test item supply](01-battle.md#m.supply_check) · [Resolve terrain and spacing for a mobile token](01-battle.md#m.equipment_mobile_token_route) · [Check a mobile token’s final position](01-battle.md#m.equipment_mobile_token_endpoint) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range) · [Search for containers and preserve ammunition](04-moderated-play.md#m.field_event_cache) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use)

<a id="m.equipment_mobile_token_route"></a>

#### Resolve terrain and spacing for a mobile token

`m.equipment_mobile_token_route` · Source p. 71

**When** — During each move of this type of board token.  
**Actor** — [Board](appendix-a-glossary.md#t.board)

**Result** — Ignore intervening terrain except impassable features. Cross gaps up to 2 inches; treat longer gaps as impassable. Climbing adds no penalty and the token cannot fall. It is a board token, so it can pass within 1 inch of units. Test its final position for proximity.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Position](appendix-a-glossary.md#t.position) · [Check a mobile token’s final position](01-battle.md#m.equipment_mobile_token_endpoint)

<a id="m.equipment_mobile_token_endpoint"></a>

#### Check a mobile token’s final position

`m.equipment_mobile_token_endpoint` · Source p. 71

**When** — After the first or any subsequent move.  
**Actor** — [Board](appendix-a-glossary.md#t.board)

**Applies when** — The token finishes within 1 inch of a unit of either side or of another token of this kind.

**Check** — Roll D6. On 2+ resolve the stored profile here. On 1 the profile has no effect.

**Result** — Remove the token in both cases. If it did not finish near a qualifying piece it stays in play.

**Related rules** — [Proximity hazard](appendix-a-glossary.md#t.proximity_marker) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Move a surviving token after priority](01-battle.md#m.equipment_mobile_token_autonomous_move)

<a id="m.equipment_mobile_token_autonomous_move"></a>

#### Move a surviving token after priority

`m.equipment_mobile_token_autonomous_move` · Source p. 71

**When** — Each round following deployment, after priority is set and before unit activations.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test the original operator’s reasoning only if the operator is at most 9 inches away and is upright unengaged or suppressed. Ignore secondary statuses for this eligibility.

**Result** — On a pass choose a direction and move up to 6 inches. If ineligible or unsuccessful, move exactly 6 inches in the scatter direction, subject to terrain. Apply the normal endpoint test.

**Related rules** — [Determine first side](01-battle.md#m.priority_duel) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve terrain and spacing for a mobile token](01-battle.md#m.equipment_mobile_token_route) · [Check a mobile token’s final position](01-battle.md#m.equipment_mobile_token_endpoint)

<a id="m.equipment_attack_mobile_token"></a>

#### Target a mobile token and retire it after a hit

`m.equipment_attack_mobile_token` · Source p. 71

**When** — When choosing a ranged or contact target.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A mobile profile token is in play.

**Choice** — Any unit may select this token as an opposing unit.

**Check** — Subtract 1 from each hit roll. After a hit roll D6; on 4+ apply the stored profile, and on 1–3 skip its effect.

**Result** — Remove a hit token regardless of the profile roll.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Place a mobile profile token and resolve its first move](01-battle.md#m.equipment_deploy_mobile_token)

<a id="m.equipment_deploy_hazard_marker"></a>

#### Place equipment hazard markers before crews

`m.equipment_deploy_hazard_marker` · Source p. 71

**When** — After preparing the board and before deploying any units.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Place the side’s purchased hazard markers.

**Check** — If both sides elect to deploy hazards, the defender places theirs first. When roles have no defender, use a roll-off and let its winner place first.

**Result** — The marker remains on the board subject to the ordinary approach and ranged-target procedures.

**Related rules** — [Container hazard](appendix-a-glossary.md#t.container_hazard) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity) · [Resolve a ranged hit against an equipment hazard](01-battle.md#m.equipment_shoot_hazard_marker)

<a id="m.equipment_hazard_area_profiles"></a>

#### Select the one-use area profile of an equipment hazard

`m.equipment_hazard_area_profiles` · Source pp. 63, 71

**When** — When an equipment hazard marker triggers.  
**Actor** — [Board](appendix-a-glossary.md#t.board)

**Result** — Place the 5-inch circular effect at the triggered token. Resolve the variant shown below once.

**Qualified ruling · exceptions and limits**

- The third profile supplies no short or long band to evaluate its short-band property; the marker rules give no substitute distance.

| Field | Value |
| --- | --- |
| fragment | Strength 3, damage 1, no penetration adjustment; apply the displacement property. |
| gas | Use the direct injury property for gas instead of a numeric strength or damage. |
| high penetration | Strength 8, penetration −4, damage 3; apply the short-band zero-reserve property when its condition can be established. |


**Related rules** — [Area marker](appendix-a-glossary.md#t.area_marker) · [Container hazard](appendix-a-glossary.md#t.container_hazard) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty)

<a id="m.equipment_shoot_hazard_marker"></a>

#### Resolve a ranged hit against an equipment hazard

`m.equipment_shoot_hazard_marker` · Source p. 71

**When** — When a unit selects an equipment hazard marker for a ranged attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Apply −1 to hit in the short band and −2 in the long band. After a hit roll D6.

**Result** — On 1–2 leave the token in its present state. On 3–4 resolve its effect immediately. On 5–6 discard the disarmed token.

**Related rules** — [Range band](appendix-a-glossary.md#t.range_band) · [Container hazard](appendix-a-glossary.md#t.container_hazard) · [Select the one-use area profile of an equipment hazard](01-battle.md#m.equipment_hazard_area_profiles)

<a id="m.equipment_stationary_concealment"></a>

#### Reduce ranged accuracy against a stationary wearer

`m.equipment_stationary_concealment` · Source p. 72

**When** — After an activation during which the wearer did not move.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Apply −2 to ranged hit rolls against the wearer until its next activation begins.

**Related rules** — [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Activation](appendix-a-glossary.md#t.activation)

<a id="m.equipment_enhance_direct_profile"></a>

#### Apply a temporary target-resistance modifier

`m.equipment_enhance_direct_profile` · Source p. 72

**When** — At the beginning of the bearer’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The bearer is upright, either unengaged or engaged.

**Choice** — The bearer may test reasoning.

**Result** — On success, treat a recipient’s resistance as 1 lower when resolving a gas or toxin attack made by this bearer for the rest of this activation.

**Related rules** — [Reasoning](appendix-a-glossary.md#t.reasoning) · [Resistance](appendix-a-glossary.md#t.resistance) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition)

<a id="m.equipment_participant_income"></a>

#### Award income for a participating equipment bearer

`m.equipment_participant_income` · Source p. 72

**When** — At battle end.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The bearer participated in the battle and was neither incapacitated nor removed as a casualty.

**Check** — Roll 4D6.

**Result** — Credit the sum to the bearer’s side. At most one copy benefits the side at a time.

**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

<a id="m.equipment_group_command_emblem"></a>

#### Increase command group size for an equipped officer

`m.equipment_group_command_emblem` · Source p. 72

**When** — When equipping a roster member and when that officer calls a group activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Only a commander or deputy may carry this profile. Limit one bearer per side.

**Result** — The officer may include one extra ready ally within 3 inches. The resulting limits on additional units are three for the commander and two for a deputy.

**Related rules** — [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Readiness](appendix-a-glossary.md#t.readiness) · [Nominate a command group](01-battle.md#m.group_nominate)

<a id="m.equipment_group_movement_emblem"></a>

#### Grant nearby ready units a temporary movement increase

`m.equipment_group_movement_emblem` · Source p. 72

**When** — When equipping a roster member or when the bearer acts while upright and unengaged.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Only a commander or deputy may carry this alternate emblem. The side has at most one bearer of this profile. No unit may carry two emblems.

**Choice** — The bearer may take the movement-boost action.

**Check** — Determine an increase in inches with a D3.

**Result** — Each ready, upright, unengaged ally whose entire base is within 6 inches of the bearer gains the increase to its movement rating until the round’s final phase.

**Qualified ruling · exceptions and limits**

- The entry does not say whether the action costs one or two slots or whether one die serves the group or each recipient rolls separately.

**Related rules** — [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Readiness](appendix-a-glossary.md#t.readiness) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Upright and free](appendix-a-glossary.md#t.upright_free)

<a id="m.equipment_reveal_opposing_card"></a>

#### Reveal a random opposing tactical card

`m.equipment_reveal_opposing_card` · Source p. 72

**When** — At game start.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — At least one bearer is in the selected crew.

**Choice** — The controlling side may require the opponent to reveal one randomly selected tactical card.

**Result** — Show the chosen card. Multiple equipped crew members meet the same single eligibility condition.

**Related rules** — [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

<a id="m.equipment_platform_descent"></a>

#### Move off a platform with assisted descent

`m.equipment_platform_descent` · Source p. 72

**When** — When an upright unengaged bearer acts.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The bearer is within 1 inch of a platform edge.

**Choice** — Spend a once-per-activation action on the descent.

**Result** — Allow at most 3 inches of horizontal travel and at most 12 inches vertically. Any elevation change must be downward.

**Related rules** — [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Position](appendix-a-glossary.md#t.position)

<a id="m.disguise_device"></a>

#### Protect the bearer while its disguise is active

`m.disguise_device` · Source pp. 72, 327, 328

**When** — While the unit’s disguise device is active, through its first expiry event.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The bearer is equipped with the active device.

**Result** — The bearer is ineligible as the target of ranged attacks, contact attacks and opposing abilities. Being detected by a patrol does not cause a general alarm. End these effects when the bearer makes a ranged or contact attack, uses an ability on an enemy, or reaches the final phase of round two. After expiry the device grants no further benefit.

**Qualified ruling · exceptions and limits**

- Protection from a targeted attack does not determine secondary or incidental hits. The source does not specify how the detector’s local ready marker is handled.

**Related rules** — [Test detection after patrol movement](06-encounters.md#m.patrol_detect) · [Mark a local alert](06-encounters.md#m.patrol_mark) · [Resolve the observer’s immediate response](06-encounters.md#m.patrol_respond) · [Raise the alarm on a defender activation opportunity](06-encounters.md#m.alarm_marker) · [Ability effect](appendix-a-glossary.md#t.ability_effect) · [Round](appendix-a-glossary.md#t.round)

<a id="m.equipment_disposable_gas_protection"></a>

#### Increase resistance for a gas check with a disposable item

`m.equipment_disposable_gas_protection` · Source p. 72

**When** — When a gas-property attack hits the bearer and at the end of a battle in which the item was used.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Increase resistance by 1 for the recipient’s gas-effect check. Remove used protection from the unit record when the battle ends.

**Qualified ruling · exceptions and limits**

- The duration of one use within the battle is unspecified.

**Related rules** — [Resistance](appendix-a-glossary.md#t.resistance) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition)

<a id="m.equipment_market_document"></a>

#### Adjust item availability and cost with a market document

`m.equipment_market_document` · Source pp. 72–73

**When** — When its bearer buys items during a visit to the ordinary campaign market.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Reduce the rarity rating by 2. For each purchase roll 3D6 to reduce the price, with a minimum price of 10 currency.

**Result** — A price roll containing two or more ones or two or more sixes exposes the document. Complete the purchase, remove the document from the bearer and assign classification two to the side, with its corresponding market access.

**Qualified ruling · exceptions and limits**

- On discovery the text calls the purchase normal without explicitly confirming which price applies to that purchase.

**Related rules** — [Market entry](appendix-a-glossary.md#t.market_offer) · [Currency](appendix-a-glossary.md#t.currency) · [Side classification](appendix-a-glossary.md#t.alignment_record) · [Set rare availability for two markets](03-campaigns.md#m.market_two_channel_rare) · [Apply market permissions](02-rosters.md#m.campaign_market_access)

<a id="m.equipment_permanent_dose_command"></a>

#### Apply continuous dose effects and extend command eligibility

`m.equipment_permanent_dose_command` · Source pp. 73, 79

**When** — Continuously while equipped; assign the side’s controller at game start.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The side has one or more bearers of the command-linked dose device.

**Choice** — Select the commander or a deputy to hold the single controller shared by every such bearer.

**Result** — Apply the linked dose’s four skills to each bearer and its random-target property to all their weapon profiles. A bearer who is neither engaged nor incapacitated must use at least one action to move toward the nearest enemy or charge a visible enemy in range. In the designated officer’s group activation, bearers anywhere on the board are eligible up to the ordinary group-size limit.

**Qualified ruling · exceptions and limits**

- The continuous-effect wording does not say when to count a wearer as having used a dose for the separate post-battle side-effect test.

**Related rules** — [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Randomize the attack recipient](01-battle.md#m.random_visible_recipient) · [Nominate a command group](01-battle.md#m.group_nominate) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Apply one temporary effect](01-battle.md#m.consumable_use)

<a id="m.equipment_safe_vertical_drop"></a>

#### Descend after a fall or jump without damage

`m.equipment_safe_vertical_drop` · Source p. 73

**When** — When the bearer falls or jumps down a level.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Move the bearer down without rolling any descent dice or assigning damage from that descent.

**Related rules** — [Position](appendix-a-glossary.md#t.position) · [Damage](appendix-a-glossary.md#t.damage) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance)

<a id="m.equipment_environment_cache_map"></a>

#### Replace an environment, deploy caches and check the map after use

`m.equipment_environment_cache_map` · Source p. 73

**When** — On generating an applicable environment, during deployment, and after each game in which this map was used.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side holds this environment map.

**Choice** — Immediately after the initial environment is drawn or rolled, the side may discard that result and generate another. If both sides have maps, a roll-off selects which side may use theirs for the scenario.

**Result** — During deployment the side using the map may place four loot containers anywhere on the board. After a game in which it used the map, roll D6: keep the map on 4+; otherwise remove it from the roster.

**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Objective container](appendix-a-glossary.md#t.objective_container) · [Roster](appendix-a-glossary.md#t.roster)

<a id="m.equipment_redirect_persistent_injury"></a>

#### Assign a persistent injury to another roster member

`m.equipment_redirect_persistent_injury` · Source p. 73

**When** — When the bearer suffers a persistent injury, including a fatal result.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The controller may select another member of its side’s roster to receive that injury instead.

**Result** — Apply the injury effects to the substitute. If the bearer was taken out of play, it stays out. A substitute on the board stays there unless the transferred code is 61–66, which removes the substitute as well.

**Related rules** — [Roster](appendix-a-glossary.md#t.roster) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

<a id="m.equipment_companion_target_gate"></a>

#### Test a linked companion before it can attack a protected target

`m.equipment_companion_target_gate` · Source p. 73

**When** — Before a linked companion attacks the equipment bearer.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Choice** — If its owner is within 3 inches of the target, the companion may use its owner’s reasoning rating.

**Check** — Test reasoning.

**Result** — On success proceed with the attack. Failure spends the attack action without resolving it.

**Related rules** — [Linked unit](appendix-a-glossary.md#t.linked_companion) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.equipment_ability_charm_profile"></a>

#### Generate a resolve-check penalty when a charm is purchased

`m.equipment_ability_charm_profile` · Source p. 73

**When** — Once at purchase and subsequently when a power targets the bearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6 when buying the charm.

**Result** — On 1 it gives no protection and the bearer may resell it for 3D6 currency. On 2–5 subtract 1 from the targeting ability user’s resolve check. On 6 apply a penalty of 3 instead.

**Related rules** — [Currency](appendix-a-glossary.md#t.currency) · [Ability user](appendix-a-glossary.md#t.ability_user) · [Resolve](appendix-a-glossary.md#t.resolve) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.equipment_accuracy_field"></a>

#### Modify ranged and contact accuracy while a visible field has power

`m.equipment_accuracy_field` · Source p. 73

**When** — Each time the active field’s wearer is targeted by an attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The wearer cannot combine this field with the stationary concealment item or another comparable visibility-reducing device.

**Check** — Test the field with a D6 for each targeting attack.

**Result** — While powered, apply −2 to ranged hit rolls and −1 to contact hit rolls against the wearer. In darkness always treat the wearer as revealed. On 1 the field loses power through battle end.

**Qualified ruling · exceptions and limits**

- The source does not resolve whether the triggering attack retains the field penalty when it drains the field.

**Related rules** — [Field device](appendix-a-glossary.md#t.field_device) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Reduce ranged accuracy against a stationary wearer](01-battle.md#m.equipment_stationary_concealment)

**Procedures specified elsewhere**

[Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity) · [Use direct movement equipment](01-battle.md#m.straight_transit)

<a id="topic-74"></a>

## Equipment modifiers, inventory use and persistent profile selection

Separate buying or allocating equipment from using it. A choice fixed when the item enters a loadout may continue across later activations or battles.

### Specification

<a id="m.equipment_breathing_protection"></a>

#### Adjust resistance for a breathing item

`m.equipment_breathing_protection` · Source pp. 67, 74, 76

**When** — When testing whether a gas-property hit affects its recipient.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recipient carries the ordinary or advanced breathing item.

**Result** — Use resistance +2 with the ordinary version, or +3 with the protective suit. The advanced version provides +3 by itself or +4 with that suit. Use the applicable total only for this property check.

**Related rules** — [Resistance](appendix-a-glossary.md#t.resistance) · [Apply hazard protection and a breathing equipment combination](01-battle.md#m.protection_hazard_suit) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition)

<a id="m.equipment_breathing_reserve"></a>

#### Activate the advanced item’s temporary protection

`m.equipment_breathing_reserve` · Source p. 74

**When** — When the equipped unit activates.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Once per battle the controller may declare use of the item’s reserve.

**Result** — Until its next activation, the bearer is immune to gas-property attacks, can act normally despite burning and may ignore effects that depend on breathing or air quality. Burning can still cause damage.

**Related rules** — [Activation](appendix-a-glossary.md#t.activation) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Resolve compulsory movement while burning](01-battle.md#m.burn_condition_activation)

<a id="m.equipment_convert_holding"></a>

#### Permanently change a controlled holding’s type

`m.equipment_convert_holding` · Source p. 74

**When** — When a side uses its holding-conversion item.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Choose a territory to convert.

**Result** — Delete the item from the side’s roster and permanently change the selected territory to the settlement type.

**Related rules** — [Roster](appendix-a-glossary.md#t.roster) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series)

<a id="m.equipment_borrow_composure"></a>

#### Use a visible ally’s composure rating

`m.equipment_borrow_composure` · Source p. 74

**When** — When a friendly unit would use its own composure.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The friendly unit has a reasoning target of 8+ or worse, is within 6 inches of the bearer and has line of sight to the bearer.

**Result** — The eligible unit may substitute the bearer’s composure rating for its own.

**Related rules** — [Reasoning](appendix-a-glossary.md#t.reasoning) · [Composure](appendix-a-glossary.md#t.composure) · [Determine visibility](01-battle.md#m.shot_sight) · [Measure a distance](01-battle.md#m.distance)

<a id="m.equipment_open_remove_door"></a>

#### Use an opening bonus and remove the opened door

`m.equipment_open_remove_door` · Source p. 74

**When** — When taking the ordinary action to force a door.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The acting unit carries the opening tool.

**Result** — If the controller uses this item, add 4 to the acting unit’s strength for this action. On opening the door by this method, remove it from the board.

**Related rules** — [Force a locked passage](01-battle.md#m.door_force) · [Strength](appendix-a-glossary.md#t.strength) · [Door](appendix-a-glossary.md#t.passage)

<a id="m.equipment_secondary_market_draw"></a>

#### Allocate and identify a secondary-market device

`m.equipment_secondary_market_draw` · Source p. 74

**When** — On purchase from the secondary market, then on first attempted activation after each transfer to a different unit of the side.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Assign the purchase to a unit and roll D6 to select its profile. A later recipient must pass a reasoning check on first attempted activation. Success grants subsequent normal use; failure postpones another attempt until that unit’s next game.

**Related rules** — [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve each of six secondary-market device profiles](01-battle.md#m.equipment_market_device_faces)

<a id="m.equipment_market_device_faces"></a>

#### Resolve each of six secondary-market device profiles

`m.equipment_market_device_faces` · Source p. 74

**When** — After the device type is identified or when the selected profile’s trigger occurs.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Apply the identified profile below. The two action-granting profiles use their linked procedures.

| Field | Value |
| --- | --- |
| 1 | Remove the device immediately. Its original recipient starts their next battle with the unstable-control condition. |
| 2 | Grant the interrupting-shot skill. If already known, the bearer may also take Aim in addition to the shot while resolving that skill. |
| 3 | Grant the two-slot action limiting every other unit within 6 inches to one action during its activation. See the linked procedure for the duration qualification. |
| 4 | Grant the two-slot action that tests every incapacitated unit within 12 inches and removes each failure. |
| 5 | At activation roll D6. On 1 the bearer can take no actions this round. On 2–5 it can take one extra action this round. On 6 it may be placed anywhere within 12 inches of its present position after completing its activation. |
| 6 | The bearer is immune to unstable control. Each other unit activating within 6 inches must immediately test resolve and gains the condition on failure. |


**Related rules** — [Allocate and identify a secondary-market device](01-battle.md#m.equipment_secondary_market_draw) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action) · [Prepare an aimed shot](01-battle.md#m.shot_aim) · [Restrict the action allowance of other nearby units](01-battle.md#m.equipment_limit_nearby_actions) · [Test incapacitated units near an activated device](01-battle.md#m.equipment_incapacitated_radius) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Position](appendix-a-glossary.md#t.position)

<a id="m.recovery_kit"></a>

#### Improve assisted recovery

`m.recovery_kit` · Source pp. 49, 75

**When** — When an eligible helper uses its recovery kit  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The helper is assisting a friendly recovery attempt.

**Check** — Roll one additional injury die.

**Result** — Discard one die for the kit and finish the recovery attempt by selecting a single result from the pool.

**Related rules** — [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome)

<a id="m.equipment_low_light_goggles"></a>

#### Apply the three targeting and sensory benefits of goggles

`m.equipment_low_light_goggles` · Source p. 75

**When** — When checking targeting through a smoke cloud or during darkness, or when a disruption hit calls for a reflex check.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — The bearer can attack through smoke clouds and make ranged attacks against concealed units up to 12 inches away in darkness. Add 1 to its reflex check result against a flash-property hit.

**Exceptions and limits**

- A scenario may specify additional low-light benefits.

**Related rules** — [Create and clear a three-dimensional sight obstruction](01-battle.md#m.profile_sight_blocking_cloud) · [Check low-light target eligibility](06-encounters.md#m.dark_range) · [Resolve sensory disruption](01-battle.md#m.flash_effect)

<a id="m.equipment_grant_skill_after_injury"></a>

#### Resolve an immediate injury before selecting a skill

`m.equipment_grant_skill_after_injury` · Source p. 75

**When** — When the side buys the single-use skill item.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — The side must select a unit to attempt its use immediately. Roll for a persistent injury. If the unit survives, choose one skill from any of the eight listed groups. Remove the used item from shared inventory.

| Field | Value |
| --- | --- |
| eligible skill groups | mobility, physical, contact, concealment, resolve, command, logistics, ranged |


**Related rules** — [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

<a id="m.equipment_random_event_exemption"></a>

#### Exclude a bearer from random event selection when possible

`m.equipment_random_event_exemption` · Source p. 75

**When** — When an event selects a random target.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Exclude the equipped unit if any other unit can be selected. The bearer may be a random target if no other candidate exists.

**Related rules** — [Battlefield event](appendix-a-glossary.md#t.environment_event) · [Equipment set](appendix-a-glossary.md#t.unit_loadout)

<a id="m.equipment_scenario_map"></a>

#### Identify a pre-game map and apply its persistent profile

`m.equipment_scenario_map` · Source p. 75

**When** — Before the side rolls to select the scenario in the pre-game sequence.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — The side may declare use of its map. If both sides have one, roll off to determine whose map applies this game. On first use roll D6 for its type. A surviving map keeps its determined type and can be used in future games.

| Field | Value |
| --- | --- |
| 1 | The opposing controller chooses this game’s scenario in place of a roll. Remove the map from the roster. |
| 2 | After rolling the scenario, optionally add or subtract 1. |
| 3 | Roll another D6. On 1–5 apply the fake-map outcome (type 1). On 6 this is a genuine treasure map. If the owning side wins, it may add D6 × 20 currency to shared inventory in addition to other rewards. |
| 4 | After rolling the scenario, optionally add or subtract 2. |
| 5 | D3 units of the side gain the deferred-deployment skill for this scenario. |
| 6 | After rolling the scenario, optionally add or subtract up to 3. |


**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Roster](appendix-a-glossary.md#t.roster) · [Currency](appendix-a-glossary.md#t.currency) · [Scenario](appendix-a-glossary.md#t.scenario)

<a id="m.equipment_place_single_bounty"></a>

#### Place a single outstanding campaign bounty

`m.equipment_place_single_bounty` · Source p. 76

**When** — When an equipped unit uses the single-use authorization.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Select a unit belonging to a side of the lawful alignment that has no outstanding bounty on it.

**Result** — Place a bounty on the selected unit and consume the item. The bounty lasts until fulfilled, the target dies, or the campaign ends.

**Related rules** — [Side classification](appendix-a-glossary.md#t.alignment_record) · [Campaign](appendix-a-glossary.md#t.campaign) · [Roster](appendix-a-glossary.md#t.roster) · [Unit](appendix-a-glossary.md#t.unit)

<a id="m.equipment_ratings_harness"></a>

#### Apply the partial or full rating harness

`m.equipment_ratings_harness` · Source pp. 62, 76

**When** — While the unit’s partial or full harness functions.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Both versions give +2 strength and +1 resistance, potentially above usual maxima. These bonuses lapse if the harness is lost or ceases functioning. All carried cumbersome ranged items gain the support benefit: a shot costs one once-per-activation action instead of two slots.

**Exceptions and limits**

- The partial version reduces movement by 1 and worsens the reflex rating by one step. The full version applies neither penalty.
- Neither version can be combined with the powered claw attachment or another rating harness.

**Related rules** — [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Reflex](appendix-a-glossary.md#t.reflex) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use)

<a id="m.equipment_capture_escape_item"></a>

#### Attempt a post-battle escape with a carried item

`m.equipment_capture_escape_item` · Source p. 76

**When** — When the equipped unit is captured at battle end.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The controller may attempt to escape.

**Check** — Roll D6.

**Result** — On 1–2 it remains captured. On 3–4 it escapes and rolls for a persistent injury. On 5–6 it escapes unharmed by the escape test. Any escape clears custody and deletes the item from the unit’s record.

**Related rules** — [Check for a captive](03-campaigns.md#m.custody_check) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus)

<a id="m.equipment_temporary_round_boost"></a>

#### Activate a once-per-game rating boost and resolve its end-phase risk

`m.equipment_temporary_round_boost` · Source p. 76

**When** — At the start of the equipped unit’s turn when chosen to act; its follow-up check occurs at the start of that round’s final phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The unit may use the item once per game.

**Result** — Immediately discard one minor injury if present. Add 2 each to movement, strength and resistance until round end. On D6 of 1 at the start of the final phase, roll one injury die and apply it to the bearer.

**Related rules** — [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.equipment_access_bonus"></a>

#### Modify two specific access checks

`m.equipment_access_bonus` · Source p. 76

**When** — When the item bearer tests reasoning to operate a door terminal or bypass a container lock.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Add 2 to the result of the reasoning check.

**Related rules** — [Access a door remotely](01-battle.md#m.door_remote) · [Bypass a container lock](06-encounters.md#m.container_open_access) · [Reasoning](appendix-a-glossary.md#t.reasoning)

<a id="m.equipment_increase_carry_capacity"></a>

#### Increase ordinary or specialist carrying capacity

`m.equipment_increase_carry_capacity` · Source p. 77

**When** — When assigning attack items to a unit wearing this carrying harness.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Increase the ordinary limit from three slots to four, or the hired bounty specialist’s limit from five slots to six. An item with the double-slot mark still uses two slots.

**Related rules** — [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Choose a hire and validate its equipment allowance](03-campaigns.md#m.hire_contract_loadout) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire)

<a id="m.equipment_binding_recovery_dice"></a>

#### Modify the bearer’s own or assisted recovery from binding

`m.equipment_binding_recovery_dice` · Source p. 77

**When** — When recovering from the binding condition, or assisting another unit recovering from that condition.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — For its own binding recovery the bearer adds one injury die, chooses one result and discards the other. When it assists another bound unit, add two injury dice and choose one result to apply.

**Exceptions and limits**

- The duplicate printed paragraph does not introduce a second modifier.

**Related rules** — [Resolve recovery while bound](01-battle.md#m.binding_recovery) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Binding condition](appendix-a-glossary.md#t.binding_condition)

**Procedures specified elsewhere**

[Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Escape a movement-restricting attachment](01-battle.md#m.equipment_escape_restraint) · [Expire temporary exposure](06-encounters.md#m.dark_restore) · [Resolve a single-use area-effect item](01-battle.md#m.equipment_single_use_area_table) · [Restrain a contacted opponent](01-battle.md#m.equipment_apply_restraint) · [Restrict the action allowance of other nearby units](01-battle.md#m.equipment_limit_nearby_actions) · [Spend stored ability uses or suffer an overload](01-battle.md#m.equipment_ability_accumulator) · [Test incapacitated units near an activated device](01-battle.md#m.equipment_incapacitated_radius) · [Use the accumulating movement-impairment dose](01-battle.md#m.dose_movement_table) · [Use the accumulating target-selection dose](01-battle.md#m.dose_target_table)

<a id="topic-78"></a>

## Random device identification and transfer

Assign the unidentified purchase to a unit before rolling its D6 profile. Write down the result. A later transfer keeps that result. The new holder tests reasoning the first time they want to activate it. A pass authorizes later uses. On a failure, the holder can try again next game. Use the six results below for this particular device family (Source p. 78).

### Specification

<a id="m.unknown_device_assignment"></a>

#### Identify a newly purchased device and track later operators

`m.unknown_device_assignment` · Source p. 78

**When** — On acquisition and on first attempted use after a transfer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The team has bought the unidentified device.

**Choice** — Assign the purchase to a unit before revealing the profile.

**Check** — Roll D6 once for its profile. After a subsequent transfer to a different unit, test the new operator’s reasoning on first attempted activation.

**Result** — Retain the original profile across transfers. Success authorizes future uses by this operator. Failure postpones the next attempt until the next game.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.unknown_device_backfire"></a>

#### Resolve unidentified device profile 1

`m.unknown_device_backfire` · Source p. 78

**When** — Immediately when the profile is revealed.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The identification die shows 1.

**Check** — Roll D3 for hit count.

**Result** — Apply that many strength-3, damage-1 hits to the assigned unit, then mark the device unusable.

**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Apply numeric damage](01-battle.md#m.impact_damage)

<a id="m.unknown_device_contact"></a>

#### Resolve unidentified device profile 2

`m.unknown_device_contact` · Source p. 78

**When** — While the assigned unit has this device equipped.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The identification die showed 2.

**Result** — Unarmed attacks use the bearer’s strength plus 2, deal 2 damage and gain the powered contact property described in the linked procedure. Apply −2 to ranged hit rolls by the equipped unit.

**Related rules** — [Apply numeric damage](01-battle.md#m.impact_damage) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit)

<a id="m.unknown_device_phase"></a>

#### Resolve unidentified device profile 3

`m.unknown_device_phase` · Source p. 78

**When** — When the bearer activates.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The identification die showed 3 and the device retains charge this battle.

**Choice** — The bearer may enter the temporary state.

**Check** — Roll D6 on each entry. A 4+ prevents further uses this battle.

**Result** — Until the bearer’s next activation, disregard terrain, falling effects and attacks against the bearer. Attacks from abilities still apply. The bearer cannot attack or interact with its surroundings during this interval.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit) · [Ability effect](appendix-a-glossary.md#t.ability_effect)

<a id="m.unknown_device_morale"></a>

#### Resolve unidentified device profile 4

`m.unknown_device_morale` · Source p. 78

**When** — When the bearer activates.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The identification die showed 4.

**Check** — Every other unit within 6 inches makes a panic check, including friendly units.

**Result** — A failing unit becomes broken. The bearer is immune.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit)

<a id="m.unknown_device_recovery"></a>

#### Resolve unidentified device profile 5

`m.unknown_device_recovery` · Source p. 78

**When** — During recovery when the bearer rolls for itself or assists an incapacitated unit, and after battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The identification die showed 5.

**Check** — Roll two additional injury dice for the recovery roll and select the dice that take effect.

**Result** — One crew member from the bearer’s side may escort a patient for free during battle settlement.

**Related rules** — [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Resolve critical care](03-campaigns.md#m.injury_critical_care)

<a id="m.unknown_device_advancement"></a>

#### Resolve unidentified device profile 6

`m.unknown_device_advancement` · Source p. 78

**When** — On reasoning checks and each experience award to the bearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The identification die showed 6.

**Check** — Add 5 to the reasoning check roll.

**Result** — Increase each gain of experience by 1 point.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="topic-79"></a>

## Consumable use, effects and persistence

Unless the dose specifies a different window, a unit may use it before battle or spend a repeatable action during its activation. One dose ordinarily lasts that battle. If another dose is still active, count the new one as well and roll D6. A result at or below that count removes the unit from play and puts it into recovery without a lasting injury roll. If the unit began the battle with multiple effects, check at its first activation. Each profile below also identifies its own side effects (Source pp. 79–81).

### Specification

<a id="m.consumable_supplier"></a>

#### Establish a consumable source

`m.consumable_supplier` · Source p. 79

**When** — On purchasing the consumable on the restricted market  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Buy one or multiple uses. Allocate them to units or retain them in reserve.

**Result** — Record a source for this consumable type. Treat its availability as common for the next purchase from that source.

**Related rules** — [Supplier scope](appendix-a-glossary.md#r.supplier_scope) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Apply market permissions](02-rosters.md#m.campaign_market_access)

<a id="m.consumable_supply_loss"></a>

#### Check continued supplier access

`m.consumable_supply_loss` · Source p. 79

**When** — After buying through an established supplier  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D6.

**Result** — On 1 lose the supplier advantage. The next purchase of this type uses the normal availability check.

**Related rules** — [Supplier scope](appendix-a-glossary.md#r.supplier_scope) · [Establish a consumable source](01-battle.md#m.consumable_supplier)

<a id="m.consumable_overlap"></a>

#### Test overlapping temporary effects

`m.consumable_overlap` · Source p. 79

**When** — Whenever a unit takes a dose while another effect of this class is active  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6. A result no greater than the number taken, including this dose, triggers an adverse reaction.

**Result** — On a reaction remove the unit from action and record a recovery absence. Skip the persistent injury roll.

**Exceptions and limits**

- A unit that starts the battle under multiple effects checks as soon as it activates.

**Related rules** — [Consumable charge](appendix-a-glossary.md#t.consumable_charge) · [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Apply one temporary effect](01-battle.md#m.consumable_use)

<a id="m.consumable_compulsory_advance"></a>

#### Gain four skills and advance under compulsion

`m.consumable_compulsory_advance` · Source p. 79

**When** — On applying this charge and during the resulting activations.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Grant the linked skills for suppression avoidance, injury-die reduction, recovery assistance and an extra contact die when charging. Give every weapon the random-target property. On activation, the unit must spend at least one action moving toward the closest enemy or use a double action to charge a visible enemy within charge reach.

**Qualified ruling · exceptions and limits**

- Engagement or severe injury waives the compulsory action. The other profile effects continue.
- The profile uses a shortened name for the fourth skill. The linked charge skill is the corresponding entry in the skill list.

**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Randomize the attack recipient](01-battle.md#m.random_visible_recipient) · [Close into contact](01-battle.md#m.charge_in) · [Test continued eligibility after the advance charge](01-battle.md#m.consumable_advance_dependency)

<a id="m.consumable_advance_dependency"></a>

#### Test continued eligibility after the advance charge

`m.consumable_advance_dependency` · Source p. 79

**When** — During battle wrap-up after any use of the compulsory-advance charge.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test resistance. Add 2 to the rolled die before comparing it to the rating.

**Result** — Failure gives the unit a persistent dependency. A dependent unit must have taken this charge to enter a crew.

**Exceptions and limits**

- The side can clear this dependency only by spending 10 times the sum of 2D6 in currency when buying equipment after a battle.

**Related rules** — [Gain four skills and advance under compulsion](01-battle.md#m.consumable_compulsory_advance) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Currency](appendix-a-glossary.md#t.currency)

<a id="m.consumable_draw_ability"></a>

#### Draw a temporary ability and test for instability

`m.consumable_draw_ability` · Source p. 80

**When** — When the unit uses this ability-granting charge.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6 for the charge. If the result grants an ability, roll a separate D6 to select its profile.

**Result** — On 1 give the user the unstable condition. On 2–5 grant the selected ability. On 6 do both. The ability die selects, in order, displacement of a hit target, a burning property for a ranged item, a one-action limit in a radius, a forced supply test, an induced panic test or improved mobility.

**Exceptions and limits**

- The resource-harvest encounter uses its own exposure and ability tables. Its first ability has different wording about displacing obstacles.

**ability by d6**

| Field | Value |
| --- | --- |
| 1 | [Displace the target hit by the temporary ability](01-battle.md#m.consumable_move_hit_target) |
| 2 | [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) |
| 3 | [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap) |
| 4 | [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) |
| 5 | [Force a penalized panic test](01-battle.md#m.ability_induce_panic) |
| 6 | [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) |


**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Unstable control](appendix-a-glossary.md#t.unstable) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve the permanent effects of the temporary-ability charge](01-battle.md#m.consumable_ability_aftermath) · [Displace the target hit by the temporary ability](01-battle.md#m.consumable_move_hit_target) · [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) · [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility)

<a id="m.consumable_move_hit_target"></a>

#### Displace the target hit by the temporary ability

`m.consumable_move_hit_target` · Source p. 80

**When** — Upon resolving this once-per-activation ability.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The user gained this ability from the consumable table.

**Choice** — Select an enemy unit or an obstacle within 12 inches and in sight.

**Check** — Immediately make a ranged attack against the selected target.

**Result** — On a hit move that target D3 inches in any direction. Both permitted target types can be moved by this profile.

**Exceptions and limits**

- The separate encounter table allows an obstacle as a target but directs only an enemy to move.

**Related rules** — [Draw a temporary ability and test for instability](01-battle.md#m.consumable_draw_ability) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Determine visibility](01-battle.md#m.shot_sight) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Resolve the encounter displacement ability](06-encounters.md#m.harvest_displace) · [Low obstacle](appendix-a-glossary.md#t.obstacle)

<a id="m.harvest_ranged_condition"></a>

#### Give a carried ranged item the burning property

`m.harvest_ranged_condition` · Source pp. 80, 259, 352

**When** — On resolving this one-slot, once-per-activation continuous ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The ability comes from the consumable, the linked companion’s second table result or the resource-harvest encounter.

**Choice** — Select one ranged item carried by the ability user.

**Result** — While the ability is maintained, the selected item has the property that can apply the burning condition. The general ability uses a different item category.

**Related rules** — [Maintain a continuous effect](01-battle.md#m.ability_maintain) · [Temporarily add a condition property to one item](01-battle.md#m.ability_add_burning_trait) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Ranged item](appendix-a-glossary.md#t.ranged_item)

<a id="m.harvest_action_cap"></a>

#### Limit nearby activations for the rest of this round

`m.harvest_action_cap` · Source pp. 80, 352

**When** — When resolving this two-slot ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The ability-granting consumable or resource-harvest encounter grants this version.

**Result** — For the rest of the current round, a nearby unit’s activation permits only one action. The radius is twelve inches and applies equally to allies and opponents.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Limit nearby units to one action](01-battle.md#m.ability_nearby_action_cap)

<a id="m.consumable_ability_aftermath"></a>

#### Resolve the permanent effects of the temporary-ability charge

`m.consumable_ability_aftermath` · Source p. 80

**When** — After a game ends, if this unit used the ability-granting charge in that game.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test resolve, keeping the unmodified total as well as whether the check succeeds.

**Result** — Failure worsens the unit’s resolve target by one step, for example from 7+ to 8+. On an unmodified total of 12, give it a permanent requirement to begin every future battle unstable.

**Related rules** — [Draw a temporary ability and test for instability](01-battle.md#m.consumable_draw_ability) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve](appendix-a-glossary.md#t.resolve) · [Unstable control](appendix-a-glossary.md#t.unstable)

<a id="m.consumable_six_rating_tests"></a>

#### Test six ratings for individual temporary increases

`m.consumable_six_rating_tests` · Source p. 80

**When** — When the unit uses this charge, then while its effects last.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Independently test movement allowance, strength, resistance, reflex, attack count and composure.

**Result** — For each successful test improve that rating by D3. During the effect set command, reasoning and resolve targets to 10+ individually, preserving any target already worse.

**Qualified ruling · exceptions and limits**

- The standard check procedure supplies no check die or comparison for movement allowance or attack count. This profile names both tests without defining how to resolve them.

**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve the battle-end roll after the six-rating charge](01-battle.md#m.consumable_six_rating_aftermath) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Command](appendix-a-glossary.md#t.command) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Resolve](appendix-a-glossary.md#t.resolve)

<a id="m.consumable_six_rating_aftermath"></a>

#### Resolve the battle-end roll after the six-rating charge

`m.consumable_six_rating_aftermath` · Source p. 80

**When** — After a battle ends, if the unit used the six-rating charge in that battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Sum 2D6.

**Result** — On 2 the unit dies and is immediately deleted from the roster. On 3–11 remove the effect and record a recovery absence. On 12 remove the effect and roll one persistent injury, rerolling every result from 61 through 66 until another result appears.

**Related rules** — [Test six ratings for individual temporary increases](01-battle.md#m.consumable_six_rating_tests) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Roster](appendix-a-glossary.md#t.roster) · [Injury absence](appendix-a-glossary.md#t.campaign_absence)

<a id="m.consumable_block_action"></a>

#### Spend an action testing whether temporary inhibition ends

`m.consumable_block_action` · Source p. 80

**When** — Each time a unit under this effect attempts an action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — In the release encounter the detaining side may give this charge to one of its detainees, in addition to the usual uses.

**Check** — Add the unit’s resistance to 2D6.

**Result** — A total of 11 or less spends the attempted action without carrying it out and the effect continues. At 12 or more the unit clears the effect and can act normally, including on this attempt.

**Exceptions and limits**

- The profile lists no long-term side effect.

**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Action](appendix-a-glossary.md#t.action) · [Resistance](appendix-a-glossary.md#t.resistance) · [Custody record](appendix-a-glossary.md#t.custody_record) · [Assign detained units and patrol](06-encounters.md#m.rescue_setup)

<a id="m.consumable_full_distance_move"></a>

#### Apply compulsory rolled movement and test for expiry

`m.consumable_full_distance_move` · Source pp. 80–81

**When** — While this movement charge is active and during the final phase of each round.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — The detaining side may also give the charge to one of its detainees in the release encounter. In each final phase the controlling participant may test to end the effect.

**Check** — For that optional expiry test, add resistance to 2D6. A total of at least 12 ends the effect.

**Result** — Replace the movement rating with D6 inches. When moving, use the entire distance rolled, even if it takes the unit over an edge or into enemy base contact. Base contact engages that enemy. Give all the unit’s weapons the random-target property. Once the charge wears off, each of this unit’s remaining activations in this battle allows only one action.

**Exceptions and limits**

- If unable to reach enemy base contact, stop 1 inch away in accordance with the clearance rule.

**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Check roster eligibility after the rolled-movement charge](01-battle.md#m.consumable_distance_dependency) · [Randomize the attack recipient](01-battle.md#m.random_visible_recipient) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Resolve a fall](01-battle.md#m.fall) · [Engagement](appendix-a-glossary.md#t.contact) · [Assign detained units and patrol](06-encounters.md#m.rescue_setup)

<a id="m.consumable_distance_dependency"></a>

#### Check roster eligibility after the rolled-movement charge

`m.consumable_distance_dependency` · Source p. 81

**When** — At battle wrap-up after use of the rolled-movement charge, then before later battles.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Test resistance during wrap-up. On failure mark a persistent dependency.

**Result** — Before a battle, roll D6 for a dependent unit. Only a result of 4 or more permits its inclusion in the crew.

**Exceptions and limits**

- To clear this dependency the side must pay 10 times the sum of 2D6 in currency when purchasing equipment after a battle.

**Related rules** — [Apply compulsory rolled movement and test for expiry](01-battle.md#m.consumable_full_distance_move) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Currency](appendix-a-glossary.md#t.currency)

<a id="m.consumable_contact_ratings"></a>

#### Apply contact ratings and track dependency across battles

`m.consumable_contact_ratings` · Source p. 81

**When** — Upon use, at battle wrap-up after any use and when a dependent unit takes part in a later battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — At wrap-up test resistance. A failed check marks a persistent dependency.

**Result** — Ordinary use sets contact accuracy and reflex to 2+ and adds one attack. In a later battle, a dependent unit using the charge instead gets 3+ for both targets and no extra attack. Without the charge its targets become 5+ and its attack count becomes one, preserving any individual rating already worse.

**Exceptions and limits**

- During any post-battle sequence the unit may voluntarily take a recovery absence to remove this dependency.

**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Reflex](appendix-a-glossary.md#t.reflex) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Injury absence](appendix-a-glossary.md#t.campaign_absence)

<a id="m.consumable_speed_expiry"></a>

#### Increase mobility until a compulsory expiry test succeeds

`m.consumable_speed_expiry` · Source p. 81

**When** — After the unit uses this speed charge and in each subsequent final phase while it lasts.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — For every required expiry check add the unit’s resistance to 2D6.

**Result** — Add two to movement allowance and give the user a 2+ reflex target. At a total of 10 or more the effect ends. Otherwise it continues and must be tested again in the following final phase.

**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Reflex](appendix-a-glossary.md#t.reflex) · [Resistance](appendix-a-glossary.md#t.resistance) · [Round](appendix-a-glossary.md#t.round)

<a id="m.consumable_negate_persistent_injury"></a>

#### Spend a charge to cancel a new or existing persistent injury

`m.consumable_negate_persistent_injury` · Source p. 81

**When** — After rolling a persistent injury, or during step six after equipment distribution and before the roster update.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Spend a charge on the newly rolled result, or use it in the later step to try to negate an existing injury.

**Check** — There is no extra check for cancelling a new result. For the alternative use, roll D6 for the affected unit.

**Result** — On immediate use ignore the new persistent result unless it is 66. This also cancels a favourable result such as 11. On the later use a 5 or 6 immediately negates the effects of one existing persistent injury. Lower rolls do not negate it.

**Exceptions and limits**

- The profile adds no long-term side effect of its own.

**Related rules** — [Apply one temporary effect](01-battle.md#m.consumable_use) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Lasting injury result](appendix-a-glossary.md#t.persistent_outcome) · [Roster](appendix-a-glossary.md#t.roster)

**Procedures specified elsewhere**

[Apply one temporary effect](01-battle.md#m.consumable_use) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check)

<a id="topic-82"></a>

## Attribute replacement equipment

A replacement can change the value used for a rating. Record which characteristic it affects and apply the specified limits when combining it with other adjustments.

### Specification

<a id="m.repair_implant_fit"></a>

#### Compensate for a persistent rating loss

`m.repair_implant_fit` · Source p. 82

**When** — When purchasing a matching implant after a persistent injury  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The injury permanently reduced one or more ratings. The item is available for purchase.

**Choice** — A standard installation improves one affected rating by 1. For a two-rating injury select one rating, or buy the more expensive installation to improve both.

**Result** — Apply the improvement up to the rating maximum even if the unit has gained advancements since the injury. Installation cost is included. Existing recovery absence persists.

**Exceptions and limits**

- Two standard installations cannot be used to repair one dual-rating injury. The dual improvement is unavailable for a single-rating injury.

**Related rules** — [Repair beneficiary](appendix-a-glossary.md#r.repair_beneficiary) · [Injury absence](appendix-a-glossary.md#t.campaign_absence)

<a id="m.repair_implant_attributes"></a>

#### Map a persistent injury code to eligible replacement attributes

`m.repair_implant_attributes` · Source pp. 48, 82, 145

**When** — When choosing a replacement after a permanent injury.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit suffered one of the listed injuries following its removal as a casualty.

**Choice** — For code 46 choose command or composure. For 51 choose reasoning or resolve. In either case an improved installation restores both.

**Result** — For 52 improve ranged accuracy, 53 contact accuracy, 54 movement allowance, 55 strength, and 56 resistance. Each eligible improvement is one step, subject to its normal maximum.

**Exceptions and limits**

- Only the standard installation is available for the five single-attribute codes.

**Related rules** — [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Compensate for a persistent rating loss](01-battle.md#m.repair_implant_fit) · [Resolve a repeat injury at a replaced location](01-battle.md#m.repair_implant_repeat)

<a id="m.repair_implant_repeat"></a>

#### Resolve a repeat injury at a replaced location

`m.repair_implant_repeat` · Source p. 82

**When** — When the unit suffers another persistent injury to a location with an implant  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll D6. On 1–3 apply the injury normally. On 4–6 roll another D6.

**Result** — On a second roll of 2–6 ignore this injury. On a second roll of 1 apply the injury, remove the implant and remove its benefits.

**Related rules** — [Repair beneficiary](appendix-a-glossary.md#r.repair_beneficiary) · [Compensate for a persistent rating loss](01-battle.md#m.repair_implant_fit)

<a id="topic-83"></a>

## Prestige goods and attached support markers

Record a support marker on its commander’s or deputy’s card. Keep its piece within 2 inches of that owner. Use the marker’s position for its own sight and targeting. It follows the owner across terrain and leaves the board with them. Direct shots and contact attacks cannot target it. An area attack can catch it and lead to temporary loss or destruction (Source pp. 83–84).

### Specification

<a id="m.status_item_access"></a>

#### Restrict prestige purchases to command roles

`m.status_item_access` · Source p. 83

**When** — During the post-battle trading visit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Buying one of the listed prestige goods or support markers.

**Choice** — Select the commander or a deputy as recipient, subject to the shared-inventory exception.

**Result** — Apply the usual trading procedure. The collectible for hiring discounts is held in reserve inventory.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit)

<a id="m.status_item_finished_weapon"></a>

#### Improve command and repeat a supply check

`m.status_item_finished_weapon` · Source p. 83

**When** — While the unit owns a weapon with this finish.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Any weapon may receive the finish.

**Choice** — Once per battle the bearer may reroll one failed supply check.

**Result** — Improve the bearer’s command rating by one.

**Related rules** — [Test item supply](01-battle.md#m.supply_check) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.status_item_trade_clothing"></a>

#### Improve the availability roll for a trading unit

`m.status_item_trade_clothing` · Source p. 83

**When** — When the wearer performs the post-battle trade action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wears the trading item.

**Check** — Add 1 to the roll determining item rarity.

**Result** — Use the modified roll to determine the goods offered.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit)

<a id="m.status_item_quality_weapon"></a>

#### Price and use an enhanced weapon

`m.status_item_quality_weapon` · Source p. 83

**When** — When purchasing a weapon and when attacking with it.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Select a weapon. Equipment-class grenades are ineligible.

**Choice** — The bearer may replace an equipped copy and put its ordinary version into team inventory.

**Check** — Charge 125% of the ordinary price, rounding upward to a multiple of five currency units.

**Result** — Each round the bearer may reroll one failed hit roll with the enhanced weapon.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit)

<a id="m.status_item_hire_discount"></a>

#### Use a shared collectible to reduce a contract fee

`m.status_item_hire_discount` · Source p. 83

**When** — When hiring a temporary unit and after a game in which the discount was used.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The collectible is in team inventory.

**Choice** — The team may show the collectible to reduce the fee.

**Check** — Roll D6 and subtract ten times the result from the fee. The hiring cost has a floor of 10 currency units. After the game roll a D6.

**Result** — On 1 remove both the hired unit and collectible. Independently, lose the collectible if the team leader dies and is removed from the roster.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit)

<a id="m.status_item_sale"></a>

#### Determine the value of a collectible upon sale

`m.status_item_sale` · Source p. 83

**When** — During a post-battle sequence.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The team owns the collectible.

**Choice** — Choose to sell before rolling its value.

**Check** — Roll D6. On 1 receive 5 × D3 currency. On 2–3 receive 10 × D6. On 4–5 receive 20 × D6. On 6 test the commander’s reasoning.

**Result** — On a successful reasoning test receive 50 × D6 currency. On a failed test receive 20 × D6. Add the sale proceeds to reserve inventory.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.status_item_medical_fee"></a>

#### Reroll the medical escort fee

`m.status_item_medical_fee` · Source p. 83

**When** — When the equipped unit conducts the post-battle medical escort.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The fee is being determined.

**Choice** — The unit may reroll the fee dice.

**Result** — Use the second fee even if it is higher.

**Related rules** — [Resolve critical care](03-campaigns.md#m.injury_critical_care)

<a id="m.status_item_income"></a>

#### Add income for an available wearer

`m.status_item_income` · Source p. 83

**When** — During the post-battle income collection step.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The wearer has no injury absence on its roster record.

**Check** — Roll D3.

**Result** — Add ten times the result in currency to the side’s income.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit)

<a id="m.status_item_support_marker"></a>

#### Keep an attached support marker with its owner

`m.status_item_support_marker` · Source p. 84

**When** — During roster assignment, movement and removal.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Only a commander or deputy may have this equipment.

**Result** — Record the item on its owner. Represent it separately within 2 inches for its own sight and targeting. It conveys no friendly-unit presence or owner location. It accompanies owner movement when activated, ignores terrain and cannot fall. When its owner leaves the board it leaves for the rest of the game.

**Related rules** — [Unit](appendix-a-glossary.md#t.unit) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece)

<a id="m.status_item_marker_area"></a>

#### Resolve area effects against an attached marker

`m.status_item_marker_area` · Source p. 84

**When** — When a circular area marker or flame template covers this equipment.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The marker cannot be a direct shooting or contact target and cannot engage.

**Check** — Attacker rolls D6. On 1–3 leave the marker in place. On 4–6 it is hit and the owner rolls D6.

**Result** — On an owner roll of 1 destroy the equipment and delete it from the roster. On 2–6 remove it for this game only.

**Related rules** — [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve marker recipients](01-battle.md#m.area_recipients)

<a id="m.status_item_marker_recovery"></a>

#### Add a recovery die for the equipment owner

`m.status_item_marker_recovery` · Source p. 84

**When** — When rolling recovery for the owner.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The medical marker is in use.

**Check** — Add one injury die to the available pool, including those from assisting units or equipment.

**Result** — Select one die to resolve and discard the remainder.

**Related rules** — [Roll for end-of-round recovery](01-battle.md#m.recovery_roll)

<a id="m.status_item_marker_shot"></a>

#### Resolve an attached marker’s independent shot at the owner’s target

`m.status_item_marker_shot` · Source pp. 43, 44, 55, 84

**When** — When the owner makes a ranged attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The owner has an attached attack marker.

**Choice** — Use the owner’s target. If the owner has no ranged weapon, the owner may select an enemy the marker sees using target priority from the owner’s position.

**Check** — Roll one separate hit die at 5+ and one ammunition die. Measure range, sight and cover from the marker. Apply no aim, gear or skill modifiers belonging to the owner.

**Result** — Use its compact sidearm profile. Its owner never obstructs the shot and cannot take its stray hits. Short range ends at 4 inches (+1), long range at 12 inches (no modifier). Use strength 2, damage 1, no penetration modifier, ammunition 4+, one rapid-fire die and the nonreloadable-supply property.

**Exceptions and limits**

- A declared shot beyond 12 inches misses. Resolve the marker’s supply die and any resulting supply check.

**Related rules** — [Select the target by priority](01-battle.md#m.shot_priority) · [Classify three-dimensional cover](01-battle.md#m.shot_cover) · [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Test item supply](01-battle.md#m.supply_check)

**Procedures specified elsewhere**

[Extend sentry detection and improve aim for the owner](01-battle.md#m.status_item_marker_sensor)

<a id="topic-85"></a>

## Attack traits

An attack property changes a particular step of an ordinary attack. Read it when that step is reached, using the selected profile and the actual die faces or target state it names.

<a id="restricted-stock"></a>

**Restricted stock (Source pp. 44, 88).** Resolve the attack that caused the failed supply check. Mark the item depleted and cross off the failed restricted mode for the rest of this battle. If the item has another available mode, use that mode’s supply target to reload. An item with only the restricted mode stays unavailable. For purchased expendable stock, also delete that mode from the roster until replaced. [Supply check](#m.supply_check) · [Ordinary reload](#m.supply_reload) · [Expendable stock](#m.profile_expendable_stock)

<a id="silent-profile"></a>

**Silent attack (Source p. 88).** When firing this profile in a sentry encounter, skip the noise check for that attack. Under the darkness rules, firing this profile lets a hidden user remain concealed. Other causes of alarm or detection still apply. [Sentry alarm](06-encounters.md#m.alarm_noise) · [Darkness and revelation](06-encounters.md#m.dark_reveal)

### Specification

<a id="m.profile_restricted_stock"></a>

#### Cross off a restricted mode after a failed supply check

`m.profile_restricted_stock` · Source pp. 44, 88

**When** — When a supply alert requires a check for the selected restricted-stock mode.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit used a ready mode with restricted stock.

**Check** — Use the selected mode’s supply threshold and applicable modifiers.

**Result** — Finish this attack. On a failed check mark the item depleted and the selected mode unavailable for the remainder of the battle. A pass leaves its modes available.

**Exceptions and limits**

- A different available mode can be used to reload a shared item. This does not restore the crossed-off mode.
- Independent components track depletion separately. A supply cache can expressly override the restriction. Expendable purchased stock has a separate roster loss.

**Related rules** — [Test item supply](01-battle.md#m.supply_check) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Track two independent supplies](01-battle.md#m.profile_independent_supply) · [Draw on a board cache](01-battle.md#m.supply_cache_use) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock)

<a id="m.profile_silent_attack"></a>

#### Skip sentry noise and retain concealment for a quiet attack

`m.profile_silent_attack` · Source pp. 88, 328

**When** — After resolving a ranged attack with the quiet property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Apply each consequence only if its encounter rule is enabled.

**Check** — Skip the sentry noise roll for this attack.

**Result** — A concealed shooter in darkness keeps concealment when firing this mode.

**Exceptions and limits**

- Other sources of alarm and revelation still apply.

**Related rules** — [Check for alarm after a ranged attack](06-encounters.md#m.alarm_noise) · [Expose the acting unit](06-encounters.md#m.dark_reveal)

<a id="m.property_frontal_protection"></a>

#### Modify armour protection against an attack from the front

`m.property_frontal_protection` · Source p. 85

**When** — When an attack originates against a bearer with a facing, before the attack can make it prone or suppressed.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The bearer has this frontal protection item and a forward arc.

**Check** — Check the origin against the bearer’s forward 90-degree arc. If uncertain, compare the centre of the attacker’s base against the arc. For a circular attack use its marker centre as the origin.

**Result** — For an origin within the arc, add 2 to the armour save against a contact attack, capped at a 2+ save, or add 1 against a ranged attack. An origin outside the arc gives no bonus.

**Qualified ruling · exceptions and limits**

- A bearer lacking a facing cannot use this protection. The 2+ ceiling is printed with the contact bonus; the text does not separately attach a ceiling to the ranged bonus.

**Related rules** — [Protection item](appendix-a-glossary.md#t.protection_item) · [Forward arc](appendix-a-glossary.md#t.facing_arc) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve one protection check](01-battle.md#m.impact_save) · [Suppress an upright free unit](01-battle.md#m.shot_pin)

<a id="m.property_rear_strength"></a>

#### Adjust attack strength from outside a target’s forward arc

`m.property_rear_strength` · Source p. 85

**When** — When resolving an attack with the rear-angle property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacker is outside the target’s forward arc.

**Result** — Increase this attack’s strength by 1.

**Exceptions and limits**

- If the attacker has the matching skill and this item already has the property, the skill supplies its larger bonus instead.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Forward arc](appendix-a-glossary.md#t.facing_arc) · [Strength](appendix-a-glossary.md#t.strength) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

<a id="m.burn_condition_activation"></a>

#### Resolve compulsory movement while burning

`m.burn_condition_activation` · Source pp. 16, 29, 85

**When** — When a unit with the burning condition activates.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — First resolve one strength-3, penetration −1, damage-1 hit on that unit. Use its resulting posture if it remains on the board.

**Result** — A suppressed unit immediately stands free. An upright free unit then moves 2D6 inches in the direction indicated by the directional die. Stop before entering the 1-inch exclusion around an enemy or on contact with impassable terrain. A path within half an inch of a platform edge risks a fall; crossing beyond the edge causes a fall. The mover may end prone and suppressed, then attempt to clear the condition.

**Exceptions and limits**

- An upright engaged or prone incapacitated unit stays where it is and attempts to clear the condition.

**Related rules** — [Posture options](appendix-a-glossary.md#r.posture_options) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Check a fall from an edge](01-battle.md#m.edge_test) · [Resolve a fall](01-battle.md#m.fall) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Burning condition](appendix-a-glossary.md#t.burning_condition)

<a id="m.property_delayed_area"></a>

#### Place and resolve an out-of-sight delayed circular attack

`m.property_delayed_area` · Source p. 85

**When** — When the bearer attacks a target outside its line of sight using this property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The declared attack uses this profile.

**Choice** — Place a 3-inch circular marker anywhere on the board instead of rolling to hit.

**Check** — Roll the directional die and 2D6 for inches. Its marked hit face leaves the marker in place; on an arrow move the marker the rolled distance in that direction.

**Result** — The marker can cross walls, floors and other impassable terrain regardless of the user’s position. If it leaves the battlefield the attack has no effect. Otherwise at the start of the current round’s final phase, before its first step, the weapon hits each unit then touched by the marker.

**Exceptions and limits**

- The replacement method is specified for an unseen target. Its permissive placement and traversal differ from ordinary circular scatter.

**Related rules** — [Area marker](appendix-a-glossary.md#t.area_marker) · [Read a directional die](01-battle.md#m.dice_direction) · [Read separate or summed six-sided dice](01-battle.md#m.dice_read_expression) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Advance the round](01-battle.md#m.round_order)

<a id="m.property_deliver_consumable"></a>

#### Apply a carried consumable effect on a qualifying hit

`m.property_deliver_consumable` · Source p. 85

**When** — When declaring the use of a profile with this delivery property, and when resolving its wound step.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Friendly units are ineligible.

**Choice** — Declare a consumable that the user has equipped; firing does not spend a dose. If the profile also has a qualifying direct-injury or gas property, that property may be used instead.

**Check** — For the declared consumable, replace the wound roll with one D6. It takes effect if the die meets or exceeds target resistance or shows a natural 6.

**Result** — On success apply the selected effect to the target as if the target had taken a dose. On failure that effect does nothing.

**Related rules** — [Consumable charge](appendix-a-glossary.md#t.consumable_charge) · [Resistance](appendix-a-glossary.md#t.resistance) · [Apply one temporary effect](01-battle.md#m.consumable_use) · [Test overlapping temporary effects](01-battle.md#m.consumable_overlap) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition)

<a id="m.profile_independent_supply"></a>

#### Track two independent supplies

`m.profile_independent_supply` · Source pp. 44, 85

**When** — When firing or checking supply for a dual-component item  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The host carries the two-component property.

**Choice** — Select one of its two profiles for this attack.

**Check** — For a supply check roll twice and keep the worse result.

**Result** — Apply depletion to that component. The other component remains usable if its separate supply permits.

**Exceptions and limits**

- This property overrides ordinary item-wide depletion.

**Related rules** — [Item modes](appendix-a-glossary.md#r.item_modes) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Test item supply](01-battle.md#m.supply_check)

<a id="m.property_unstable_on_hit"></a>

#### Test resolve against a condition-causing hit

`m.property_unstable_on_hit` · Source pp. 22, 86

**When** — When a unit is hit by an attack carrying the destabilizing property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — The struck unit tests resolve.

**Result** — On failure apply the unstable condition. A pass avoids that condition.

**Related rules** — [Resolve](appendix-a-glossary.md#t.resolve) · [Unstable control](appendix-a-glossary.md#t.unstable) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve unstable control](01-battle.md#m.unstable_activation)

<a id="m.property_special_target_damage"></a>

#### Resolve the anti-vegetation profile against two special target types

`m.property_special_target_damage` · Source pp. 39, 86, 408

**When** — When this profile hits a qualifying vegetation feature or a unit of the specified resilient environmental type.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — A qualifying vegetation feature immediately takes D3 damage. A unit of the specified environmental type loses one reserve point and is removed if its injury die gives a casualty-removal result.

**Qualified ruling · exceptions and limits**

- The latter type ordinarily converts removal into incapacitation; this hit expressly removes it on that injury result. The optional vegetation destruction rule ordinarily restricts damaging profiles. This profile instead explicitly assigns D3 damage to the feature but does not give a conversion between that damage and the optional destruction-marker count.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Injury die](appendix-a-glossary.md#t.injury_die) · [Optionally remove a damaged grove](01-battle.md#m.terrain_grove_clearance) · [Generate a three-value result](01-battle.md#m.dice_three) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.property_contact_scenery_throw"></a>

#### Use a thrown item for one contact attack against a scenery target

`m.property_contact_scenery_throw` · Source p. 86

**When** — When making contact attacks against a scenery target.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has a thrown item carrying this contact-scenery property.

**Choice** — Elect to use the item for this attack.

**Result** — Replace the normal attack-dice allowance with one attack against the selected scenery. It hits automatically.

**Exceptions and limits**

- Locked doors and destructible scenario objectives are eligible examples.

**Related rules** — [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Resolve a limited throwing profile](01-battle.md#m.profile_throw_range)

<a id="m.property_auxiliary_item"></a>

#### Use an auxiliary attack item and track its separate carrying limit

`m.property_auxiliary_item` · Source p. 86

**When** — When equipping the unit or using this auxiliary profile with another contact item or sidearm.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Use it alongside another contact item or sidearm to gain an additional shot or an additional contact attack.

**Result** — Exclude items with this property from the ordinary carried-weapon count. The unit may carry at most ten items with this property.

**Exceptions and limits**

- The inventory limit does not state that the bearer can combine ten auxiliary attacks in one action.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Declared ranged attack](appendix-a-glossary.md#t.shot) · [Allocate attack dice](01-battle.md#m.contact_dice)

<a id="m.reaction_equipment_trait"></a>

#### Limit a recipient’s reaction equipment

`m.reaction_equipment_trait` · Source pp. 45, 86, 91

**When** — When an attack with this property rolls its qualifying natural hit face.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack uses a profile with the reaction-equipment restriction.

**Check** — The ordinary trigger face is a natural 6.

**Result** — For its reaction attacks during this combat the recipient must use its unarmed attack profile.

**Exceptions and limits**

- A compatible skill improves the threshold for an item that already carries this property.

| Field | Value |
| --- | --- |
| natural trigger faces | 6 |


**Related rules** — [Return contact attacks](01-battle.md#m.contact_reaction) · [Select contact attacks](01-battle.md#m.contact_select) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

<a id="m.property_pull_after_hit"></a>

#### Pull a surviving recipient after resolving an attack

`m.property_pull_after_hit` · Source pp. 86–87

**When** — After resolving this profile’s attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The chosen recipient was hit and has not been removed as a casualty.

**Choice** — The attacker may attempt to pull the recipient.

**Check** — Roll D6; on a result at least equal to the recipient’s strength, roll D3 for the pull distance in inches.

**Result** — Move the recipient straight toward the attacker, stopping at any terrain it hits. On contact with a unit other than the attacker, move both units the remaining distance toward the attacker.

**Exceptions and limits**

- If the profile also penetrated through multiple recipients, only the last unit hit can be pulled. A failed test gives no movement.

**Related rules** — [Strength](appendix-a-glossary.md#t.strength) · [Position](appendix-a-glossary.md#t.position) · [Generate a three-value result](01-battle.md#m.dice_three) · [Move directly toward or away](01-battle.md#m.directed_move)

<a id="m.property_entangle_response"></a>

#### Prevent deflection and penalize a restrained reaction

`m.property_entangle_response` · Source p. 86

**When** — When a contact hit comes from this profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Read the unmodified hit face.

**Result** — The opposing unit cannot cancel this hit by the defensive reroll property. On a natural 6, apply an additional −2 to the hit rolls of any reaction attacks made by that target.

**Related rules** — [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Read the unmodified die face](01-battle.md#m.dice_natural_face) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Resolve a contact hit](01-battle.md#m.contact_hit)

<a id="m.property_panic_instead_of_injury"></a>

#### Exchange an injury roll for a panic test

`m.property_panic_instead_of_injury` · Source pp. 48, 86

**When** — When an attack from this profile would make an injury roll.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack has reached the injury step.

**Check** — Make the target’s panic test with a −2 modifier and its normal bonuses for nearby eligible allies. Apply any immunity to panic tests.

**Result** — Instead of rolling injury dice, immediately apply panic and the compulsory shelter movement on failure. Passing avoids this panic effect.

**Related rules** — [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger) · [Make a compulsory cover move](01-battle.md#m.panic_move) · [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Injury die](appendix-a-glossary.md#t.injury_die)

<a id="m.profile_direct_condition"></a>

#### Resolve a direct injury profile

`m.profile_direct_condition` · Source pp. 47, 48, 86

**When** — When a hit has the property that bypasses protection and suppression  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recipient is a unit susceptible to this direct-injury property.

**Check** — Roll D6 against the target’s resistance. A roll at least equal to resistance, or an unmodified 6, succeeds.

**Result** — On success roll for injury directly, preserving the target’s reserve. On failure end the hit. Skip suppression, the ordinary wound check and the save.

**Exceptions and limits**

- If the profile replaces injury with panic, take the modified panic test only when the resistance roll would cause an injury.
- The optional clarification resolves an attack on an inorganic target using the ordinary wound procedure.

**Compilation interpretation** — Against an inorganic target, such as a door, use the ordinary wound check with the attack profile’s strength in place of the direct-injury check.

**Related rules** — [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply a direct injury](01-battle.md#m.impact_direct_injury) · [Exchange an injury roll for a panic test](01-battle.md#m.property_panic_instead_of_injury)

<a id="m.property_strength_area"></a>

#### Test strength in place of a wound roll and slow traversal of the marker

`m.property_strength_area` · Source p. 86

**When** — When a profile with this property catches a unit in its circular area, then during the remainder of that round.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use this property for every affected model.

**Check** — Replace the ordinary wound roll with a D6 test for each unit against that unit’s strength. A result at or below strength passes, except that 6 always fails.

**Result** — Leave the resolved marker in place after firing. For the rest of this round, spend 2 inches of movement for each inch travelled through that footprint. Remove the marker in the final phase.

**Qualified ruling · exceptions and limits**

- The entry specifies which strength check passes or fails but does not explicitly spell out the subsequent wound consequence of each outcome. Preserve the distinction between this test and an attacker’s ordinary wound roll.

**Related rules** — [Strength](appendix-a-glossary.md#t.strength) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Move along a path](01-battle.md#m.ordinary_move)

<a id="m.profile_throw_range"></a>

#### Resolve a limited throwing profile

`m.profile_throw_range` · Source pp. 63, 86, 88, 313

**When** — When taking an ordinary ranged action with the throwing property  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Use the unit’s strength rating times the profile’s factor in inches as long range. There is no short band.

**Result** — Resolve the attack without a supply die. Immediately afterward make a supply check. On failure this unit loses use of this item type for the rest of the battle and cannot reload it.

**Exceptions and limits**

- The designated cache event permits failed supply checks to be rerolled and permits these items to be reloaded like other weapons on failure.
- The single-use property exhausts its profile automatically. Its once-per-game limit still applies during the cache event.

**Related rules** — [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Determine range band](01-battle.md#m.shot_range) · [Roll the supply die](01-battle.md#m.shot_supply) · [Test item supply](01-battle.md#m.supply_check) · [Exhaust a one-use attack item after use](01-battle.md#m.profile_single_use) · [Search for containers and preserve ammunition](04-moderated-play.md#m.field_event_cache)

<a id="m.profile_coating_condition"></a>

#### Apply a temporary movement and ignition penalty

`m.profile_coating_condition` · Source p. 87

**When** — When a unit is hit by this coating profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Mark the hit unit. While marked, subtract 1 from its movement allowance, with a minimum of 1, omit the D3 extra charge distance, and subtract 1 from its reflex-check roll. A hit with the burning property ignites it on 2+ instead of 4+. Remove the mark during the final phase or sooner if a burning-property hit sets it alight.

**Related rules** — [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Reflex](appendix-a-glossary.md#t.reflex) · [Close into contact](01-battle.md#m.charge_in) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Condition](appendix-a-glossary.md#t.condition)

<a id="m.profile_ability_defense_bypass"></a>

#### Bypass ability-granted saves and double damage against ability users

`m.profile_ability_defense_bypass` · Source p. 87

**When** — When resolving a hit from this profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Ignore any save that an ability grants the target. Against an ability user, double the profile’s damage.

**Related rules** — [Ability user](appendix-a-glossary.md#t.ability_user) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve one protection check](01-battle.md#m.impact_save) · [Apply numeric damage](01-battle.md#m.impact_damage)

<a id="m.profile_continue_hit_line"></a>

#### Continue a successful hit along a line of further recipients

`m.profile_continue_hit_line` · Source p. 87

**When** — After this profile hits, wounds and the recipient fails its save or makes none.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Extend a line through the recipient away from the attacker. Among units within 1 inch of the line and within the profile’s long range, use the one nearest to the recipient as the candidate. Roll one D6.

**Result** — At 3+ resolve another attack against this candidate, reducing the previous attack strength by 1. Repeat after another unsaved wound if a further candidate qualifies. Stop if strength reaches zero, no candidate remains or the continuation roll fails.

**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Range band](appendix-a-glossary.md#t.range_band) · [Strength](appendix-a-glossary.md#t.strength) · [Position](appendix-a-glossary.md#t.position)

<a id="m.impact_displacement_trait"></a>

#### Move a recipient on a qualifying impact

`m.impact_displacement_trait` · Source pp. 7, 87, 91

**When** — Immediately on a qualifying hit with the displacement property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack profile carries the effect.

**Check** — Compare the hit roll with the target’s strength. For a circular area attack roll a separate D6 per recipient and compare that instead.

**Result** — At or above the target’s strength move the recipient 1 inch directly away from the attacker, or from the area centre for a circular attack. If impassable terrain or another unit prevents the full movement, move as far as possible and add 1 to this attack’s damage.

**Exceptions and limits**

- If base centre and area centre coincide, use a random direction. A contact attacker may follow directly to stay in contact unless the attack crossed a barricade. If any part of the displaced base crosses a platform edge, a successful reflex check stops it at the edge and a failure causes a fall.

| Field | Value |
| --- | --- |
| displacement in | 1 |
| blocked damage bonus | 1 |
| area test die sides | 6 |


**Related rules** — [Resolve a contact hit](01-battle.md#m.contact_hit) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Strength](appendix-a-glossary.md#t.strength) · [Damage](appendix-a-glossary.md#t.damage)

<a id="m.profile_zero_reserve_casualty"></a>

#### Convert injury dice to automatic removals at zero reserve

`m.profile_zero_reserve_casualty` · Source pp. 87–88

**When** — When this profile’s successful wound reduces the recipient’s reserve to zero.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — For the short-range version, apply this conversion only in the short band. For the unrestricted version, apply it at any qualifying range. Treat each injury die this event would generate as a removal result without rolling it.

**Exceptions and limits**

- The trigger is the reduction to zero. The text does not state a new trigger for a recipient that was already at zero.

**Related rules** — [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Range band](appendix-a-glossary.md#t.range_band) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

<a id="m.profile_paired_contact_rating"></a>

#### Apply paired contact equipment to attack count

`m.profile_paired_contact_rating` · Source pp. 45, 87

**When** — When calculating the contact dice of a unit equipped with this paired profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Treat the bearer as carrying two contact-trait items for the dual-item attack-die bonus. On a charge, double the bearer’s attack rating before adding the applicable extra dice.

**Related rules** — [Trait](appendix-a-glossary.md#t.trait) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Close into contact](01-battle.md#m.charge_in)

<a id="m.contact_deflection_trait"></a>

#### Reroll a successful opposing contact hit

`m.contact_deflection_trait` · Source pp. 10, 86, 87, 91

**When** — After a contact attack against a defender with a deflection item or the deflection skill.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The opposing attack has at least one eligible hit.

**Choice** — Require its attacker to reroll distinct successful hit dice.

**Result** — One deflection item permits one hit reroll. Two such items permit two. Use the replacement faces when resolving the attack.

**Exceptions and limits**

- An entangling hit prohibits this reroll. A powered-profile hit may only be deflected by an opposing powered profile. A hit die cannot be rerolled twice.
- A defender with the deflection skill can reroll one additional eligible hit, even when carrying no deflection items.

| Field | Value |
| --- | --- |
| rerolls by equipped items | 1 = 1 · 2 = 2 |


**Related rules** — [Replace a permitted roll](01-battle.md#m.reroll) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

<a id="m.automatic_reload"></a>

#### Restore supply without testing

`m.automatic_reload` · Source p. 87

**When** — When reloading an item with the abundant-supply trait.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Restore its supply automatically for the usual reload action cost. Depletion checks during attacks still apply.

**Related rules** — [Restore a depleted item](01-battle.md#m.supply_reload) · [Test item supply](01-battle.md#m.supply_check)

<a id="m.profile_powered_contact_hit"></a>

#### Restrict deflection and increase damage on a hit roll of six

`m.profile_powered_contact_hit` · Source p. 87

**When** — When resolving an attack made with the powered profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Only an opposing powered item can deflect this attack. If the hit roll is 6, add 1 to the attack’s damage and disallow any save.

**Exceptions and limits**

- This clause specifies a hit roll of 6; it does not use the unmodified-face qualifier printed for several other traits.

**Related rules** — [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Resolve one protection check](01-battle.md#m.impact_save) · [Damage](appendix-a-glossary.md#t.damage)

<a id="m.upgrade_injury_face"></a>

#### Upgrade a single injury die

`m.upgrade_injury_face` · Source p. 87

**When** — After an injury roll for an attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attack used a profile with this property.

**Choice** — The attacker may roll for an upgrade.

**Check** — Roll D6. Succeed on a natural 6 or a result at least equal to the target’s resistance.

**Result** — On success the attacker may change one minor injury die to incapacitation.

**Related rules** — [Resolve each injury face](01-battle.md#m.injury_outcome) · [Resistance](appendix-a-glossary.md#t.resistance)

<a id="m.profile_posthit_minor_injury"></a>

#### Check an additional injury after hit resolution

`m.profile_posthit_minor_injury` · Source p. 88

**When** — After resolving the successful hit or hits this profile inflicted on a recipient.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll an additional D6.

**Result** — On 4+ give the recipient one minor injury in addition to the attack’s ordinary effects.

**Qualified ruling · exceptions and limits**

- The text specifies one extra die after successful hits against a recipient. It does not spell out a per-hit check count for a multi-hit attack.

**Compilation interpretation** — Make the additional minor-injury check after resolving the hit, whatever outcome the hit produced.

**Related rules** — [Resolve each injury face](01-battle.md#m.injury_outcome) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Resistance](appendix-a-glossary.md#t.resistance) · [Apply numeric damage](01-battle.md#m.impact_damage)

<a id="m.shot_variable_hits"></a>

#### Determine variable hit count

`m.shot_variable_hits` · Source pp. 44, 88

**When** — When a profile has a variable-hit rating  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Roll one or more supply dice, up to the rating.

**Check** — Sum their hit symbols on a successful hit roll. Check supply separately for each alert.

**Result** — Produce the resulting number of hits. Any failed supply check depletes the item. Two or more failures also disable the item for the rest of this battle.

**Related rules** — [Supply die](appendix-a-glossary.md#t.supply_die) · [Roll the supply die](01-battle.md#m.shot_supply) · [Test item supply](01-battle.md#m.supply_check) · [Distribute variable hits](01-battle.md#m.shot_split)

<a id="m.shot_split"></a>

#### Distribute variable hits

`m.shot_split` · Source pp. 88, 95

**When** — After a variable-hit attack scores multiple hits, before any wound checks  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Keep the first hit on the declared target. Assign each remaining hit to that target or to another eligible unit within 3 inches of it.

**Result** — Lock all allocations before resolving the hits.

**Exceptions and limits**

- Additional recipients must be in range and sight and no harder to hit than the initial recipient.
- For a qualifying critical hit from the first-hit damage skill, double damage only on the first hit assigned to the original recipient.

**Related rules** — [Shot impacts](appendix-a-glossary.md#r.shot_impacts) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit)

<a id="m.random_visible_recipient"></a>

#### Randomize the attack recipient

`m.random_visible_recipient` · Source p. 88

**When** — Before attacking with the affected item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The profile requires random targeting.

**Check** — Randomly select among all eligible units within the attacker’s line of sight.

**Result** — Use the selected recipient in place of ordinary target priority.

**Related rules** — [Determine visibility](01-battle.md#m.shot_sight) · [Select the target by priority](01-battle.md#m.shot_priority)

<a id="m.profile_six_wound_damage"></a>

#### Increase damage on an unmodified wound roll of six

`m.profile_six_wound_damage` · Source p. 88

**When** — When this profile’s wound die shows an unmodified 6.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Increase the damage of that attack by 1.

**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Damage](appendix-a-glossary.md#t.damage) · [Apply numeric damage](01-battle.md#m.impact_damage)

<a id="m.profile_random_wound_count"></a>

#### Generate a random number of wound checks from a hit

`m.profile_random_wound_count` · Source p. 88

**When** — When this profile hits the target.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll one D6 to determine how many wound checks to make.

**Result** — Use that many wound rolls in place of the ordinary single wound roll.

**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Hit](appendix-a-glossary.md#t.impact)

<a id="m.profile_forced_suppression"></a>

#### Override suppression avoidance and prevent saves on a wound face

`m.profile_forced_suppression` · Source p. 88

**When** — When a target is hit by this profile, and when resolving its wound die.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — A hit suppresses an upright, unengaged target even if its ability normally prevents ranged-hit suppression. Independently, an unmodified wound roll of 6 prevents every save against that attack.

**Related rules** — [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.profile_shield_disruption"></a>

#### Bypass a directional shield and weaken field protection

`m.profile_shield_disruption` · Source p. 88

**When** — When resolving this profile against shield protection.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — If a wounded recipient uses a field save, roll two dice for it and use the lower one.

**Result** — Disregard the effects of the directional protective-shield trait. Apply the field’s normal save threshold to the lower die if a field check is made.

**Related rules** — [Choose alternate field protection](01-battle.md#m.field_select) · [Resolve one protection check](01-battle.md#m.impact_save) · [Field device](appendix-a-glossary.md#t.field_device) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Modify armour protection against an attack from the front](01-battle.md#m.property_frontal_protection)

<a id="m.profile_automatic_wound_on_hit"></a>

#### Automatically wound on an unmodified hit roll of six

`m.profile_automatic_wound_on_hit` · Source p. 88

**When** — When a hit die for this profile shows a natural 6.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Treat the wound check as passed without rolling a wound die. Continue through any permitted save and damage.

**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Activate a charging platform](01-battle.md#m.terrain_platform_charge)

<a id="m.profile_six_wound_penetration"></a>

#### Double penetration on an unmodified wound roll of six

`m.profile_six_wound_penetration` · Source p. 88

**When** — When the wound die for this profile shows a natural 6.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Double the profile’s penetration modifier for this attack.

**Related rules** — [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resolve one protection check](01-battle.md#m.impact_save) · [Penetration](appendix-a-glossary.md#t.penetration)

<a id="m.profile_single_contact_attack"></a>

#### Limit a dual-use profile to one contact attack

`m.profile_single_contact_attack` · Source p. 88

**When** — When using an item with the dual-use sidearm property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The item has this property.

**Choice** — Use the profile for a ranged attack or a single attack in contact.

**Result** — Apply its range-band accuracy bonus for ranged use only. Omit that bonus when spending its single contact attack.

**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Determine range band](01-battle.md#m.shot_range)

<a id="m.profile_single_use"></a>

#### Exhaust a one-use attack item after use

`m.profile_single_use` · Source p. 88

**When** — Whenever the bearer uses this one-use profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Count the use as an automatic failed supply check. The item may be used only once during this battle. Omit the supply die for this use unless the profile also uses variable-hit dice.

**Related rules** — [Roll the supply die](01-battle.md#m.shot_supply) · [Test item supply](01-battle.md#m.supply_check) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Depleted item](appendix-a-glossary.md#t.depleted)

<a id="m.profile_sight_blocking_cloud"></a>

#### Create and clear a three-dimensional sight obstruction

`m.profile_sight_blocking_cloud` · Source p. 88

**When** — When this profile reaches its resolved impact point.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Place a marker at the impact point instead of hitting units. The obstruction extends 2½ inches from the marker’s centre and extends vertically as well as horizontally. It blocks sight and attacks into, through or out of it. Movement through the area is permitted. During the final phase roll a D6: remove the marker on 1–4; otherwise leave it.

**Exceptions and limits**

- This profile inflicts no wounds and causes no suppression. Equipment with a specific permission to see and attack through the obstruction can override it.

**Related rules** — [Determine visibility](01-battle.md#m.shot_sight) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Move along a path](01-battle.md#m.ordinary_move)

<a id="m.profile_reserve_bypassing_injury"></a>

#### Replace the normal wound check with a direct injury check

`m.profile_reserve_bypassing_injury` · Source pp. 47, 48, 89

**When** — When a hit made with this profile reaches the wound step.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Roll one D6. A result at least equal to the target’s resistance or an unmodified 6 qualifies for an injury roll. Otherwise the hit causes no injury.

**Result** — Resolve any ordinary permitted save before rolling injury for a dash-damage profile. Apply any resulting injury without reducing the recipient’s reserve points.

**Exceptions and limits**

- This property omits the wound check. Unlike the other direct-injury profile that expressly suppresses saves and ordinary pinning, it contains no such exclusions.

**Compilation interpretation** — The note permits an armoured target to save after an incapacitation or removal result; success cancels that result. Reserve points remain intact even if the target is incapacitated. Against an inorganic object such as a door, resolve an ordinary wound check using the profile’s strength. The note’s save timing differs from the ordinary pre-injury procedure on Source p. 47.

**Related rules** — [Resistance](appendix-a-glossary.md#t.resistance) · [Apply a direct injury](01-battle.md#m.impact_direct_injury) · [Resolve one protection check](01-battle.md#m.impact_save) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.profile_overheat_supply_alert"></a>

#### Test the attacker for removal on a supply alert

`m.profile_overheat_supply_alert` · Source p. 89

**When** — When the supply symbol appears on the variable firepower die for an attack using this profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Make the required supply check and roll an additional D6 for overload.

**Result** — On 1–3 remove the attacker as a casualty. Resolve the attack against its target even if the attacker was removed. On 4–6 the extra die causes no removal.

**Related rules** — [Roll the supply die](01-battle.md#m.shot_supply) · [Test item supply](01-battle.md#m.supply_check) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Casualty removal](appendix-a-glossary.md#t.casualty)

<a id="m.profile_cumbersome_use"></a>

#### Apply the two-slot shooting cost and contact-item limit

`m.profile_cumbersome_use` · Source p. 89

**When** — When firing with this profile or choosing items during contact attacks.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — A shot using this item consumes both action slots. When the item has the contact trait as well, using it for contact attacks occupies both hands and excludes using another item at the same time.

**Exceptions and limits**

- A qualifying attachment or skill may change a particular restriction as specified. Ignoring one restriction does not by itself remove the trait.

**Related rules** — [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Select contact attacks](01-battle.md#m.contact_select) · [Double action](appendix-a-glossary.md#t.double_action) · [Reduce a heavy item’s action cost](01-battle.md#m.attachment_cost_reduction) · [Change wielding capacity for a cumbersome item](01-battle.md#m.skill_heavy_grip) · [Change the shot action class](01-battle.md#m.skill_repeat_shot)

<a id="m.binding_recovery"></a>

#### Resolve recovery while bound

`m.binding_recovery` · Source pp. 16, 49, 89

**When** — When resolving end-of-round recovery for a bound unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Check** — Resolve the selected injury die for recovery.

**Result** — On a minor result apply the ordinary minor recovery effect and remove binding. A severe result leaves binding in place. A removal result takes the unit off the board. In campaign play apply the fixed 12–26 persistent-injury outcome for that removal, instead of rolling on the table.

**Related rules** — [Condition](appendix-a-glossary.md#t.condition) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Binding condition](appendix-a-glossary.md#t.binding_condition)

<a id="m.binding_wrap"></a>

#### Resolve binding at battle end

`m.binding_wrap` · Source pp. 16, 89

**When** — At battle end and in the following campaign custody determination.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An opposing unit is still bound at battle end.

**Result** — It recovers automatically at battle end and avoids the ordinary end-of-battle injury removal check. When checking custody, add 1 per enemy unit still bound at battle end and include those units among the potential captives.

**Related rules** — [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Check for a captive](03-campaigns.md#m.custody_check) · [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order) · [Condition](appendix-a-glossary.md#t.condition) · [Binding condition](appendix-a-glossary.md#t.binding_condition)

**Procedures specified elsewhere**

[Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) · [Check for alarm after a ranged attack](06-encounters.md#m.alarm_noise) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Place and expire an illumination area](06-encounters.md#m.dark_light_area) · [Remove a failed special supply profile](01-battle.md#m.profile_expendable_stock) · [Resolve sensory disruption](01-battle.md#m.flash_effect) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Select contact attacks](01-battle.md#m.contact_select) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Test to clear the burning marker](01-battle.md#m.burn_condition_clear) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction)

<a id="topic-90"></a>

## Skill groups

When a unit gains a skill, first establish the groups it may use and how the entry is selected. A granted skill changes only the actions, tests or timing windows in its own specification.

### Specification

<a id="m.skill_access_draw"></a>

#### Determine a newly acquired skill

`m.skill_access_draw` · Source pp. 90, 116, 144, 170, 205

**When** — When an improvement or profile gives a new skill.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — For a chosen skill select from the permitted group. For a random skill declare the permitted group before rolling.

**Check** — Roll D6 against the group’s six entries.

**Result** — Add the acquired skill to the unit. On a duplicate random result, roll again. The two-market and changing-resource procedures also reroll results the unit cannot use.

**Qualified ruling · exceptions and limits**

- Affiliation and role determine access. Commanders have primary access to the command group and deputies have secondary access. Source p. 144 describes eight ordinary groups; the table on both pages also includes two restricted groups. Access to a particular group still depends on the profile and the purchase.
- The patrol commander’s printed matrix lists command as secondary, conflicting with the general primary command access. Both entries apply to that rank and the source gives no precedence.

**Related rules** — [Look up chosen advancement cost and value](03-campaigns.md#m.upgrade_price_table) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Look up patrol skill access by rank](02-rosters.md#m.patrol_skill_matrix)

<a id="m.skill_draw_outcomes"></a>

#### Look up the die face in a standard skill group

`m.skill_draw_outcomes` · Source pp. 90, 94

**When** — After the group has been selected for random skill acquisition and the D6 has been rolled.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The unit has access to the selected group and this acquisition uses a random result.

**Check** — Index the selected group’s six ordered outcomes by the D6 face, starting at 1.

**Result** — Grant the skill represented by the selected cell. Multiple mechanics in one cell are effects of one skill. In the scarcity campaign replace the entire support-group result on faces 2 and 6 with the corresponding alternate result.

**Exceptions and limits**

- These are the eight groups listed in the standard summary. Additional group-specific tables can apply to other eligible units. Use the applicable acquisition procedure for duplicates and unusable results.

Use the [skill lookup tables](appendix-b-lookups.md#skills).

**Related rules** — [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_keep_fall_posture"></a>

#### Remain upright after a fall

`m.skill_keep_fall_posture` · Source p. 90

**When** — After resolving the bearer’s fall.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The fall neither removed nor incapacitated the unit.

**Check** — Test reflex.

**Result** — A success leaves the unit upright. A failure allows the ordinary suppression from the fall.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Resolve a fall](01-battle.md#m.fall) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Reflex](appendix-a-glossary.md#t.reflex)

<a id="m.skill_reduce_fall_distance"></a>

#### Reduce effective descent height

`m.skill_reduce_fall_distance` · Source p. 90

**When** — When measuring a fall or a jump down.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer falls or jumps from a ledge.

**Result** — Halve the vertical distance and round upward to a whole inch before resolving the descent.

| Field | Value |
| --- | --- |
| divisor | 2 |
| rounding | ceiling |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Resolve a fall](01-battle.md#m.fall) · [Jump to a lower level](01-battle.md#m.jump_down)

<a id="m.skill_climb"></a>

#### Remove ordinary climb surcharge

`m.skill_climb` · Source p. 90

**When** — When a unit with this climbing skill uses a vertical route.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Result** — Use the ladder rate on ordinary climbs as well.

**Related rules** — [Change elevation](01-battle.md#m.climb) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_avoid_wound"></a>

#### Avoid a wound or move clear of an area

`m.skill_avoid_wound` · Source p. 90

**When** — On suffering a wound from a ranged or contact attack, before the save. The area branch rechecks whether the unit is hit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The recipient has this avoidance skill.

**Choice** — For a successful area check, choose a legal move of up to 2 inches before checking the marker again.

**Check** — Roll D6. Only a 6 activates the benefit.

**Result** — For an ordinary attack, success cancels its remaining effects. On failure continue with protection or the wound as applicable.

**Exceptions and limits**

- For circular and tapered area attacks a 6 allows movement and a new coverage check. It does not itself cancel the attack. The move must keep 1 inch of clearance from enemy units.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Area marker](appendix-a-glossary.md#t.area_marker) · [Resolve marker recipients](01-battle.md#m.area_recipients) · [Resolve one protection check](01-battle.md#m.impact_save) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing)

<a id="m.skill_reduce_gap_distance"></a>

#### Discount the measured width of a gap

`m.skill_reduce_gap_distance` · Source p. 90

**When** — When the bearer measures a gap for a leap.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The intended movement crosses a gap.

**Result** — Omit the first two inches when determining its effective width. No reflex test is needed for a gap at most two inches wide. Resolve the other leap requirements as usual.

| Field | Value |
| --- | --- |
| ignored inches | 2 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Cross a gap](01-battle.md#m.cross_gap) · [Measure a distance](01-battle.md#m.distance)

<a id="m.skill_stand_offer"></a>

#### Offer a free stand on activation

`m.skill_stand_offer` · Source pp. 7, 22, 90

**When** — When activating a unit with this skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit is suppressed.

**Choice** — After the check, choose whether to stand.

**Check** — Test reflex on a D6 using applicable modifiers.

**Result** — Success offers the ordinary stand action at zero slot cost. Failure leaves its ordinary one-slot cost in effect.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Reflex](appendix-a-glossary.md#t.reflex) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Stand from suppression](01-battle.md#m.suppressed_stand)

<a id="m.skill_second_move"></a>

#### Extend a repeated move

`m.skill_second_move` · Source p. 90

**When** — When the unit with this skill makes two ordinary moves in one activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Choice** — Choose the longer second move.

**Result** — Double the movement allowance for the second move only.

**Related rules** — [Move along a path](01-battle.md#m.ordinary_move) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_charge_contact_bonus"></a>

#### Enhance a contact item on a charge

`m.skill_charge_contact_bonus` · Source p. 91

**When** — When resolving attacks granted by charging.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The attack uses an item carrying the contact trait.

**Result** — Add one strength to that attack and give its item the displacement-on-hit trait.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Close into contact](01-battle.md#m.charge_in) · [Strength](appendix-a-glossary.md#t.strength) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait)

<a id="m.skill_heavy_grip"></a>

#### Change wielding capacity for a cumbersome item

`m.skill_heavy_grip` · Source p. 91

**When** — When equipping a cumbersome item for use.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer elects to wield it in one hand.

**Choice** — May use one hand.

**Result** — Allow one-handed use. The item continues to occupy two carried-item slots.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Validate carried items](02-rosters.md#m.roster_slot_budget) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.skill_contact_nominated_die"></a>

#### Enhance one designated contact die

`m.skill_contact_nominated_die` · Source pp. 45, 91, 249

**When** — Before rolling a contact attack pool.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The attacking unit has the designated-die skill.

**Choice** — The controller may mark one allocated die before rolling. A die assigned to a sidearm is ineligible.

**Result** — If the marked die hits, add 1 to strength and 1 to damage for that attack. All other dice retain their original profiles.

| Field | Value |
| --- | --- |
| dice nominated | 1 |
| strength bonus | 1 |
| damage bonus | 1 |


**Related rules** — [Allocate attack dice](01-battle.md#m.contact_dice) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Strength](appendix-a-glossary.md#t.strength) · [Damage](appendix-a-glossary.md#t.damage) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_contact_relocate"></a>

#### Relocate an adjacent opponent

`m.skill_contact_relocate` · Source pp. 7, 27, 91

**When** — During an upright engaged unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The actor has the forced-relocation skill. The initiating unit is upright and engaged.

**Choice** — Spend one once-per-activation action. Select an enemy engaged in base contact with the actor, or an incapacitated enemy within 1 inch.

**Check** — The target tests reflex. On failure roll D3 for distance in inches.

**Result** — On failure move the target in a direction the actor chooses. After moving, an initially upright target becomes suppressed. Resolve any collision during this movement. A successful reflex check prevents the displacement.

**Exceptions and limits**

- Ordinary clearance resumes after the forced displacement and its effects. An incapacitated target remains incapacitated unless another effect changes its state.

| Field | Value |
| --- | --- |
| action cost | 1 |
| incapacitated target range in | 1 |
| distance die sides | 3 |


**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Keep clearance from enemies](01-battle.md#m.enemy_spacing) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Once-per-activation action](appendix-a-glossary.md#t.once_action)

<a id="m.skill_relocation_collision"></a>

#### Resolve contact during forced relocation

`m.skill_relocation_collision` · Source pp. 15, 27, 91

**When** — When the selected unit contacts another base or terrain during skill-driven relocation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The relocation skill is moving the unit.

**Result** — Hitting terrain or an upright unit ends the movement. Resolve one hit with strength three and damage one against the moving unit. A struck unit takes a hit with the same profile and receives suppression.

**Qualified ruling · exceptions and limits**

- The stop-and-hit clause specifies an upright struck unit, but the clause affecting the struck unit covers any unit. The text does not settle whether the forced suppression replaces pre-existing severe injury on a prone struck unit.

| Field | Value |
| --- | --- |
| collision strength | 3 |
| collision damage | 1 |


**Related rules** — [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

<a id="m.skill_unarmed_defense"></a>

#### Increase resistance against an unarmed contact attack

`m.skill_unarmed_defense` · Source p. 91

**When** — When another unit resolves an attack against the bearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The attack is unarmed and made in contact.

**Result** — Use resistance plus two for this attack only.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Resistance](appendix-a-glossary.md#t.resistance)

<a id="m.skill_contact_crowd"></a>

#### Ignore crowding and assist while engaged

`m.skill_contact_crowd` · Source pp. 45, 46, 91

**When** — At contact hit resolution involving a unit with this skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The skilled unit is the attacker or a potential helper.

**Result** — Ignore all enemy-interference hit penalties on the skilled unit’s attacks. When aiding a friendly attacker against an enemy it engages, it may supply the ordinary +1 assist despite also engaging other enemies.

**Exceptions and limits**

- Other accuracy modifiers still apply. This grants no additional modifier per enemy engaged.

| Field | Value |
| --- | --- |
| interference modifier per enemy | 0 |
| assist bonus | 1 |


**Related rules** — [Resolve a contact hit](01-battle.md#m.contact_hit) · [Engagement](appendix-a-glossary.md#t.contact) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_reply_to_misses"></a>

#### Add reaction dice for unsuccessful attacks

`m.skill_reply_to_misses` · Source pp. 45, 87, 91

**When** — When rolling the skilled defender’s contact reaction dice.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The defender is eligible to make reaction attacks.

**Check** — Count the original attacker’s contact attacks that failed to hit after any relevant defensive effects.

**Result** — Add one reaction attack die for each such attack. Include attacks that missed originally and those whose successful hit was lost to a defensive effect.

**Qualified ruling · exceptions and limits**

- An attack that hit but failed to wound or was saved still counts as a hit. If the original attacks were divided among multiple targets, the entry does not expressly narrow the count to dice assigned to the reacting unit.

| Field | Value |
| --- | --- |
| extra dice per failed hit | 1 |


**Related rules** — [Allocate attack dice](01-battle.md#m.contact_dice) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_contact_strip_items"></a>

#### Grant a reaction-equipment restriction

`m.skill_contact_strip_items` · Source pp. 86, 91

**When** — When the skilled unit uses an item with the contact property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The attacking unit has the restriction-granting skill.

**Check** — Use a natural hit face of 6 for an item newly gaining the property, or 5–6 if the item already had it.

**Result** — Grant the reaction restriction to the selected contact item. If the final unmodified die shows a qualifying face, the target must make its reactions in this combat unarmed.

**Exceptions and limits**

- The effect does not delete carried equipment or block reactions completely.

| Field | Value |
| --- | --- |
| new property faces | 6 |
| existing property faces | 5, 6 |


**Related rules** — [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Return contact attacks](01-battle.md#m.contact_reaction) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Trait](appendix-a-glossary.md#t.trait)

<a id="m.skill_contact_deflect"></a>

#### Gain an additional defensive hit reroll

`m.skill_contact_deflect` · Source pp. 10, 86, 87, 91

**When** — After an enemy rolls contact hits against the skilled unit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The defender has the hit-deflection skill.

**Choice** — Choose eligible successful enemy hit rolls for the attacker to repeat.

**Result** — With no deflection item, use the ordinary one-hit defensive reroll. If already equipped with at least one such item, increase the normal number of eligible hit rerolls by one.

**Exceptions and limits**

- The ordinary item-specific restrictions on which hits can be rerolled remain. An individual die can only be rerolled once.

| Field | Value |
| --- | --- |
| extra rerolls | 1 |
| unarmed allowance | 1 |


**Related rules** — [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Replace a permitted roll](01-battle.md#m.reroll) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Trait](appendix-a-glossary.md#t.trait)

<a id="m.skill_repeat_contact"></a>

#### Permit repeated contact actions

`m.skill_repeat_contact` · Source p. 91

**When** — When allocating action slots.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The unit is taking its ordinary contact attack action.

**Result** — Classify the contact attack as repeatable at one slot per use.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Select contact attacks](01-battle.md#m.contact_select)

<a id="m.skill_contact_evade_hit"></a>

#### Evade one contact hit from an opponent

`m.skill_contact_evade_hit` · Source pp. 7, 91

**When** — When a contact hit is scored against the skill bearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — An attempt remains against this opponent.

**Choice** — Attempt to evade that hit.

**Check** — Test the defender’s reflex.

**Result** — Success converts this hit to a miss. Failure leaves the hit in place. An attempt uses the allowance even when the test fails.

**Qualified ruling · exceptions and limits**

- Only one attempt applies against multiple attacks by the same enemy. The text names both a round and a combat as the reset interval and does not settle a second combat with that enemy in the same round.

| Field | Value |
| --- | --- |
| attempts per opponent interval | 1 |


**Related rules** — [Resolve a contact hit](01-battle.md#m.contact_hit) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Reflex](appendix-a-glossary.md#t.reflex) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_rear_strength"></a>

#### Improve an attack from outside the target arc

`m.skill_rear_strength` · Source pp. 85, 89, 92

**When** — When the bearer uses a contact-property item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The attacker is outside the target’s forward arc.

**Result** — Give the item the conditional strength bonus for attacking from outside the target arc. Add 1 to the attack strength, or 2 instead if the item already had that property.

**Qualified ruling · exceptions and limits**

- If using the compilation’s optional interpretation, exclude a ranged attack made with an extended-contact item. An attack using that item’s extended engagement reach is a contact attack.

| Field | Value |
| --- | --- |
| new property bonus | 1 |
| existing property bonus | 2 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Forward arc](appendix-a-glossary.md#t.facing_arc) · [Strength](appendix-a-glossary.md#t.strength) · [Trait](appendix-a-glossary.md#t.trait) · [Compare impact strength and resistance](01-battle.md#m.impact_wound) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact)

<a id="m.skill_custody_escape_bonus"></a>

#### Improve an equipped escape attempt

`m.skill_custody_escape_bonus` · Source pp. 76, 92

**When** — After the unit is captured at battle end.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The unit has the specific concealed escape item and elects its escape test.

**Choice** — The controller may add 1 to the escape die.

**Check** — Roll D6 for the item and apply the chosen bonus.

**Result** — On 1–2 stay in custody. On 3–4 escape and roll a persistent injury. On 5–6 escape. A successful escape clears custody and consumes the item.

**Qualified ruling · exceptions and limits**

- The item lists outcomes only through 6. If adding the optional bonus would produce 7, the text does not explicitly assign that total an outcome.

| Field | Value |
| --- | --- |
| optional roll bonus | 1 |
| remains captive | 1, 2 |
| escape with injury | 3, 4 |
| escape | 5, 6 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Check for a captive](03-campaigns.md#m.custody_check) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Custody record](appendix-a-glossary.md#t.custody_record)

<a id="m.skill_retreat_reflex"></a>

#### Improve the bearer’s retreat test

`m.skill_retreat_reflex` · Source pp. 7, 21, 92

**When** — When attempting the ordinary retreat action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer makes the departing unit’s reflex check.

**Check** — Add 2 to the D6 result. An unmodified 1 fails even with this bonus.

**Result** — On a pass apply the ordinary retreat procedure. The bonus belongs to the departing unit rather than opposing reaction checks.

| Field | Value |
| --- | --- |
| roll bonus | 2 |
| automatic failure face | 1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Attempt withdrawal from contact](01-battle.md#m.break_contact) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Reflex](appendix-a-glossary.md#t.reflex)

<a id="m.skill_open_target_penalty"></a>

#### Reduce ranged accuracy against an exposed unit

`m.skill_open_target_penalty` · Source pp. 43, 92

**When** — When an enemy targets the bearer with a ranged attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is upright, free of enemy contact and in the open.

**Result** — At long range subtract 2 from the enemy’s hit roll. Otherwise subtract 1. Apply just the modifier for the current band.

| Field | Value |
| --- | --- |
| long modifier | -2 |
| other band modifier | -1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Cover grade](appendix-a-glossary.md#t.cover_grade) · [Range band](appendix-a-glossary.md#t.range_band) · [Determine range band](01-battle.md#m.shot_range) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

<a id="m.skill_deferred_deployment"></a>

#### Deploy a unit out of sight before round one

`m.skill_deferred_deployment` · Source pp. 10, 11, 92, 252

**When** — When the bearer would deploy at the start of the battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The unit qualifies for initial deployment.

**Choice** — The controller may hold the unit aside until just before the first round.

**Check** — If both participants have units with this skill, roll off for first placement and alternate one unit per placement.

**Result** — At deferred deployment place the unit anywhere on the board invisible to every enemy and more than 6 inches from every enemy.

| Field | Value |
| --- | --- |
| enemy exclusion in | 6 |
| alternating placements | 1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Position](appendix-a-glossary.md#t.position) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Determine visibility](01-battle.md#m.shot_sight)

<a id="m.skill_short_target_only"></a>

#### Restrict targeting of a prone unit

`m.skill_short_target_only` · Source p. 92

**When** — When an opponent selects this unit as a ranged target.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The unit is prone and the item has a short range band.

**Result** — Block targeting beyond the short band. An item without a short band bypasses this restriction. Other targeting restrictions still apply.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Exclude a prone unit in cover](01-battle.md#m.shot_hidden) · [Determine range band](01-battle.md#m.shot_range) · [Prone](appendix-a-glossary.md#t.prone)

<a id="m.skill_interrupt_visible_action"></a>

#### Interrupt a declared enemy action with one shot

`m.skill_interrupt_visible_action` · Source pp. 21, 43, 92

**When** — Immediately after a visible enemy declares an action and before it performs that action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is upright, free of contact and ready.

**Choice** — Spend the bearer’s readiness to interrupt.

**Result** — Immediately make an ordinary one-slot shooting action against the declaring enemy. If this makes that enemy suppressed or severely injured, end its activation before the interrupted action occurs. Otherwise the interruption itself does not cancel the action.

| Field | Value |
| --- | --- |
| readiness spent | 1 |
| immediate shots | 1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Readiness](appendix-a-glossary.md#t.readiness) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Activation](appendix-a-glossary.md#t.activation)

<a id="m.skill_charge_extra_die"></a>

#### Add a contact die after charging

`m.skill_charge_extra_die` · Source p. 92

**When** — When assembling the dice for contact attacks granted by a charge.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The contact attack is part of the charge.

**Result** — Add one attack die to the pool in addition to the ordinary charge bonus.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Close into contact](01-battle.md#m.charge_in) · [Allocate attack dice](01-battle.md#m.contact_dice)

<a id="m.skill_charge_gate"></a>

#### Require resolve before charging this unit

`m.skill_charge_gate` · Source p. 92

**When** — Before an enemy starts a charge that would make a contact attack against the bearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The proposed charge would produce such an attack.

**Check** — Test the opposing unit’s resolve.

**Result** — Failure prevents all movement on the charge and ends the charger’s activation immediately. Success permits normal charge resolution.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Close into contact](01-battle.md#m.charge_in) · [Resolve](appendix-a-glossary.md#t.resolve) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.skill_long_followup"></a>

#### Extend a contact follow-up move

`m.skill_long_followup` · Source pp. 92, 250

**When** — When choosing movement after a contact exchange.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The ordinary follow-up move is available and chosen.

**Result** — Set the maximum follow-up distance to four inches.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Take a free contact follow-up](01-battle.md#m.contact_followup)

<a id="m.skill_waive_suppression"></a>

#### Permit a unit to decline suppression

`m.skill_waive_suppression` · Source p. 92

**When** — When the bearer is hit by a ranged attack.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill.

**Choice** — If the check passes and the hit would suppress the bearer, it may decline suppression.

**Check** — Test composure for the bearer.

**Result** — Resolve all other consequences of the hit. If the bearer declines suppression, keep its current posture.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Composure](appendix-a-glossary.md#t.composure) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.skill_reduce_injury_pool"></a>

#### Change the injury dice rolled for this unit

`m.skill_reduce_injury_pool` · Source pp. 47, 92

**When** — When making an injury roll for the bearer.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill.

**Choice** — Against damage 1 the bearer’s controller chooses which of two dice to discard.

**Result** — For a damage-1 attack roll two injury dice and apply the die the defending unit’s controller retains. For another injury roll, roll one fewer injury die than usual.

**Exceptions and limits**

- The general reduction has no stated minimum pool size. The damage-1 exception applies only to an attack of that damage rating.

| Field | Value |
| --- | --- |
| single damage | 1 |
| single damage dice | 2 |
| single damage discard | 1 |
| other damage dice adjustment | -1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Injury die](appendix-a-glossary.md#t.injury_die) · [Damage](appendix-a-glossary.md#t.damage) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.skill_prepare_recovery"></a>

#### Remove one prior minor injury or improve recovery

`m.skill_prepare_recovery` · Source pp. 47, 49, 92

**When** — Immediately before this unit’s final-phase recovery test.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is about to make the test.

**Choice** — If the successful effect grants an extra die, the controller chooses one die to discard.

**Check** — Roll D6. A result of 4 or more activates the effect.

**Result** — On success with at least one prior minor injury, remove one of those injuries and reverse its resistance penalty. On success with no prior minor injury, add one recovery die and discard one die from the rolled pool. Resolve recovery with the usual single retained outcome. On 1–3 make the ordinary recovery test unchanged.

| Field | Value |
| --- | --- |
| trigger min | 4 |
| minor injuries removed | 1 |
| extra dice | 1 |
| discard | 1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Resistance](appendix-a-glossary.md#t.resistance) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Apply the selected recovery face](01-battle.md#m.recovery_outcome)

<a id="m.skill_group_capacity"></a>

#### Increase group activation capacity

`m.skill_group_capacity` · Source p. 93

**When** — When a unit initiates a group activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The initiator can already lead a group.

**Result** — Increase its limit of additional participants by one. The normal readiness, distance and nomination rules still apply.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Nominate a command group](01-battle.md#m.group_nominate)

<a id="m.skill_composure_rescue"></a>

#### Replace a nearby failed composure result

`m.skill_composure_rescue` · Source p. 93

**When** — After a friendly unit within six inches fails a composure check.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The failing unit is friendly and within the required distance.

**Check** — Test command for the skill bearer.

**Result** — If the bearer passes its command check, count the ally’s failed result as a success.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Command](appendix-a-glossary.md#t.command) · [Composure](appendix-a-glossary.md#t.composure)

<a id="m.skill_side_morale_bonus"></a>

#### Reduce the side morale total

`m.skill_side_morale_bonus` · Source p. 93

**When** — When this side rolls for collective morale.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is on the board and is not incapacitated.

**Result** — Subtract one from the rolled morale total. Compare the adjusted total with the starting crew size.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Test collective morale](01-battle.md#m.side_morale_test) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

<a id="m.skill_nearby_experience"></a>

#### Increase another unit’s experience award

`m.skill_nearby_experience` · Source p. 93

**When** — Each time a different friendly unit within six inches earns one experience point.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The gain belongs to another friendly unit within range.

**Check** — Test command for the bearer.

**Result** — On success give the recipient two points for this award. On failure award one as usual.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Command](appendix-a-glossary.md#t.command) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.skill_rally_nearby"></a>

#### Rally nearby panicked allies

`m.skill_rally_nearby` · Source p. 93

**When** — At the end of this unit’s activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is upright and free.

**Choice** — May attempt the command check.

**Check** — Test command.

**Result** — On a pass clear panic on every friendly panicked unit within six inches immediately.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Panic](appendix-a-glossary.md#t.withdrawal_condition) · [Command](appendix-a-glossary.md#t.command) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.skill_interrupt_charge_shot"></a>

#### Fire before an enemy begins its charge

`m.skill_interrupt_charge_shot` · Source p. 93

**When** — After an enemy declares a charge and before it moves.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is upright and free, can see the enemy, and has not used this interruption this round.

**Choice** — The bearer may interrupt to make an ordinary once-per-activation shot at the charging unit.

**Result** — Resolve the shot against the declarer. If it suppresses or incapacitates that unit, end the interrupted activation immediately and cancel its pending actions. Otherwise resume the charge if the unit remains able to act.

| Field | Value |
| --- | --- |
| max uses per round | 1 |
| target | charge declarer |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Close into contact](01-battle.md#m.charge_in) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Suppress an upright free unit](01-battle.md#m.shot_pin) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Reaction attack](appendix-a-glossary.md#t.reaction)

<a id="m.skill_choose_finisher_injury"></a>

#### Choose between two persistent injury results

`m.skill_choose_finisher_injury` · Source pp. 93, 145

**When** — When the bearer finishes an incapacitated enemy.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. A lasting injury outcome is being determined for this finishing action.

**Choice** — Use the normal roll, or generate two outcomes and select one.

**Check** — For the option roll two independent D66 results.

**Result** — Apply only the selected lasting injury result to the removed unit.

| Field | Value |
| --- | --- |
| optional outcomes | 2 |
| outcomes kept | 1 |
| die | D66 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

<a id="m.skill_rank_group_activation"></a>

#### Grant or extend a group activation by rank

`m.skill_rank_group_activation` · Source pp. 20, 36, 93

**When** — When the unit starts its activation.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. Eligible allies are ready and within three inches of the bearer.

**Choice** — The bearer may initiate a group activation and nominate eligible allies within its allowance.

**Result** — An ordinary bearer can take one additional participant, a deputy two, or a commander three. Resolve the nominated group using the ordinary activation procedure.

**Qualified ruling · exceptions and limits**

- The ordinary restriction on a group participant initiating a nested group activation still applies.
- For a bearer below deputy rank who relies on a relay for a distant nominee, the relay wording names ranks while the skill grants equivalent group authority. Resolve whether this lets the bearer use the relay.

| Field | Value |
| --- | --- |
| radius in | 3 |
| additional participants | ordinary = 1 · [Deputy](appendix-a-glossary.md#t.deputy) = 2 · [Commander](appendix-a-glossary.md#t.commander) = 3 |


**Related rules** — [Nominate a command group](01-battle.md#m.group_nominate) · [Extend eligibility for group activation](01-battle.md#m.relay_group_range) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Readiness](appendix-a-glossary.md#t.readiness) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_react_after_charge_move"></a>

#### Interrupt after an enemy charge move

`m.skill_react_after_charge_move` · Source p. 93

**When** — Immediately after enemy charge movement, before its attacks.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The charging enemy finishes within six inches. The bearer is ready, upright and free.

**Choice** — The bearer may activate immediately to charge towards that enemy.

**Result** — Resolve the bearer’s charge. If it ends in engagement with that enemy, the bearer may take the usual immediate contact attack. Clear the bearer’s ready marker for this activation.

| Field | Value |
| --- | --- |
| trigger radius in | 6 |
| uses readiness | Yes |
| interrupt after | enemy charge movement |
| interrupt before | enemy charge attacks |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Close into contact](01-battle.md#m.charge_in) · [Resolve a contact attack and its replies in order](01-battle.md#m.contact_sequence) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Readiness](appendix-a-glossary.md#t.readiness) · [Reaction attack](appendix-a-glossary.md#t.reaction) · [Engagement](appendix-a-glossary.md#t.contact)

<a id="m.skill_contact_minor_repair"></a>

#### Remove a prior minor injury after wounding

`m.skill_contact_minor_repair` · Source p. 94

**When** — For each unsaved wound the bearer inflicts on an opposing unit with a contact-trait item.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. At least one prior minor injury can be removed.

**Choice** — May remove one prior injury for this wound.

**Result** — Discard one minor injury immediately, restoring its one-point resistance loss.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Resistance](appendix-a-glossary.md#t.resistance) · [Resolve each injury face](01-battle.md#m.injury_outcome)

<a id="m.skill_follow_finisher"></a>

#### Allow movement after a finishing action

`m.skill_follow_finisher` · Source p. 94

**When** — Immediately after the unit finishes an incapacitated opponent.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The finishing action has resolved.

**Choice** — May take the follow-up move.

**Result** — Permit an additional follow-up move of up to two inches in any direction.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Take a free contact follow-up](01-battle.md#m.contact_followup)

<a id="m.skill_engaged_panic"></a>

#### Pass local panic checks in engagement

`m.skill_engaged_panic` · Source p. 94

**When** — When the bearer is required to test for local panic.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. At least one opponent is engaged with the bearer.

**Result** — Automatically pass the panic check without rolling.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Engagement](appendix-a-glossary.md#t.contact)

<a id="m.skill_charge_variable_attacks"></a>

#### Trade charge accuracy for extra attacks

`m.skill_charge_variable_attacks` · Source p. 94

**When** — When the bearer charges.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. Resolve contact attacks granted by the charge.

**Check** — Roll D3 for the number of additional attacks.

**Result** — Increase the charge attack count by the die result. Apply minus one to the bearer’s hit rolls for those charge attacks, including the ordinary attacks in the same pool.

| Field | Value |
| --- | --- |
| extra attack dice | D3 |
| charge hit modifier | -1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Close into contact](01-battle.md#m.charge_in) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Attack count](appendix-a-glossary.md#t.attack_count)

<a id="m.skill_single_contact_strike"></a>

#### Replace the contact attack pool with one attack

`m.skill_single_contact_strike` · Source p. 94

**When** — Before rolling any contact hits for this attack sequence.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The selected attack uses no item with the sidearm trait.

**Choice** — The bearer may replace its ordinary contact attacks with one attack.

**Check** — Resolve the single contact hit roll.

**Result** — On a hit double this attack’s strength and damage. The recipient cannot make an armour save against it.

| Field | Value |
| --- | --- |
| replacement attack count | 1 |
| strength multiplier on hit | 2 |
| damage multiplier on hit | 2 |
| armour save allowed | No |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Allocate attack dice](01-battle.md#m.contact_dice) · [Select contact attacks](01-battle.md#m.contact_select) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Resolve one protection check](01-battle.md#m.impact_save) · [Damage](appendix-a-glossary.md#t.damage) · [Strength](appendix-a-glossary.md#t.strength) · [Trait](appendix-a-glossary.md#t.trait)

<a id="m.skill_contact_speed_growth"></a>

#### Increase movement after inflicting an unsaved wound

`m.skill_contact_speed_growth` · Source p. 94

**When** — For every unsaved wound inflicted on an opponent.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer used an item with the contact trait.

**Result** — Increase the bearer’s movement allowance by one inch per such wound for the rest of this battle.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.skill_aim_reasoning"></a>

#### Improve a prepared shot with a reasoning check

`m.skill_aim_reasoning` · Source p. 94

**When** — When performing the ordinary preparation action for a ranged shot.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The unit prepares the shot.

**Check** — Test reasoning.

**Result** — On success add one further point to the hit modifier from preparation. On failure retain the usual preparation effect.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Prepare an aimed shot](01-battle.md#m.shot_aim) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Test a unit rating](01-battle.md#m.characteristic_check)

<a id="m.skill_bonus_market_duty"></a>

#### Add a purchase duty to ordinary post-battle actions

`m.skill_bonus_market_duty` · Source p. 94

**When** — During post-battle duties under the ordinary market version of this skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is eligible for post-battle actions.

**Choice** — May choose an extra purchase duty, even after already taking one.

**Result** — Grant one additional purchase duty. The changing-resource campaign substitutes a different skill.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty) · [Determine rare purchase ceiling](03-campaigns.md#m.campaign_availability)

<a id="m.skill_bonus_salvage_duty"></a>

#### Add a salvage duty in the late scarcity phase

`m.skill_bonus_salvage_duty` · Source p. 94

**When** — During post-battle duties in the late phase of the changing-resource campaign.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is eligible for duties and has this alternate skill.

**Choice** — May take an additional salvage duty, including a second duty of this type.

**Result** — Grant one extra salvage duty.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty)

<a id="m.skill_available_member_income"></a>

#### Earn income through an available roster member

`m.skill_available_member_income` · Source p. 94

**When** — At the scenario reward step after battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The bearer is neither in custody nor in injury absence.

**Check** — Roll one D3.

**Result** — Add ten times the face value to the side’s currency reserve.

**Exceptions and limits**

- The bearer may earn this income even if left out of the battle.

| Field | Value |
| --- | --- |
| income die | D3 |
| currency per face | 10 |
| deployment required | No |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Custody record](appendix-a-glossary.md#t.custody_record) · [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Currency](appendix-a-glossary.md#t.currency)

<a id="m.skill_assist_retry_removal"></a>

#### Retry removal faces when helping recovery

`m.skill_assist_retry_removal` · Source p. 94

**When** — When the bearer assists a friendly unit’s recovery.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The pool contains an initial removal face.

**Result** — Reroll each initial removal face once. Retain each replacement even when it again indicates removal. Use the ordinary recovery selection procedure afterward.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Roll for end-of-round recovery](01-battle.md#m.recovery_roll) · [Replace a permitted roll](01-battle.md#m.reroll)

<a id="m.skill_supply_retry_nearby"></a>

#### Allow a failed supply check to be retried

`m.skill_supply_retry_nearby` · Source p. 94

**When** — Immediately after the bearer, or another unit of its own side within 6 inches, fails a supply check.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The original die is still eligible for a reroll.

**Choice** — May reroll the failed check.

**Result** — Offer one reroll. Accept the replacement.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Test item supply](01-battle.md#m.supply_check) · [Replace a permitted roll](01-battle.md#m.reroll)

<a id="m.skill_rare_visit_bonus"></a>

#### Raise rare-item availability on a market visit

`m.skill_rare_visit_bonus` · Source p. 94

**When** — When the bearer performs a market duty after battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. Use the ordinary trading skill for this campaign.

**Result** — Increase the roll for rare-item availability on this primary-market visit by one.

**Exceptions and limits**

- In the changing-resource campaign replace this skill with the salvage modifier.

| Field | Value |
| --- | --- |
| rare availability bonus | 1 |
| market | primary |
| duration | visit |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Determine rare purchase ceiling](03-campaigns.md#m.campaign_availability) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty) · [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment)

<a id="m.skill_single_purchase_discount"></a>

#### Reduce the price of one purchased item

`m.skill_single_purchase_discount` · Source p. 94

**When** — During a primary-market visit for which the bearer used its market duty.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. Use the ordinary trading skill for this campaign.

**Choice** — Select one individual item in the purchase, if desired.

**Result** — Reduce that one purchase price by 20 currency. Additional copies bought on the same visit keep their normal prices.

**Qualified ruling · exceptions and limits**

- The source gives no minimum price for an item normally costing less than the reduction. The alternate campaign replaces the entire skill.

| Field | Value |
| --- | --- |
| discount currency | 20 |
| max items per visit | 1 |
| price floor | — |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Raise rare-item availability on a market visit](01-battle.md#m.skill_rare_visit_bonus) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Market entry](appendix-a-glossary.md#t.market_offer) · [Currency](appendix-a-glossary.md#t.currency)

<a id="m.skill_salvage_result_adjustment"></a>

#### Modify a salvage outcome roll

`m.skill_salvage_result_adjustment` · Source pp. 94, 201

**When** — When the bearer takes a salvage duty in the late phase.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. Use the changing-resource campaign replacement for the ordinary trading skill.

**Choice** — Select an increase of one or two.

**Result** — Add the selected amount to the die total before looking up the salvage result.

**Qualified ruling · exceptions and limits**

- The salvage table ends at 12. The skill text does not specify a cap, reroll or result for a modified total above 12.

| Field | Value |
| --- | --- |
| permitted additions | 1, 2 |
| table min | 2 |
| table max | 12 |
| overflow result | — |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table) · [Switch to late resource rules](03-campaigns.md#m.scarcity_open_late_phase) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Salvage roll](appendix-a-glossary.md#t.salvage_entitlement)

<a id="m.skill_repeat_shot"></a>

#### Change the shot action class

`m.skill_repeat_shot` · Source p. 95

**When** — During an activation of a unit with this shooting skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The selected item lacks the cumbersome trait.

**Result** — Treat its shooting action as repeatable at one action per use.

**Exceptions and limits**

- Ignoring another effect of the cumbersome trait does not remove that trait.

**Related rules** — [Spend the activation allowance](01-battle.md#m.action_budget) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier)

<a id="m.skill_paired_sidearms"></a>

#### Remove the paired-item penalty and allow different targets

`m.skill_paired_sidearms` · Source p. 95

**When** — When using the paired sidearm option.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The attack qualifies for the ordinary paired procedure.

**Choice** — The bearer may allocate the two items to different eligible opposing units.

**Result** — Remove the paired-attack minus-one modifier from both hit rolls. All other applicable modifiers remain.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Use two eligible sidearms](01-battle.md#m.shot_pair) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

<a id="m.skill_first_critical_hit"></a>

#### Double damage on a qualifying hit

`m.skill_first_critical_hit` · Source p. 95

**When** — After a successful ranged attack with this skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The item has no circular-area trait and the unmodified hit face was six.

**Result** — Double the damage of this hit. For a variable-hit profile, double only its first hit.

| Field | Value |
| --- | --- |
| multiplier | 2 |
| natural face | 6 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Apply numeric damage](01-battle.md#m.impact_damage)

<a id="m.skill_ignore_target_priority"></a>

#### Use any eligible target without a priority check

`m.skill_ignore_target_priority` · Source p. 95

**When** — When choosing the target of a ranged attack with this skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The proposed target is eligible for the attack.

**Result** — Ignore the ordinary nearest-target restriction and its alternative-target check. Other targeting requirements remain. The same skill also modifies qualifying damage.

**Exceptions and limits**

- This eligibility override also applies to profiles excluded from its damage benefit.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Select the target by priority](01-battle.md#m.shot_priority) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit)

<a id="m.skill_natural_six_save"></a>

#### Bypass armor on a natural six

`m.skill_natural_six_save` · Source p. 95

**When** — When resolving a ranged hit.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. The hit die showed an unmodified six and the item lacks the circular-area trait.

**Result** — Disallow the armor save for that shot.

**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Resolve one protection check](01-battle.md#m.impact_save)

<a id="m.skill_cover_accuracy"></a>

#### Replace engagement and cover penalties

`m.skill_cover_accuracy` · Source p. 95

**When** — When making a ranged attack with this skill.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has this skill. An ordinary ranged hit roll is being resolved.

**Result** — Use zero for the target-engagement penalty and the partial-cover penalty. Full cover gives minus one. Keep other hit modifiers.

| Field | Value |
| --- | --- |
| engagement | 0 |
| open | 0 |
| partial | 0 |
| full | -1 |


**Related rules** — [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Classify three-dimensional cover](01-battle.md#m.shot_cover) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic)

**Procedures specified elsewhere**

[Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Move twice the movement allowance and then attack](01-battle.md#m.skill_mobile_shot) · [Record a restraint in place of a finishing action](01-battle.md#m.skill_record_restraint) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Signal a wider viewing arc](01-battle.md#m.signal_arc)
