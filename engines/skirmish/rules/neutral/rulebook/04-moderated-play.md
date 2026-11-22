# Chapter IV · Moderated play and campaign options

[Contents](README.md)

[Moderator role, favours and auxiliary force creation](#topic-263) · [Scenario complications and independent opponents](#topic-267) · [Private secondary objectives](#topic-273) · [Commercial alliances and delegated units](#topic-282) · [Alternative alliances and representatives](#topic-295) · [Optional environment generation and events](#topic-305) · [Continuous and partially reset campaigns](#topic-316)

<a id="topic-263"></a>

## Moderator role, favours and auxiliary force creation

**Request campaign assistance**

1. **Check permission and choose a table.** The organizer selects the sides that may request assistance at the start of the week or another approved time. Find your roster below and choose an eligible table before rolling.
2. **Roll for assistance.** Roll 2D6. Add 1 per other campaign roster with a strictly higher rating, up to +3. Tied rosters add zero.
3. **Apply one outcome.** Find your modified total in the selected table. Apply that row immediately or at the later time it specifies.

**Assistance eligibility and outcome tables**

| Eligible roster | Outcome table |
| --- | --- |
| Ordinary founding roster, class one | [Founding assistance](#m.assistance_table_founding "Book page") |
| Ordinary founding roster, class two | [Independent assistance](#m.assistance_table_independent "Book page") |
| Configurable contractor roster | [Independent assistance](#m.assistance_table_independent "Book page") or, if the commander has an affiliation, [that affiliation’s founding assistance](#m.assistance_table_founding "Book page") |
| Hybrid roster or roster with the hybrid modification | [Hybrid assistance](#m.assistance_table_hybrid "Book page") |
| Ritual roster, roster with the ritual modification, or four-rank roster | [Ritual assistance](#m.assistance_table_ritual "Book page") |

For example, an ordinary class-one roster chooses founding assistance. Two higher-rated rosters and one tied roster turn a roll of 7 into 9. Add a trainee without a hiring fee and pay the usual cost for its equipment. [Assistance roll](#m.campaign_assistance_roll "Book page") · Source pp. 263–265.

The organizer can also build an opposing force for a particular encounter. This choice is independent of assistance rolls. Creatures and bystanders placed this way activate in the end phase. A campaign without an organizer can still run its usual pre- and post-battle records. [Auxiliary forces](#m.assistance_moderator_force) · [Shared accounting](#m.campaign_shared_accounting)

### Specification

<a id="m.campaign_assistance_roll"></a>

#### Resolve optional campaign assistance

**When** — At a campaign week’s start or another time approved by the organizer  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The organizer allows this side a roll and its roster template and classification identify an eligible assistance table.

**Check** — Sum 2D6. Add one per campaign side with strictly higher rating, capped at +3.

**Result** — Look up the modified total on the eligible table and apply that result immediately.

**Exceptions and limits**

- Ordinary founding rosters use the founding table when class one and the independent table when class two. Configurable contractor rosters may always use the independent table and may choose the founding table associated with their commander's affiliation if they have one. Hybrid rosters and rosters with the hybrid modification use the hybrid table. Ritual rosters, rosters with the ritual modification and the four-rank roster use the ritual table.

| Field | Value |
| --- | --- |
| higher roster bonus cap | 3 |
| select table before roll | Yes |
| rows applied | 1 |
| templates by table | founding = ordinary class one, roster 109 with commander origin · independent = ordinary class two, roster 109 · hybrid = roster 131, roster 132 · ritual = roster 119, roster 122, roster 125 |


**Related rules** — [Roster rating](appendix-a-glossary.md#t.roster_value) · [Roster template](appendix-a-glossary.md#t.founding_list) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Apply the founding assistance table](04-moderated-play.md#m.assistance_table_founding) · [Apply the independent assistance table](04-moderated-play.md#m.assistance_table_independent) · [Apply the hybrid assistance table](04-moderated-play.md#m.assistance_table_hybrid) · [Apply the ritual assistance table](04-moderated-play.md#m.assistance_table_ritual)

`m.campaign_assistance_roll` · Source pp. 263, 264, 265

<a id="m.assistance_table_founding"></a>

#### Apply the founding assistance table

**When** — At the window specified by the selected assistance result.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side rolled on the founding assistance table. Use the row containing its modified total.

**Result** — Apply only the selected row. Resolve its effect immediately unless the row names a later window.

**Founding assistance outcomes by modified 2D6 total**

| Modified total | Founding assistance effect | Parameters |
| --- | --- | --- |
| 2 | **Remove member.** Remove one chosen trainee or line member. | choose role = trainee, line |
| 3–5 | **Retry.** Receive nothing now and optionally try again after the next battle. | rule = [Grant an early retry](04-moderated-play.md#m.campaign_assistance_repeat) |
| 6–8 | **Equipment.** Select founding-list arms or gear worth up to ten times two dice. | budget = 2D6x10 · from = founding list |
| 9–10 | **New trainee.** Add a trainee and pay the usual equipment costs. | hiring fee = 0 · equipment = paid |
| 11–12 | **Training.** Choose D3+1 members to gain D6 experience each. | rule = [Distribute separate assistance experience rolls](04-moderated-play.md#m.assistance_training) |
| 13+ | **Veteran.** Generate a line member with up to 150 currency in kit and 2D6 experience. | role = line · equipment max = 150 · xp = 2D6 |


*Optional rule.*

**Related rules** — [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll) · [Grant an early retry](04-moderated-play.md#m.campaign_assistance_repeat) · [Distribute separate assistance experience rolls](04-moderated-play.md#m.assistance_training)

`m.assistance_table_founding` · Source pp. 263, 264

<a id="m.assistance_table_independent"></a>

#### Apply the independent assistance table

**When** — At the window specified by the selected assistance result.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side rolled on the independent assistance table. Use the row containing its modified total.

**Result** — Apply only the selected row. Resolve its effect immediately unless the row names a later window.

**Independent assistance outcomes by modified 2D6 total**

| Modified total | Independent assistance effect | Parameters |
| --- | --- | --- |
| 2 | **Remove member.** Remove a trainee or line member of your choice; the configurable roster instead loses a line contractor. | roles = trainee, line · roster 109 = line contractor |
| 3–5 | **Temporary contract.** Take one basic contractor free for the next battle. Each round end the commander must pass a command check or that contractor leaves play. | free basic contract = 1 · duration = next battle · round end = [Test the commander to retain a free contractor](04-moderated-play.md#m.assistance_hire_flight) |
| 6–8 | **Equipment.** Add common standard-market items to reserve up to ten times two dice in value. | budget = 2D6x10 · from = standard market common |
| 9–10 | **New member.** Add a free trainee or line member to an ordinary roster, or a line contractor to the configurable roster. Give it up to 60 in kit from its own list. | ordinary roles = trainee, line · roster 109 = line contractor · kit limit = 60 |
| 11–12 | **Training.** Choose D3+1 members to gain D6 experience each. | rule = [Distribute separate assistance experience rolls](04-moderated-play.md#m.assistance_training) |
| 13+ | **Weekly contract.** For this campaign week hire one ordinary or unique specialist contractor free. | roles = specialist contract, unique specialist contract · free = Yes · duration = campaign week |


*Optional rule.*

**Related rules** — [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll) · [Test the commander to retain a free contractor](04-moderated-play.md#m.assistance_hire_flight) · [Distribute separate assistance experience rolls](04-moderated-play.md#m.assistance_training) · [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration)

`m.assistance_table_independent` · Source pp. 263, 264

<a id="m.assistance_table_hybrid"></a>

#### Apply the hybrid assistance table

**When** — At the window specified by the selected assistance result.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side rolled on the hybrid assistance table. Use the row containing its modified total.

**Result** — Apply only the selected row. Resolve its effect immediately unless the row names a later window.

**Hybrid assistance outcomes by modified 2D6 total**

| Modified total | Hybrid assistance effect | Parameters |
| --- | --- | --- |
| 2 | **Remove line.** Remove a chosen hybrid line member or ordinary line member. Its equipment may return to reserve. | retain kit = Yes |
| 3–5 | **Unreliable gear.** Select up to 100 in founding-list weapons or gear. Every weapon in this award gains instability and indiscriminate targeting if missing. | founding kit limit = 100 · weapon properties = unstable, reckless |
| 6–8 | **Replace line.** Remove a hybrid or ordinary line member and bank its kit. You may recruit a free hybrid deputy or ordinary line member without equipment, optionally with an extra arm. | retain old kit = Yes · new fee = 0 · new kit = No · optional extra arm = Yes |
| 9–10 | **Random skill.** A chosen member gains a random skill from a primary or secondary group. | member count = 1 · groups = primary, secondary |
| 11–12 | **Power access.** Choose a hybrid line member or deputy, or an ordinary line member or trainee. It becomes a power user, chooses one hybrid-group power and gains primary access to that group. | eligible = hybrid line, ordinary line, hybrid deputy, trainee · powers = 1 · group = primary |
| 13+ | **Limited deployment.** For one battle this week include the page 272 creature with forward deployment. Between setup steps seven and eight roll D3. Remove it during that round’s final phase. Cards, weekly events and similar effects cannot remove it earlier. | profile page = 272 · infiltrates = Yes · prebattle roll between = 7, 8 · end round = D3 · maximum battles = 1 |


*Optional rule.*

**Related rules** — [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll) · [Select one of four fixed independent-unit builds](04-moderated-play.md#m.major_fixed_profile)

`m.assistance_table_hybrid` · Source pp. 263, 265

<a id="m.assistance_table_ritual"></a>

#### Apply the ritual assistance table

**When** — At the window specified by the selected assistance result.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side rolled on the ritual assistance table. Use the row containing its modified total.

**Result** — Apply only the selected row. Resolve its effect immediately unless the row names a later window.

**Ritual assistance outcomes by modified 2D6 total**

| Modified total | Ritual assistance effect | Parameters |
| --- | --- | --- |
| 2 | **Roster loss.** Remove one random roster member. If the side had no transformed creature, also add one. | remove random = 1 · grant transformed if absent = Yes |
| 3–5 | **Ritual retry.** During this cycle the ritual commander may reroll the post-battle ritual. If that option is used, a double counts as double one. | role = ritual commander · window = this cycle · rerolled pair counts as = 1, 1 |
| 6–8 | **Equipment.** Add items to reserve from the founding list, up to ten times two dice in value. | budget = 2D6x10 · from = founding list |
| 9–10 | **Multiple recruits.** Add up to three unequipped line members of the correct template role. Each rolls one lasting injury for each recruit beyond the first. | rule = [Apply injuries to an entire assistance intake](04-moderated-play.md#m.assistance_extra_recruits) |
| 11–12 | **Power access.** Choose any member to become a power user and select one ritual-group power with primary access. An existing ritual specialist may take a new power skill from that group instead. | chosen members = 1 · powers = 1 · group = primary |
| 13+ | **Next battle removals.** In the next battle, roll on the special reward table each time a member removes an opponent. | rule = [Resolve the next-battle removal bonus](04-moderated-play.md#m.assistance_removal_reward) |


*Optional rule.*

**Related rules** — [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll) · [Apply injuries to an entire assistance intake](04-moderated-play.md#m.assistance_extra_recruits) · [Resolve the next-battle removal bonus](04-moderated-play.md#m.assistance_removal_reward)

`m.assistance_table_ritual` · Source pp. 263, 265

<a id="m.campaign_assistance_repeat"></a>

#### Grant an early retry

**When** — After resolving optional campaign assistance  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Using the ordinary roster assistance table and the modified total is 3–5.

**Result** — Gain no benefit from this roll. Allow another request after the side’s next battle.

**Exceptions and limits**

- On the alternate classification table, this result supplies one free temporary member for the next scenario. At each round end test the commander’s command. Failure makes the temporary unit leave.

**Related rules** — [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll)

`m.campaign_assistance_repeat` · Source pp. 264

<a id="m.assistance_training"></a>

#### Distribute separate assistance experience rolls

**When** — Immediately on a modified assistance total of 11 or 12.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side used the founding or independent table.

**Result** — Roll D3+1 for the number of members. Choose that many members. Roll a separate D6 experience award for each.

*Optional rule.*

**Related rules** — [Apply the independent assistance table](04-moderated-play.md#m.assistance_table_independent) · [Apply the founding assistance table](04-moderated-play.md#m.assistance_table_founding)

`m.assistance_training` · Source pp. 264

<a id="m.assistance_hire_flight"></a>

#### Test the commander to retain a free contractor

**When** — In each end phase of the next scenario.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side fielded the free contractor from the independent table’s 3–5 result.

**Result** — At each round end in its next scenario test the commander’s command. Failure removes the free contractor from the battlefield.

*Optional rule.*

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Apply the independent assistance table](04-moderated-play.md#m.assistance_table_independent)

`m.assistance_hire_flight` · Source pp. 264

<a id="m.assistance_extra_recruits"></a>

#### Apply injuries to an entire assistance intake

**When** — When accepting new recruits from the ritual assistance table.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side rolled a modified 9 or 10.

**Result** — Choose zero to three compatible line members without equipment. For two recruits roll one lasting injury per recruit. For three roll two per recruit. A single recruit makes no roll.

*Optional rule.*

**Related rules** — [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Apply the ritual assistance table](04-moderated-play.md#m.assistance_table_ritual)

`m.assistance_extra_recruits` · Source pp. 265

<a id="m.assistance_removal_reward"></a>

#### Resolve the next-battle removal bonus

**When** — Each time a friendly member removes an enemy as a casualty in the next battle.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side received the ritual assistance result of 13 or more.

**Result** — For each qualifying removal roll a die, with any accumulated modifier for that member. One removes the experience for that removal. Two or three adds one to the next such roll in this battle, cumulatively. Four or more improves a characteristic for the rest of the battle. Each such award must improve a different characteristic.

*Optional rule.*

**Related rules** — [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Apply the ritual assistance table](04-moderated-play.md#m.assistance_table_ritual)

`m.assistance_removal_reward` · Source pp. 265

<a id="m.assistance_moderator_force"></a>

#### Create and activate a moderator-controlled force

**When** — When preparing a moderated encounter, and during its end phase for creatures and bystanders.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The organizer adds an auxiliary force, independent creature or bystander to the encounter.

**Result** — The moderator can introduce optional objectives, events, prepared boards and opponents. Without a moderator, participants can maintain their own records and agree on secondary objectives or a narrative encounter. Build an auxiliary side using an available roster under independent-game rules, using a budget near its opposition or higher for greater difficulty, appropriate skills and list or standard-market gear. For independent creatures the moderator chooses count, placement, profiles, gear and abilities. Optional bystanders use the shared ordinary profile with inexpensive weapons. The moderator controls both creatures and bystanders during the final phase.

| Field | Value |
| --- | --- |
| requires assistance roll | No |
| auxiliary side | standalone roster construction |
| external creature activation | end phase |
| bystander activation | end phase |


*Optional rule.*

**Related rules** — [Distribute campaign administration](04-moderated-play.md#m.campaign_shared_accounting) · [Allocate founding funds](02-rosters.md#m.roster_budget) · [Use the bystander profile in the crowd encounter](06-encounters.md#m.crowd_profile)

`m.assistance_moderator_force` · Source pp. 263, 266

<a id="m.campaign_shared_accounting"></a>

#### Distribute campaign administration

**When** — At campaign setup  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The group plays without a dedicated organizer.

**Choice** — The group may use private objectives or choose a narrative scenario.

**Result** — Each participant handles their own pre- and post-battle bookkeeping and tracks assets held.

**Related rules** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership) · [Private objective](appendix-a-glossary.md#t.hidden_assignment)

`m.campaign_shared_accounting` · Source pp. 263

**Procedures specified elsewhere**

[Allow an optional referee-controlled side to enter](06-encounters.md#m.crowd_extra_side) · [Choose a moderator-controlled protection team](06-encounters.md#m.protected_moderator) · [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Select one of four fixed independent-unit builds](04-moderated-play.md#m.major_fixed_profile) · [Use the bystander profile in the crowd encounter](06-encounters.md#m.crowd_profile)

<a id="topic-267"></a>

## Scenario complications and independent opponents

Use the lower roster rating to find the opponent’s threat grade. Roll D6 for its family (1–3 ability user, 4–6 custom build), or choose the grade or family by agreement or organizer decision. From round two, test for arrival after priority. A legal arrival always leaves more than 6 inches between the newcomer and every unit. A failed placement carries the attempt over to the next round. [Grade and family](#m.complication_class) · [Arrival locations](#m.complication_arrival)

Activate the newcomer at the start of each end phase, before collective morale tests. The organizer controls it. In a two-player game without an organizer, roll off anew for each activation. Even the controller’s own units are enemies to it. Record each unsaved wound and the final removal separately for rewards. [Control](#m.complication_control) · [Experience and standing](#m.complication_rewards)

### Specification

<a id="m.complication_arrival"></a>

#### Attempt optional independent-unit arrival

**When** — From round two onward, immediately after determining first player  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the optional scenario complication and attempt an arrival.

**Check** — The first player or organizer rolls one D6.

**Result** — On 1–3 nothing arrives. On 4 place the scenario-controlled unit in the first player’s deployment zone, on 5 within 6 inches of the board centre, and on 6 anywhere on the board. In every placement, keep it more than 6 inches from every unit. If no legal placement exists, skip this round and try again next round.

**Exceptions and limits**

- Ordinarily participants agree before play. The organizer may introduce the complication during play as a surprise.

**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Scenario](appendix-a-glossary.md#t.scenario) · [Priority marker](appendix-a-glossary.md#t.order_marker) · [Board](appendix-a-glossary.md#t.board)

`m.complication_arrival` · Source pp. 267

<a id="m.complication_class"></a>

#### Set the complication’s difficulty and profile family

**When** — When generating the independent unit  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional independent-unit complication is active.

**Choice** — Participants or organizer may select the difficulty, family, or both.

**Check** — One D6 for the family if generated randomly.

**Result** — Use the lower participating roster rating to choose difficulty: 1,000–1,300 low, 1,301–1,600 medium, 1,601+ high. On 1–3 select profile family one, on 4–6 family two.

**Exceptions and limits**

- No rating band below 1,000 is supplied.

**Related rules** — [Roster rating](appendix-a-glossary.md#t.roster_value) · [Profile](appendix-a-glossary.md#t.profile) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Attempt optional independent-unit arrival](04-moderated-play.md#m.complication_arrival) · [Select a grade of independent ability user](04-moderated-play.md#m.major_caster_profile) · [Build a graded custom independent unit](04-moderated-play.md#m.external_build_slots)

`m.complication_class` · Source pp. 268

<a id="m.complication_control"></a>

#### Control an independent unit at round closure

**When** — At the opening of the end phase before side morale tests  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The optional scenario-controlled unit is in play.

**Check** — Without an organizer, each participant rolls a D6; reroll ties.

**Result** — The organizer controls its activation. Without an organizer, the higher-rolling participant controls it for this activation only. It acts normally and treats all other units, including the controller’s own units, as enemies.

**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Activation](appendix-a-glossary.md#t.activation) · [Side morale failure](appendix-a-glossary.md#t.side_morale)

`m.complication_control` · Source pp. 268

<a id="m.complication_rewards"></a>

#### Score an independent-unit encounter

**When** — On an unsaved wound or casualty removal of the complication unit  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit wounded or removed the scenario-controlled participant.

**Result** — Grant one experience to a unit inflicting an unsaved wound. Grant two experience to the unit causing removal and add one standing to its side on removal.

**Related rules** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Wounding hit](appendix-a-glossary.md#t.wounding_hit) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.complication_rewards` · Source pp. 268

<a id="m.major_caster_profile"></a>

#### Select a grade of independent ability user

**When** — At preparation of an independent ability user.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Choose one of three grades.

**Check** — Read the twelve ratings for that grade.

**Result** — All grades have one bearer-strength contact attack with penetration −2 and damage two. A hit tests the recipient against instability and a natural six to wound adds damage. Equip the injury buffer, optical equipment and breathing protection. Grant charge, fall, evasion, suppression and repeat-contact skills and the unlicensed ability-user status according to the linked records.

**Exceptions and limits**

- The highest grade adds the basic fight/shoot gate. The fall skill has two linked mechanical effects but consumes only one skill in the named list. A suppression-resistance skill requires a check; it is not absolute immunity.

**1**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 4 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 3 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 2 |
| [Command](appendix-a-glossary.md#t.command) | 5 |
| [Composure](appendix-a-glossary.md#t.composure) | 5 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 9 |


| Field | Value |
| --- | --- |
| attack | reach = contact · strength = bearer · penetration = -2 · damage = 2 · supply target = — · accuracy modifier = 0 · traits = [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**skills**

| Field | Value |
| --- | --- |
| 1 | [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) |
| 2 | [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) |
| 3 | [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) |
| 4 | [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) |
| 5 | [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| 6 | [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) |
| 7 | [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) |


| Field | Value |
| --- | --- |
| ability user status | unlicensed |
| equipment | [Reduce the first injury roll](01-battle.md#m.injury_buffer), [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles), [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) |
| incoming basic gate | No |


**2**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 3 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 4 |
| [Strength](appendix-a-glossary.md#t.strength) | 4 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 4 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 4 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 3 |
| [Command](appendix-a-glossary.md#t.command) | 5 |
| [Composure](appendix-a-glossary.md#t.composure) | 4 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 5 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 9 |


| Field | Value |
| --- | --- |
| attack | reach = contact · strength = bearer · penetration = -2 · damage = 2 · supply target = — · accuracy modifier = 0 · traits = [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**skills**

| Field | Value |
| --- | --- |
| 1 | [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) |
| 2 | [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) |
| 3 | [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) |
| 4 | [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) |
| 5 | [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| 6 | [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) |
| 7 | [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) |


| Field | Value |
| --- | --- |
| ability user status | unlicensed |
| equipment | [Reduce the first injury roll](01-battle.md#m.injury_buffer), [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles), [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) |
| incoming basic gate | No |


**3**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 2 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 3 |
| [Strength](appendix-a-glossary.md#t.strength) | 5 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 5 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 5 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 4 |
| [Command](appendix-a-glossary.md#t.command) | 5 |
| [Composure](appendix-a-glossary.md#t.composure) | 3 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 4 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 9 |


| Field | Value |
| --- | --- |
| attack | reach = contact · strength = bearer · penetration = -2 · damage = 2 · supply target = — · accuracy modifier = 0 · traits = [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**skills**

| Field | Value |
| --- | --- |
| 1 | [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) |
| 2 | [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) |
| 3 | [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) |
| 4 | [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) |
| 5 | [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| 6 | [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) |
| 7 | [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) |


| Field | Value |
| --- | --- |
| ability user status | unlicensed |
| equipment | [Reduce the first injury roll](01-battle.md#m.injury_buffer), [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles), [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) |
| incoming basic gate | Yes |


**Related rules** — [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Resolve graded protection and generate additional abilities](04-moderated-play.md#m.external_profile_grade) · [Test before an enemy targets a major opponent](04-moderated-play.md#m.external_resolve_gate) · [Exchange two actions for a random allowance](04-moderated-play.md#m.external_variable_budget) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Test resolve against a condition-causing hit](01-battle.md#m.property_unstable_on_hit) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression)

`m.major_caster_profile` · Source pp. 51, 71, 75, 76, 86, 88, 90, 91, 92, 269, 415

<a id="m.complication_variable_budget"></a>

#### Randomize a scenario-controlled unit’s action allowance

**When** — When the independent unit of profile family one activates  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Any difficulty of the first independent profile family is in use.

**Choice** — Keep the ordinary allowance or roll for the alternative.

**Check** — On choosing the alternative roll one D3.

**Result** — The controller may replace its two ordinary actions with D3 actions for this activation.

**Related rules** — [Set the complication’s difficulty and profile family](04-moderated-play.md#m.complication_class) · [Control an independent unit at round closure](04-moderated-play.md#m.complication_control) · [Activation](appendix-a-glossary.md#t.activation) · [Action](appendix-a-glossary.md#t.action) · [Exchange two actions for a random allowance](04-moderated-play.md#m.external_variable_budget)

`m.complication_variable_budget` · Source pp. 268, 269

<a id="m.external_variable_budget"></a>

#### Exchange two actions for a random allowance

**When** — When an independent ability user of any grade activates.  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — The unit has this profile’s optional action-count ability.

**Choice** — Keep the ordinary pair of actions or choose a D3.

**Check** — Roll only when the random option is chosen.

**Result** — Replace the two ordinary slots with the D3 result for this activation.

**Exceptions and limits**

- The option may reduce the allowance to one. It is not an extra D3 on top of the pair.

| Field | Value |
| --- | --- |
| ordinary slots | 2 |
| random die sides | 3 |


**Related rules** — [Spend the activation allowance](01-battle.md#m.action_budget) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

`m.external_variable_budget` · Source pp. 269, 415

<a id="m.external_resolve_gate"></a>

#### Test before an enemy targets a major opponent

**When** — Before moving or attacking as part of the declared qualifying action.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — An enemy targets the relevant profile.

**Check** — For the armoured leader or historical climber, test on a shooting or charge declaration. The slow primary tests only on a charge. For these three profiles roll 3D6 and use the two lowest against resolve. For a grade-three ability user, a basic fight or basic shooting action instead requires an ordinary 2D6 resolve test.

**Result** — On success proceed with the ordinary action. On failure the declared action ends immediately without the movement or attack.

**Exceptions and limits**

- No special gate applies to the evasive fixed profile, or to grade-one or grade-two ability users. The grade-three gate does not add a charge test.

| Field | Value |
| --- | --- |
| extended actions | shoot, charge |
| narrow actions | charge |
| three dice keep lowest | 2 |
| grade three actions | basic fight, basic shoot |
| grade three dice | 2 |


**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Select a grade of independent ability user](04-moderated-play.md#m.major_caster_profile) · [Select one of four fixed independent-unit builds](04-moderated-play.md#m.major_fixed_profile) · [Action](appendix-a-glossary.md#t.action) · [Resolve](appendix-a-glossary.md#t.resolve)

`m.external_resolve_gate` · Source pp. 7, 269, 413, 414, 415

<a id="m.complication_invariant_save"></a>

#### Set a difficulty-dependent save

**When** — When an attack allows the independent unit to make its special save  
**Actor** — [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit)

**Applies when** — The scenario-controlled unit uses profile family one.

**Result** — Use 6+ at low difficulty, 5+ at medium and 4+ at high. Penetration cannot modify this save.

**Related rules** — [Set the complication’s difficulty and profile family](04-moderated-play.md#m.complication_class) · [Penetration](appendix-a-glossary.md#t.penetration) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Resolve graded protection and generate additional abilities](04-moderated-play.md#m.external_profile_grade)

`m.complication_invariant_save` · Source pp. 269

<a id="m.external_profile_grade"></a>

#### Resolve graded protection and generate additional abilities

**When** — During setup of the independent ability-user profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The profile has a selected grade.

**Check** — Roll a D6 once per extra slot: one, two or three dice at the corresponding grade. Read each die separately from the ordered six-entry table.

**Result** — Grant both common abilities plus the rolled extra entries. The fixed save is 6+, 5+ or 4+ by ascending grade, ignoring armour penetration. The common abilities grant maintained elevation movement and an immediate tapered ranged attack.

**Exceptions and limits**

- The text gives no duplicate reroll instruction. Retain raw repeated rolls for adjudication. The attack here uses penetration −2; it is neither the maintained item-granting version nor an ordinary profile with no penetration. p270 expands the p415 short-form table for this specific unit.

| Field | Value |
| --- | --- |
| save targets | 6, 5, 4 |
| additional rolls | 1, 2, 3 |


**d6 table**

| Field | Value |
| --- | --- |
| 1 | [Move a visible enemy or obstacle after a successful ability hit](04-moderated-play.md#m.major_displace) |
| 2 | [Temporarily add a condition property to one item](01-battle.md#m.ability_add_burning_trait) |
| 3 | [Limit nearby units to one action](01-battle.md#m.ability_nearby_action_cap) |
| 4 | [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) |
| 5 | [Force a penalized panic test](01-battle.md#m.ability_induce_panic) |
| 6 | [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) |


| Field | Value |
| --- | --- |
| common | [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation), [Make an immediate tapered attack after a successful cast](04-moderated-play.md#m.major_template_cast) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Temporarily add a condition property to one item](01-battle.md#m.ability_add_burning_trait) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) · [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Limit nearby units to one action](01-battle.md#m.ability_nearby_action_cap) · [Test before an enemy targets a major opponent](04-moderated-play.md#m.external_resolve_gate) · [Exchange two actions for a random allowance](04-moderated-play.md#m.external_variable_budget) · [Select a grade of independent ability user](04-moderated-play.md#m.major_caster_profile) · [Move a visible enemy or obstacle after a successful ability hit](04-moderated-play.md#m.major_displace) · [Make an immediate tapered attack after a successful cast](04-moderated-play.md#m.major_template_cast) · [Penetration](appendix-a-glossary.md#t.penetration)

`m.external_profile_grade` · Source pp. 52, 53, 54, 269, 270, 415

<a id="m.major_template_cast"></a>

#### Make an immediate tapered attack after a successful cast

**When** — When an independent ability user successfully resolves its common attack power.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The user performed the basic ability action.

**Result** — Immediately make one ranged attack using a tapered profile with strength two, penetration −2, damage one, the persistent burning property and no supply characteristic.

**Exceptions and limits**

- Use ordinary tapered placement, hit and condition rules. The other common power is a separate maintained movement effect.

| Field | Value |
| --- | --- |
| strength | 2 |
| penetration | -2 |
| damage | 1 |
| supply target | — |


**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Resolve graded protection and generate additional abilities](04-moderated-play.md#m.external_profile_grade)

`m.major_template_cast` · Source pp. 270, 415

<a id="m.major_displace"></a>

#### Move a visible enemy or obstacle after a successful ability hit

**When** — When the caster uses the first additional ability.  
**Actor** — [Ability user](appendix-a-glossary.md#t.ability_user)

**Applies when** — The named target is a visible enemy unit or obstacle within twelve inches.

**Choice** — After hitting, choose any movement direction.

**Check** — Make a ranged attack. On a hit roll one D3.

**Result** — Move the chosen target the rolled distance.

**Exceptions and limits**

- p270 says to move the target, so the eligible obstacle can be displaced. It gives no special collision damage or suppression for this profile’s version.

| Field | Value |
| --- | --- |
| range inches | 12 |
| displacement die | 3 |


**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Resolve graded protection and generate additional abilities](04-moderated-play.md#m.external_profile_grade) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

`m.major_displace` · Source pp. 270, 415

<a id="m.external_build_slots"></a>

#### Build a graded custom independent unit

**When** — Before play, by participant agreement or moderator construction.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Choose one of three grades and one of its three printed profile rows.

**Choice** — Select from five attack items, four equipment options and the mobility, physical, contact or resolve skill groups.

**Check** — Attack-item and equipment limits equal the grade. Skill limits equal grade plus one. Count skill slots, including those whose effect has two rule references.

**Result** — Use the chosen twelve-value profile, selected attack modes, equipment and skills. The five attack entries include two ordinary contact profiles, two extended-reach attacks of different ranges and damage, and a quiet binding template. Equipment provides first-injury buffering, 5+ armour, optical benefits or breathing protection.

**Exceptions and limits**

- The grade sets allowances instead of granting every option. A moderator may design a custom opponent for the encounter. Do not import skill groups or equipment from the other independent builds.
- The worked profile on page 272 includes the uncovered-target accuracy skill from concealment. The same page limits custom selection to mobility, physical, contact and resolve. Use the listed skill for the worked profile and the four stated groups for ordinary custom builds.

**rating columns**

| Field | Value |
| --- | --- |
| 1 | [Movement allowance](appendix-a-glossary.md#t.movement_allowance) |
| 2 | [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) |
| 3 | [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) |
| 4 | [Strength](appendix-a-glossary.md#t.strength) |
| 5 | [Resistance](appendix-a-glossary.md#t.resistance) |
| 6 | [Wound reserve](appendix-a-glossary.md#t.reserve_points) |
| 7 | [Reflex](appendix-a-glossary.md#t.reflex) |
| 8 | [Attack count](appendix-a-glossary.md#t.attack_count) |
| 9 | [Command](appendix-a-glossary.md#t.command) |
| 10 | [Composure](appendix-a-glossary.md#t.composure) |
| 11 | [Resolve](appendix-a-glossary.md#t.resolve) |
| 12 | [Reasoning](appendix-a-glossary.md#t.reasoning) |


| Field | Value |
| --- | --- |
| rows | 1 = (6, 3, 6, 2, 3, 3, 4, 2, 5, 6, 7, 10), (5, 5, 6, 3, 4, 2, 3, 3, 7, 7, 7, 10), (3, 4, 6, 3, 3, 2, 5, 2, 5, 5, 5, 4) · 2 = (6, 3, 6, 3, 3, 4, 4, 3, 6, 4, 7, 10), (5, 4, 6, 3, 4, 3, 3, 3, 7, 5, 7, 10), (3, 4, 6, 4, 3, 3, 4, 3, 5, 4, 5, 4) · 3 = (7, 3, 6, 4, 5, 5, 4, 3, 6, 3, 6, 10), (6, 4, 6, 4, 5, 4, 3, 4, 7, 4, 6, 10), (5, 4, 6, 5, 5, 4, 4, 3, 5, 3, 5, 10) |
| attack limits | 1, 2, 3 |
| gear limits | 1, 2, 3 |
| skill limits | 2, 3, 4 |


**attack options**

| Entry | Reach | Strength | Penetration | Damage | Supply target | Accuracy modifier | Traits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| direct injury | contact | — | -2 | — | — | 0 | [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |
| critical damage | contact | bearer plus 1 | -1 | 1 | — | 0 | [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |
| extended reaction | contact, 3 | bearer | -1 | 1 | — | 0 | [Prevent deflection and penalize a restrained reaction](01-battle.md#m.property_entangle_response), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |
| extended double damage | contact, 1 | bearer plus 1 | 0 | 2 | — | 0 | [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |
| binding template | taper | 2 | 0 | — | 2 | 0 | [Place a tapered effect](01-battle.md#m.area_taper_place), [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) |


| Field | Value |
| --- | --- |
| equipment options | injury buffer = [Reduce the first injury roll](01-battle.md#m.injury_buffer) · primary save = save 5 plus · low light optics = [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · breathing protection = [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) |


**skill slots**

| Field | Value |
| --- | --- |
| mobility | skill.mobility.1, skill.mobility.2, skill.mobility.3, skill.mobility.4, skill.mobility.5, skill.mobility.6 |
| physical | skill.physical.1, skill.physical.2, skill.physical.3, skill.physical.4, skill.physical.5, skill.physical.6 |
| contact | skill.contact.1, skill.contact.2, skill.contact.3, skill.contact.4, skill.contact.5, skill.contact.6 |
| resolve | skill.resolve.1, skill.resolve.2, skill.resolve.3, skill.resolve.4, skill.resolve.5, skill.resolve.6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place a tapered effect](01-battle.md#m.area_taper_place) · [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Prevent deflection and penalize a restrained reaction](01-battle.md#m.property_entangle_response) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Profile](appendix-a-glossary.md#t.profile) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

`m.external_build_slots` · Source pp. 67, 71, 75, 76, 88, 90, 91, 92, 271, 272, 416

<a id="m.major_fixed_profile"></a>

#### Select one of four fixed independent-unit builds

**When** — When introducing a fixed-profile major opponent.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scenario or organizer selects a catalogue variant.

**Choice** — Choose one of the four anonymous entries in the profile table. The evasive entry may use the listed pair of contact items.

**Check** — Use the twelve ratings, item profiles, save and linked effects for the selected build.

**Result** — The armoured leader brings two companions and uses the extended resolve gate. The historical climbing build has three attack profiles, 4+ armour, full-rate vertical climbing, a suppression-resistance skill and the direct-movement equipment. The evasive build has the injury buffer and optical item plus four skills. The slow primary has a 5+ save, cannot be suppressed or targeted by the finishing action, and uses the narrower charge gate.

**Exceptions and limits**

- p364 makes companions optional under the encounter replacement profile and lists their separate ratings; p413 requires two for this catalogue build. Its contact strength is the bearer’s current strength on p413. The independent climbing build on p414 is expressly an editorial adaptation from earlier material.
- The worked profile on page 272 includes the uncovered-target accuracy skill from concealment. The same page limits custom selection to mobility, physical, contact and resolve. Use the listed skill for the worked profile and the four stated groups for ordinary custom builds.

**armoured pair leader**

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
| attacks | (reach = contact · strength = bearer · penetration = -3 · damage = 2 · supply target = — · accuracy modifier = 0 · traits = ∅) |
| effects | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) |
| companions | 2 |
| companion profile | rule = [Apply the primary or optional replacement profile](06-encounters.md#m.hunt_profile) · variant = companion |
| gate | shoot or charge |


**adapted climber**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 6 |
| [Strength](appendix-a-glossary.md#t.strength) | 5 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 5 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 4 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 3 |
| [Command](appendix-a-glossary.md#t.command) | 5 |
| [Composure](appendix-a-glossary.md#t.composure) | 3 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 5 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 10 |


| Field | Value |
| --- | --- |
| save target | 4 |


**attacks**

| Entry | Reach | Strength | Penetration | Damage | Supply target | Accuracy modifier | Traits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | taper | 2 | 0 | — | 2 | 0 | [Place a tapered effect](01-battle.md#m.area_taper_place), [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) |
| 2 | contact | — | -2 | — | — | 0 | [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |
| 3 | contact | bearer plus 1 | -1 | 1 | — | 0 | [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


| Field | Value |
| --- | --- |
| effects | [Optional editor adaptation for climbing units](07-independent-units.md#m.editorial_climber), [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression), [Use direct movement equipment](01-battle.md#m.straight_transit) |
| gate | shoot or charge |
| editorial alternative | Yes |


**evasive striker**

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 6 |
| [Strength](appendix-a-glossary.md#t.strength) | 4 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 5 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 4 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 4 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 4 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 10 |


| Field | Value |
| --- | --- |
| save target | — |


**attacks**

| Entry | Reach | Strength | Penetration | Damage | Supply target | Accuracy modifier | Traits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | contact | — | -2 | — | — | 0 | [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |
| 2 | contact | bearer plus 1 | -1 | 1 | — | 0 | [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |


**effects**

| Field | Value |
| --- | --- |
| 1 | [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) |
| 2 | [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) |
| 3 | [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| 4 | [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) |
| 5 | [Reduce the first injury roll](01-battle.md#m.injury_buffer) |
| 6 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) |


**suppression immune**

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
| attacks | (reach = contact · strength = 7 · penetration = -3 · damage = 2 · supply target = — · accuracy modifier = 0 · traits = ∅) |
| effects | [Control a major opponent at the final-phase opening](07-independent-units.md#m.external_hunter), [Apply the primary or optional replacement profile](06-encounters.md#m.hunt_profile) |
| gate | charge |
| immune | suppression, finishing action |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place a tapered effect](01-battle.md#m.area_taper_place) · [Bind a recipient after a successful wound check](01-battle.md#m.binding_hit) · [Optional editor adaptation for climbing units](07-independent-units.md#m.editorial_climber) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Control a major opponent at the final-phase opening](07-independent-units.md#m.external_hunter) · [Test before an enemy targets a major opponent](04-moderated-play.md#m.external_resolve_gate) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Apply the primary or optional replacement profile](06-encounters.md#m.hunt_profile) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Use direct movement equipment](01-battle.md#m.straight_transit) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack)

`m.major_fixed_profile` · Source pp. 67, 71, 73, 75, 88, 90, 91, 92, 272, 363, 364, 413, 414

**Procedures specified elsewhere**

[Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) · [Limit nearby units to one action](01-battle.md#m.ability_nearby_action_cap) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) · [Temporarily add a condition property to one item](01-battle.md#m.ability_add_burning_trait)

<a id="topic-273"></a>

## Private secondary objectives

1. **Agree.** Both participants must agree to use private objectives and both sides must be eligible. An active partnership normally prevents their use.
2. **Deal.** Add two distinct jokers to a standard 52-card deck. The lower-rated participant draws first. On equal ratings roll off on D6. Each participant shuffles the remaining deck and draws one private card. Show a joker immediately and replace it with two private draws. Drawing both jokers can give one participant three objectives. [Deal and look up cards by suit and rank](#m.campaign_private_draw "Book page")
3. **Reveal.** Read each card’s trigger before deploying. Keep the card secret until that trigger. When disclosure is optional, the holder chooses whether to reveal. In the lookup, ace is 1, jack 11, queen 12 and king 13.
4. **Resolve.** Apply the card’s effect and settle the reward at its stated time. Discard it once resolved unless the entry retains effects or a later reward. Settle each card once. [Resolve a private objective](#m.campaign_private_resolution "Book page")

Revealing an objective can start a task whose reward is settled later. For example, with the two of spades reveal the card on the first objective action in the enemy deployment zone. Tally successful two-slot actions across your crew. Three successes by battle end earn D3 standing, even if three different units each contributed once. The ace of spades instead tracks a streak by a single unit. [Two of spades](#m.private_zone_total) · [Ace of spades](#m.private_zone_streak)

### Specification

<a id="m.campaign_private_draw"></a>

#### Deal private objectives

**When** — During pre-battle preparation  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Both participants agree to use private objectives and their sides are eligible.

**Check** — At equal ratings, higher D6 result draws first.

**Result** — Use this optional system only when both participants agree. With a 52-card four-suit deck and two distinct wildcards, let the lower-rated participant shuffle and draw privately first. When ratings tie, roll off on D6. Each participant shuffles the remaining deck before drawing. Immediately show each drawn wildcard and replace it with two private draws; two wildcards can give the same participant three objectives.

**Exceptions and limits**

- An active partnership normally prevents use of this module.

**suits**

**spades**

| Field | Value |
| --- | --- |
| 1 | [Complete three consecutive actions with one unit](04-moderated-play.md#m.private_zone_streak) |
| 2 | [Accumulate three objective actions across a side](04-moderated-play.md#m.private_zone_total) |
| 3 | [Test an improved item on a random crew member](04-moderated-play.md#m.private_improved_item) |
| 4 | [Destroy doors or damage a selected terrain feature](04-moderated-play.md#m.private_terrain_damage) |
| 5 | [Reach five opposing casualties](04-moderated-play.md#m.private_five_casualties) |
| 6 | [Place a token on a randomly selected opponent](04-moderated-play.md#m.private_place_token) |
| 7 | [Keep opponents away from a nominated site](04-moderated-play.md#m.private_hold_site) |
| 8 | [End the battle with four units in the enemy zone](04-moderated-play.md#m.private_four_in_zone) |
| 9 | [Remove a senior and leave no opposing seniors on the board](04-moderated-play.md#m.private_remove_seniors) |
| 10 | [Cause qualifying falls and count further enemies](04-moderated-play.md#m.private_caused_falls) |
| 11 | [Remove an enemy with an unarmed attack](04-moderated-play.md#m.private_unarmed_removal) |
| 12 | [Remove all opposing trainees or three lowest-value line members](04-moderated-play.md#m.private_clear_trainees) |
| 13 | [Win within the round limit](04-moderated-play.md#m.private_fast_win) |


**hearts**

| Field | Value |
| --- | --- |
| 1 | [Remove a randomly selected opposing unit](04-moderated-play.md#m.private_random_enemy) |
| 2 | [Protect a nominated junior and reward its contribution](04-moderated-play.md#m.private_protect_junior) |
| 3 | [Search distinct sites for a hidden objective](04-moderated-play.md#m.private_hidden_object) |
| 4 | [End a successful contact attack before wounding](04-moderated-play.md#m.private_waive_wounds) |
| 5 | [Cause distinct opponents to panic](04-moderated-play.md#m.private_panic_total) |
| 6 | [Reduce opposing hit penalties during the battle](04-moderated-play.md#m.private_exposed_crew) |
| 7 | [Collect currency through a contact action](04-moderated-play.md#m.private_collect_in_contact) |
| 8 | [Remove an opponent under a falling unit](04-moderated-play.md#m.private_falling_recipient) |
| 9 | [Produce a large injury pool containing a removal face](04-moderated-play.md#m.private_injury_pool) |
| 10 | [Remove an enemy outside all enemy witnesses’ sight](04-moderated-play.md#m.private_unwitnessed_removal) |
| 11 | [Fire five qualifying weapons without wounding](04-moderated-play.md#m.private_unsuccessful_volley) |
| 12 | [Shadow a selected enemy until battle end](04-moderated-play.md#m.private_follow_target) |
| 13 | [Collect income for nonfatal casualties on both sides](04-moderated-play.md#m.private_treatment_income) |


**clubs**

| Field | Value |
| --- | --- |
| 1 | [Restrict command support and reward participants on victory](04-moderated-play.md#m.private_limited_command) |
| 2 | [Reduce four ratings on a random crew member](04-moderated-play.md#m.private_injured_start) |
| 3 | [Draw reserves in exchange for risking all experience](04-moderated-play.md#m.private_added_reserves) |
| 4 | [Retry supply checks while taking more ranged damage](04-moderated-play.md#m.private_reserve_supply) |
| 5 | [Worsen composure and reward a win](04-moderated-play.md#m.private_reduced_composure) |
| 6 | [Deploy first and concede the opening priority roll](04-moderated-play.md#m.private_opposing_priority) |
| 7 | [Switch control of the first removed line member](04-moderated-play.md#m.private_reverse_line) |
| 8 | [Award each successful finisher once](04-moderated-play.md#m.private_finish_once) |
| 9 | [Disable group activation for the first senior to activate](04-moderated-play.md#m.private_block_group) |
| 10 | [Enter contact with two models and remove all contacted enemies](04-moderated-play.md#m.private_crowded_contact) |
| 11 | [Reward each rallying unit once](04-moderated-play.md#m.private_rally_once) |
| 12 | [Reward distinct units for surviving applicable hazards](04-moderated-play.md#m.private_hazard_once) |
| 13 | [Ignore minor injuries and take higher persistent results](04-moderated-play.md#m.private_ignore_minor) |


**diamonds**

| Field | Value |
| --- | --- |
| 1 | [Incapacitate or remove four distinct enemies in one round](04-moderated-play.md#m.private_round_casualties) |
| 2 | [Remove an isolated opponent in contact combat](04-moderated-play.md#m.private_isolated_contact) |
| 3 | [Account for at least half of the opposing crew](04-moderated-play.md#m.private_half_absent) |
| 4 | [Observe a high but failed resolve check](04-moderated-play.md#m.private_failed_resolve) |
| 5 | [Complete checks at three distinct nominated sites](04-moderated-play.md#m.private_three_sites) |
| 6 | [Search an opposing contact casualty with a growing modifier](04-moderated-play.md#m.private_cumulative_search) |
| 7 | [Leave every on-board opponent prone](04-moderated-play.md#m.private_all_prone) |
| 8 | [Record the enemy commander and withdraw the recorder](04-moderated-play.md#m.private_record_and_exit) |
| 9 | [Complete three central actions with the nominated carrier](04-moderated-play.md#m.private_centre_counter) |
| 10 | [Pay an opposing side to withdraw a junior unit](04-moderated-play.md#m.private_induce_exit) |
| 11 | [Withdraw the nominated carrier from the opposing zone](04-moderated-play.md#m.private_courier_round) |
| 12 | [Gather three incapacitated units near a marked point](04-moderated-play.md#m.private_three_incapacitated) |
| 13 | [Lose the nominated unit to a contact weapon](04-moderated-play.md#m.private_selected_casualty) |


| Field | Value |
| --- | --- |
| cards per suit | 13 |
| wildcards | 2 |
| initial draws each | 1 |
| replacement draws per wildcard | 2 |


**Related rules** — [Private objective](appendix-a-glossary.md#t.hidden_assignment) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Campaign partnership](appendix-a-glossary.md#r.campaign_partnership) · [Complete three consecutive actions with one unit](04-moderated-play.md#m.private_zone_streak) · [Accumulate three objective actions across a side](04-moderated-play.md#m.private_zone_total) · [Test an improved item on a random crew member](04-moderated-play.md#m.private_improved_item) · [Destroy doors or damage a selected terrain feature](04-moderated-play.md#m.private_terrain_damage) · [Reach five opposing casualties](04-moderated-play.md#m.private_five_casualties) · [Place a token on a randomly selected opponent](04-moderated-play.md#m.private_place_token) · [Keep opponents away from a nominated site](04-moderated-play.md#m.private_hold_site) · [End the battle with four units in the enemy zone](04-moderated-play.md#m.private_four_in_zone) · [Remove a senior and leave no opposing seniors on the board](04-moderated-play.md#m.private_remove_seniors) · [Cause qualifying falls and count further enemies](04-moderated-play.md#m.private_caused_falls) · [Remove an enemy with an unarmed attack](04-moderated-play.md#m.private_unarmed_removal) · [Remove all opposing trainees or three lowest-value line members](04-moderated-play.md#m.private_clear_trainees) · [Win within the round limit](04-moderated-play.md#m.private_fast_win) · [Remove a randomly selected opposing unit](04-moderated-play.md#m.private_random_enemy) · [Protect a nominated junior and reward its contribution](04-moderated-play.md#m.private_protect_junior) · [Search distinct sites for a hidden objective](04-moderated-play.md#m.private_hidden_object) · [End a successful contact attack before wounding](04-moderated-play.md#m.private_waive_wounds) · [Cause distinct opponents to panic](04-moderated-play.md#m.private_panic_total) · [Reduce opposing hit penalties during the battle](04-moderated-play.md#m.private_exposed_crew) · [Collect currency through a contact action](04-moderated-play.md#m.private_collect_in_contact) · [Remove an opponent under a falling unit](04-moderated-play.md#m.private_falling_recipient) · [Produce a large injury pool containing a removal face](04-moderated-play.md#m.private_injury_pool) · [Remove an enemy outside all enemy witnesses’ sight](04-moderated-play.md#m.private_unwitnessed_removal) · [Fire five qualifying weapons without wounding](04-moderated-play.md#m.private_unsuccessful_volley) · [Shadow a selected enemy until battle end](04-moderated-play.md#m.private_follow_target) · [Collect income for nonfatal casualties on both sides](04-moderated-play.md#m.private_treatment_income) · [Restrict command support and reward participants on victory](04-moderated-play.md#m.private_limited_command) · [Reduce four ratings on a random crew member](04-moderated-play.md#m.private_injured_start) · [Draw reserves in exchange for risking all experience](04-moderated-play.md#m.private_added_reserves) · [Retry supply checks while taking more ranged damage](04-moderated-play.md#m.private_reserve_supply) · [Worsen composure and reward a win](04-moderated-play.md#m.private_reduced_composure) · [Deploy first and concede the opening priority roll](04-moderated-play.md#m.private_opposing_priority) · [Switch control of the first removed line member](04-moderated-play.md#m.private_reverse_line) · [Award each successful finisher once](04-moderated-play.md#m.private_finish_once) · [Disable group activation for the first senior to activate](04-moderated-play.md#m.private_block_group) · [Enter contact with two models and remove all contacted enemies](04-moderated-play.md#m.private_crowded_contact) · [Reward each rallying unit once](04-moderated-play.md#m.private_rally_once) · [Reward distinct units for surviving applicable hazards](04-moderated-play.md#m.private_hazard_once) · [Ignore minor injuries and take higher persistent results](04-moderated-play.md#m.private_ignore_minor) · [Incapacitate or remove four distinct enemies in one round](04-moderated-play.md#m.private_round_casualties) · [Remove an isolated opponent in contact combat](04-moderated-play.md#m.private_isolated_contact) · [Account for at least half of the opposing crew](04-moderated-play.md#m.private_half_absent) · [Observe a high but failed resolve check](04-moderated-play.md#m.private_failed_resolve) · [Complete checks at three distinct nominated sites](04-moderated-play.md#m.private_three_sites) · [Search an opposing contact casualty with a growing modifier](04-moderated-play.md#m.private_cumulative_search) · [Leave every on-board opponent prone](04-moderated-play.md#m.private_all_prone) · [Record the enemy commander and withdraw the recorder](04-moderated-play.md#m.private_record_and_exit) · [Complete three central actions with the nominated carrier](04-moderated-play.md#m.private_centre_counter) · [Pay an opposing side to withdraw a junior unit](04-moderated-play.md#m.private_induce_exit) · [Withdraw the nominated carrier from the opposing zone](04-moderated-play.md#m.private_courier_round) · [Gather three incapacitated units near a marked point](04-moderated-play.md#m.private_three_incapacitated) · [Lose the nominated unit to a contact weapon](04-moderated-play.md#m.private_selected_casualty)

`m.campaign_private_draw` · Source pp. 273, 282

<a id="m.campaign_private_resolution"></a>

#### Resolve a private objective

**When** — At the objective’s specified reveal point  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side holds the objective.

**Choice** — The holder decides whether to reveal when an objective expressly makes disclosure optional.

**Result** — Keep the card secret until its own reveal trigger. Resolve its effects and earned rewards, then discard it unless its entry retains effects or a later reward. Do not settle an already discarded card again.

**Exceptions and limits**

- An objective may specify different handling after resolution.

**Related rules** — [Private objective](appendix-a-glossary.md#t.hidden_assignment) · [Deal private objectives](04-moderated-play.md#m.campaign_private_draw)

`m.campaign_private_resolution` · Source pp. 273

<a id="m.private_zone_streak"></a>

#### Complete three consecutive actions with one unit

**When** — Reveal on the first attempt at the objective action.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The acting unit is inside the opposing deployment zone and spends a two-slot action.

**Result** — Record each successful action. When one unit completes three consecutively, gain D3+1 standing.

**Exceptions and limits**

- The text does not define whether an unrelated intervening action interrupts the streak. Track consecutive qualifying actions under the agreed reading.
- The action is recorded on success, but the card supplies no separate success roll.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 1 |
| action cost | 2 |
| successes | 3 |
| reward | D3+1 standing |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Activation](appendix-a-glossary.md#t.activation) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.private_zone_streak` · Source pp. 274

<a id="m.private_zone_total"></a>

#### Accumulate three objective actions across a side

**When** — Reveal on the first objective action; evaluate the award at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. A friendly unit takes the two-slot action in the opposing deployment zone.

**Result** — Record each successful action. At battle end gain D3 standing if the side has at least three successes, which may come from different units.

**Exceptions and limits**

- The card calls for successful attempts but specifies no separate test. The similarly named action in the other assignment deck has different rules.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 2 |
| action cost | 2 |
| successes | 3 |
| reward | D3 standing |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Action](appendix-a-glossary.md#t.action) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.private_zone_total` · Source pp. 274

<a id="m.private_improved_item"></a>

#### Test an improved item on a random crew member

**When** — Reveal at battle start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. One friendly crew member is selected randomly.

**Choice** — Identify one weapon carried by the drawn member.

**Result** — Increase one of that member’s weapons by one strength and one damage for this battle. If the side wins, gain D3 standing.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 3 |
| strength | 1 |
| damage | 1 |
| reward | D3 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Damage](appendix-a-glossary.md#t.damage)

`m.private_improved_item` · Source pp. 274

<a id="m.private_terrain_damage"></a>

#### Destroy doors or damage a selected terrain feature

**When** — Reveal at battle start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Use the requirement for the current board format.

**Choice** — On the open board choose the qualifying feature.

**Result** — On the walled board destroy at least three doors. On the open board select terrain within 6 inches of the centre and destroy its eight reserve points against resistance eight. Attacks hit it automatically, and the damaged feature remains on the board. Completing the applicable objective earns D3 standing.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 4 |
| walled doors | 3 |
| open centre radius | 6 |
| feature resistance | 8 |
| feature reserve | 8 |
| reward | D3 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Set a passage state](01-battle.md#m.door_state) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Board](appendix-a-glossary.md#t.board)

`m.private_terrain_damage` · Source pp. 274

<a id="m.private_five_casualties"></a>

#### Reach five opposing casualties

**When** — Reveal at battle end if the requirement is met.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. At least five enemy members are casualties. Exclude units that fled.

**Result** — Gain D3+1 standing.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 5 |
| minimum enemy casualties | 5 |
| reward | D3+1 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.private_five_casualties` · Source pp. 274

<a id="m.private_place_token"></a>

#### Place a token on a randomly selected opponent

**When** — Reveal at battle start and draw one opposing crew member at random.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. A friendly unit in base contact with that particular opponent may perform a one-slot nonrepeatable action.

**Result** — Successful placement earns D3 standing. The stated additional D3 standing depends on the opponent’s history at battle end. Check whether that unit avoided both incapacitation and casualty removal throughout the battle.

**Exceptions and limits**

- The action has no explicit test. The word additional suggests an earlier success, but the bonus sentence explicitly tests only the target’s history. If the action never succeeded, its eligibility needs a ruling.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 6 |
| action cost | 1 |
| placement | D3 standing |
| supplement | D3 standing |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Action](appendix-a-glossary.md#t.action) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_place_token` · Source pp. 274

<a id="m.private_hold_site"></a>

#### Keep opponents away from a nominated site

**When** — Reveal at battle start and check control at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Choose a feature or tile at least 12 inches from the friendly deployment zone.

**Choice** — Choose a feature or tile and retain the selection.

**Result** — Gain D3 standing if no opponent is within 6 inches of the selected feature or, when using a tile, no opponent occupies that tile.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 7 |
| own zone min | 12 |
| feature exclusion | 6 |
| reward | D3 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Board](appendix-a-glossary.md#t.board) · [Position](appendix-a-glossary.md#t.position)

`m.private_hold_site` · Source pp. 275

<a id="m.private_four_in_zone"></a>

#### End the battle with four units in the enemy zone

**When** — Reveal at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Four or more friendly units are in the enemy deployment zone.

**Result** — Gain D6 standing.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 8 |
| minimum units | 4 |
| reward | D6 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Position](appendix-a-glossary.md#t.position) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.private_four_in_zone` · Source pp. 275

<a id="m.private_remove_seniors"></a>

#### Remove a senior and leave no opposing seniors on the board

**When** — Reveal when a friendly unit removes an opposing commander or deputy as a casualty.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. At battle end there are no opposing commanders or deputies on the board.

**Result** — Gain D6 standing.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 9 |
| opposing seniors remaining | 0 |
| reward | D6 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_remove_seniors` · Source pp. 275

<a id="m.private_caused_falls"></a>

#### Cause qualifying falls and count further enemies

**When** — Reveal when a friendly action knocks an enemy into a pit or causes a fall that removes it as a casualty.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. For the supplementary award the battle must end with three or more enemies qualifying across those two routes.

**Result** — Gain D3 standing immediately, then another D3 standing if the battle-end threshold is reached.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 10 |
| supplement at | 3 |
| initial | D3 standing |
| supplement | D3 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Resolve a fall](01-battle.md#m.fall) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_caused_falls` · Source pp. 275

<a id="m.private_unarmed_removal"></a>

#### Remove an enemy with an unarmed attack

**When** — Reveal when the unarmed attack removes its target.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. A friendly unit made the attack and the removed unit was an enemy.

**Result** — Gain D3 standing, replaced by D6 when the removed target was a commander or deputy.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 11 |
| ordinary | D3 standing |
| senior | D6 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy)

`m.private_unarmed_removal` · Source pp. 275

<a id="m.private_clear_trainees"></a>

#### Remove all opposing trainees or three lowest-value line members

**When** — Reveal on fulfilling the applicable removal requirement.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The cardholder’s side must cause the required removals.

**Result** — If the opposing crew has trainees, remove every one as a casualty. If it has none, remove the three lowest-valued opposing line members. Completion earns D6 standing.

**Exceptions and limits**

- Record a tie resolution if equal costs straddle third place. A crew with fewer than three line members has no stated reduced requirement.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 12 |
| fallback count | 3 |
| reward | D6 standing |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Trainee](appendix-a-glossary.md#t.trainee) · [Line member](appendix-a-glossary.md#t.line_member) · [Roster rating](appendix-a-glossary.md#t.roster_value)

`m.private_clear_trainees` · Source pp. 275

<a id="m.private_fast_win"></a>

#### Win within the round limit

**When** — Reveal at battle end after a qualifying victory.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The side won in no more than ten rounds.

**Result** — Gain D6 standing. Replace this by 2D6 standing if the victory took five rounds or fewer.

| Field | Value |
| --- | --- |
| suit | spades |
| rank | 13 |
| outer round limit | 10 |
| higher round limit | 5 |
| rewards | D6 standing, 2D6 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Round](appendix-a-glossary.md#t.round) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.private_fast_win` · Source pp. 275

<a id="m.private_random_enemy"></a>

#### Remove a randomly selected opposing unit

**When** — Reveal at battle start after enemy crew selection and before any deployment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The opponent shuffles its crew cards and draws the target. At battle end that target must be a casualty.

**Result** — Add D6×10 currency to reserve, or 2D6×10 if a contact weapon or the finishing action produced the casualty.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 1 |
| ordinary | 10*D6 currency |
| contact or finisher | 10*2D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Combine panic checks for an immediate contact finish under the optional ruling](01-battle.md#m.contact_finish_panic)

`m.private_random_enemy` · Source pp. 276

<a id="m.private_protect_junior"></a>

#### Protect a nominated junior and reward its contribution

**When** — Reveal at battle start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Randomly select a friendly trainee, or a line member if the side has no trainees.

**Result** — At battle end, a selected member who suffered no wounds earns the side ten currency. If that member also inflicted at least one wound on an enemy, replace ten with D6×10 currency.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 2 |
| unwounded | 10 |
| also wounded enemy | 10*D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Trainee](appendix-a-glossary.md#t.trainee) · [Line member](appendix-a-glossary.md#t.line_member) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

`m.private_protect_junior` · Source pp. 276

<a id="m.private_hidden_object"></a>

#### Search distinct sites for a hidden objective

**When** — Reveal on the first attempt at a two-slot search during the battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. On a walled board search within 3 inches of a duct. On an open board use the raised area of a feature roughly 12 inches across or smaller.

**Check** — Roll D6 on an eligible search; five or six succeeds.

**Result** — A successful search pays 2D6×10 currency. On failure exclude that site from remaining possible locations. The last unsearched site succeeds automatically.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 3 |
| action cost | 2 |
| duct radius | 3 |
| approximate feature width | 12 |
| success threshold | 5 |
| reward | 10*2D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Board](appendix-a-glossary.md#t.board) · [Action](appendix-a-glossary.md#t.action)

`m.private_hidden_object` · Source pp. 276

<a id="m.private_waive_wounds"></a>

#### End a successful contact attack before wounding

**When** — May reveal after a friendly unit scores a successful contact attack against the enemy commander.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The cardholder elects to forgo every wound roll for those hits.

**Choice** — End the attack for the award or resolve it normally.

**Result** — End the attack with no further effect. Gain D6×10 currency, replaced by 2D6×10 if the attacking unit was the friendly commander.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 4 |
| ordinary | 10*D6 currency |
| commander | 10*2D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Commander](appendix-a-glossary.md#t.commander) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

`m.private_waive_wounds` · Source pp. 276

<a id="m.private_panic_total"></a>

#### Cause distinct opponents to panic

**When** — Reveal at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Friendly actions caused at least two enemy units to acquire panic.

**Result** — Gain D3×10 currency for two, or D6×10 for three or more.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 5 |
| lower count | 2 |
| higher count | 3 |
| rewards | 10*D3 currency, 10*D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Interrupt for newly acquired panic](01-battle.md#m.panic_trigger) · [Currency](appendix-a-glossary.md#t.currency)

`m.private_panic_total` · Source pp. 276

<a id="m.private_exposed_crew"></a>

#### Reduce opposing hit penalties during the battle

**When** — Reveal at battle start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side holds this private objective. For this battle, reduce by one the opponent’s penalty to hit a unit on the holder’s side.

**Result** — Full cover therefore gives −1 to hit and partial cover gives no penalty. Winning earns 2D6×10 currency. If no friendly unit became a casualty, a win instead earns 3D6×10.

**Exceptions and limits**

- Both printed examples concern cover. The instruction states the hit penalty generally and does not explicitly limit the reduction to cover or say how it combines with other penalties.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 6 |
| cover penalty reduction | 1 |
| ordinary | 10*2D6 currency |
| no casualties | 10*3D6 currency |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll) · [Apply numeric damage](01-battle.md#m.impact_damage)

`m.private_exposed_crew` · Source pp. 276

<a id="m.private_collect_in_contact"></a>

#### Collect currency through a contact action

**When** — Reveal the first time a friendly unit performs the one-slot nonrepeatable collection action.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The actor is in base contact with an opposing unit.

**Result** — Gain D3×10 currency, replaced by D6×10 if the target is an enemy commander or deputy.

**Exceptions and limits**

- The general private-card rule discards after resolution. The entry uses plural wording about actions against seniors but does not expressly retain the card for repeated payouts.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 7 |
| action cost | 1 |
| ordinary | 10*D3 currency |
| senior | 10*D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Action](appendix-a-glossary.md#t.action) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy)

`m.private_collect_in_contact` · Source pp. 277

<a id="m.private_falling_recipient"></a>

#### Remove an opponent under a falling unit

**When** — Reveal when a falling unit lands on an enemy and causes that enemy’s removal.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The falling unit may belong to either side.

**Result** — Gain 2D6×10 currency. Use 3D6×10 if the removed enemy was a commander or deputy.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 8 |
| ordinary | 10*2D6 currency |
| senior | 10*3D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Resolve a fall](01-battle.md#m.fall) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_falling_recipient` · Source pp. 277

<a id="m.private_injury_pool"></a>

#### Produce a large injury pool containing a removal face

**When** — Reveal when a friendly unit’s one attack rolls its injury dice together.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. At least three dice are in that pool and at least one shows casualty removal.

**Result** — Gain D6×10 currency.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 9 |
| minimum dice | 3 |
| required removal faces | 1 |
| reward | 10*D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Resolve each injury face](01-battle.md#m.injury_outcome) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.private_injury_pool` · Source pp. 277

<a id="m.private_unwitnessed_removal"></a>

#### Remove an enemy outside all enemy witnesses’ sight

**When** — Reveal when the cardholder removes an enemy and no enemy witness has sight to either the actor or the target.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Check sight to both units.

**Result** — Gain D3×10 currency. A contact weapon used for the removal increases the award to D6×10 instead.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 10 |
| ordinary | 10*D3 currency |
| contact | 10*D6 currency |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Position](appendix-a-glossary.md#t.position) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_unwitnessed_removal` · Source pp. 277

<a id="m.private_unsuccessful_volley"></a>

#### Fire five qualifying weapons without wounding

**When** — Reveal at the end of a qualifying round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The side fired five or more weapons carrying a circular-area, multiple-hit or burning property during that round and caused no wounds.

**Result** — Gain 2D6×10 currency.

**Exceptions and limits**

- The printed wording can be read as no wounds from the qualifying firing, or no wounds caused by the side in the round. Record the wound scope used.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 11 |
| minimum weapons | 5 |
| wounds | 0 |
| reward | 10*2D6 currency |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Roll the supply die](01-battle.md#m.shot_supply) · [Locate a missed circular effect](01-battle.md#m.area_circle_scatter) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply)

`m.private_unsuccessful_volley` · Source pp. 277

<a id="m.private_follow_target"></a>

#### Shadow a selected enemy until battle end

**When** — Reveal at battle start and randomly select an opposing crew member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. A friendly unit within 12 inches can spend its two slots to follow that target.

**Result** — That unit makes no other action this turn. If the target moves, move the follower to keep within 12 inches unless an impassable feature or enemy model stops it. If a friendly unit is still following the target at battle end, gain D6 standing.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 12 |
| action cost | 2 |
| max gap | 12 |
| reward | D6 standing |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Position](appendix-a-glossary.md#t.position) · [Action](appendix-a-glossary.md#t.action) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.private_follow_target` · Source pp. 277

<a id="m.private_treatment_income"></a>

#### Collect income for nonfatal casualties on both sides

**When** — Reveal at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Count each friendly or enemy unit removed as a casualty unless it died on the immediate-death result of 66.

**Result** — For each qualifying unit gain D3×10 currency. Use D6×10 instead for a qualifying unit with the designated medical-table result.

**Exceptions and limits**

- The source gives no numeric mapping for its special medical-result label. Supply that classification explicitly when using the higher per-member award.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 13 |
| ordinary each | 10*D3 currency |
| medical each | 10*D6 currency |
| excluded result | 66 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_treatment_income` · Source pp. 277

<a id="m.private_limited_command"></a>

#### Restrict command support and reward participants on victory

**When** — Reveal at battle start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The commander’s example-based flight support is limited to 6 inches. Any friendly member outside sight of all other friendlies worsens command and composure targets by one, capped at 12+.

**Result** — Apply those restrictions through the scenario. If the side wins, every participating friendly member gains D3 experience in addition to scenario rewards.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 1 |
| aura inches | 6 |
| isolated target delta | 1 |
| ceiling | 12 |
| reward each | D3 XP |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Pass flight checks by example](01-battle.md#m.flight_command) · [Command](appendix-a-glossary.md#t.command) · [Composure](appendix-a-glossary.md#t.composure)

`m.private_limited_command` · Source pp. 278

<a id="m.private_injured_start"></a>

#### Reduce four ratings on a random crew member

**When** — Reveal at battle start and select a random member of the friendly crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Apply the changes for this game.

**Result** — Reduce movement and strength by one and worsen the contact and ranged accuracy thresholds by one. If that member finishes without ever having been incapacitated or removed, give it D6 additional experience.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 2 |
| movement | -1 |
| strength | -1 |
| contact target | 1 |
| ranged target | 1 |
| reward | D6 XP |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Profile](appendix-a-glossary.md#t.profile) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_injured_start` · Source pp. 278

<a id="m.private_added_reserves"></a>

#### Draw reserves in exchange for risking all experience

**When** — May reveal at the start of any round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Randomly select roster members outside the current crew.

**Choice** — Choose a round in which to play the card.

**Result** — Place D3 randomly selected members in the friendly deployment area and add them to the crew for the scenario. If the side loses, none of its units gain any experience for that game.

**Exceptions and limits**

- If the outside-crew pool is smaller than the rolled D3, a shortened draw is not specified.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 3 |
| reinforcements | D3 |
| failure | no unit XP for game |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Roster](appendix-a-glossary.md#t.roster) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_added_reserves` · Source pp. 278

<a id="m.private_reserve_supply"></a>

#### Retry supply checks while taking more ranged damage

**When** — Reveal at battle start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Apply both effects for this scenario.

**Result** — Every friendly crew member may retry failed supply checks. Ranged-weapon hits against friendly units deal one extra damage. Each friendly crew member that survives without casualty removal gains D3 additional experience.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 4 |
| incoming ranged damage delta | 1 |
| reward each | D3 XP |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Roll the supply die](01-battle.md#m.shot_supply) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_reserve_supply` · Source pp. 278

<a id="m.private_reduced_composure"></a>

#### Worsen composure and reward a win

**When** — Reveal at battle start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Friendly members worsen their composure target by two for this game, up to 12+.

**Result** — On a win each friendly member gains D3 extra experience. Replace this by D6 each if the winning side had no casualties.

**Exceptions and limits**

- Use the reward’s stated recipient scope; the card does not expressly resolve whether each unit includes off-crew members.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 5 |
| composure target delta | 2 |
| ceiling | 12 |
| ordinary each | D3 XP |
| no casualty each | D6 XP |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Composure](appendix-a-glossary.md#t.composure) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_reduced_composure` · Source pp. 278

<a id="m.private_opposing_priority"></a>

#### Deploy first and concede the opening priority roll

**When** — Reveal before either side deploys.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The cardholder must set up before the opponent even if the scenario normally says otherwise.

**Result** — The opponent automatically wins the first priority roll and adds one to all later priority rolls. At battle end each friendly crew member surviving without casualty removal gains D3 extra experience.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 6 |
| first priority | opponent |
| later priority modifier | 1 |
| reward each | D3 XP |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Priority marker](appendix-a-glossary.md#t.order_marker) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_opposing_priority` · Source pp. 278

<a id="m.private_reverse_line"></a>

#### Switch control of the first removed line member

**When** — Reveal on the first casualty removal of a friendly line member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Exclude trainees, commanders and deputies.

**Result** — Keep the unit on the board, remove all existing effects including burning and depletion, and restore its original wound capacity. The opponent controls it for the rest of the scenario. A friendly member removing it gains D6 experience. Do not roll persistent injury for the switched unit.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 7 |
| restore | starting wound reserve |
| controller | opponent |
| reward | D6 XP |
| persistent rolls | 0 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Line member](appendix-a-glossary.md#t.line_member) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

`m.private_reverse_line` · Source pp. 279

<a id="m.private_finish_once"></a>

#### Award each successful finisher once

**When** — Reveal on the first successful finishing action by a friendly member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The member performing a qualifying action has not already received experience from this card.

**Result** — Give that member one additional experience. Retain the effect for further friendly members’ finishing actions for this battle. Each member may receive one point from this card.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 8 |
| max each | 1 |
| reward each | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Combine panic checks for an immediate contact finish under the optional ruling](01-battle.md#m.contact_finish_panic) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_finish_once` · Source pp. 279

<a id="m.private_block_group"></a>

#### Disable group activation for the first senior to activate

**When** — Reveal the first time a friendly commander or deputy activates.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The selected senior may not initiate group activations during the game.

**Result** — If the selected senior finishes without casualty removal it gains D6 experience as a commander or D3 as a deputy.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 9 |
| commander | D6 XP |
| deputy | D3 XP |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Nominate a command group](01-battle.md#m.group_nominate) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy)

`m.private_block_group` · Source pp. 279

<a id="m.private_crowded_contact"></a>

#### Enter contact with two models and remove all contacted enemies

**When** — Reveal when a friendly unit moves into base contact with at least two models.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The second reward requires removing all enemies in base contact during the same activation in which the card was revealed.

**Result** — Give the moving unit D3 experience on reveal. If it then fulfills the removal clause, give it another D3.

**Exceptions and limits**

- With no contacted enemy, the supplemental qualification is unspecified.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 10 |
| initial models | 2 |
| initial | D3 XP |
| supplement | D3 XP |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Position](appendix-a-glossary.md#t.position) · [Activation](appendix-a-glossary.md#t.activation) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.private_crowded_contact` · Source pp. 279

<a id="m.private_rally_once"></a>

#### Reward each rallying unit once

**When** — Reveal when a friendly unit rallies from panic.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Apply this card through the rest of the battle.

**Result** — Give the rallying unit one experience if it has not already gained experience from this card.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 11 |
| unit limit | 1 |
| reward each | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_rally_once` · Source pp. 279

<a id="m.private_hazard_once"></a>

#### Reward distinct units for surviving applicable hazards

**When** — Reveal on the first qualifying hazard survived by a friendly unit.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. A friendly unit qualifies by clearing a pit in a jump, remaining alive after taking fall damage, or surviving an interaction with a hazard that could damage it.

**Result** — Give one experience to that unit and to each later qualifying friendly member once during the battle.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 12 |
| max each | 1 |
| reward each | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Resolve a fall](01-battle.md#m.fall) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_hazard_once` · Source pp. 279

<a id="m.private_ignore_minor"></a>

#### Ignore minor injuries and take higher persistent results

**When** — Reveal the first time a friendly member suffers a minor injury.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. From reveal until game end, apply the benefit and the increased injury risk.

**Result** — Friendly units ignore the effects of minor injuries. Whenever rolling a lasting injury, roll two full D66 results and use the higher. At battle end each friendly crew member still alive gains D3 additional experience.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 13 |
| persistent rolls | 2 |
| selection | higher |
| reward each | D3 XP |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Minor injury](appendix-a-glossary.md#t.minor_injury) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.private_ignore_minor` · Source pp. 279

<a id="m.private_round_casualties"></a>

#### Incapacitate or remove four distinct enemies in one round

**When** — Reveal at the end of the qualifying round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Friendly actions incapacitated or removed at least four distinct opposing units during that round.

**Result** — Draw one random tactical card.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 1 |
| minimum distinct | 4 |
| random draws | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_round_casualties` · Source pp. 280

<a id="m.private_isolated_contact"></a>

#### Remove an isolated opponent in contact combat

**When** — Reveal when an enemy is removed by a friendly contact attack.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The target was out of sight of its own other models and more than 12 inches from every one of them.

**Result** — Draw one random tactical card.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 2 |
| exclusive distance | 12 |
| random draws | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Resolve a contact hit](01-battle.md#m.contact_hit) · [Position](appendix-a-glossary.md#t.position) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_isolated_contact` · Source pp. 280

<a id="m.private_half_absent"></a>

#### Account for at least half of the opposing crew

**When** — Reveal as soon as the threshold is reached.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. At least half of the opposing crew are incapacitated, removed as casualties or still held off-board as reinforcements.

**Result** — Draw one random tactical card. Count a unit only once across those categories.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 3 |
| fraction | 1, 2 |
| random draws | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_half_absent` · Source pp. 280

<a id="m.private_failed_resolve"></a>

#### Observe a high but failed resolve check

**When** — Reveal when an opposing unit fails a resolve check with a result of at least ten.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Both the numerical threshold and failure must be true.

**Result** — Draw one random tactical card.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 4 |
| minimum failed roll | 10 |
| random draws | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve](appendix-a-glossary.md#t.resolve) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_failed_resolve` · Source pp. 280

<a id="m.private_three_sites"></a>

#### Complete checks at three distinct nominated sites

**When** — Reveal at battle start and choose three terrain features or door controls.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Each chosen site is at least 6 inches from the friendly deployment area and all pairs of sites are at least 8 inches apart.

**Result** — A unit within 1 inch of a selected site may take a two-slot action and make a reasoning check. Success marks that site. Once all three distinct sites have succeeded, draw one random tactical card.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 5 |
| sites | 3 |
| zone min | 6 |
| pair min | 8 |
| action distance | 1 |
| action cost | 2 |
| random draws | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Select three eligible objective sites](01-battle.md#m.setup_objective_sites) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_three_sites` · Source pp. 280

<a id="m.private_cumulative_search"></a>

#### Search an opposing contact casualty with a growing modifier

**When** — Reveal at the first enemy removal caused by friendly contact combat or the finishing action.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Count earlier enemy removals by the same two methods.

**Result** — Roll D6 and add one per qualifying earlier removal. At six or more the side may draw one random tactical card.

**Exceptions and limits**

- If the first check fails, whether to attempt again at later qualifying removals is unspecified. Record the interpretation used.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 6 |
| threshold | 6 |
| modifier per previous | 1 |
| random draws | 1 |
| random draw optional | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Combine panic checks for an immediate contact finish under the optional ruling](01-battle.md#m.contact_finish_panic) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_cumulative_search` · Source pp. 280

<a id="m.private_all_prone"></a>

#### Leave every on-board opponent prone

**When** — Reveal at the end of a round when every enemy unit on the board is prone.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Ignore opposing crew members that are off-board.

**Result** — Draw one random tactical card.

**Exceptions and limits**

- If no enemy remains on the board, record whether the table allows the empty-set reading.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 7 |
| all on board prone | Yes |
| random draws | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_all_prone` · Source pp. 281

<a id="m.private_record_and_exit"></a>

#### Record the enemy commander and withdraw the recorder

**When** — The record action is available upon activation within 6 inches of the enemy commander; no separate reveal timing is printed.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. A unit must spend both action slots to record and later begin an activation in its own deployment area.

**Choice** — Choose whether the recorder withdraws.

**Result** — The participant may remove that recorder without casualty and draw one random tactical card.

**Exceptions and limits**

- No card-specific reveal window is specified; record the agreed disclosure timing.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 8 |
| record distance | 6 |
| action cost | 2 |
| exit | own zone activation start |
| random draws | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Activation](appendix-a-glossary.md#t.activation) · [Commander](appendix-a-glossary.md#t.commander) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_record_and_exit` · Source pp. 281

<a id="m.private_centre_counter"></a>

#### Complete three central actions with the nominated carrier

**When** — Reveal at battle start and randomly select a friendly crew member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. Only that unit can perform the designated two-slot action.

**Choice** — After the third qualifying action the holder may take the random draw or decline it.

**Result** — Count actions the carrier completes within 6 inches of the centre. The third plants the objective and makes one random tactics draw available. If casualty removal interrupts the carrier before that point, resolve the fragmentation hazard immediately at its position.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 9 |
| action cost | 2 |
| actions required | 3 |
| centre radius | 6 |
| random draws | 1 |
| random draw optional | Yes |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Resolve a hazard on approach](06-encounters.md#m.container_hazard_proximity) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Five-inch displacement marker profile](01-battle.md#m.profile_catalogue_marker_displacement)

`m.private_centre_counter` · Source pp. 281

<a id="m.private_induce_exit"></a>

#### Pay an opposing side to withdraw a junior unit

**When** — Reveal the first time a friendly unit performs the specified one-slot nonrepeatable action.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. It must be in base contact with an opposing line member or trainee. A commander or deputy is ineligible.

**Result** — The target tests resolve. A pass has no effect. A failure pays the opposing side D3×10 currency units. Remove a successfully bribed line member without a casualty. Discard the objective and draw a random tactics card on the first successful bribe.

**Exceptions and limits**

- The eligibility sentence includes trainees. The removal sentence names only a line member, leaving the board exit of a successfully bribed trainee unspecified.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 10 |
| action cost | 1 |
| opposing currency | 10*D3 |
| random draws | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve](appendix-a-glossary.md#t.resolve) · [Currency](appendix-a-glossary.md#t.currency) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_induce_exit` · Source pp. 281

<a id="m.private_courier_round"></a>

#### Withdraw the nominated carrier from the opposing zone

**When** — Reveal at battle start and randomly select one friendly crew member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. At round end the selected unit is in the enemy deployment area.

**Choice** — Elect whether to withdraw.

**Result** — The participant may discard the objective and withdraw the nominated unit without casualty to draw one random tactical card.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 11 |
| exit timing | round end |
| random draws | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Position](appendix-a-glossary.md#t.position) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_courier_round` · Source pp. 281

<a id="m.private_three_incapacitated"></a>

#### Gather three incapacitated units near a marked point

**When** — Reveal at battle start and select a board point at least 12 inches from the friendly deployment area.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. At any time there are at least three incapacitated units within 6 inches of the selected point.

**Result** — Discard this objective and draw one random tactical card. Units from either side count.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 12 |
| zone min | 12 |
| radius | 6 |
| minimum units | 3 |
| random draws | 1 |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Position](appendix-a-glossary.md#t.position) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_three_incapacitated` · Source pp. 281

<a id="m.private_selected_casualty"></a>

#### Lose the nominated unit to a contact weapon

**When** — Reveal at battle start and select a random friendly crew member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participant drew this optional private objective. The selected unit is removed as a casualty by a contact weapon.

**Choice** — For a qualifying senior, choose between the random draw and a chosen card.

**Result** — Draw one random tactical card. If the nominated unit was a commander or deputy, the participant may choose a tactical card instead.

| Field | Value |
| --- | --- |
| suit | diamonds |
| rank | 13 |
| ordinary draw | random |
| senior option | chosen |


**Related rules** — [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve a private objective](04-moderated-play.md#m.campaign_private_resolution) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Allocate tactical cards](06-encounters.md#m.card_hand)

`m.private_selected_casualty` · Source pp. 281

<a id="topic-282"></a>

## Commercial alliances and delegated units

Record the partner, its benefits and its obligations when the agreement begins. Whenever the partner’s entry calls for a test, add the number of tests **already made this cycle** to D6. For example, a natural 5 on the third test becomes 7 and breaks the agreement. A total of 5 or 6 suspends the benefits for the next game while obligations continue. [Agreement](#m.campaign_partner_contract) · [Strain test](#m.campaign_partner_test)

Determine whether the selected partner supplies a group before finalizing the crew. A commercial delegation enters as one crew choice with all of its members. Its commander and deputy can lead group activations within the delegation. The side’s own senior units cannot include representatives in their group activations. Pages 283–288 give the partner terms and pages 289–294 give the delegation rules.

### Specification

<a id="m.campaign_partner_contract"></a>

#### Enter a partnership

**When** — At campaign start or before a battle  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The organizer enables partnerships and the side normally has no current partner.

**Choice** — Choose an offered eligible partner, including one supplied by the organizer. The organizer may require sides to select a partner when setting up the optional module.

**Result** — Record the chosen eligible partner, benefits and obligations. The agreement lasts through the current phase unless ended earlier. While active, exclude private objectives and ordinary roster assistance.

**Exceptions and limits**

- An early break by the side normally prevents another agreement until the next phase. The organizer may override the phase lock. A partnership test that breaks the agreement has its own cycle- or week-based waiting interval.
- Participants in a standalone game may agree to use partnerships. A specific rule may lift the ordinary one-partner cap.
- The organizer may require every campaign side to take a partner and may offer additional partners. Otherwise use the listed eligible pool: six options for each classification. The active phase is occupation or takeover in the asset-control campaign and expansion or justice in the two-market campaign.

**Related rules** — [Campaign partnership](appendix-a-glossary.md#r.campaign_partnership) · [Deal private objectives](04-moderated-play.md#m.campaign_private_draw) · [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window)

`m.campaign_partner_contract` · Source pp. 282, 295

<a id="m.campaign_partner_test"></a>

#### Resolve partnership strain

**When** — When a partner’s benefit or obligation calls for a test  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The optional partnership is active.

**Check** — Roll D6 plus the number of earlier tests of this partnership in the current cycle.

**Result** — On 1–4 retain full terms. On 5–6 suspend benefits for the next game while obligations continue. On 7+ end the agreement and block another partnership until the following campaign cycle.

**Related rules** — [Campaign partnership](appendix-a-glossary.md#r.campaign_partnership) · [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window)

`m.campaign_partner_test` · Source pp. 282

<a id="m.partnership_week_window"></a>

#### Apply the alternative partnership test interval

**When** — Whenever the secondary-classification partnership requires a test  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A partner benefit or obligation in the week-based version calls for a check.

**Result** — Add the number of earlier tests of that agreement in the current campaign week to one D6. On 1–4 continue. On 5–6 suspend benefits next battle while obligations still apply. At 7+ break the agreement and bar a replacement until the following campaign week.

**Exceptions and limits**

- A side in classification one selects from the first partner pool, while classification two selects from the alternate pool. Ordinary early termination at the side’s initiative follows the separate phase rule.

| Field | Value |
| --- | --- |
| thresholds | (1, 4, continue), (5, 6, suspend benefits next game), (7, —, break) |
| prior test window | current campaign week |
| first pool | water, fuel, processing, labour, finance, metal |
| alternate pool | import, impersonation, substitute equipment, consumables, displaced house, ability |


**Related rules** — [External partnership](appendix-a-glossary.md#t.partnership) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Side classification](appendix-a-glossary.md#t.alignment_record)

`m.partnership_week_window` · Source pp. 282, 295, 296

<a id="m.commercial_recovery_support"></a>

#### Receive or improve an early-recovery support member

**When** — While offering 283 applies, then at the end of the pre-battle experience step.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll D6 per member marked absent for injury under the support member’s rule.

**Result** — Receive the ordinary support member without payment. If already employing one, improve its early-return threshold from six to five or six. A recovered member is available for that battle.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Injury absence](appendix-a-glossary.md#t.campaign_absence)

`m.commercial_recovery_support` · Source pp. 247, 283

<a id="m.commercial_package_283"></a>

#### Select the commercial recovery support agreement

**When** — When choosing a commercial partner and throughout its agreement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Choose one offered partner category.

**Result** — Apply the recovery support benefit, the shared support check with maximum total 10, and the encounter-selection duty. Apply the additional linked obligation at its stated time.

| Field | Value |
| --- | --- |
| benefits | [Receive or improve an early-recovery support member](04-moderated-play.md#m.commercial_recovery_support), [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) |
| obligations | [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty), [Pay a commercial share from scenario currency](04-moderated-play.md#m.commercial_currency_levy) |
| max support total | 10 |
| delegation page | 290 |
| ordinary hires | 0 |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Receive or improve an early-recovery support member](04-moderated-play.md#m.commercial_recovery_support) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty) · [Pay a commercial share from scenario currency](04-moderated-play.md#m.commercial_currency_levy) · [Field the commercial representative party on page 290](04-moderated-play.md#m.commercial_delegation_290)

`m.commercial_package_283` · Source pp. 283

<a id="m.commercial_support"></a>

#### Request or receive a commercial support group

**When** — During pre-battle selection.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The commercial support benefit applies.

**Choice** — Request support, or receive compulsory support when defending one of the four duty encounters.

**Check** — Roll D6 plus current standing. The maximum supportive totals for offerings 283 through 288 are 10, 11, 9, 10, 11 and 9 respectively.

**Result** — A requested group joins on a total at or below its limit. A compulsory group joins at either result; exceeding its limit also tests the agreement. Add the whole supplied group to the crew at no hire cost, including when normal selection is random. Offerings 283–287 use representative groups 290–294 respectively. Offering 288 instead adds D3+2 ordinary temporary hires.

**Exceptions and limits**

- The compulsory clause is printed within the benefit while the defence-selection obligation appears separately. If a warning has suspended all benefits, the source does not explicitly reconcile a forced contingent with that suspension.

| Field | Value |
| --- | --- |
| maximum totals | 283 = 10 · 284 = 11 · 285 = 9 · 286 = 10 · 287 = 11 · 288 = 9 |
| defence scenarios | scenario.container_raid, scenario.guarded_supplies, scenario.moving_cargo, scenario.protected_unit |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty) · [Field one complete representative party in one crew slot](04-moderated-play.md#m.commercial_representatives) · [Choose a hire and validate its equipment allowance](03-campaigns.md#m.hire_contract_loadout)

`m.commercial_support` · Source pp. 283, 284, 285, 286, 287, 288, 289

<a id="m.commercial_defence_duty"></a>

#### Restrict an allied side’s encounter selection

**When** — During pre-battle encounter selection.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The allied side would ordinarily choose the scenario.

**Choice** — Roll, or bypass the roll and test the agreement to choose freely.

**Check** — On D6 faces one through three, choose one of the four designated encounters and defend. On four or higher choose normally.

**Result** — The restricted choices are the container raid, guarded supplies, moving cargo and protected unit encounters. Accepting a forced duty does not itself trigger a strain test. Compulsory representatives use a separate check.

| Field | Value |
| --- | --- |
| scenarios | scenario.container_raid, scenario.guarded_supplies, scenario.moving_cargo, scenario.protected_unit |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test)

`m.commercial_defence_duty` · Source pp. 283, 284, 285, 286, 287, 288

<a id="m.commercial_currency_levy"></a>

#### Pay a commercial share from scenario currency

**When** — During the post-battle sequence.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The partnership is offering 283, 284 or 287 and this scenario granted currency.

**Choice** — Keep the entire reward and test, or pay the share.

**Check** — Roll D3 and multiply by ten for the share.

**Result** — Pay up to the currency actually earned. If the roll exceeds the scenario award, pay it all and test the agreement. A roll exactly equal to the award requires no test.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Currency](appendix-a-glossary.md#t.currency)

`m.commercial_currency_levy` · Source pp. 283, 284, 287

<a id="m.commercial_supply"></a>

#### Improve the supply property of eligible ranged items

**When** — While offering 284 is active.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The owned item is one of the three listed output-family sizes, a combination item with that component, or has the burning property.

**Result** — Remove the restrictive supply property if present. An eligible item that lacked the restriction instead gains automatic replenishment.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) · [Mid-range profile with repeating and higher-strength modes](01-battle.md#m.profile_catalogue_repeat_or_surge) · [Long repeating profile with an unstable circular alternative](01-battle.md#m.profile_catalogue_repeat_or_area_surge) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply)

`m.commercial_supply` · Source pp. 284

<a id="m.commercial_package_284"></a>

#### Select the commercial supply support agreement

**When** — When choosing a commercial partner and throughout its agreement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Choose one offered partner category.

**Result** — Apply the supply support benefit, the shared support check with maximum total 11, and the encounter-selection duty. Apply the additional linked obligation at its stated time.

| Field | Value |
| --- | --- |
| benefits | [Improve the supply property of eligible ranged items](04-moderated-play.md#m.commercial_supply), [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) |
| obligations | [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty), [Pay a commercial share from scenario currency](04-moderated-play.md#m.commercial_currency_levy) |
| max support total | 11 |
| delegation page | 291 |
| ordinary hires | 0 |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Improve the supply property of eligible ranged items](04-moderated-play.md#m.commercial_supply) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty) · [Pay a commercial share from scenario currency](04-moderated-play.md#m.commercial_currency_levy) · [Field the commercial representative party on page 291](04-moderated-play.md#m.commercial_delegation_291)

`m.commercial_package_284` · Source pp. 284

<a id="m.commercial_injury_retry"></a>

#### Reroll a lasting injury for an allied unit

**When** — When a roster member would roll a lasting injury under offering 285.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Keep the original result or replace it.

**Check** — For a replacement make a new ordered D66 roll.

**Result** — Use the second result even when worse. The replacement is final for this benefit.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

`m.commercial_injury_retry` · Source pp. 285

<a id="m.commercial_package_285"></a>

#### Select the commercial injury support agreement

**When** — When choosing a commercial partner and throughout its agreement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Choose one offered partner category.

**Result** — Apply the injury support benefit, the shared support check with maximum total 9, and the encounter-selection duty. Apply the additional linked obligation at its stated time.

| Field | Value |
| --- | --- |
| benefits | [Reroll a lasting injury for an allied unit](04-moderated-play.md#m.commercial_injury_retry), [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) |
| obligations | [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty), [Select a critical casualty before treatment](04-moderated-play.md#m.commercial_critical_levy) |
| max support total | 9 |
| delegation page | 292 |
| ordinary hires | 0 |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Reroll a lasting injury for an allied unit](04-moderated-play.md#m.commercial_injury_retry) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty) · [Select a critical casualty before treatment](04-moderated-play.md#m.commercial_critical_levy) · [Field the commercial representative party on page 292](04-moderated-play.md#m.commercial_delegation_292)

`m.commercial_package_285` · Source pp. 285

<a id="m.commercial_critical_levy"></a>

#### Select a critical casualty before treatment

**When** — At the start of post-battle step five, before medical escort.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side has a unit with a critical result from 61 through 65.

**Choice** — Surrender the selected unit or elect to use a medical escort and test the agreement.

**Check** — Draw one affected friendly member at random.

**Result** — Remove a surrendered member from the roster as though it died. An elected escort retains the selected member for the normal treatment procedure, including its ordinary costs and risks.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Resolve critical care](03-campaigns.md#m.injury_critical_care)

`m.commercial_critical_levy` · Source pp. 285

<a id="m.commercial_primary_skill"></a>

#### Grant a temporary primary skill to one senior member

**When** — During pre-battle preparation.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — One available commander or deputy belongs to the allied side.

**Choice** — Choose that member and one of its primary skills.

**Result** — Treat the member as having the extra skill for this battle only.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy)

`m.commercial_primary_skill` · Source pp. 286

<a id="m.commercial_package_286"></a>

#### Select the commercial skill training agreement

**When** — When choosing a commercial partner and throughout its agreement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Choose one offered partner category.

**Result** — Apply the skill training benefit, the shared support check with maximum total 10, and the encounter-selection duty. Apply the additional linked obligation at its stated time.

| Field | Value |
| --- | --- |
| benefits | [Grant a temporary primary skill to one senior member](04-moderated-play.md#m.commercial_primary_skill), [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) |
| obligations | [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty), [Resolve a commercial obligation over captives](04-moderated-play.md#m.commercial_captive_levy) |
| max support total | 10 |
| delegation page | 293 |
| ordinary hires | 0 |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Grant a temporary primary skill to one senior member](04-moderated-play.md#m.commercial_primary_skill) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty) · [Resolve a commercial obligation over captives](04-moderated-play.md#m.commercial_captive_levy) · [Field the commercial representative party on page 293](04-moderated-play.md#m.commercial_delegation_293)

`m.commercial_package_286` · Source pp. 286

<a id="m.commercial_captive_levy"></a>

#### Resolve a commercial obligation over captives

**When** — During post-battle custody handling.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side holds one or more captives under offering 286.

**Choice** — Transfer them immediately. Keeping or ordinarily selling captives instead tests the agreement. Alternatively accept a ransom in place of a rescue opportunity.

**Result** — For this alternative ransom, return the captive to its owner for half its value rounded up to a multiple of five, and break the partnership immediately.

**Exceptions and limits**

- The normal retain-or-sell alternative requires testing. The ransom causes a break without a die roll.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale)

`m.commercial_captive_levy` · Source pp. 286

<a id="m.commercial_reward_die"></a>

#### Add a die to a scenario currency reward

**When** — When offering 287 earns scenario currency.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Check** — Roll one more D6 than normal when calculating that reward.

**Result** — Include the extra die before applying the ordinary multiplier. The share owed after the battle still uses a separate levy procedure.

**Exceptions and limits**

- The printed example changes D6 times ten to 2D6 times ten. For a fixed award without a printed die or multiplier the text does not specify how to incorporate the extra die.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Pay a commercial share from scenario currency](04-moderated-play.md#m.commercial_currency_levy) · [Currency](appendix-a-glossary.md#t.currency)

`m.commercial_reward_die` · Source pp. 287

<a id="m.commercial_package_287"></a>

#### Select the commercial currency bonus agreement

**When** — When choosing a commercial partner and throughout its agreement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Choose one offered partner category.

**Result** — Apply the currency bonus benefit, the shared support check with maximum total 11, and the encounter-selection duty. Apply the additional linked obligation at its stated time.

| Field | Value |
| --- | --- |
| benefits | [Add a die to a scenario currency reward](04-moderated-play.md#m.commercial_reward_die), [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) |
| obligations | [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty), [Pay a commercial share from scenario currency](04-moderated-play.md#m.commercial_currency_levy) |
| max support total | 11 |
| delegation page | 294 |
| ordinary hires | 0 |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Add a die to a scenario currency reward](04-moderated-play.md#m.commercial_reward_die) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty) · [Pay a commercial share from scenario currency](04-moderated-play.md#m.commercial_currency_levy) · [Field the commercial representative party on page 294](04-moderated-play.md#m.commercial_delegation_294)

`m.commercial_package_287` · Source pp. 287

<a id="m.commercial_market_discount"></a>

#### Reduce rarity and price for market ranged items

**When** — When buying an eligible ranged weapon at the standard market.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Use the ordinary discount or test the agreement for the stronger discount.

**Check** — Roll D3.

**Result** — Reduce rarity by two. Subtract ten times the die from the price, or twenty times the die if taking the tested option. The final price has a minimum of five.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Currency](appendix-a-glossary.md#t.currency)

`m.commercial_market_discount` · Source pp. 288

<a id="m.commercial_package_288"></a>

#### Select the commercial market discount agreement

**When** — When choosing a commercial partner and throughout its agreement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Choose one offered partner category.

**Result** — Apply the market discount benefit, the shared support check with maximum total 9, and the encounter-selection duty. Apply the additional linked obligation at its stated time.

| Field | Value |
| --- | --- |
| benefits | [Reduce rarity and price for market ranged items](04-moderated-play.md#m.commercial_market_discount), [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) |
| obligations | [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty), [Transfer equipment carried by a dead member](04-moderated-play.md#m.commercial_dead_equipment) |
| max support total | 9 |
| delegation page | — |
| ordinary hires | D3+2 |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Reduce rarity and price for market ranged items](04-moderated-play.md#m.commercial_market_discount) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Restrict an allied side’s encounter selection](04-moderated-play.md#m.commercial_defence_duty) · [Transfer equipment carried by a dead member](04-moderated-play.md#m.commercial_dead_equipment) · [Choose a hire and validate its equipment allowance](03-campaigns.md#m.hire_contract_loadout)

`m.commercial_package_288` · Source pp. 288

<a id="m.commercial_dead_equipment"></a>

#### Transfer equipment carried by a dead member

**When** — At the post-battle roster update.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The member died during the battle or from a critical injury.

**Choice** — Give the partner the member’s carried weapons and equipment, or decline and test the agreement.

**Result** — On surrender remove the carried items from the side’s disposal. Declining this obligation leaves other applicable equipment recovery rules in effect.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.commercial_dead_equipment` · Source pp. 288

<a id="m.commercial_representatives"></a>

#### Field one complete representative party in one crew slot

**When** — At crew selection, during group activation and at a representative casualty.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use a fixed party from pages 290–294.

**Choice** — Select the entire party or leave it out.

**Result** — The leader, deputy and one or two guards take one crew slot together. For group activations and senior flight support their leader and deputy have those ranks only for their own representatives. Representatives cannot join another senior’s group. The leader’s order skill affects only another member of its own party. Other allied-side rules apply normally, including post-battle skills or equipment. Assign a casualty the 12–26 result without rolling. When both seniors leave play for any reason the remaining guards behave as though the side failed its morale test.

**Exceptions and limits**

- The variable group of ordinary hires from offering 288 is not described as one of these fixed representative parties.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Nominate a command group](01-battle.md#m.group_nominate) · [Pass flight checks by example](01-battle.md#m.flight_command) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Test collective morale](01-battle.md#m.side_morale_test) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Redirect a representative leader’s ranged hit](04-moderated-play.md#m.commercial_shield)

`m.commercial_representatives` · Source pp. 20, 49, 289, 290, 291, 292, 293, 294

<a id="m.commercial_shield"></a>

#### Redirect a representative leader’s ranged hit

**When** — When the head of a representative party takes a ranged hit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Transfer the hit and every effect to one of that party’s guards within two inches.

**Result** — Apply the entire hit to the selected guard. The deputy is not a protected recipient under this rule.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Field one complete representative party in one crew slot](04-moderated-play.md#m.commercial_representatives)

`m.commercial_shield` · Source pp. 289

<a id="m.commercial_rating_option"></a>

#### Apply the optional commercial party crew values

**When** — When calculating a battle’s crew rating.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Use the base treatment or elect the editor’s estimated crew values.

**Result** — The note describes the printed commercial-alliance treatment as adding zero to crew rating. Under the optional estimate, offerings 283 through 287 add respectively 600, 700, 600, 800 and 550. For offering 288 add 30 plus carried equipment value per ordinary hire.

**Exceptions and limits**

- This optional estimate is its own variant and describes the supplied allied participants. Ordinary independently hired units follow their contract rating rule.

| Field | Value |
| --- | --- |
| optional values | 283 = 600 · 284 = 700 · 285 = 600 · 286 = 800 · 287 = 550 · 288 = 30 plus equipment per unit |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Request or receive a commercial support group](04-moderated-play.md#m.commercial_support) · [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration)

`m.commercial_rating_option` · Source pp. 232, 289

<a id="m.commercial_delegation_290"></a>

#### Field the commercial representative party on page 290

**When** — When the commercial party joins the crew.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Select every indicated member as one crew slot.

**Result** — Field the listed leader, deputy and 1 guard. Use each unit’s complete ratings, equipment, skills and related effects. The leader’s order action may target only another member of this party.

**Exceptions and limits**

- Only one guard. Each officer and the guard have their own equipment and skills.

**members**

| Entry | Ratings | Equipment | Skills | Skill effects | Equipment variants |
| --- | --- | --- | --- | --- | --- |
| leader | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 7 · composure = 7 · resolve = 6 · reasoning = 6 | [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection), [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury), [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets), [Reduce the first injury roll](01-battle.md#m.injury_buffer), [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) | skill.contact.5, skill.command.5 | [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) = five plus · [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) = standard |
| deputy | movement allowance = 4 · contact accuracy = 5 · ranged accuracy = 4 · strength = 2 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 8 · composure = 8 · resolve = 6 · reasoning = 6 | [Nine-inch short-band direct-injury or delivery profile](01-battle.md#m.profile_catalogue_nine_inch_direct_injury), [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury), [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets), [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) | skill.mobility.3 | [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) = five plus · [Nine-inch short-band direct-injury or delivery profile](01-battle.md#m.profile_catalogue_nine_inch_direct_injury) = direct injury |
| guard 1 | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 5 · strength = 5 · resistance = 5 · reserve points = 3 · reflex = 4 · attack count = 2 · command = 8 · composure = 6 · resolve = 7 · reasoning = 7 | [Companion’s unmodified-strength contact displacement profile](01-battle.md#m.profile_catalogue_companion_contact_displacement), [Apply hazard protection and a breathing equipment combination](01-battle.md#m.protection_hazard_suit), [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) | skill.resolve.1 | [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) | [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) = undersuit |


| Field | Value |
| --- | --- |
| whole crew slots | 1 |
| special procedures | [Increase the allied side’s capture total for surviving representatives](04-moderated-play.md#m.commercial_capture_bonus), [Sell or ransom a captured unit at full value](04-moderated-play.md#m.commercial_immediate_redemption) |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Field one complete representative party in one crew slot](04-moderated-play.md#m.commercial_representatives) · [Redirect a representative leader’s ranged hit](04-moderated-play.md#m.commercial_shield) · [Increase the allied side’s capture total for surviving representatives](04-moderated-play.md#m.commercial_capture_bonus) · [Sell or ransom a captured unit at full value](04-moderated-play.md#m.commercial_immediate_redemption) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Nine-inch short-band direct-injury or delivery profile](01-battle.md#m.profile_catalogue_nine_inch_direct_injury) · [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Companion’s unmodified-strength contact displacement profile](01-battle.md#m.profile_catalogue_companion_contact_displacement) · [Apply hazard protection and a breathing equipment combination](01-battle.md#m.protection_hazard_suit) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer)

`m.commercial_delegation_290` · Source pp. 289, 290

<a id="m.commercial_capture_bonus"></a>

#### Increase the allied side’s capture total for surviving representatives

**When** — When checking at battle end whether an opposing unit is captured.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Add one if the leader did not become a casualty and one for each other member of the three-person party who did not become a casualty. Apply the resulting modifier to the otherwise applicable capture check.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Check for a captive](03-campaigns.md#m.custody_check) · [Check two-market custody after a sole-side finish](03-campaigns.md#m.market_custody_check)

`m.commercial_capture_bonus` · Source pp. 290

<a id="m.commercial_immediate_redemption"></a>

#### Sell or ransom a captured unit at full value

**When** — Immediately after capturing an opposing unit with the party’s benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Elect immediate full-value sale. The captive’s owner may prevent that sale by agreeing to an immediate ransom for the same value.

**Result** — The holder gains the captive’s full value. A successful ransom returns the unit to its owner. An immediate sale resolves before its side can attempt rescue. If no immediate sale is chosen, continue ordinary custody.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Negotiate immediate return](03-campaigns.md#m.custody_exchange) · [Currency](appendix-a-glossary.md#t.currency)

`m.commercial_immediate_redemption` · Source pp. 290

<a id="m.commercial_delegation_291"></a>

#### Field the commercial representative party on page 291

**When** — When the commercial party joins the crew.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Select every indicated member as one crew slot.

**Result** — Field the listed leader, deputy and 2 guards. Use each unit’s complete ratings, equipment, skills and related effects. The leader’s order action may target only another member of this party.

**Exceptions and limits**

- The two guards must select the same option. The equipment paragraph says all three receive the sensory marker although this party has four individuals across three profiles. It does not identify an omitted individual if three persons were intended.

**members**

| Entry | Ratings | Equipment | Skills | Skill effects | Equipment variants | Equipment options |
| --- | --- | --- | --- | --- | --- | --- |
| leader | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 7 · composure = 7 · resolve = 7 · reasoning = 6 | [Extended automatic-wound profile](01-battle.md#m.profile_catalogue_extended_auto), [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply), [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) | skill.concealment.3, skill.command.5 | [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) | [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) = burnout field · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) = standard | · |
| deputy | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 7 · composure = 8 · resolve = 7 · reasoning = 7 | [Strength-four tapered-area profile](01-battle.md#m.profile_catalogue_strength_four_template), [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength), [Resolve a field with a burnout risk](01-battle.md#m.field_burnout), [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) | skill.resolve.4 | [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) = standard · [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) = burnout field | · |
| guard 1 | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 8 · composure = 8 · resolve = 7 · reasoning = 7 | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) | skill.mobility.5 | [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) = standard | axe = [Contact profile with increased strength and restricted reactions](01-battle.md#m.profile_catalogue_strength_suppress_reaction) · club = [Two-damage contact profile with a positive armour modifier](01-battle.md#m.profile_catalogue_positive_armour_contact) |
| guard 2 | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 8 · composure = 8 · resolve = 7 · reasoning = 7 | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) | skill.mobility.5 | [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) = standard | axe = [Contact profile with increased strength and restricted reactions](01-battle.md#m.profile_catalogue_strength_suppress_reaction) · club = [Two-damage contact profile with a positive armour modifier](01-battle.md#m.profile_catalogue_positive_armour_contact) |


| Field | Value |
| --- | --- |
| whole crew slots | 1 |
| special procedures | [Enable or end the low-light encounter rules](04-moderated-play.md#m.commercial_darkness), [Resolve a marker attack before a representative leaves](04-moderated-play.md#m.commercial_exit_flash) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Field one complete representative party in one crew slot](04-moderated-play.md#m.commercial_representatives) · [Redirect a representative leader’s ranged hit](04-moderated-play.md#m.commercial_shield) · [Enable or end the low-light encounter rules](04-moderated-play.md#m.commercial_darkness) · [Resolve a marker attack before a representative leaves](04-moderated-play.md#m.commercial_exit_flash) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Extended automatic-wound profile](01-battle.md#m.profile_catalogue_extended_auto) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Strength-four tapered-area profile](01-battle.md#m.profile_catalogue_strength_four_template) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [Contact profile with increased strength and restricted reactions](01-battle.md#m.profile_catalogue_strength_suppress_reaction) · [Two-damage contact profile with a positive armour modifier](01-battle.md#m.profile_catalogue_positive_armour_contact) · [Thrown five-inch sensory-disruption profile](01-battle.md#m.profile_catalogue_throw_flash)

`m.commercial_delegation_291` · Source pp. 289, 291

<a id="m.commercial_darkness"></a>

#### Enable or end the low-light encounter rules

**When** — After crew selection but before deployment, or during any final phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — Announce low light before deployment; optionally end those rules in a final phase.

**Result** — Apply the ordinary low-light rules to the battle while enabled.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Check low-light target eligibility](06-encounters.md#m.dark_range) · [Expose the acting unit](06-encounters.md#m.dark_reveal)

`m.commercial_darkness` · Source pp. 291

<a id="m.commercial_exit_flash"></a>

#### Resolve a marker attack before a representative leaves

**When** — Immediately before removing any member of party 291 from play.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Centre an ordinary sensory-marker attack on the departing member and resolve it before removing that piece.

**Exceptions and limits**

- The trigger says removed from play and is not restricted to casualties. It applies to any party member independently of the disputed inventory wording.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Thrown five-inch sensory-disruption profile](01-battle.md#m.profile_catalogue_throw_flash)

`m.commercial_exit_flash` · Source pp. 291

<a id="m.commercial_delegation_292"></a>

#### Field the commercial representative party on page 292

**When** — When the commercial party joins the crew.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Select every indicated member as one crew slot.

**Result** — Field the listed leader, deputy and 2 guards. Use each unit’s complete ratings, equipment, skills and related effects. The leader’s order action may target only another member of this party.

**Exceptions and limits**

- The two guards have matching contact items and ordinary area-protection layers.

**members**

**leader**

| Field | Value |
| --- | --- |
| ratings | movement allowance = 4 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 7 · composure = 8 · resolve = 7 · reasoning = 6 |


**equipment**

| Field | Value |
| --- | --- |
| 1 | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) |
| 3 | [Add a recovery die for the equipment owner](01-battle.md#m.status_item_marker_recovery) |
| 4 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) |
| 5 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) |


| Field | Value |
| --- | --- |
| skills | skill.resolve.3, skill.command.5 |
| skill effects | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) |
| equipment variants | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) = five plus · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) = standard · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) = ordinary |


**deputy**

| Field | Value |
| --- | --- |
| ratings | movement allowance = 4 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 5 · attack count = 1 · command = 7 · composure = 8 · resolve = 8 · reasoning = 7 |
| equipment | [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury), [Resolve an attached marker’s independent shot at the owner’s target](01-battle.md#m.status_item_marker_shot), [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection), [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) |
| skills | skill.resolve.3 |
| skill effects | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) |
| equipment variants | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) = ordinary |


**guard 1**

| Field | Value |
| --- | --- |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 5 · strength = 4 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 2 · command = 8 · composure = 7 · resolve = 8 · reasoning = 8 |
| equipment | [Two-handed penetrating reach profile](01-battle.md#m.profile_catalogue_twohand_penetrating_reach), [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) |
| skills | skill.physical.3 |
| skill effects | [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) |
| equipment variants | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) = ordinary area layer |


**guard 2**

| Field | Value |
| --- | --- |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 5 · strength = 4 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 2 · command = 8 · composure = 7 · resolve = 8 · reasoning = 8 |
| equipment | [Two-handed penetrating reach profile](01-battle.md#m.profile_catalogue_twohand_penetrating_reach), [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) |
| skills | skill.physical.3 |
| skill effects | [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) |
| equipment variants | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) = ordinary area layer |


| Field | Value |
| --- | --- |
| whole crew slots | 1 |
| special procedures | [Check critical casualties for conversion and equipment transfer](04-moderated-play.md#m.commercial_critical_conversion) |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Field one complete representative party in one crew slot](04-moderated-play.md#m.commercial_representatives) · [Redirect a representative leader’s ranged hit](04-moderated-play.md#m.commercial_shield) · [Check critical casualties for conversion and equipment transfer](04-moderated-play.md#m.commercial_critical_conversion) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Add a recovery die for the equipment owner](01-battle.md#m.status_item_marker_recovery) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Resolve an attached marker’s independent shot at the owner’s target](01-battle.md#m.status_item_marker_shot) · [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Two-handed penetrating reach profile](01-battle.md#m.profile_catalogue_twohand_penetrating_reach) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers)

`m.commercial_delegation_292` · Source pp. 289, 292

<a id="m.commercial_critical_conversion"></a>

#### Check critical casualties for conversion and equipment transfer

**When** — During post-battle wrap-up.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A friendly or opposing unit was removed as a casualty during the battle and received a critical code from 61 to 65.

**Check** — Roll one D6 for each such unit.

**Result** — On six replace the critical result with 66. Immediately transfer all carried weapons and equipment including armour to the reserve of the side served by the party. Other die faces preserve the original injury.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.commercial_critical_conversion` · Source pp. 292

<a id="m.commercial_delegation_293"></a>

#### Field the commercial representative party on page 293

**When** — When the commercial party joins the crew.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Select every indicated member as one crew slot.

**Result** — Field the listed leader, deputy and 2 guards. Use each unit’s complete ratings, equipment, skills and related effects. The leader’s order action may target only another member of this party.

**Exceptions and limits**

- Choose one extended contact item or the pair of contact items for the leader. Both guards have the same loadout.

**members**

| Entry | Ratings | Equipment | Skills | Skill effects | Equipment variants | Equipment options |
| --- | --- | --- | --- | --- | --- | --- |
| leader | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 6 · strength = 4 · resistance = 4 · reserve points = 2 · reflex = 4 · attack count = 2 · command = 7 · composure = 6 · resolve = 7 · reasoning = 9 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets), [Reduce the first injury roll](01-battle.md#m.injury_buffer), [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) | skill.physical.5, skill.command.5 | [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate), [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) = four plus | reach = [Two-handed penetrating reach profile](01-battle.md#m.profile_catalogue_twohand_penetrating_reach) · pair = [Three-inch automatic-wound profile](01-battle.md#m.profile_catalogue_long_auto), [Contact accuracy, deflection and reaction restriction](01-battle.md#m.profile_catalogue_boosted_contact_deflect_disarm) |
| deputy | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 8 · composure = 7 · resolve = 7 · reasoning = 8 | [Extended automatic-wound profile](01-battle.md#m.profile_catalogue_extended_auto), [Pulling profile with hit continuation](01-battle.md#m.profile_catalogue_pull_through_target), [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers), [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) | skill.contact.3 | [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) = ordinary area layer | · |
| guard 1 | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 2 · command = 8 · composure = 7 · resolve = 8 · reasoning = 10 | [Two-handed penetrating reach profile](01-battle.md#m.profile_catalogue_twohand_penetrating_reach), [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers), [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) | skill.contact.6 | [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) = ordinary area layer | · |
| guard 2 | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 2 · command = 8 · composure = 7 · resolve = 8 · reasoning = 10 | [Two-handed penetrating reach profile](01-battle.md#m.profile_catalogue_twohand_penetrating_reach), [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers), [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) | skill.contact.6 | [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) = ordinary area layer | · |


| Field | Value |
| --- | --- |
| whole crew slots | 1 |
| special procedures | [Check one junior member after a qualifying removal](04-moderated-play.md#m.commercial_junior_reward) |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Field one complete representative party in one crew slot](04-moderated-play.md#m.commercial_representatives) · [Redirect a representative leader’s ranged hit](04-moderated-play.md#m.commercial_shield) · [Check one junior member after a qualifying removal](04-moderated-play.md#m.commercial_junior_reward) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) · [Two-handed penetrating reach profile](01-battle.md#m.profile_catalogue_twohand_penetrating_reach) · [Three-inch automatic-wound profile](01-battle.md#m.profile_catalogue_long_auto) · [Contact accuracy, deflection and reaction restriction](01-battle.md#m.profile_catalogue_boosted_contact_deflect_disarm) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Extended automatic-wound profile](01-battle.md#m.profile_catalogue_extended_auto) · [Pulling profile with hit continuation](01-battle.md#m.profile_catalogue_pull_through_target) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact)

`m.commercial_delegation_293` · Source pp. 289, 293

<a id="m.commercial_junior_reward"></a>

#### Check one junior member after a qualifying removal

**When** — During wrap-up.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — An allied line member or trainee caused an enemy casualty with a contact attack or finishing action.

**Check** — Draw one eligible member at random, then roll a D6.

**Result** — On one immediately delete that member with every carried weapon and equipment item. On six add D3 times ten to the side’s reserve. Faces two through five have no effect.

**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured) · [Resolve a contact attack and its replies in order](01-battle.md#m.contact_sequence) · [Roster](appendix-a-glossary.md#t.roster) · [Currency](appendix-a-glossary.md#t.currency)

`m.commercial_junior_reward` · Source pp. 293

<a id="m.commercial_delegation_294"></a>

#### Field the commercial representative party on page 294

**When** — When the commercial party joins the crew.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Select every indicated member as one crew slot.

**Result** — Field the listed leader, deputy and 2 guards. Use each unit’s complete ratings, equipment, skills and related effects. The leader’s order action may target only another member of this party.

**Exceptions and limits**

- Each guard chooses its own long-band profile or the solid-and-spread supply profile independently.

**members**

| Entry | Ratings | Equipment | Skills | Skill effects | Equipment variants | Equipment options | Optional modes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| leader | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 1 · command = 6 · composure = 5 · resolve = 7 · reasoning = 5 | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply), [Powered rear-attack item](01-battle.md#m.profile_catalogue_rear_power), [Resolve a displacement field](01-battle.md#m.field_displace), [Resolve an attached marker’s independent shot at the owner’s target](01-battle.md#m.status_item_marker_shot) | skill.concealment.2, skill.command.5 | [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex), [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) = standard | · | · |
| deputy | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 7 · composure = 6 · resolve = 7 · reasoning = 6 | [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output), [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration), [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets), [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) | skill.concealment.5 | [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) = five plus | · | · |
| guard 1 | movement allowance = 5 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 8 · composure = 6 · resolve = 8 · reasoning = 7 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | skill.concealment.5 | [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) | · | long = [Long-band displacement profile with three supply options](01-battle.md#m.profile_catalogue_long_displacement_accuracy) · spread = [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | spread = solid, spread · long = standard |
| guard 2 | movement allowance = 5 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 8 · composure = 6 · resolve = 8 · reasoning = 7 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | skill.concealment.5 | [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) | · | long = [Long-band displacement profile with three supply options](01-battle.md#m.profile_catalogue_long_displacement_accuracy) · spread = [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | spread = solid, spread · long = standard |


| Field | Value |
| --- | --- |
| whole crew slots | 1 |
| special procedures | [Try to seize the attacking role before encounter selection](04-moderated-play.md#m.commercial_reverse_roles) |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Field one complete representative party in one crew slot](04-moderated-play.md#m.commercial_representatives) · [Redirect a representative leader’s ranged hit](04-moderated-play.md#m.commercial_shield) · [Try to seize the attacking role before encounter selection](04-moderated-play.md#m.commercial_reverse_roles) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Powered rear-attack item](01-battle.md#m.profile_catalogue_rear_power) · [Resolve a displacement field](01-battle.md#m.field_displace) · [Resolve an attached marker’s independent shot at the owner’s target](01-battle.md#m.status_item_marker_shot) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Increase command group size for an equipped officer](01-battle.md#m.equipment_group_command_emblem) · [Long-band displacement profile with three supply options](01-battle.md#m.profile_catalogue_long_displacement_accuracy) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply)

`m.commercial_delegation_294` · Source pp. 289, 294

<a id="m.commercial_reverse_roles"></a>

#### Try to seize the attacking role before encounter selection

**When** — After pre-battle step two and before step three.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side served by party 294 would defend in any encounter.

**Choice** — Attempt the party leader’s command check. On success choose one of the two permitted ambush encounters.

**Check** — Roll a normal command check for that leader.

**Result** — On success play an open or central ambush with the allied side attacking. On failure the opponent remains attacker and chooses the encounter normally. Preserve any holding at stake and other campaign outcomes.

| Field | Value |
| --- | --- |
| eligible scenarios | scenario.open_ambush, scenario.central_ambush |


**Related rules** — [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Scenario](appendix-a-glossary.md#t.scenario) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.commercial_reverse_roles` · Source pp. 294

**Procedures specified elsewhere**

[Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only)

<a id="topic-295"></a>

## Alternative alliances and representatives

A class-two side chooses from the six alternative partners. Record the week of each strain test. Each earlier test this week adds one to the next roll, and a table-imposed break lasts until the following week. Ending an agreement early at the side’s initiative instead uses the phase restriction. [Partner eligibility](#m.alternative_partner_offer) · [Week-based test](#m.partnership_week_window)

Use the selected partner’s own entry to determine whether it supplies a group, a single representative or another benefit. Pages 301–304 give profiles and equipment. The optional crew values on page 301 are editorial estimates for groups that want representatives to count towards the rating comparison.

### Specification

<a id="m.alternative_partner_offer"></a>

#### Choose from the six alternative partnerships

**When** — At campaign start or before a battle.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The organizer enables this campaign option, or both independent-game participants consent. The entry procedure requires a side without a current partner.

**Choice** — Select an eligible partner when the moderator permits alliances, or by mutual consent in an independent game.

**Result** — Class two selects from importers, sponsors, workshop, distributors, dissidents or ability network. Class one uses the six commercial partners. Record benefits and obligations. Normally a side has one partner, receives no ordinary founding assistance and uses no private objectives. A side breaking its agreement early normally waits until next phase unless the moderator overrides this. A break imposed by the strain table instead names the following campaign week. The moderator can create new offers or require partnerships.

**Related rules** — [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [External partnership](appendix-a-glossary.md#t.partnership) · [Apply class-specific market, alliance and custody rights](03-campaigns.md#m.enterprise_class_rights) · [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll) · [Deal private objectives](04-moderated-play.md#m.campaign_private_draw)

`m.alternative_partner_offer` · Source pp. 295, 296, 297, 298, 299, 300

<a id="m.alternative_commander_gift"></a>

#### Attach and withdraw a partnership weapon

**When** — On formation and break-up of an importer agreement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — The commander may accept a randomly selected weapon from the restricted market’s imported section.

**Result** — Place the selected item on the commander’s card. Immediately withdraw that same weapon if the partnership breaks.

**Related rules** — [Look up restricted market offers on page 229](03-campaigns.md#m.market_list_229) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Adjust availability under two alternative partnerships](04-moderated-play.md#m.alternative_trade_access)

`m.alternative_commander_gift` · Source pp. 297

<a id="m.alternative_trade_access"></a>

#### Adjust availability under two alternative partnerships

**When** — When acquiring the relevant restricted-market items or checking the consumables supplier.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Result** — Importers reduce the legality threshold of imported weapons and gear by two. Distributors reduce both rarity and legality thresholds for all chemical consumables by two and suppress the supplier exhaustion check while partnered.

**Related rules** — [Market entry](appendix-a-glossary.md#t.market_offer) · [Choose from the six alternative partnerships](04-moderated-play.md#m.alternative_partner_offer) · [Check continued supplier access](01-battle.md#m.consumable_supply_loss)

`m.alternative_trade_access` · Source pp. 297, 299

<a id="m.alternative_contingent"></a>

#### Add free alternative representatives to the crew

**When** — Before choosing the starting crew.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — Take the representative for this battle, or test the partnership to decline mandatory support.

**Result** — Chosen representatives join the crew even under random selection. The importer party and workshop party each take one crew slot. The former is mandatory on its imposed encounter; the latter in any of those three encounters or whenever the roster includes substitute kit. The sponsor envoy is mandatory in concealed-unit, narrow-approach or protected-unit encounters. Distributors offer D3+2 basic contractors, mandatory in their three named encounters. The dissident envoy is mandatory against a patrol or partner of the commercial or central authority. The ability envoy is mandatory in resource harvest. There is no hiring fee.

| Field | Value |
| --- | --- |
| fee | 0 |
| distributor quantity | D3+2 |
| compulsory scenario pages | sponsors = 358, 349, 355 · distributors = 347, 352, 360 · ability network = 352 · workshop = 360, 355, 344 · importers if imposed = 360, 355, 344 |


**Related rules** — [Restrict a partner’s choice of encounter](04-moderated-play.md#m.alternative_mandated_scenario) · [Field a partner group as one crew choice](04-moderated-play.md#m.partnership_group_slot) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Prepare the concealed-unit encounter](06-encounters.md#m.infiltrator_setup) · [Set up the narrow board and small crews](06-encounters.md#m.narrow_approach_setup) · [Prepare an encounter with a protected defender](06-encounters.md#m.protected_setup) · [Field the sponsor’s single representative](04-moderated-play.md#m.delegate_sponsor_envoy) · [Field the workshop partner group](04-moderated-play.md#m.delegate_workshop_party) · [Field the importer partner group](04-moderated-play.md#m.delegate_importer_party) · [Configure the dissident representative’s equipment and skills](04-moderated-play.md#m.delegate_dissident_envoy) · [Configure the ability network’s representative](04-moderated-play.md#m.delegate_ability_envoy) · [Optionally include an estimated representative value in crew rating](04-moderated-play.md#m.delegate_optional_valuation)

`m.alternative_contingent` · Source pp. 297, 298, 299, 300, 301

<a id="m.partnership_group_slot"></a>

#### Field a partner group as one crew choice

**When** — During pre-battle crew selection  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side has an active importer or workshop partnership.

**Result** — The parties from the importer and workshop partners cost no recruitment fee and count as one crew slot each. If accepted, include all four importer members or all five workshop members even under random crew selection. The importer is required for its partner-imposed encounter; the workshop is required in the three stated encounters or when the roster includes substitute kit. A side can decline a compulsory group by testing the partnership.

**Exceptions and limits**

- When crew selection includes a carrier of a substitute weapon, the opponent may take a contract hunter without paying its fee. A carrier sold to the regular captive purchaser brings its full value.
- Page 298 describes a possible excess of two or three units. The explicit page 303 composition gives four additional units when all five members occupy one place.

| Field | Value |
| --- | --- |
| crew slots | 1 |
| members | workshop = 5 · importers = 4 |
| compulsory scenario pages | 360, 355, 344 |
| compulsory trigger | workshop = listed scenario, roster has substitute weapon · importers = partner imposed scenario |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Starting crew](appendix-a-glossary.md#t.starting_crew) · [External partnership](appendix-a-glossary.md#t.partnership) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Acquire and flag a discounted partner item](04-moderated-play.md#m.partnership_discount_substitute) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale) · [Restrict a partner’s choice of encounter](04-moderated-play.md#m.alternative_mandated_scenario) · [Choose attackers and add a commander to the sampled defence](06-encounters.md#m.leader_encounter_crews) · [Prepare an encounter with a protected defender](06-encounters.md#m.protected_setup) · [Place defenders near the centre before placing attackers](06-encounters.md#m.holdout_deploy) · [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Field the importer partner group](04-moderated-play.md#m.delegate_importer_party) · [Field the workshop partner group](04-moderated-play.md#m.delegate_workshop_party)

`m.partnership_group_slot` · Source pp. 297, 298, 302, 303

<a id="m.alternative_mandated_scenario"></a>

#### Restrict a partner’s choice of encounter

**When** — Before play when the partnered side may choose the encounter.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — Bypass the roll and choose freely by testing the partnership.

**Check** — Otherwise roll D6: one to three imposes the package, four to six leaves choice free.

**Result** — Importers require the designated-commander, protected-unit or central-defence encounter as attacker. Sponsors require container raid, container collection or moving cargo and prescribe no role. Distributors require crowded board, resource harvest or designated commander as attacker.

| Field | Value |
| --- | --- |
| by partner | importers = pages = 360, 355, 344 · required role = attacker · sponsors = pages = 338, 332, 350 · required role = — · distributors = pages = 347, 352, 360 · required role = attacker |


**Related rules** — [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Choose attackers and add a commander to the sampled defence](06-encounters.md#m.leader_encounter_crews) · [Prepare an encounter with a protected defender](06-encounters.md#m.protected_setup) · [Place defenders near the centre before placing attackers](06-encounters.md#m.holdout_deploy) · [Allocate raid cards using the two roster ratings](06-encounters.md#m.raid_roster_cards) · [Deploy from the two empty collection tiles](06-encounters.md#m.collection_deploy) · [Prepare an unobstructed route and deploy both crews](06-encounters.md#m.cargo_setup) · [Prepare two crews for an encounter with bystanders](06-encounters.md#m.crowd_setup) · [Select harvest crews and place deposits](06-encounters.md#m.harvest_setup)

`m.alternative_mandated_scenario` · Source pp. 297, 299

<a id="m.alternative_investigation"></a>

#### Resolve the absence following a delegation appearance

**When** — During settlement after fielding the importer party.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — Accept investigation or ignore it and test the partnership.

**Result** — Draw one random roster member who is outside recovery. That member misses the next battle.

**Related rules** — [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Injury absence](appendix-a-glossary.md#t.campaign_absence)

`m.alternative_investigation` · Source pp. 297

<a id="m.alternative_weekly_protection"></a>

#### Shield a nominated side from one classification change

**When** — At weekly opening and after fielding a sponsor representative.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — Choose any side, including your own, for the weekly protection.

**Result** — That side may ignore one action that would switch it to class two this week. After fielding the sponsor envoy, roll one die: six reclassifies the allied roster to class two. The side may avoid this roll by testing the partnership.

**Related rules** — [Record initial classification and permitted switches](03-campaigns.md#m.enterprise_alignment) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window)

`m.alternative_weekly_protection` · Source pp. 297

<a id="m.partnership_discount_substitute"></a>

#### Acquire and flag a discounted partner item

**When** — At the secondary market while the corresponding partnership is active  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — During an active substitute-equipment agreement, the side visits the secondary market. Any weapon may be bought in substitute form.

**Result** — Reduce rarity by 2. Charge 80% of price rounded down to a multiple of five. Treat the substitute as restricted at a rating equal to its adjusted rarity. Apply the contact-risk trait if the item has the contact trait or the item instability trait otherwise.

| Field | Value |
| --- | --- |
| rarity delta | -2 |
| price percent | 80 |
| round down to | 5 |
| example | regular cost = 120 · regular rarity = 11 · new cost = 95 · new rarity = 9 |


**Related rules** — [Market entry](appendix-a-glossary.md#t.market_offer) · [Trait](appendix-a-glossary.md#t.trait) · [External partnership](appendix-a-glossary.md#t.partnership) · [Set restricted-item availability](03-campaigns.md#m.market_secondary_restricted)

`m.partnership_discount_substitute` · Source pp. 298

<a id="m.alternative_workshop"></a>

#### Apply workshop privileges and opposing benefits

**When** — During the agreement, at crew selection and when selling a captive.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Result** — Treat the allied roster as having an ammunition support member outside its normal support limit. Allow restricted-market purchases of substitute weapons at the special terms. If the crew contains a bearer, its opponent may include a specialist contractor without a fee. A member armed with a substitute sells at full value. The compulsory workshop party uses roster-level possession for its trigger.

**Related rules** — [Acquire and flag a discounted partner item](04-moderated-play.md#m.partnership_discount_substitute) · [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Support member](appendix-a-glossary.md#t.support_member) · [Recruit the supply maintenance member](03-campaigns.md#m.auxiliary_profile_maintenance) · [Scale supply rerolls with available support](03-campaigns.md#m.support_supply_rerolls)

`m.alternative_workshop` · Source pp. 298

<a id="m.alternative_partner_tithe"></a>

#### Pay an alternative partner from reserve

**When** — During post-battle settlement.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — A distributor partner asks for a share only when the scenario earned currency. A dissident partner requires payment after every battle.

**Check** — Roll D3 and multiply by ten.

**Result** — Pay the amount or test the partnership. The dissident agreement explicitly requires a test if payment is unaffordable. The distributor text lets the side test instead of rolling but does not specify how to handle an already rolled share greater than its funds.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Currency](appendix-a-glossary.md#t.currency) · [Resolve dissident obligations and victory awards](04-moderated-play.md#m.alternative_opposition)

`m.alternative_partner_tithe` · Source pp. 299

<a id="m.alternative_opposition"></a>

#### Resolve dissident obligations and victory awards

**When** — When challenged for an asset and when settling a victory.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — Against a patrol, commercial partner or central-authority partner, accept a stake challenge or test the partnership.

**Result** — Winning against a class-one opponent grants D6 times ten currency. Against a designated opponent use 2D6 times ten and one standing instead. The representative is required against designated opponents.

**Related rules** — [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window)

`m.alternative_opposition` · Source pp. 299

<a id="m.alternative_power_grant"></a>

#### Permanently train one member and settle on dissolution

**When** — When the ability-network agreement forms and if the side breaks it.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — At founding of the agreement choose a member and generate one random power from the page 80 table. On break-up choose whether to pay the member’s value.

**Result** — The chosen member becomes an unlicensed power user and retains the power permanently. If the former partner does not receive that member’s value, delete the member from the roster.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt) · [Unit](appendix-a-glossary.md#t.unit) · [Draw a temporary ability and test for instability](01-battle.md#m.consumable_draw_ability)

`m.alternative_power_grant` · Source pp. 300

<a id="m.alternative_power_risk"></a>

#### Resolve pre-battle exclusion and post-battle exposure

**When** — Before crew selection, and after a battle in which the side used a power.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The indicated alternative partnership is active.

**Choice** — Instead of the pre-battle random choice or the post-battle roll, test the partnership.

**Check** — Before crew selection draw a random member outside recovery and test resolve. At settlement roll D6 plus the number of unlicensed power users who fought for the side.

**Result** — A failed pre-battle check excludes that member this game. A settlement score of seven or more forces a lasting injury roll on a randomly selected roster member.

**Exceptions and limits**

- The description for declining the post-battle roll mentions surrendering a partner member. It gives no additional roster-removal procedure.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

`m.alternative_power_risk` · Source pp. 300

<a id="m.delegate_optional_valuation"></a>

#### Optionally include an estimated representative value in crew rating

**When** — When valuing the starting crew for a battle with alternative partner representatives.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Under the baseline rule the allied party adds no crew rating, which can affect eligibility for lower-valued crew benefits. The editor proposes the following estimated additions: 600 for the importers, 500 for the dissident envoy, 500 for the sponsor envoy, 300 for the ability network and 400 for the workshop. For distributors add 30 per basic contractor plus that contractor’s equipped item costs. Apply this only to the crew actually fielded. The estimated value is not a recruitment fee.

| Field | Value |
| --- | --- |
| editorial | Yes |
| crew rating additions | importers = 600 · dissidents = 500 · sponsors = 500 · distributors = — · ability network = 300 · workshop = 400 |
| per distributor contractor | 30 |
| contractor equipment included | Yes |
| baseline addition | 0 |


**Related rules** — [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Field the importer partner group](04-moderated-play.md#m.delegate_importer_party) · [Field the workshop partner group](04-moderated-play.md#m.delegate_workshop_party) · [Field the sponsor’s single representative](04-moderated-play.md#m.delegate_sponsor_envoy) · [Configure the ability network’s representative](04-moderated-play.md#m.delegate_ability_envoy) · [Configure the dissident representative’s equipment and skills](04-moderated-play.md#m.delegate_dissident_envoy) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Field a partner group as one crew choice](04-moderated-play.md#m.partnership_group_slot)

`m.delegate_optional_valuation` · Source pp. 297, 298, 299, 300, 301

<a id="m.delegate_sponsor_envoy"></a>

#### Field the sponsor’s single representative

**When** — When the sponsor’s representative is included in the crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Use the supplied twelve ratings, toxin sidearm, toxin sword, four wearable beam items, mesh protection, accuracy field and targeting disguise. The representative has ranged evasion, deferred deployment and contact-hit evasion. Its narrative disguises confer no additional procedure beyond its listed equipment and skills.

| Field | Value |
| --- | --- |
| attributes | movement = 5 · contact accuracy = 3 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 3 · reflex = 4 · attacks = 2 · command = 7 · composure = 5 · resolve = 6 · reasoning = 6 |
| equipment | toxin sidearm, toxin sword, wearable beam, wearable beam, wearable beam, wearable beam, mesh protection, accuracy field, identity mask |
| skills | [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty), [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) |


**Related rules** — [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Protect the bearer while its disguise is active](01-battle.md#m.disguise_device) · [Modify ranged and contact accuracy while a visible field has power](01-battle.md#m.equipment_accuracy_field) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Auxiliary strength-one profile with three-inch reach](01-battle.md#m.profile_catalogue_auxiliary_three_inch_reach) · [Defensive direct-injury contact item](01-battle.md#m.profile_catalogue_defensive_injury) · [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets)

`m.delegate_sponsor_envoy` · Source pp. 72, 73, 297, 301

<a id="m.delegate_importer_party"></a>

#### Field the importer partner group

**When** — When the partner’s temporary party is included for this battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Include one commander, one deputy and 2 workers as one crew place. Use the three twelve-rating profiles and their skill lists. The commander carries the standard imported sling weapon, toxin knife, woven protection and injury reducer. The deputy has the two-mode scattergun, blade and mesh protection. Each worker takes a blade, fragment protection and its own choice of automatic or light sidearm. Apply the shared command, transfer, morale and persistent-injury rules only to this party. In other respects these are members of the allied side.

| Entry | Commander | Deputy | Worker | Automatic | Light |
| --- | --- | --- | --- | --- | --- |
| members | attributes = movement = 4 · contact accuracy = 4 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attacks = 2 · command = 7 · composure = 6 · resolve = 6 · reasoning = 6 · equipment = imported sling, toxin knife, woven armour, recovery booster · skills = [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) | attributes = movement = 4 · contact accuracy = 5 · ranged accuracy = 4 · strength = 2 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 8 · composure = 7 · resolve = 6 · reasoning = 6 · equipment = scattergun kit, fighting blade, mesh protection · skills = [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) | attributes = movement = 4 · contact accuracy = 3 · ranged accuracy = 4 · strength = 5 · resistance = 5 · reserve points = 3 · reflex = 4 · attacks = 2 · command = 8 · composure = 7 · resolve = 7 · reasoning = 7 · equipment = fighting blade, fragment armour · skills = ∅ | · | · |
| counts | 1 | 1 | 2 | · | · |
| worker kits | · | · | · | automatic sidearm | light sidearm |


**Related rules** — [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Field a partner group as one crew choice](04-moderated-play.md#m.partnership_group_slot) · [Restrict command scope within a partner group](04-moderated-play.md#m.partnership_group_command) · [Trigger group-only morale failure](04-moderated-play.md#m.partnership_group_morale) · [Redirect a ranged hit to a partner escort](04-moderated-play.md#m.partnership_group_transfer) · [Use a fixed no-lasting-penalty outcome for a temporary party casualty](04-moderated-play.md#m.delegate_group_injury) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Short repeating profile with enhanced penetration](01-battle.md#m.profile_catalogue_short_burst_penetration) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Limit deterioration of an ordinary protection threshold](01-battle.md#m.protection_save_floor)

`m.delegate_importer_party` · Source pp. 297, 302

<a id="m.partnership_group_command"></a>

#### Restrict command scope within a partner group

**When** — During grouped activation or command-based morale support  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The side fielded the import party or substitute-equipment party.

**Result** — The senior and deputy members can lead coordinated activations with members of their own party. No party member can join a group activation led from outside the party. Each senior or deputy confers its rank-based morale support only on its own party. The senior’s action-granting order skill can target only another member of that same party.

**Exceptions and limits**

- Both party commanders can direct only their own group members with the direct-order skill. The workshop commander’s extra group capacity increases the ordinary two additional members to three. The importer commander has the ordinary capacity of two.

**Related rules** — [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Activation](appendix-a-glossary.md#t.activation) · [Field a partner group as one crew choice](04-moderated-play.md#m.partnership_group_slot) · [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Nominate a command group](01-battle.md#m.group_nominate) · [Increase group activation capacity](01-battle.md#m.skill_group_capacity) · [Field the importer partner group](04-moderated-play.md#m.delegate_importer_party) · [Field the workshop partner group](04-moderated-play.md#m.delegate_workshop_party)

`m.partnership_group_command` · Source pp. 20, 93, 302, 303

<a id="m.delegate_group_injury"></a>

#### Use a fixed no-lasting-penalty outcome for a temporary party casualty

**When** — When any member of either temporary alternative partner group becomes a casualty.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Skip the persistent injury roll. Treat the permanent consequences as the 12–26 row: no lasting injury or recovery absence. The member remains a casualty of this battle. Except for the explicitly listed subgroup exceptions, each representative counts as part of the allied side.

| Field | Value |
| --- | --- |
| fixed band | 12, 26 |
| separate lasting roll | No |


**Related rules** — [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Field the importer partner group](04-moderated-play.md#m.delegate_importer_party) · [Field the workshop partner group](04-moderated-play.md#m.delegate_workshop_party) · [Custody record](appendix-a-glossary.md#t.custody_record) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Restrict command scope within a partner group](04-moderated-play.md#m.partnership_group_command)

`m.delegate_group_injury` · Source pp. 145, 302, 303

<a id="m.partnership_group_transfer"></a>

#### Redirect a ranged hit to a partner escort

**When** — Immediately after the group commander receives a ranged hit  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A regular member of the import or substitute-equipment party is within 2 inches of that party’s senior member when the senior receives a ranged hit.

**Result** — The controller may have that eligible member receive the impact instead, including every associated effect.

**Related rules** — [Hit](appendix-a-glossary.md#t.impact) · [Declared ranged attack](appendix-a-glossary.md#t.shot) · [Commander](appendix-a-glossary.md#t.commander) · [Field a partner group as one crew choice](04-moderated-play.md#m.partnership_group_slot) · [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Field the importer partner group](04-moderated-play.md#m.delegate_importer_party) · [Field the workshop partner group](04-moderated-play.md#m.delegate_workshop_party)

`m.partnership_group_transfer` · Source pp. 302, 303

<a id="m.partnership_group_morale"></a>

#### Trigger group-only morale failure

**When** — When both senior members leave play  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The senior member and deputy of either the import or substitute-equipment party have both left play for any reason.

**Result** — Its remaining worker-rank members behave as if their side failed its morale test, irrespective of total losses.

**Related rules** — [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Removed](appendix-a-glossary.md#t.removed) · [Field a partner group as one crew choice](04-moderated-play.md#m.partnership_group_slot) · [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Field the importer partner group](04-moderated-play.md#m.delegate_importer_party) · [Field the workshop partner group](04-moderated-play.md#m.delegate_workshop_party)

`m.partnership_group_morale` · Source pp. 302, 303

<a id="m.delegate_workshop_party"></a>

#### Field the workshop partner group

**When** — When the partner’s temporary party is included for this battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Include one commander, one deputy and 3 workers as one crew place. Use the three twelve-rating profiles and their skill lists. The commander carries a combined automatic and energy sidearm, electrical baton and mesh protection. The deputy has a light sidearm, electrical whip and mesh protection. Each worker individually selects either the salvaged rifle or a salvaged automatic sidearm with a blade. Apply the shared command, transfer, morale and persistent-injury rules only to this party. In other respects these are members of the allied side.

**Exceptions and limits**

- The workshop composition specifies five figures, although page 298’s illustrative explanation of the one-slot rule understates the possible extra headcount. Use the explicit composition and one-slot instruction.

| Entry | Commander | Deputy | Worker | Long | Short |
| --- | --- | --- | --- | --- | --- |
| members | attributes = movement = 4 · contact accuracy = 4 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attacks = 2 · command = 8 · composure = 7 · resolve = 6 · reasoning = 6 · equipment = paired auto plasma, electrical baton, mesh protection · skills = [Increase group activation capacity](01-battle.md#m.skill_group_capacity), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) | attributes = movement = 4 · contact accuracy = 5 · ranged accuracy = 4 · strength = 2 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 7 · composure = 6 · resolve = 6 · reasoning = 6 · equipment = light sidearm, electrical whip, mesh protection · skills = [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus) | attributes = movement = 4 · contact accuracy = 5 · ranged accuracy = 5 · strength = 3 · resistance = 5 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 8 · composure = 8 · resolve = 8 · reasoning = 8 · equipment = ∅ · skills = ∅ | · | · |
| counts | 1 | 1 | 3 | · | · |
| worker kits | · | · | · | salvaged automatic rifle | salvaged auto sidearm, fighting blade |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Field a partner group as one crew choice](04-moderated-play.md#m.partnership_group_slot) · [Restrict command scope within a partner group](04-moderated-play.md#m.partnership_group_command) · [Trigger group-only morale failure](04-moderated-play.md#m.partnership_group_morale) · [Redirect a ranged hit to a partner escort](04-moderated-play.md#m.partnership_group_transfer) · [Use a fixed no-lasting-penalty outcome for a temporary party casualty](04-moderated-play.md#m.delegate_group_injury) · [Increase group activation capacity](01-battle.md#m.skill_group_capacity) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Defensive automatic-wound profile](01-battle.md#m.profile_catalogue_deflect_auto) · [Primary and secondary profiles for combined equipment](01-battle.md#m.profile_catalogue_dual) · [Three-inch automatic-wound profile](01-battle.md#m.profile_catalogue_long_auto) · [Repeating long-range profile with reduced supply](01-battle.md#m.profile_catalogue_long_reduced_supply_burst) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Repeating sidearm with reduced supply](01-battle.md#m.profile_catalogue_sidearm_reduced_supply_burst) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets)

`m.delegate_workshop_party` · Source pp. 298, 303

<a id="m.delegate_ability_envoy"></a>

#### Configure the ability network’s representative

**When** — When the ability network’s representative is added to a crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Select three abilities from this representative’s own list.

**Result** — Use the supplied profile and mesh protection. The representative has a charge-deterrent skill and unlicensed ability-user status. The representative may select three distinct abilities from the six listed options: one maintained tapered attack, single-target displacement, radial push, proximity instability, a one-move activation restriction and shared resolve or panic ratings.

| Field | Value |
| --- | --- |
| profile | attributes = movement = 4 · contact accuracy = 5 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attacks = 1 · command = 8 · composure = 6 · resolve = 4 · reasoning = 9 · equipment = mesh protection · skills = [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) |
| choose | 3 |


**options**

| Field | Value |
| --- | --- |
| 1 | [Gain a temporary template item](01-battle.md#m.ability_template_profile) |
| 2 | [Displace the target of a successful hit](01-battle.md#m.ability_displace_single) |
| 3 | [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) |
| 4 | [Trigger instability near the user](01-battle.md#m.ability_proximity_instability) |
| 5 | [Limit an opponent’s next activation](01-battle.md#m.single_move_limit) |
| 6 | [Share mental ratings with nearby allies](01-battle.md#m.ability_share_ratings) |


| Field | Value |
| --- | --- |
| ability status | unlicensed |


**Related rules** — [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) · [Award a profile bounty](01-battle.md#m.ability_user_bounty) · [Value a captured ability user](01-battle.md#m.ability_user_sale) · [Gain a temporary template item](01-battle.md#m.ability_template_profile) · [Displace the target of a successful hit](01-battle.md#m.ability_displace_single) · [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) · [Trigger instability near the user](01-battle.md#m.ability_proximity_instability) · [Limit an opponent’s next activation](01-battle.md#m.single_move_limit) · [Share mental ratings with nearby allies](01-battle.md#m.ability_share_ratings) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets)

`m.delegate_ability_envoy` · Source pp. 51, 52, 53, 54, 300, 304

<a id="m.delegate_dissident_envoy"></a>

#### Configure the dissident representative’s equipment and skills

**When** — When the dissident representative joins the crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Retain four wearable beam items and light rigid protection. The representative may add either complete kit: two improved light sidearms and a toxin sword, or one bolt sidearm and an impact hammer. Independently choose a displacement field or a deflection field. The representative may take two skills from the mobility, contact, concealment or ranged groups.

| Field | Value |
| --- | --- |
| profile | attributes = movement = 4 · contact accuracy = 3 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 3 · reflex = 3 · attacks = 2 · command = 7 · composure = 6 · resolve = 6 · reasoning = 6 · equipment = wearable beam, wearable beam, wearable beam, wearable beam, light rigid armour · skills = ∅ |
| equipment sets | precision = master light sidearm, master light sidearm, toxin sword · impact = bolt sidearm, impact hammer |
| field choice | displacement = displacement field · deflection = deflection field |
| number of skills | 2 |
| skill groups | mobility, contact, concealment, ranged |


**Related rules** — [Add free alternative representatives to the crew](04-moderated-play.md#m.alternative_contingent) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Price and use an enhanced weapon](01-battle.md#m.status_item_quality_weapon) · [Attack profile](appendix-a-glossary.md#t.attack_profile) · [Field device](appendix-a-glossary.md#t.field_device) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) · [Resolve a displacement field](01-battle.md#m.field_displace) · [Auxiliary strength-one profile with three-inch reach](01-battle.md#m.profile_catalogue_auxiliary_three_inch_reach) · [Defensive direct-injury contact item](01-battle.md#m.profile_catalogue_defensive_injury) · [Powered three-damage automatic-wound item](01-battle.md#m.profile_catalogue_heavy_auto) · [Two-damage sidearm and ammunition options](01-battle.md#m.profile_catalogue_high_damage) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets)

`m.delegate_dissident_envoy` · Source pp. 83, 90, 299, 304

**Procedures specified elsewhere**

[Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window) · [Enter a partnership](04-moderated-play.md#m.campaign_partner_contract) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test)

<a id="topic-305"></a>

## Optional environment generation and events

After choosing the scenario, roll D6 for the environment before laying out terrain or tiles. On an enclosed board redraw the abyss or sea. At the start of round one, draw an event card or roll D66. Apply the event along with any effect it specifies for the current environment. [Environment selection](#m.field_environment_generate) · [Event lookup](#m.field_event_generate)

Record how many full rounds the event has lasted. In each end phase roll D6 against its discard value, replacing it on a success. Replace it automatically after three full rounds, or immediately if its entry says so. Clear any markers, terrain and creatures it introduced. For example, rolling 33 after 34 repeats the same event. The odd tens die substitutes a power interruption. [Discard timing](#m.field_event_discard) · [Power interruption](#m.field_event_blackout)

### Specification

<a id="m.field_environment_generate"></a>

#### Select a battlefield environment

**When** — After scenario selection and before placing terrain or tiles  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The participants choose to use the optional environment module.

**Check** — Roll D6. Results 1–6 designate an industrial, elevated, flooded, vegetated, anomaly or unstable environment, in order.

**Result** — Assign one environment using its six-entry list. Its setup requirements and effects apply to this battlefield, and it may alter later temporary events.

**Exceptions and limits**

- Redraw the elevated and flooded environments in the enclosed tile-based board format.
- Players may represent the environment through board setup or its abstract effects. The suggested specialty tiles and scenery are optional.

| Field | Value |
| --- | --- |
| by face | industrial, abyss, sea, vegetation, unstable mind, unstable structure |


*Optional rule.*

**Related rules** — [Battlefield environment](appendix-a-glossary.md#t.environment_mode) · [Scenario](appendix-a-glossary.md#t.scenario) · [Environment active event](appendix-a-glossary.md#r.environment_active_event) · [Cross a board with unsupported ground](04-moderated-play.md#m.field_environment_abyss) · [Apply the industrial setup and rewards](04-moderated-play.md#m.field_environment_industrial) · [Swim from flooded ground to safety](04-moderated-play.md#m.field_environment_sea) · [Apply impairment and injury amplification](04-moderated-play.md#m.field_environment_unstable_mind) · [Expand area markers and weaken structures](04-moderated-play.md#m.field_environment_unstable_structure) · [Apply a dense vegetation environment](04-moderated-play.md#m.field_environment_vegetation)

`m.field_environment_generate` · Source pp. 305, 306, 325

<a id="m.field_environment_industrial"></a>

#### Apply the industrial setup and rewards

**When** — When setting up or paying scenario currency in environment 1  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The industrial environment is active.

**Result** — During setup, aim for six or more industrial features. Their contingent effects activate on 4+ instead of only 6. A side determining a scenario currency award may generate it twice and keep the larger amount.

**Exceptions and limits**

- Where the encounter offers no currency award, the winner receives ten times D6.

*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.field_environment_industrial` · Source pp. 305

<a id="m.field_environment_abyss"></a>

#### Cross a board with unsupported ground

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Aim to place raised terrain and walkways with a route between opposite sides. Ground-level bases need terrain support. A fall into unsupported space requires reflex. Failure removes the unit. Success places it among reinforcements eligible to return next round. Redraw this environment for a walled board.

| Field | Value |
| --- | --- |
| transitions | (name = board · window = setup · emit = require supported ground = Yes · aim for connected walkways = Yes), (name = fall · window = fall into abyss · emit = check = [Reflex](appendix-a-glossary.md#t.reflex) · pass = reserve next round · fail = remove) |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.field_environment_abyss` · Source pp. 305

<a id="m.field_environment_sea"></a>

#### Swim from flooded ground to safety

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — On an open board aim to provide raised routes with a path across. Ground-level bases must remain on terrain. A fall into liquid deals no fall damage. The unit takes no actions there. At activation test strength. Failure removes it. Success allows swimming up to its move rating and climbing to the nearest exit edge if it reaches terrain or a ladder. Redraw for a walled board.

| Field | Value |
| --- | --- |
| transitions | (name = board · window = setup · emit = require supported ground = Yes · aim for connected walkways = Yes), (name = fall · window = fall into sea · emit = damage = 0 · place at fall point = Yes), (name = swim · window = activate in sea · emit = actions = 0 · check = [Strength](appendix-a-glossary.md#t.strength) · fail = remove · pass swim limit = movement · exit = nearest edge if reached) |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.field_environment_sea` · Source pp. 305

<a id="m.field_environment_vegetation"></a>

#### Apply a dense vegetation environment

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Aim for at least six large areas of predatory plants. Increase plant strength by one and attack reach by three inches. Under the optional destruction rules, each damaged plant heals one in the final phase. Long-range shooting has a further minus one.

| Field | Value |
| --- | --- |
| transitions | (name = setup · window = setup · emit = desired plant areas min = 6), (name = attack · window = plant attack · emit = strength modifier = 1 · added reach = 3), (name = heal · window = round end · emit = heal each damaged plant = 1 · when = plant destruction enabled = Yes), (name = range · window = long range shot · emit = hit modifier = -1) |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Optionally remove a damaged grove](01-battle.md#m.terrain_grove_clearance) · [Determine range band](01-battle.md#m.shot_range)

`m.field_environment_vegetation` · Source pp. 306

<a id="m.field_environment_unstable_mind"></a>

#### Apply impairment and injury amplification

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Failure on resolve or composure adds mental impairment alongside the ordinary result. For a lasting injury after removal while engaged or by a finishing action roll twice and use the higher result. A contact-weapon or finishing removal of an enemy gives the attacker one extra experience.

| Field | Value |
| --- | --- |
| transitions | (name = mind · window = failed resolve or composure · emit = impairment markers = 1), (name = injury · window = engaged or finisher lasting result · emit = rolls = 2 · choose = higher), (name = xp · window = enemy contact weapon or finisher removal · emit = extra experience = 1) |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.field_environment_unstable_mind` · Source pp. 306

<a id="m.field_environment_unstable_structure"></a>

#### Expand area markers and weaken structures

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Before resolving an area marker roll D6. On five or six add an identical marker touching it in a scatter-die direction, then resolve units beneath either. On elevated terrain any newly prone unit tests reflex for a fall regardless of edge distance. Reduce resistance of structures with resistance and wounds by two, minimum one.

| Field | Value |
| --- | --- |
| transitions | (name = blast · window = place area before hits · emit = d6 at least = 5 · add same marker = 1 · touching in scatter direction = Yes), (name = fall · window = newly prone on raised terrain · emit = test fall = Yes · any edge distance = Yes), (name = structure · window = structure with resistance and wounds · emit = resistance modifier = -2 · minimum = 1) |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.field_environment_unstable_structure` · Source pp. 306

<a id="m.field_event_generate"></a>

#### Generate a temporary battlefield event

**When** — At the start of round one and whenever a battlefield event is replaced  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Using the optional environment and event module.

**Choice** — Use the event cards or the D66 table.

**Check** — For the table read 2D6 as tens and units. If the same event is rolled twice consecutively, replace it with a power interruption on an odd tens die or structural collapse on an even tens die.

**Result** — Apply the selected event immediately, including any additions for the current environment. For a dice lookup use the tens die as the row, then the units die as the column. Use the odd/even replacement if the result repeats the previous event.

**Exceptions and limits**

- The prose gives the even-tens event a different name from the table. The table matches the structural collapse entry on page 315. The repeat substitution is specified only for dice generation.

| Field | Value |
| --- | --- |
| units die by column | 1–2, 3–4, 5–6 |


**tens die rows**

| Field | Value |
| --- | --- |
| 1 | [Resolve a round-end swarm](04-moderated-play.md#m.field_event_swarm), [Alter long range fire, scatter and falls in high wind](04-moderated-play.md#m.field_event_wind), [Apply range and stray-hit effects through obscuring clouds](04-moderated-play.md#m.field_event_obscuration) |
| 2 | [Select and apply one rain effect](04-moderated-play.md#m.field_event_rain), [Generate a random area effect after activation](04-moderated-play.md#m.field_event_spores), [Convert injured units into independent opponents](04-moderated-play.md#m.field_event_converted_units) |
| 3 | [Limit movement and ignition in thin air](04-moderated-play.md#m.field_event_thin_air), [Resolve a hidden contact hazard and aid deadline](04-moderated-play.md#m.field_event_paralysis), [Place and move independent small animals](04-moderated-play.md#m.field_event_roaming_animals) |
| 4 | [Deploy stationary hazard markers and replace destroyed markers](04-moderated-play.md#m.field_event_fixed_predators), [Apply isolation attacks and visibility penalties](04-moderated-play.md#m.field_event_isolation), [Apply surface contamination and its movement penalties](04-moderated-play.md#m.field_event_contamination) |
| 5 | [Relocate a unit that loses its way](04-moderated-play.md#m.field_event_disorientation), [Search for containers and preserve ammunition](04-moderated-play.md#m.field_event_cache), [Add overload and contact hazards](04-moderated-play.md#m.field_event_static) |
| 6 | [Intensify panic and remove fleeing auxiliaries](04-moderated-play.md#m.field_event_dread), [Force attacks or movement from selected upright units](04-moderated-play.md#m.field_event_compulsion), [Test for an external ranged attack in the priority phase](04-moderated-play.md#m.field_event_ambushers) |


| Field | Value |
| --- | --- |
| repeat odd tens | [Disable terrain effects and ordinary door controls](04-moderated-play.md#m.field_event_blackout) |
| repeat even tens | [Resolve a structural collapse](04-moderated-play.md#m.field_event_collapse) |


*Qualified ruling.* See the stated limits and the source pages below.

*Optional rule.*

**Related rules** — [Environment active event](appendix-a-glossary.md#r.environment_active_event) · [Disable terrain effects and ordinary door controls](04-moderated-play.md#m.field_event_blackout) · [Resolve a structural collapse](04-moderated-play.md#m.field_event_collapse) · [Test for an external ranged attack in the priority phase](04-moderated-play.md#m.field_event_ambushers) · [Search for containers and preserve ammunition](04-moderated-play.md#m.field_event_cache) · [Force attacks or movement from selected upright units](04-moderated-play.md#m.field_event_compulsion) · [Apply surface contamination and its movement penalties](04-moderated-play.md#m.field_event_contamination) · [Convert injured units into independent opponents](04-moderated-play.md#m.field_event_converted_units) · [Relocate a unit that loses its way](04-moderated-play.md#m.field_event_disorientation) · [Intensify panic and remove fleeing auxiliaries](04-moderated-play.md#m.field_event_dread) · [Deploy stationary hazard markers and replace destroyed markers](04-moderated-play.md#m.field_event_fixed_predators) · [Apply isolation attacks and visibility penalties](04-moderated-play.md#m.field_event_isolation) · [Apply range and stray-hit effects through obscuring clouds](04-moderated-play.md#m.field_event_obscuration) · [Resolve a hidden contact hazard and aid deadline](04-moderated-play.md#m.field_event_paralysis) · [Select and apply one rain effect](04-moderated-play.md#m.field_event_rain) · [Place and move independent small animals](04-moderated-play.md#m.field_event_roaming_animals) · [Generate a random area effect after activation](04-moderated-play.md#m.field_event_spores) · [Add overload and contact hazards](04-moderated-play.md#m.field_event_static) · [Resolve a round-end swarm](04-moderated-play.md#m.field_event_swarm) · [Limit movement and ignition in thin air](04-moderated-play.md#m.field_event_thin_air) · [Alter long range fire, scatter and falls in high wind](04-moderated-play.md#m.field_event_wind)

`m.field_event_generate` · Source pp. 307, 308, 315

<a id="m.field_event_discard"></a>

#### Retire and replace an event

**When** — In each round’s end phase  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A temporary battlefield event with a discard threshold is active.

**Check** — Roll one D6 against the event-specific threshold.

**Result** — If the die meets or exceeds its threshold, remove the event, clear everything it introduced including markers, units and terrain, then immediately generate a replacement. Otherwise retain it.

**Exceptions and limits**

- After three full rounds discard automatically without rolling. Entries specifying immediate discard resolve on their own schedule.

*Optional rule.*

**Related rules** — [Environment active event](appendix-a-glossary.md#r.environment_active_event) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate)

`m.field_event_discard` · Source pp. 307

<a id="m.field_event_collapse"></a>

#### Resolve a structural collapse

**When** — When the even-repeat special event is generated  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The event module is active.

**Result** — Suppress every unit on the battlefield. Replace the environment immediately, apply the new environment and discard this event immediately.

**Exceptions and limits**

- Units within half an inch of an edge may fall as a consequence.

*Optional rule.*

**Related rules** — [Suppressed](appendix-a-glossary.md#t.suppressed) · [Environment active event](appendix-a-glossary.md#r.environment_active_event) · [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_collapse` · Source pp. 307, 315

<a id="m.field_event_campaign_injury"></a>

#### Limit environmental lasting damage

**When** — When an event or environment removes a unit during campaign play  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Using the optional battlefield module in a campaign.

**Result** — Make a single lasting injury roll for the removed unit.

**Exceptions and limits**

- The two participants may agree to different handling.

*Optional rule.*

**Related rules** — [Injury recipient](appendix-a-glossary.md#r.injury_recipient) · [Battlefield environment](appendix-a-glossary.md#t.environment_mode) · [Battlefield event](appendix-a-glossary.md#t.environment_event)

`m.field_event_campaign_injury` · Source pp. 307

<a id="m.field_event_blackout"></a>

#### Disable terrain effects and ordinary door controls

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Use darkness throughout. Retain ordinary terrain geometry, movement and sight rules and disable the terrain’s other effects. Doors seal against ordinary opening, but can be forced.

| Field | Value |
| --- | --- |
| transitions | (name = blackout · window = event start · emit = darkness = Yes · terrain special effects = No · doors = force only) |
| discard | 4 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_blackout` · Source pp. 308

<a id="m.field_event_swarm"></a>

#### Resolve a round-end swarm

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — At round end each side rolls for each member. One triggers an attack, or one to two in vegetation. Every attacked unit tests strength. On failure an upright unit becomes prone. A unit already prone when it fails must save or suffer a minor injury, or removal if it was severely injured. Under mental instability an attacked unit also tests resolve against impairment. Industrial fixtures attack all units within one inch when activated.

**transitions**

| Entry | Name | Window | Emit | Environment | Replaces |
| --- | --- | --- | --- | --- | --- |
| 1 | trigger | round end each unit | attacked on d6 max = 1 | · | · |
| 2 | green | round end each unit | attacked on d6 max = 2 | vegetation | trigger |
| 3 | resolve | attacked | check = [Strength](appendix-a-glossary.md#t.strength) · failure upright = prone · failure prone = save or minor · failure incapacitated = save or remove | · | · |
| 4 | mental | attacked | check = [Resolve](appendix-a-glossary.md#t.resolve) · fail = impairment | unstable mind | · |
| 5 | machine | fixture activated | attack all within = 1 | industrial | · |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_swarm` · Source pp. 308

<a id="m.field_event_wind"></a>

#### Alter long range fire, scatter and falls in high wind

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Long-range fire takes minus one to hit, area markers scatter even on a hit, and gas or smoke is cancelled on 4+ after firing. Reroll successful reflex checks for falling when newly prone within half an inch of an edge. Above an abyss use minus two and cancel on 3+. Vegetation gains six inches of plant range instead of three. In unstable structures add two markers when the environment would add one.

**transitions**

| Entry | Name | Window | Emit | Environment | Replaces |
| --- | --- | --- | --- | --- | --- |
| 1 | fire | shoot | long hit modifier = -1 · always scatter = Yes · cancel gas smoke min = 4 | · | · |
| 2 | abyss | shoot | long hit modifier = -2 · always scatter = Yes · cancel gas smoke min = 3 | abyss | fire |
| 3 | fall | newly prone within half inch of edge | reroll successful reflex = Yes | · | · |
| 4 | plant | plant attack | replace extra reach = 6 | vegetation | · |
| 5 | markers | environment adds marker | replace extra count = 2 | unstable structure | · |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_wind` · Source pp. 308

<a id="m.field_event_obscuration"></a>

#### Apply range and stray-hit effects through obscuring clouds

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Short-range accuracy falls by one, long-range by two. Blast markers scatter even on a hit. A stray shot can hit a unit within 2 inches of the line from attacker to target. Above an abyss the highest level ignores the cloud unless attacking down. In a flooded area, units in or level with the liquid ignore it unless attacking up. Industrial activation clears the feature and a three-inch radius through round end.

**transitions**

| Entry | Name | Window | Emit | When | Environment |
| --- | --- | --- | --- | --- | --- |
| 1 | shoot | cloud applies | short hit modifier = -1 · long hit modifier = -2 · always scatter = Yes · stray max distance from shot line inches = 2 | · | · |
| 2 | high | shoot | ignore cloud = Yes | at highest = Yes · shooting down = No | abyss |
| 3 | low | shoot | ignore cloud = Yes | at or in sea = Yes · shooting up = No | sea |
| 4 | clear | fixture activated | clear radius = 3 · until = round end | · | industrial |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_obscuration` · Source pp. 309

<a id="m.field_event_rain"></a>

#### Select and apply one rain effect

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Roll D6 when the event starts. One or two worsens non-field saves by one. Three or four lowers resistance by one for resistance checks and wound rolls and reveals units in darkness. Five or six adds two to the extinguishing roll. Under mental instability resolve tests suffer a two-point penalty. Flooded boards lose terrain level with the liquid and its occupants enter the sea. Vegetation heals all plant damage in each end phase before testing whether the event ends.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | type | event start | d6 bands = (1, 2, non field save one worse), (3, 4, resistance minus one and reveal), (5, 6, extinguish plus two) | · |
| 2 | mind | resolve check | penalty = 2 | unstable mind |
| 3 | flood | event start | remove sea level terrain = Yes · place occupants in sea = Yes | sea |
| 4 | heal | end phase before discard check | heal all plant damage = Yes | vegetation |


| Field | Value |
| --- | --- |
| discard | 3 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_rain` · Source pp. 309

<a id="m.field_event_spores"></a>

#### Generate a random area effect after activation

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — After activation a natural one triggers spores. Roll a second die: one or two creates choking gas, three or four fear gas, five or six smoke, centred on that unit. Vegetation uses five-inch area markers and adds two inches to smoke radius. Each industrial activation rolls once: on one each unit within one inch suffers a random effect. Above an abyss only the triggering unit suffers non-smoke effects and the smoke radius is one and a half inches.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | trigger | activation end | d6 max = 1 · on trigger = random spore effect | · |
| 2 | choose | random spore effect | d6 bands = (1, 2, choking), (3, 4, fear), (5, 6, smoke) · centre = triggering unit | · |
| 3 | plant | area | diameter = 5 · smoke radius bonus = 2 | vegetation |
| 4 | machine | fixture activated | d6 max = 1 · random effect each within = 1 | industrial |
| 5 | abyss | area | non smoke targets = trigger only · smoke radius = 1.5 | abyss |


| Field | Value |
| --- | --- |
| discard | 4 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_spores` · Source pp. 309

<a id="m.field_event_converted_units"></a>

#### Convert injured units into independent opponents

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Convert a unit on an incapacitated or removal result in a recovery test. At battle end converted members go into recovery without another adverse effect. In vegetation convert a casualty immediately instead of removing it. With unstable structures a 4+ after area fire adds D3 converted units touching the marker, placed by the shooter. On an industrial board a unit emerging from a hatch, vent or duct converts on 5+ after normal placement.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | recovery | recovery incapacitated or removed | convert = Yes | · |
| 2 | end | battle end converted original member | recovery = Yes · other adverse effects = No | · |
| 3 | plants | unit removed | replace removal with conversion = Yes | vegetation |
| 4 | marker | after area fire before marker removed | d6 min = 4 · place d3 touching = shooter | unstable structure |
| 5 | hatch | vent hatch duct exit | d6 min = 5 · place then convert = Yes | industrial |


| Field | Value |
| --- | --- |
| discard | 4 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Operate an independent converted unit](04-moderated-play.md#m.field_converted_profile)

`m.field_event_converted_units` · Source pp. 310

<a id="m.field_converted_profile"></a>

#### Operate an independent converted unit

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Use the listed profile with a club, an item treated as a club or unarmed attacks. It cannot be suppressed, passes composure checks and ignores all injury faces except removal, which incapacitates it instead. During the recovery step, an incapacitated unit stands up and takes no further action at that time. Only a finisher against it while incapacitated removes it. Burning never causes automatic panic and it cannot extinguish itself. One action per activation. Roll 2D6 movement, treating contact as a charge and attacking immediately. Replace enemies it removes with converted units in the final phase.

**transitions**

| Entry | Name | Window | Emit |
| --- | --- | --- | --- |
| 1 | profile | spawn | ratings = 2D6, 5, 6, 3, 3, 1, 6, 1, 12, 4, 6, 12 · attack options = club, unarmed · actions = 1 |
| 2 | resist | check or injury | auto pass composure = Yes · ignore suppression = Yes · only removal face = incapacitated |
| 3 | stand | incapacitated recovery | stand = Yes · other actions = 0 |
| 4 | finish | finisher while incapacitated | remove = Yes |
| 5 | burn | burning | automatic panic = No · may extinguish = No |
| 6 | move | move | inches = 2D6 · contact = charge and attack |
| 7 | victim | final phase | replace enemies removed by unit = Yes |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_converted_profile` · Source pp. 310

<a id="m.field_event_thin_air"></a>

#### Limit movement and ignition in thin air

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Without a breathing mask a unit cannot take two move actions on its turn. Reduce ignition-weapon strength by one, minimum one, and prevent its hits from applying burning. Units level with an abyss or within half an inch of a platform or level edge ignore the effects. Vegetation attack range becomes one inch. An industrial activation clears the area on and within three inches of its feature through round end.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | air | effects apply | move actions max without mask = 1 · ignition strength modifier = -1 · minimum strength = 1 · apply burning = No | · |
| 2 | ignore | at abyss level or within half inch edge | ignore effects = Yes | abyss |
| 3 | plant | plant attack | reach = 1 | vegetation |
| 4 | clean | fixture activated | clear radius = 3 · until = round end | industrial |


| Field | Value |
| --- | --- |
| discard | 4 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_thin_air` · Source pp. 310

<a id="m.field_event_paralysis"></a>

#### Resolve a hidden contact hazard and aid deadline

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — On ending a move within an inch of liquid or using a hatch, vent or duct, a natural one triggers an attack. Test resistance. Success allows normal passage; failure paralyses. Before the following final phase another member may assist. With assistance the victim becomes incapacitated; without it remove the victim. Falling into the sea guarantees an attack. Vegetation counts as liquid. In a mentally unstable area a survivor of the resistance test must also pass resolve or suffer impairment.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | check | near liquid end move or passage | d6 max = 1 · on trigger = attacked | · |
| 2 | attack | attacked | check = [Resistance](appendix-a-glossary.md#t.resistance) · pass = continue · fail = paralysed | · |
| 3 | aid | next final phase if paralysed | assisted = incapacitate · unassisted = remove | · |
| 4 | sea | fall into sea | attacked = Yes | sea |
| 5 | plants | plant terrain | counts as liquid = Yes | vegetation |
| 6 | mind | passed resistance | check = [Resolve](appendix-a-glossary.md#t.resolve) · fail = impairment | unstable mind |


| Field | Value |
| --- | --- |
| discard | 4 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_paralysis` · Source pp. 311

<a id="m.field_event_roaming_animals"></a>

#### Place and move independent small animals

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Starting with priority, alternate placing D3+3 animals at least one inch from other units outside both deployment zones. Before the discard test each charges a unit within eight inches, otherwise moves 2D6 in a scatter direction until blocked by impassable terrain; climb and descend freely. After all move add D3 more. Delivery-unit control checks by the page 97 roster take minus three if an animal is within twelve. A companion within six when its owner activates must charge it. In unstable structures area fire adds D3 touching the marker on 4+, placed by the shooter. Industrial activation adds D3 touching the feature alternately. A fall into the sea adds D3 in the sea at least six inches from the fallen unit, placed alternately. These animals move freely through liquid.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | start | event start | count = D3+3 · placement = alternate priority first · minimum from units = 1 · outside deployment = Yes · profile = [Use the hazard guard companion profile](03-campaigns.md#m.companion_profile_hazard_guard) | · |
| 2 | move | each end phase before discard | charge radius = 8 · otherwise scatter distance = 2D6 · ignore levels = Yes · stop at impassable = Yes · after all add = D3 | · |
| 3 | delivery | delivery controller within 12 | reasoning modifier = -3 | · |
| 4 | link | owner activates companion within 6 | must charge animal = Yes | · |
| 5 | blast | after area fire | d6 min = 4 · shooter place touching = D3 | unstable structure |
| 6 | industrial | fixture activated | alternate touching fixture = D3 | industrial |
| 7 | sea | fall into sea | alternate in sea = D3 · minimum from victim = 6 · animals ignore water = Yes | sea |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Use the hazard guard companion profile](03-campaigns.md#m.companion_profile_hazard_guard)

`m.field_event_roaming_animals` · Source pp. 311

<a id="m.field_event_fixed_predators"></a>

#### Deploy stationary hazard markers and replace destroyed markers

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — After deployment and before first activation, alternate placing three markers starting with priority, outside deployment and at least twelve inches from deployed units and one another. The destroyer of a marker may replace it under those limits. An activated industrial feature treats its hatches as markers through round end. In an abyss, markers beneath units attack using the lesser of six inches or actual separation. In unstable structures roll after area attacks, adding a marker at the centre of one attack marker on 5+.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | start | after deployment before activation | count = 3 · outside deployment = Yes · minimum apart and from units = 12 · alternate priority first = Yes | · |
| 2 | replace | marker destroyed | destroyer may replace = Yes · normal limits = Yes | · |
| 3 | hatch | fixture activated | hatches are hazards until round end = Yes | industrial |
| 4 | below | unit over marker | maximum effective range = 6 | abyss |
| 5 | area | after area attack | d6 min = 5 · new hazard centred on one marker = Yes | unstable structure |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_fixed_predators` · Source pp. 312

<a id="m.field_event_isolation"></a>

#### Apply isolation attacks and visibility penalties

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Use the isolation hazard rule and penalize long-range accuracy by one unless the firer has vision goggles or thermal optics. Vegetation requires two other units within eight inches to avoid isolation. In a mentally unstable area roll two hazard dice and use the lower. A unit in the sea rolls on the hazard table when it activates.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | rule | activation | rule = [Resolve an isolated activation](06-encounters.md#m.isolation_event) | · |
| 2 | shot | long range without named optics | hit modifier = -1 | · |
| 3 | plant | isolation test | others required within eight = 2 | vegetation |
| 4 | mind | hazard table | roll count = 2 · choose = lower | unstable mind |
| 5 | liquid | activate in sea | roll hazard = Yes | sea |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Resolve an isolated activation](06-encounters.md#m.isolation_event)

`m.field_event_isolation` · Source pp. 312

<a id="m.field_event_contamination"></a>

#### Apply surface contamination and its movement penalties

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Before priority roll for each member. A one applies contamination. Reduce movement by one, minimum one, remove the charge bonus die, worsen reflex by one and catch fire on 2+ from ignition hits. An activated industrial feature forces the same test within an inch, a sea fall guarantees contamination, and on unstable structures contact with an area marker requires a test.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | test | before priority each unit | d6 max = 1 · apply = contamination | · |
| 2 | effects | contaminated | movement modifier = -1 · minimum move = 1 · charge extra die = No · reflex target modifier = 1 · ignition threshold = 2 | · |
| 3 | industrial | fixture activated | test within = 1 | industrial |
| 4 | sea | fall into sea | automatically contaminate = Yes | sea |
| 5 | structure | area marker touch | test = Yes | unstable structure |


| Field | Value |
| --- | --- |
| discard | 3 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_contamination` · Source pp. 312

<a id="m.field_event_disorientation"></a>

#### Relocate a unit that loses its way

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — At activation with no other unit visible test reasoning. Failure lets the opponent place the unit within twelve inches of its position, outside impassable terrain and more than one inch from any unit. Mental instability adds impairment when lost. In vegetation, if within six inches of a plant when lost, the opponent may instead choose any point within six inches of any predatory plant. Falling into the abyss makes the unit lost instead of removed.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | isolated | activate without visible unit | check = [Reasoning](appendix-a-glossary.md#t.reasoning) · fail = lost | · |
| 2 | lost | lost | placer = opponent · max distance = 12 · exclude impassable = Yes · exclude within one of unit = Yes | · |
| 3 | mind | lost | impairment = Yes | unstable mind |
| 4 | plants | lost near plant | alternative destination within any plant = 6 | vegetation |
| 5 | abyss | abyss would remove | replace removal with = lost | abyss |


| Field | Value |
| --- | --- |
| discard | 4 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_disorientation` · Source pp. 313

<a id="m.field_event_cache"></a>

#### Search for containers and preserve ammunition

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — A double action searches for a container. Roll D6 plus one per other ally within six. Six or more places a container touching the searcher, or four or more in an industrial environment. For the battle allow failed supply checks to be rerolled and thrown items to be reloaded after supply failure. In a mentally unstable area a failed search requires resolve or adds impairment. In unstable structures a grenade misfires on a scatter hit regardless of its companion die.

| Field | Value |
| --- | --- |
| transitions | (name = search · window = search action · emit = slots = 2 · rule = [Search for a container during a cache event](01-battle.md#m.field_cache_search)), (name = supply · window = supply check · emit = reroll failed = Yes · reload thrown = Yes · duration = battle), (name = unstable · window = grenade scatter hit · emit = misfire = Yes · environment = unstable structure) |
| discard | 3 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard) · [Search for a container during a cache event](01-battle.md#m.field_cache_search)

`m.field_event_cache` · Source pp. 313

<a id="m.field_event_static"></a>

#### Add overload and contact hazards

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Give energy weapons instability; an already unstable energy weapon overloads automatically on a supply symbol. Movement into contact gives both units a strength-one, damage-one hit before further actions. Movement in darkness reveals the mover. Industrial activation hits every unit within one inch at the same strength and damage. A plant attack adds D3 such hits; above an abyss each unit suffers D3 contact hits.

**transitions**

| Entry | Name | Window | Emit | Environment | Replaces |
| --- | --- | --- | --- | --- | --- |
| 1 | energy | energy attack | grant instability = Yes · if already unstable = overload on supply symbol | · | · |
| 2 | contact | move into contact | hits per unit = 1 · strength = 1 · damage = 1 · before followup = Yes | · | · |
| 3 | abyss | move into contact | hits per unit = D3 · strength = 1 · damage = 1 · before followup = Yes | abyss | contact |
| 4 | light | move during activation in darkness | reveal = Yes | · | · |
| 5 | machine | fixture activated | hit each within = 1 · strength = 1 · damage = 1 | industrial | · |
| 6 | plants | plant attack | extra hits = D3 · strength = 1 · damage = 1 | vegetation | · |


| Field | Value |
| --- | --- |
| discard | 3 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_static` · Source pp. 313

<a id="m.field_event_dread"></a>

#### Intensify panic and remove fleeing auxiliaries

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — Apply a two-point penalty to panic tests. A contractor or support member that breaks leaves as a casualty without a lasting injury roll. Mental instability adds impairment on a failed panic test. Vegetation forces a panic test at the beginning or end of activation within three inches of a plant. In an abyss a failed panic test within half an inch of an edge requires resolve; failure makes the unit jump.

**transitions**

| Entry | Name | Window | Emit | Environment |
| --- | --- | --- | --- | --- |
| 1 | test | panic check | penalty = 2 | · |
| 2 | exit | contract or support panics | remove as casualty = Yes · lasting rolls = 0 | · |
| 3 | mind | failed panic check | impairment = Yes | unstable mind |
| 4 | plant | activation start or end within three inches of plant | panic check = Yes | vegetation |
| 5 | abyss | failed panic check within half inch of edge | check = [Resolve](appendix-a-glossary.md#t.resolve) · fail = jump into abyss | abyss |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_dread` · Source pp. 314

<a id="m.field_event_compulsion"></a>

#### Force attacks or movement from selected upright units

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — At round end each participant draws one of their own upright units at random. Failure on resolve forces an attack at the closest unit with a randomly chosen contact weapon if engaged, or a randomly chosen ranged weapon if free. With mental instability draw two and resolve in order. Over an abyss or sea replace the attack with a jump into the hazard if possible, else move as close to it as possible.

**transitions**

| Entry | Name | Window | Emit | Environment | Replaces |
| --- | --- | --- | --- | --- | --- |
| 1 | select | round end each side | random upright = 1 | · | · |
| 2 | mind | round end each side | random upright = 2 · in draw order = Yes | unstable mind | select |
| 3 | test | selected | check = [Resolve](appendix-a-glossary.md#t.resolve) · fail = compelled | · | · |
| 4 | attack | compelled | target = nearest unit · engaged = random contact weapon · free = random ranged weapon | · | · |
| 5 | abyss | compelled | jump or move closest = abyss | abyss | attack |
| 6 | sea | compelled | jump or move closest = sea | sea | attack |


| Field | Value |
| --- | --- |
| discard | 4 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_compulsion` · Source pp. 314

<a id="m.field_event_ambushers"></a>

#### Test for an external ranged attack in the priority phase

**When** — At the listed windows while this environment or event is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The optional battlefield environment module is active.

**Result** — At priority check each upright free unit. A one triggers a long-range attack at ranged accuracy 5+ ignoring cover. The attacker’s profile has ranges 9/18, long modifier minus one, strength two, penetration plus one and damage one. The target may instead give up readiness and roll a firepower die for one ranged item, checking supply on its symbol, to ignore the attack for itself and all within six inches. Vegetation attacks on one or two. Mental instability replaces the first attack with a resolve test: failure deals strength five, damage two; success gives impairment. Industrial attacks use the salvaged automatic rifle instead.

**transitions**

| Entry | Name | Window | Emit | Environment | Replaces |
| --- | --- | --- | --- | --- | --- |
| 1 | test | priority upright free | attack on d6 max = 1 | · | · |
| 2 | plant | priority upright free | attack on d6 max = 2 | vegetation | test |
| 3 | shot | attack | accuracy = 5 · range band = long · ignore cover = Yes · ranges = 9, 18 · long modifier = -1 · strength = 2 · penetration = 1 · damage = 1 | · | · |
| 4 | machine | attack | accuracy = 5 · range band = long · ignore cover = Yes · weapon = salvaged automatic rifle | industrial | shot |
| 5 | mind | first attack | replace attack = Yes · check = [Resolve](appendix-a-glossary.md#t.resolve) · fail hit = 5, 2 · pass = impairment | unstable mind | · |
| 6 | cancel | target discards readiness | roll weapon firepower = Yes · check supply on symbol = Yes · protect within = 6 | · | · |


| Field | Value |
| --- | --- |
| discard | 5 |


*Optional rule.*

**Related rules** — [Select a battlefield environment](04-moderated-play.md#m.field_environment_generate) · [Generate a temporary battlefield event](04-moderated-play.md#m.field_event_generate) · [Retire and replace an event](04-moderated-play.md#m.field_event_discard)

`m.field_event_ambushers` · Source pp. 314

<a id="topic-316"></a>

## Continuous and partially reset campaigns

For continuous play, follow claim, downtime and contest with a second downtime before the next claim phase. Existing sides can continue through this break, and newcomers can enter. If the organizer refreshes holdings, a side with a rating of 3,180 may keep up to three of its holdings. In a partially reset campaign, finish the old campaign and assign distinctions first, then form successor rosters and apply the relevant awards for one campaign. [Continuous cycle](#m.campaign_repeat_phases) · [Holdings](#m.campaign_repeat_assets) · [Successor awards](#m.cycle_successor_awards)

If using temporary compensation, compare the values specified by the scenario after crew selection. With the suggested threshold of 400, a difference of 450 gives the lower side 400 temporary currency. It could choose one tactical card and draw two random cards. This replaces the extra draws for the disparity. The scenario’s initial cards still apply. [Budget](#m.cycle_gap_budget) · [Purchase limits](#m.cycle_benefit_purchase)

### Specification

<a id="m.campaign_repeat_phases"></a>

#### Repeat a campaign cycle

**When** — At the close of a cycle  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The group uses the optional open-ended format.

**Result** — An unstructured campaign can continue indefinitely. In the structured asset campaign, alternate claim, ordinary downtime, contest and cycle downtime. Then begin the next claim phase. During cycle downtime apply normal downtime to every roster. New rosters may enter, players may retire or form successors, and existing rosters may continue without an extra transition action.

**Related rules** — [Schedule the contest](03-campaigns.md#m.campaign_phase_clock) · [Campaign](appendix-a-glossary.md#t.campaign) · [Found a successor roster using selected prior members](03-campaigns.md#m.cycle_successor) · [Retire directly or choose the threshold-gated final encounter](04-moderated-play.md#m.cycle_retirement) · [Return format-specific campaign cards](04-moderated-play.md#m.cycle_change_format)

`m.campaign_repeat_phases` · Source pp. 316

<a id="m.campaign_repeat_assets"></a>

#### Refresh held assets

**When** — During the break between cycles  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The open-ended asset-control format is in use and the organizer elects to refresh holdings.

**Choice** — Each side chooses which of its holdings to retain within its allowance.

**Result** — Retain up to one chosen holding per full 1,000 roster rating and release the rest. For three through eight participating sides use three holdings per participant, counting continuing and new sides alike. Draw one guaranteed card per category represented among newcomers, even when multiple newcomers share that category. Fill the remaining places from the shuffled pool and reveal the selected holdings to everyone.

**Related rules** — [Repeat a campaign cycle](04-moderated-play.md#m.campaign_repeat_phases) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership)

`m.campaign_repeat_assets` · Source pp. 138, 316

<a id="m.cycle_change_format"></a>

#### Return format-specific campaign cards

**When** — When one campaign ends and the next campaign uses a different format.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Return every card unique to the outgoing format to the campaign manager. An ordinary break between cycles of the same format does not trigger this return.

| Field | Value |
| --- | --- |
| requires format change | Yes |


**Related rules** — [Repeat a campaign cycle](04-moderated-play.md#m.campaign_repeat_phases) · [Refresh held assets](04-moderated-play.md#m.campaign_repeat_assets) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.cycle_change_format` · Source pp. 316

<a id="m.cycle_gap_budget"></a>

#### Replace scenario gap cards with a temporary benefit budget

**When** — After crew selection and before announcing asset benefits in the pre-battle sequence.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Choice** — The manager may enable this alternative and set a minimum difference. The source suggests 400 for the threshold. Below the chosen threshold use the scenario’s ordinary extra-card rule.

**Check** — Compare whichever rating the scenario uses for the disadvantaged side: whole roster rating or the total cost of the starting crew. Award 100 temporary currency per complete 100 difference to the lower side.

**Result** — Replace only the additional random tactical draws generated by the disparity. Initial scenario cards remain available. Spend the resulting budget only on the benefit menu.

**Exceptions and limits**

- The calculation paragraph describes starting-crew rating loosely after explicitly assigning the choice of metric to the scenario. Use that scenario metric consistently.

| Field | Value |
| --- | --- |
| budget unit | 100 |
| difference step | 100 |
| suggested minimum | 400 |
| after step | 5 |
| before step | 6 |


**Related rules** — [Spend the temporary budget subject to independent menu limits](04-moderated-play.md#m.cycle_benefit_purchase) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Currency](appendix-a-glossary.md#t.currency)

`m.cycle_gap_budget` · Source pp. 316, 317, 318

<a id="m.cycle_crew_cap"></a>

#### Apply an optional roster-value ceiling to unrestricted chosen crews

**When** — When choosing a crew without a scenario size limit during a continuous campaign.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Choice** — The manager may enable this cap for unrestricted chosen selection.

**Result** — Use a limit of 15 counted units for ratings 1,001–2,000, 20 for 2,001–3,000, and 25 for 3,001 or more. Exclude temporary hired specialists and all units provided by the gap-compensation benefit from this maximum; their addition can exceed it.

**Exceptions and limits**

- The printed table begins at 1,001 and gives no cap for a lower rating. The introductory scope is unrestricted chosen selection. A scenario with its own crew size keeps that requirement.

| Field | Value |
| --- | --- |
| bands | (1001, 2000, 15), (2001, 3000, 20), (3001, —, 25) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Apply one-battle service, deployment and eligibility restrictions](04-moderated-play.md#m.cycle_benefit_service) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.cycle_crew_cap` · Source pp. 316

<a id="m.cycle_successor_awards"></a>

#### Carry the prior winner’s benefits into one successor campaign

**When** — Upon founding a successor after the previous campaign has concluded and distinctions were awarded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — For a prior casualty distinction distribute up to three one-point awards among distinct recruits from an old roster. The standing distinction permits one free support profile from the supply, exploration, observation, medical or provisioning roles. The prior battle-count winner may choose either role for its first battle.

**Check** — For the holdings distinction, randomly select one further starting holding from all holdings after all players have chosen their initial holdings.

**Result** — The wealth distinction adds 100 currency to the starting reserve. The battle-count distinction also adds three starting standing and overrides ordinary first-battle role assignment. Apply benefits for each distinct award earned. They apply for this campaign only. Reassign distinctions at its end.

**Exceptions and limits**

- The three experience points cannot be concentrated. The source gives no alternative payout for points that cannot be assigned to a sufficient number of eligible returning recruits.

| Field | Value |
| --- | --- |
| extra holdings | 1 |
| returner xp pool | 3 |
| max xp per returner | 1 |
| starting currency bonus | 100 |
| starting standing bonus | 3 |
| free support choices | 5 |


**Related rules** — [Found a successor roster using selected prior members](03-campaigns.md#m.cycle_successor) · [Assign the five asset-campaign distinctions](03-campaigns.md#m.cycle_distinctions) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Currency](appendix-a-glossary.md#t.currency) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Support member](appendix-a-glossary.md#t.support_member)

`m.cycle_successor_awards` · Source pp. 152, 317

<a id="m.cycle_benefit_purchase"></a>

#### Spend the temporary budget subject to independent menu limits

**When** — Once gap-compensation currency has been determined.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Combine menu entries at will within the temporary budget. For variable-price hires use the amount from the relevant unit listing. Recruit ordinary line units from the side’s appropriate list.

**Result** — Random tactical draws cost 100 each, maximum five. Chosen tactical cards cost 200 each, maximum two. One random secondary objective costs 100; one chosen secondary objective costs 200. Temporary support has no listed quantity cap. Temporary line units have a cap of three, trainees have no listed quantity cap, and the limits for a unique named-profile hire, an independent contract hunter and generic temporary units are one, one and five respectively. Optional equipment purchases must be for benefit-funded hires. Lose all unspent funds.

**Exceptions and limits**

- Page 318’s footnote requires normal composition for the trainee row, while the paragraph immediately below expressly exempts those trainees. Report the conflict when the two readings yield different legal purchases. A lack of quantity limit never waives the currency budget.

| Field | Value |
| --- | --- |
| menu | random tactical = 5, 100 · selected tactical = 2, 200 · random secondary = 1, 100 · selected secondary = 1, 200 · support = —, — · line = 3, — · trainee = —, — · unique hire = 1, — · contract hunter = 1, — · generic hire = 5, — |
| variable prices from unit listing | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Replace scenario gap cards with a temporary benefit budget](04-moderated-play.md#m.cycle_gap_budget) · [Apply one-battle service, deployment and eligibility restrictions](04-moderated-play.md#m.cycle_benefit_service) · [Tactical card](appendix-a-glossary.md#t.tactical_card) · [Trainee](appendix-a-glossary.md#t.trainee) · [Line member](appendix-a-glossary.md#t.line_member) · [Support member](appendix-a-glossary.md#t.support_member) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire)

`m.cycle_benefit_purchase` · Source pp. 317, 318

<a id="m.cycle_benefit_service"></a>

#### Apply one-battle service, deployment and eligibility restrictions

**When** — After buying temporary units with a gap-compensation budget, and until the battle is over.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Automatically add the hires to the crew outside the ordinary selection and quantity limits, even if the matching type is already at its usual cap. Never add the hire to the permanent roster. The hire may not participate in group activation and does not count as present at battle start for collective morale strength. Equipment purchased with this budget is lost at the end. A temporary contract hunter does not use its usual return-for-another-battle rule.

**Exceptions and limits**

- A temporary unit still joins the crew; the morale exception concerns the number present at the start. Its exemption from the crew-size ceiling does not exempt it from the benefit menu’s purchasing limits.

| Field | Value |
| --- | --- |
| service battles | 1 |
| counts in initial morale | No |
| eligible for group activation | No |


**Related rules** — [Spend the temporary budget subject to independent menu limits](04-moderated-play.md#m.cycle_benefit_purchase) · [Draw a crew](06-encounters.md#m.crew_sample) · [Apply an optional roster-value ceiling to unrestricted chosen crews](04-moderated-play.md#m.cycle_crew_cap) · [Nominate a command group](01-battle.md#m.group_nominate) · [Test collective morale](01-battle.md#m.side_morale_test) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Roster](appendix-a-glossary.md#t.roster)

`m.cycle_benefit_service` · Source pp. 318

<a id="m.cycle_retirement"></a>

#### Retire directly or choose the threshold-gated final encounter

**When** — At any time during a campaign, after its manager has set the optional final-encounter threshold at campaign start.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — A side may retire normally at any rating. Above the predetermined threshold the player may instead take part in a final encounter.

**Result** — The retiring side enters the designated exit encounter as attacker. The manager or one or more other campaign participants control the defending crew. Its composition depends on the game configuration.

**Exceptions and limits**

- The comparison is strictly greater than the threshold. The suggested value of 4,000 is not compulsory. The source mentions possible later encounters without specifying any additional variant here.

| Field | Value |
| --- | --- |
| suggested threshold | 4000 |
| comparison | strictly greater |


**Related rules** — [Build the retirement encounter crews](06-encounters.md#m.exit_setup) · [Assemble the defending side against a retiring roster](06-encounters.md#m.exit_defender_options) · [Close the retirement campaign](06-encounters.md#m.exit_final_result) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.cycle_retirement` · Source pp. 318, 404, 405

**Procedures specified elsewhere**

[Found a successor roster using selected prior members](03-campaigns.md#m.cycle_successor)
