## Build a team

Choose a format before recruiting. The sample format allows six units and 460 credits. The full format allows ten units and 1,250 credits. Both use one equipment set per unit, the complete founding list and the same rank restrictions.

1. Recruit one commander. Choose deputies, line members and trainees for the remaining places. The number of line members must equal or exceed the combined number of commanders, deputies and trainees.
2. Pay each rank’s recruitment cost from its faction sheet. Copy all twelve ratings. The commander, deputies and line members receive their listed armour at recruitment. A trainee starts without armour.
3. Buy from the founding price register for the chosen faction. Record each purchase on its bearer. A trainee may purchase sidearms, contact items, thrown items, protection and personal equipment at up to 20 credits per item. Only commanders and deputies may carry heavy items or group command equipment. Across all line members, assign at most one specialist ranged weapon. Officer purchases count toward their own slots and the team budget. They leave the line-member allowance available.
4. Use one equipment set per member, with up to three weapon slots and one copy of each nonweapon item, including issued protection. In the ten-unit format this limit applies separately to each host for ammunition and attachments. Use the slot value in the price register. Auxiliary contact items have a separate limit of ten copies per unit. Assign ammunition and attachments to a compatible purchased item on the same member. Each host copy accepts at most one marked optic.
5. Choose one free starting skill from the eligible entries for each commander and deputy. Line members and trainees receive zero starting skills. Apply rank effects and the properties of the selected equipment mode. Sum recruitment and purchase costs, then discard unused credits.

**Example adjustment.** On card 1.1, replace the 35-credit goggles before purchase with platform descent equipment (10) and an access control kit (15). Replace group coordination with local rally. The commander costs 145 credits and the six-unit team costs 450. The remaining 10 credits expire at founding.

**Machine-readable records.** In the distributed set, `team-catalogue.json` lists the ranks, purchases, skills and granted effects by stable ID. Submit the faction, format and member records to `team_builder.py`. Each member lists its role, purchased equipment IDs and starting skill IDs. Use a member’s hosts map to assign each ammunition or attachment purchase. Its key is the accessory’s zero-based position in equipment, and its value is the host’s zero-based position. The checker derives costs and effects. Run these commands in the sample-factions directory.

```sh
python3 team_builder.py --generate faction_1 --format full --seed 17 > draft.json
python3 team_builder.py --check draft.json
```

[`m.roster_select_founders` · Skirmish, Book p. 260](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=260) · [`m.roster_line_ratio` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261) · [`m.roster_slot_budget` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261) · [`m.event_base_skill` · Skirmish, Book p. 753](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=753)

## Faction 1 skill access

Each commander and deputy selects one primary skill at founding. Trainees start with zero. The specialist row applies after advancement. Ordinary line members have no skill-access row.

| Group | Commander | Deputy | Trainee | Specialist |
| --- | --- | --- | --- | --- |
| Mobility | Unavailable | Secondary | Secondary | Secondary |
| Physical | Primary | Primary | Unavailable | Secondary |
| Contact | Primary | Primary | Secondary | Primary |
| Concealment | Unavailable | Unavailable | Unavailable | Unavailable |
| Resolve | Secondary | Secondary | Primary | Primary |
| Command | Primary | Secondary | Unavailable | Unavailable |
| Ranged | Unavailable | Unavailable | Unavailable | Unavailable |
| Logistics | Secondary | Unavailable | Unavailable | Unavailable |

[`m.roster_standard_a_skills` · Skirmish, Book p. 264](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=264)

## Faction 2 skill access

Each commander and deputy selects one primary skill at founding. Trainees start with zero. The specialist row applies after advancement. Ordinary line members have no skill-access row.

| Group | Commander | Deputy | Trainee | Specialist |
| --- | --- | --- | --- | --- |
| Mobility | Primary | Secondary | Secondary | Secondary |
| Physical | Unavailable | Unavailable | Unavailable | Unavailable |
| Contact | Unavailable | Unavailable | Unavailable | Secondary |
| Concealment | Primary | Primary | Primary | Primary |
| Resolve | Unavailable | Unavailable | Unavailable | Unavailable |
| Command | Primary | Secondary | Unavailable | Unavailable |
| Ranged | Secondary | Primary | Secondary | Primary |
| Logistics | Secondary | Secondary | Unavailable | Unavailable |

[`m.roster_standard_b_skills` · Skirmish, Book p. 270](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=270)

## Faction 1 ordinary weapons

Prices are founding credits for one copy. Slots are ordinary carrying slots. A purchase includes only the modes in its profile entry.

| Item | Category | Credits | Slots |
| --- | --- | --- | --- |
| Reference Automatic Firearm 1 | Standard Ranged | 10 | 1 |
| Reference Rifle 2 | Standard Ranged | 15 | 1 |
| Reference Combination Item 1 | Standard Ranged | 20 | 2 |
| Reference Combination Item 2 | Standard Ranged | 40 | 2 |
| Reference Contact Item 6 | Contact | 10 | 1 |
| Reference Contact Item 1 | Contact | 10 | 1 |
| Reference Contact Item 7 | Contact | 15 | 1 |
| Reference Contact Item 8 | Contact | 20 | 1 |
| Reference Contact Item 2 | Contact | 25 | 2 |
| Reference Contact Item 3 | Contact | 35 | 2 |
| Reference Contact Item 9 | Contact | 60 | 2 |
| Reference Sidearm 2 | Sidearm | 5 | 1 |
| Reference Sidearm 1 | Sidearm | 5 | 1 |
| Reference Sidearm 7 | Sidearm | 75 | 1 |

**Profiles and effects** · [Standard ranged](#standard-ranged-profiles) · [Sidearm](#sidearm-profiles) · [Contact](#contact-profiles)

[`m.roster_a_founding_prices` · Skirmish, Book p. 265](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=265) · [`m.roster_slot_budget` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261)

## Faction 1 specialist and heavy weapons

Prices are founding credits for one copy. Slots are ordinary carrying slots. A purchase includes only the modes in its profile entry.

| Item | Category | Credits | Slots |
| --- | --- | --- | --- |
| Reference Specialist Rifle 1 | Specialist Ranged | 30 | 1 |
| Reference Specialist Rifle 2 | Specialist Ranged | 110 | 1 |
| Reference Specialist Rifle 3 | Specialist Ranged | 130 | 1 |
| Reference Heavy Item 1 | Heavy Ranged | 125 | 2 |
| Reference Heavy Item 2 | Heavy Ranged | 130 | 2 |
| Reference Heavy Item 3 | Heavy Ranged | 195 | 2 |

**Profiles and effects** · [Specialist ranged](#specialist-ranged-profiles) · [Heavy ranged](#heavy-ranged-profiles)

[`m.roster_a_founding_prices` · Skirmish, Book p. 265](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=265) · [`m.roster_slot_budget` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261)

## Faction 1 thrown items and equipment

Prices are founding credits for one copy. Slots are ordinary carrying slots. A purchase includes only the modes in its profile entry.

| Item | Category | Credits | Slots |
| --- | --- | --- | --- |
| Reference Thrown Item 1 | Thrown | 15 | 0 |
| Reference Thrown Item 2 | Thrown | 30 | 0 |
| Reference Thrown Item 3 | Thrown | 35 | 0 |
| Reference Thrown Item 4 | Thrown | 40 | 0 |
| Reference Thrown Item 5 | Thrown | 45 | 0 |
| Reference Thrown Item 6 | Thrown | 50 | 0 |
| Light protective armour | Protection | 10 | 0 |
| Protective armour 2 | Protection | 15 | 0 |
| Reference Ammunition 1 | Personal Equipment | 5 | 0 |
| Platform descent equipment | Personal Equipment | 10 | 0 |
| Disposable breathing protection | Personal Equipment | 10 | 0 |
| Custody release kit | Personal Equipment | 10 | 0 |
| Respirator | Personal Equipment | 15 | 0 |
| Access control kit | Personal Equipment | 15 | 0 |
| Mobile token | Personal Equipment | 30 | 0 |
| Reference Ammunition 2 | Personal Equipment | 35 | 0 |
| Aim optic | Personal Equipment | 35 | 0 |
| Low-light goggles | Personal Equipment | 35 | 0 |
| Group command equipment | Personal Equipment | 40 | 0 |

**Profiles and effects** · [Thrown](#thrown-profiles) · [Armour and personal gear](#protection-and-personal-equipment) · [Attachments and unit equipment](#attachments-and-unit-equipment) · [Ammunition](#ammunition-profiles)

[`m.roster_a_founding_prices` · Skirmish, Book p. 265](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=265) · [`m.roster_slot_budget` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261)

## Faction 2 ordinary weapons

Prices are founding credits for one copy. Slots are ordinary carrying slots. A purchase includes only the modes in its profile entry.

| Item | Category | Credits | Slots |
| --- | --- | --- | --- |
| Reference Rifle 3 | Standard Ranged | 10 | 1 |
| Reference Automatic Firearm 2 | Standard Ranged | 15 | 1 |
| Reference Rifle 1 | Standard Ranged | 15 | 1 |
| Reference Rifle 4 | Standard Ranged | 30 | 1 |
| Reference Contact Item 4 | Contact | 20 | 1 |
| Reference Contact Item 10 | Contact | 25 | 0 |
| Reference Contact Item 5 | Contact | 25 | 1 |
| Reference Restraint 1 | Contact | 35 | 1 |
| Reference Sidearm 3 | Sidearm | 5 | 1 |
| Reference Sidearm 1 | Sidearm | 5 | 1 |
| Reference Sidearm 4 | Sidearm | 10 | 1 |
| Reference Sidearm 5 | Sidearm | 30 | 1 |
| Reference Sidearm 6 | Sidearm | 50 | 1 |
| Reference Sidearm 7 | Sidearm | 75 | 1 |
| Reference Sidearm 8 | Sidearm | 80 | 1 |

**Profiles and effects** · [Standard ranged](#standard-ranged-profiles) · [Sidearm](#sidearm-profiles) · [Contact](#contact-profiles)

[`m.roster_b_founding_prices` · Skirmish, Book p. 271](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=271) · [`m.roster_slot_budget` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261)

## Faction 2 specialist and heavy weapons

Prices are founding credits for one copy. Slots are ordinary carrying slots. A purchase includes only the modes in its profile entry.

| Item | Category | Credits | Slots |
| --- | --- | --- | --- |
| Reference Specialist Rifle 1 | Specialist Ranged | 30 | 1 |
| Reference Specialist Rifle 4 | Specialist Ranged | 100 | 1 |
| Reference Specialist Rifle 5 | Specialist Ranged | 115 | 1 |
| Reference Specialist Rifle 6 | Specialist Ranged | 120 | 1 |
| Reference Specialist Rifle 7 | Specialist Ranged | 135 | 1 |
| Reference Specialist Rifle 3 | Specialist Ranged | 140 | 1 |
| Reference Heavy Item 3 | Heavy Ranged | 195 | 2 |

**Profiles and effects** · [Specialist ranged](#specialist-ranged-profiles) · [Heavy ranged](#heavy-ranged-profiles)

[`m.roster_b_founding_prices` · Skirmish, Book p. 271](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=271) · [`m.roster_slot_budget` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261)

## Faction 2 thrown items and equipment

Prices are founding credits for one copy. Slots are ordinary carrying slots. A purchase includes only the modes in its profile entry.

| Item | Category | Credits | Slots |
| --- | --- | --- | --- |
| Reference Thrown Item 7 | Thrown | 10 | 0 |
| Reference Thrown Item 8 | Thrown | 15 | 0 |
| Reference Thrown Item 1 | Thrown | 15 | 0 |
| Reference Thrown Item 9 | Thrown | 40 | 0 |
| Reference Thrown Item 6 | Thrown | 50 | 0 |
| Light protective armour | Protection | 10 | 0 |
| Protective armour 2 | Protection | 15 | 0 |
| Disposable breathing protection | Personal Equipment | 10 | 0 |
| Signature reduction attachment | Personal Equipment | 10 | 0 |
| Custody release kit | Personal Equipment | 10 | 0 |
| Respirator | Personal Equipment | 15 | 0 |
| Low-light goggles | Personal Equipment | 20 | 0 |
| Direct movement device | Personal Equipment | 25 | 0 |
| Restraint recovery kit | Personal Equipment | 25 | 0 |
| Patrol sensor | Personal Equipment | 30 | 0 |
| Cover optic | Personal Equipment | 35 | 0 |
| Aim optic | Personal Equipment | 35 | 0 |

**Profiles and effects** · [Thrown](#thrown-profiles) · [Armour and personal gear](#protection-and-personal-equipment) · [Attachments and unit equipment](#attachments-and-unit-equipment)

[`m.roster_b_founding_prices` · Skirmish, Book p. 271](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=271) · [`m.roster_slot_budget` · Skirmish, Book p. 261](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=261)

## Standard ranged profiles

Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. A dash means no listed value. Use the properties of the selected mode.

| Item and mode | Short | Long | Strength | Save | Damage | Supply | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference Automatic Firearm 1 | 8 (+1) | 24 (+0) | 3 | 0 | 1 | 5+ | P31 · 1 variable-hit die |
| Reference Automatic Firearm 2 | 8 (+1) | 24 (+0) | 3 | 0 | 1 | 4+ | P31 · 1 variable-hit die |
| Reference Combination Item 1 · extended contact | Contact (-1) | 2 (+0) | S+1 | 0 | 1 | — | P06, P10, P13 |
| Reference Combination Item 1 · repeating | 8 (+1) | 24 (+0) | 3 | 0 | 1 | 5+ | P31 · 1 variable-hit die |
| Reference Combination Item 2 · extended contact | Contact (-1) | 2 (+0) | S+1 | 0 | 1 | — | P06, P10, P13 |
| Reference Combination Item 2 · variable wound template | — (+0) | Template (+0) | 2 | 0 | 1 | 6+ | P03, P02, P16 |
| Reference Combination Item 2 · burning template | — (+0) | Template (+0) | 3 | 0 | 1 | 6+ | P05, P02, P18 |
| Reference Rifle 1 | 18 (+1) | 24 (+0) | 3 | 0 | 1 | 2+ | P03 |
| Reference Rifle 2 | 4 (+2) | 8 (+0) | 3 | 0 | 1 | 6+ | P03, P16 |
| Reference Rifle 3 | 2×S (+0) | 4×S (-1) | — | -1 | — | 5+ | P18, P20, P17 |
| Reference Rifle 4 · solid | 8 (+1) | 16 (+0) | 4 | 0 | 2 | 4+ | P08 |
| Reference Rifle 4 · spread | 4 (+2) | 8 (+0) | 2 | 0 | 1 | 4+ | P16 |

**Property register** · [P01–P06](#properties-p01-to-p06) · [P07–P12](#properties-p07-to-p12) · [P13–P18](#properties-p13-to-p18) · [P19–P24](#properties-p19-to-p24) · [P31–P33](#properties-p31-to-p33)

[`m.profile_catalogue_long_reduced_supply_burst` · Skirmish, Book p. 104](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=104) · [`m.profile_catalogue_long_burst_options` · Skirmish, Book p. 96](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=96) · [`m.profile_catalogue_contact_burst_pair` · Skirmish, Book p. 102](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=102) · [`m.profile_catalogue_contact_area_pair` · Skirmish, Book p. 103](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=103) · [`m.profile_catalogue_long_easy_supply` · Skirmish, Book p. 101](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=101) · [`m.profile_catalogue_compact_multi_hit` · Skirmish, Book p. 105](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=105) · [`m.profile_catalogue_strength_scaled_direct_injury` · Skirmish, Book p. 111](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=111) · [`m.profile_catalogue_mixed_spread_supply` · Skirmish, Book p. 106](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=106)

## Sidearm profiles

Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. A dash means no listed value. Use the properties of the selected mode.

| Item and mode | Short | Long | Strength | Save | Damage | Supply | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference Sidearm 1 | 6 (+2) | 12 (+0) | 3 | 0 | 1 | 4+ | P03, P21 |
| Reference Sidearm 2 | 4 (+1) | 12 (+0) | 3 | 0 | 1 | 5+ | P31, P18, P21 · 1 variable-hit die |
| Reference Sidearm 3 | 4 (+1) | 12 (+0) | 3 | 0 | 1 | 4+ | P31, P21 · 1 variable-hit die |
| Reference Sidearm 4 | 8 (+1) | 12 (+0) | 3 | 0 | 1 | 2+ | P03, P21 |
| Reference Sidearm 5 · solid | 4 (+1) | 12 (+0) | 3 | 0 | 1 | 4+ | P31, P21, P20 · 1 variable-hit die |
| Reference Sidearm 5 · direct injury | 4 (+0) | 12 (+0) | — | 0 | — | 6+ | P31, P18, P21, P20, P17 · 1 variable-hit die |
| Reference Sidearm 6 · lower output | 6 (+2) | 12 (+0) | 5 | -1 | 2 | 5+ | P18, P21 |
| Reference Sidearm 6 · higher output | 6 (+1) | 12 (+0) | 7 | -2 | 3 | 5+ | P18, P21, P15 |
| Reference Sidearm 7 | — (+0) | Template (+0) | 3 | 0 | 1 | 5+ | P05, P02 |
| Reference Sidearm 8 | — (+0) | Template (+0) | 4 | 0 | — | 6+ | P20, P02, P04 |

**Property register** · [P01–P06](#properties-p01-to-p06) · [P13–P18](#properties-p13-to-p18) · [P19–P24](#properties-p19-to-p24) · [P31–P33](#properties-p31-to-p33)

[`m.profile_catalogue_sidearm_variable_strength` · Skirmish, Book p. 94](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=94) · [`m.profile_catalogue_sidearm_reduced_supply_burst` · Skirmish, Book p. 93](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=93) · [`m.profile_catalogue_burst` · Skirmish, Book p. 85](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=85) · [`m.profile_catalogue_supply` · Skirmish, Book p. 90](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=90) · [`m.profile_catalogue_silent` · Skirmish, Book p. 89](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=89) · [`m.profile_catalogue_sidearm_variable_output` · Skirmish, Book p. 92](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=92) · [`m.profile_catalogue_burning` · Skirmish, Book p. 89](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=89) · [`m.profile_catalogue_sidearm_silent_binding` · Skirmish, Book p. 94](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=94)

## Contact profiles

Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. A dash means no listed value. Use the properties of the selected mode.

| Item and mode | Short | Long | Strength | Save | Damage | Supply | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference Contact Item 1 | — (+0) | Contact (+0) | S | +1 | 2 | — | P06 |
| Reference Contact Item 2 | — (+0) | Contact (-1) | S+2 | 0 | 2 | — | P06, P10 |
| Reference Contact Item 3 | — (+0) | Contact (-1) | S+1 | 0 | 3 | — | P06, P08, P10 |
| Reference Contact Item 4 | — (+0) | Contact (+0) | — | 0 | — | — | P06, P17 |
| Reference Contact Item 5 | Contact (+0) | 2 (+0) | S+1 | 0 | 1 | — | P06, P09, P13 |
| Reference Contact Item 6 | — (+0) | Contact (+0) | S+1 | 0 | 1 | — | P30, P06 |
| Reference Contact Item 7 | — (+0) | Contact (+0) | S | -1 | 1 | — | P28, P06 |
| Reference Contact Item 8 | — (+0) | Contact (+1) | S+1 | 0 | 1 | — | P26, P06 |
| Reference Contact Item 9 | Contact (-1) | 2 (+0) | S+2 | -2 | 2 | — | P06, P10, P13 |
| Reference Contact Item 10 | Contact (+0) | 3 (+0) | 1 | 0 | 1 | 6+ | P24, P06, P13 |
| Reference Restraint 1 | — (+0) | Contact (+1) | 3 | 0 | — | — | P28, P06, P04 |

**Property register** · [P01–P06](#properties-p01-to-p06) · [P07–P12](#properties-p07-to-p12) · [P13–P18](#properties-p13-to-p18) · [P19–P24](#properties-p19-to-p24) · [P25–P30](#properties-p25-to-p30)

[`m.profile_catalogue_positive_armour_contact` · Skirmish, Book p. 169](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=169) · [`m.profile_catalogue_twohand_strong` · Skirmish, Book p. 184](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=184) · [`m.profile_catalogue_twohand_push` · Skirmish, Book p. 185](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=185) · [`m.profile_catalogue_direct_injury` · Skirmish, Book p. 181](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=181) · [`m.profile_catalogue_extended_auto` · Skirmish, Book p. 179](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=179) · [`m.profile_catalogue_strength_suppress_reaction` · Skirmish, Book p. 154](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=154) · [`m.profile_catalogue_rear_contact_penetration` · Skirmish, Book p. 161](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=161) · [`m.profile_catalogue_boosted_reaction_penalty` · Skirmish, Book p. 162](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=162) · [`m.profile_catalogue_twohand_penetrating_reach` · Skirmish, Book p. 158](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=158) · [`m.profile_catalogue_auxiliary_three_inch_reach` · Skirmish, Book p. 160](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=160) · [`m.profile_catalogue_bind_rear` · Skirmish, Book p. 186](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=186)

## Specialist ranged profiles

Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. A dash means no listed value. Use the properties of the selected mode.

| Item and mode | Short | Long | Strength | Save | Damage | Supply | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference Specialist Rifle 1 | 24 (+0) | 48 (+1) | 4 | -1 | 1 | 4+ | P08 |
| Reference Specialist Rifle 2 · primary repeating | 8 (+1) | 24 (+0) | 3 | 0 | 1 | 4+ | P14, P31 · 1 variable-hit die |
| Reference Specialist Rifle 2 · secondary template | — (+0) | Template (+0) | 4 | -1 | 1 | 5+ | P05, P14, P02, P15 |
| Reference Specialist Rifle 3 | — (+0) | Template (+0) | 4 | -1 | 1 | 5+ | P05, P02 |
| Reference Specialist Rifle 4 · repeating | 12 (+2) | 24 (+0) | 5 | -1 | 2 | 5+ | P31, P18 · 1 variable-hit die |
| Reference Specialist Rifle 4 · higher strength | 12 (+1) | 24 (+0) | 7 | -2 | 3 | 5+ | P18, P15 |
| Reference Specialist Rifle 5 | — (+0) | Template (+0) | 5 | 0 | — | 5+ | P20, P02, P04 |
| Reference Specialist Rifle 6 | 9 (+1) | 18 (+0) | special | -1 | 2 | 5+ | P01, P32, P29 · Ø 3″ |
| Reference Specialist Rifle 7 | 6 (+1) | 12 (+0) | 8 | -4 | 3 | 4+ | P23, P18 · removal at short range |

**Property register** · [P01–P06](#properties-p01-to-p06) · [P07–P12](#properties-p07-to-p12) · [P13–P18](#properties-p13-to-p18) · [P19–P24](#properties-p19-to-p24) · [P25–P30](#properties-p25-to-p30) · [P31–P33](#properties-p31-to-p33)

[`m.profile_catalogue_long_displacement_accuracy` · Skirmish, Book p. 119](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=119) · [`m.profile_catalogue_long_combined_components` · Skirmish, Book p. 113](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=113) · [`m.profile_catalogue_strength_four_template` · Skirmish, Book p. 115](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=115) · [`m.profile_catalogue_repeat_or_surge` · Skirmish, Book p. 123](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=123) · [`m.profile_catalogue_quiet_binding_template` · Skirmish, Book p. 125](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=125) · [`m.profile_catalogue_slow_area_special_strength` · Skirmish, Book p. 116](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=116) · [`m.profile_catalogue_three_damage_short_removal` · Skirmish, Book p. 120](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=120)

## Heavy ranged profiles

Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. A dash means no listed value. Use the properties of the selected mode.

| Item and mode | Short | Long | Strength | Save | Damage | Supply | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference Heavy Item 1 · area | 15 (+0) | 30 (-1) | 4 | 0 | 1 | 4+ | P01, P08, P10 · Ø 5″ |
| Reference Heavy Item 1 · penetrating | 15 (+0) | 30 (-1) | 6 | -2 | 2 | 6+ | P10 |
| Reference Heavy Item 2 | 20 (+0) | 40 (-1) | 4 | -1 | 1 | 4+ | P31, P10 · 2 variable-hit dice |
| Reference Heavy Item 3 | — (+0) | Template (+0) | 5 | -2 | 1 | 5+ | P05, P02, P10 |

**Property register** · [P01–P06](#properties-p01-to-p06) · [P07–P12](#properties-p07-to-p12) · [P31–P33](#properties-p31-to-p33)

[`m.profile_catalogue_double_band_area_choice` · Skirmish, Book p. 130](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=130) · [`m.profile_catalogue_long_repeater_options` · Skirmish, Book p. 131](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=131) · [`m.profile_catalogue_strong_burning_template` · Skirmish, Book p. 130](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=130)

## Thrown profiles

Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. A dash means no listed value. Use the properties of the selected mode.

| Item and mode | Short | Long | Strength | Save | Damage | Supply | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference Thrown Item 1 | — (+0) | 3×S (+0) | — | 0 | — | 4+ | P19, P22 |
| Reference Thrown Item 2 | — (+0) | 3×S (+0) | 3 | 0 | 1 | 4+ | P01, P22, P08 · Ø 3″ |
| Reference Thrown Item 3 | — (+0) | 2×S (+0) | 5 | -1 | 2 | 5+ | P01, P08, P22 · Ø 5″ |
| Reference Thrown Item 4 | — (+0) | 3×S (+0) | 3 | 0 | 1 | 5+ | P01, P05, P22 · Ø 5″ |
| Reference Thrown Item 5 | — (+0) | 3×S (-1) | 6 | -2 | 2 | 4+ | P25, P22 |
| Reference Thrown Item 6 | — (+0) | 3×S (+0) | — | 0 | — | 5+ | P01, P11, P22 · Ø 3″ |
| Reference Thrown Item 7 | — (+0) | 3×S (+0) | 2 | -1 | 1 | 4+ | P32, P22 |
| Reference Thrown Item 8 | — (+0) | 3×S (+0) | — | 0 | — | 5+ | P01, P07, P22 · Ø 5″ |
| Reference Thrown Item 9 | — (+0) | 3×S (+0) | — | 0 | — | 6+ | P01, P27, P11, P22 · Ø 3″ |

**Property register** · [P01–P06](#properties-p01-to-p06) · [P07–P12](#properties-p07-to-p12) · [P19–P24](#properties-p19-to-p24) · [P25–P30](#properties-p25-to-p30) · [P31–P33](#properties-p31-to-p33)

[`m.profile_catalogue_throw_cloud` · Skirmish, Book p. 151](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=151) · [`m.profile_catalogue_throw_small_displacement` · Skirmish, Book p. 144](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=144) · [`m.profile_catalogue_throw_large_displacement` · Skirmish, Book p. 142](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=142) · [`m.profile_catalogue_throw_large_burning` · Skirmish, Book p. 145](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=145) · [`m.profile_catalogue_throw_contact_scenery` · Skirmish, Book p. 146](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=146) · [`m.profile_catalogue_throw_gas` · Skirmish, Book p. 143](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=143) · [`m.profile_catalogue_throw_reflex` · Skirmish, Book p. 151](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=151) · [`m.profile_catalogue_throw_flash` · Skirmish, Book p. 148](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=148) · [`m.profile_catalogue_throw_gas_panic` · Skirmish, Book p. 150](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=150)

## Ammunition profiles

Short and long limits are in tabletop inches. Parentheses give the hit modifier at that band. S is bearer strength. Save is the modifier to the target’s save. Supply is a D6 target. A dash means no listed value. Use the properties of the selected mode.

| Item and mode | Short | Long | Strength | Save | Damage | Supply | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reference Ammunition 1 · increased strength · Reference Sidearm 1 | 5 (+1) | 10 (+0) | 4 | 0 | 1 | 4+ | P12, P21 |
| Reference Ammunition 2 · displacement injury · Reference Combination Item 2 | 8 (+0) | 12 (-1) | 4 | -1 | 2 | 4+ | P08, P33 |

**Property register** · [P07–P12](#properties-p07-to-p12) · [P19–P24](#properties-p19-to-p24) · [P31–P33](#properties-p31-to-p33)

[`m.profile_catalogue_sidearm_variable_strength` · Skirmish, Book p. 94](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=94) · [`m.profile_catalogue_contact_area_pair` · Skirmish, Book p. 103](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=103)

## Protection and personal equipment

Use the price register for the bearer’s faction. A host is one purchased item on the same unit.

| Item | Gameplay effect |
| --- | --- |
| Protective armour 2 | Ordinary save 5+ before modifiers. Use one ordinary armour save for a hit. |
| Custody release kit | When captured at battle end, the bearer may roll D6. On 1–2 it remains in custody. On 3–4 it escapes and rolls a persistent injury. On 5–6 it escapes unharmed by this check. Remove the kit after a successful escape. |
| Light protective armour | Save on 6+ ordinarily or 5+ against circular markers and projected flame templates, before modifiers. |
| Low-light goggles | Attack through smoke. In darkness, make ranged attacks against concealed units within 12″. Add 1 to reflex checks against flash hits. Apply any additional scenario benefit. |
| Platform descent equipment | An upright, unengaged bearer within 1″ of a platform edge may spend one action, once per activation. Move up to 3″ horizontally and up to 12″ down. |
| Access control kit | Add 2 to the bearer’s reasoning check to operate a door terminal or bypass a container lock. |
| Disposable breathing protection | Add 1 to resistance for a gas-effect check. Remove the used item at battle end. Agree how long one use lasts within the battle before play. |
| Respirator | Use resistance +2 for a gas-effect check, or +3 when combined with the specified protective suit. |
| Direct movement device | An upright, unengaged bearer spends both action slots to move up to 12″ in one straight segment. The endpoints may be at different elevations. Terrain blocks the segment. |
| Restraint recovery kit | For the bearer’s own binding recovery add one injury die. When assisting another bound unit add two. In either case choose one result to apply. |

[`m.protection_fixed_targets` · Skirmish, Book p. 190](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=190) · [`m.equipment_capture_escape_item` · Skirmish, Book p. 210](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=210) · [`m.protection_area_layers` · Skirmish, Book p. 191](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=191) · [`m.equipment_low_light_goggles` · Skirmish, Book p. 208](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=208) · [`m.equipment_platform_descent` · Skirmish, Book p. 202](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=202) · [`m.equipment_access_bonus` · Skirmish, Book p. 210](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=210) · [`m.equipment_disposable_gas_protection` · Skirmish, Book p. 203](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=203) · [`m.equipment_breathing_protection` · Skirmish, Book p. 206](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=206) · [`m.straight_transit` · Skirmish, Book p. 36](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=36) · [`m.equipment_binding_recovery_dice` · Skirmish, Book p. 210](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=210)

## Attachments and unit equipment

Use the price register for the bearer’s faction. A host is one purchased item on the same unit.

| Item | Gameplay effect |
| --- | --- |
| Aim optic | On its assigned standard, specialist or heavy ranged item, change the prepared hit bonus from +1 to +2. One marked optic per host copy. |
| Cover optic | On its assigned eligible ranged mode, use 0 for partial cover and −1 for full cover. Permit targeting through smoke and within 12″ in darkness. Exclude variable-hit and circular modes. One marked optic per host copy. |
| Signature reduction attachment | Assign to a sidearm or standard ranged item. Its attack skips the sentry alarm roll and leaves a concealed bearer hidden in darkness. |
| Mobile token | Once per activation spend one action. Assign a carried thrown profile, place a token in base contact and check supply. Test reasoning. On a pass choose direction, otherwise scatter. Move up to 6″. Apply the route, endpoint and subsequent token rules. |
| Group command equipment | One bearer per side, commander or deputy only. Add one ready ally within 3″ to its ordinary group limit. The resulting limits are three for a commander and two for a deputy. |
| Patrol sensor | During patrol observation, the bearer may check outside its forward arc. Add 1 to its detection D6. An unmodified 1 fails. |

[`m.attachment_aim_bonus` · Skirmish, Book p. 140](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=140) · [`m.attachment_cover_optic` · Skirmish, Book p. 140](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=140) · [`m.attachment_quiet` · Skirmish, Book p. 139](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=139) · [`m.equipment_deploy_mobile_token` · Skirmish, Book p. 199](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=199) · [`m.equipment_mobile_token_route` · Skirmish, Book p. 199](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=199) · [`m.equipment_mobile_token_endpoint` · Skirmish, Book p. 199](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=199) · [`m.equipment_mobile_token_autonomous_move` · Skirmish, Book p. 199](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=199) · [`m.equipment_attack_mobile_token` · Skirmish, Book p. 200](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=200) · [`m.equipment_group_command_emblem` · Skirmish, Book p. 202](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=202) · [`m.patrol_detect` · Skirmish, Book p. 769](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=769)

## Command skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Group coordination | 1 commander, 2 commander | When leading a group, add one to the normal limit of additional ready units. Apply the ordinary distance and nomination rules. |
| 2 | Composure support | 1 commander, 2 commander | When a friendly unit within 6″ fails a composure check, test the bearer’s command. A pass converts the ally’s failure to a success. |
| 3 | Collective morale adjustment | 1 commander, 2 commander | While the bearer is on the board and is not incapacitated, subtract 1 from the side’s collective morale roll. Compare the adjusted total with starting crew size. |
| 4 | Nearby experience award | 1 commander, 2 commander | When another friendly unit within 6″ earns one experience point, test the bearer’s command. A pass increases this award to two. A failure leaves it at one. |
| 5 | Assigned actions | 1 commander, 2 commander | An upright, unengaged bearer may spend both slots to give a friendly unit within 6″ two immediate actions. The recipient can act without readiness and retains any ready marker. |
| 6 | Local rally | 1 commander, 2 commander | At the end of its activation an upright, unengaged bearer may test command. A pass immediately clears panic on every friendly panicked unit within 6″. |

[`m.skill_group_capacity` · Skirmish, Book p. 249](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=249) · [`m.skill_composure_rescue` · Skirmish, Book p. 249](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=249) · [`m.skill_side_morale_bonus` · Skirmish, Book p. 249](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=249) · [`m.skill_nearby_experience` · Skirmish, Book p. 250](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=250) · [`m.direct_actions` · Skirmish, Book p. 34](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=34) · [`m.skill_rally_nearby` · Skirmish, Book p. 250](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=250)

## Physical skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Charge strength adjustment | 1 commander, 1 deputy | During the contact attack granted by a charge, a contact-trait item gains +1 strength and displacement on hit. |
| 2 | Single-hand equipment use | 1 commander, 1 deputy | The bearer may use a cumbersome item in one hand and select a second eligible contact item. A two-slot item still occupies two carrying slots. |
| 3 | Designated contact die | 1 commander, 1 deputy | Before rolling a contact pool, the bearer may mark one die allocated to an item other than a sidearm. If it hits, add 1 to strength and damage for that attack only. |
| 4 | Contact impact | 1 commander, 1 deputy | An upright engaged bearer may spend one action once per activation against an engaged enemy. Roll two D6. If either reaches resistance, the enemy takes one hit at bearer strength +2, damage 2. Otherwise the bearer takes one hit at own strength, damage 1. |
| 5 | Contact relocation | 1 commander, 1 deputy | An upright engaged bearer may spend one action once per activation. Select an engaged enemy in base contact or an incapacitated enemy within 1″. On a failed reflex test move it D3″ in any direction and suppress it if upright. Terrain or an upright unit stops movement. Each participant in a collision takes a strength 3, damage 1 hit. Suppress a struck unit. |
| 6 | Unarmed contact defence | 1 commander, 1 deputy | When another unit makes an unarmed contact attack against the bearer, use resistance +2 for that attack. |

[`m.skill_charge_contact_bonus` · Skirmish, Book p. 240](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=240) · [`m.skill_heavy_grip` · Skirmish, Book p. 240](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=240) · [`m.skill_contact_nominated_die` · Skirmish, Book p. 240](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=240) · [`m.skill_contact_impact` · Skirmish, Book p. 42](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=42) · [`m.skill_contact_relocate` · Skirmish, Book p. 241](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=241) · [`m.skill_relocation_collision` · Skirmish, Book p. 241](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=241) · [`m.skill_unarmed_defense` · Skirmish, Book p. 242](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=242)

## Contact skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Contact assistance | 1 commander, 1 deputy | Ignore enemy-interference penalties on this unit’s contact attacks. It may give the usual +1 assist while engaging other enemies. Keep other modifiers. |
| 2 | Reaction dice for misses | 1 commander, 1 deputy | Gain one reaction die per original contact attack that ultimately missed, including a hit lost to a defensive effect. A saved hit or failed wound still counts as a hit. Agree how to count split attacks before play. |
| 3 | Reaction restriction | 1 commander, 1 deputy | Give the selected contact item the reaction restriction. On a final unmodified hit die of 6, the target uses the unarmed profile for reactions in this combat. If the item already had the property, apply it on 5–6. |
| 4 | Contact hit reroll | 1 commander, 1 deputy | With no deflection item, choose one eligible successful enemy contact hit for the attacker to reroll. With a deflection item, increase the normal allowance by one. Apply the item’s restrictions. Reroll each die at most once. |
| 5 | Contact hit avoidance | 1 commander, 1 deputy | Test reflex against one contact hit per opponent. A pass converts it to a miss. A failure spends the attempt. Agree whether a second combat against the same opponent in the round resets the allowance. |
| 6 | Repeat contact action | 1 commander, 1 deputy | Treat the ordinary contact attack as repeatable. Each use costs one action slot and requires an eligible attack. |

[`m.skill_contact_crowd` · Skirmish, Book p. 242](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=242) · [`m.skill_reply_to_misses` · Skirmish, Book p. 242](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=242) · [`m.skill_contact_strip_items` · Skirmish, Book p. 243](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=243) · [`m.skill_contact_deflect` · Skirmish, Book p. 243](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=243) · [`m.skill_contact_evade_hit` · Skirmish, Book p. 244](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=244) · [`m.skill_repeat_contact` · Skirmish, Book p. 244](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=244)

## Mobility skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Fall recovery | 2 commander | For a fall or jump down, halve the vertical distance and round up to a whole inch. After a fall, if the unit remains on the board and is not incapacitated, test reflex. A pass leaves it upright. A failure permits ordinary suppression. |
| 2 | Climbing | 2 commander | Use the ladder movement rate on ordinary climbs. Apply the usual route and landing requirements. |
| 3 | Wound avoidance | 2 commander | After suffering a wound, before a save, roll D6. On 6 cancel remaining ordinary attack effects. Against a circular or tapered area, on 6 move up to 2″ with 1″ enemy clearance and recheck coverage. |
| 4 | Gap allowance | 2 commander | Ignore the first 2″ of a gap when measuring a leap. A gap of 2″ or less requires no reflex test. Apply the other leap requirements. |
| 5 | Stand on activation | 2 commander | When a suppressed bearer activates, test reflex on D6 with applicable modifiers. On a pass it may stand for zero slots. On a failure standing costs one slot. |
| 6 | Extended second move | 2 commander | When taking two ordinary moves in one activation, the bearer may double its movement allowance for the second move only. |

[`m.skill_reduce_fall_distance` · Skirmish, Book p. 238](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=238) · [`m.skill_keep_fall_posture` · Skirmish, Book p. 238](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=238) · [`m.skill_climb` · Skirmish, Book p. 239](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=239) · [`m.skill_avoid_wound` · Skirmish, Book p. 239](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=239) · [`m.skill_reduce_gap_distance` · Skirmish, Book p. 239](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=239) · [`m.skill_stand_offer` · Skirmish, Book p. 239](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=239) · [`m.skill_second_move` · Skirmish, Book p. 240](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=240)

## Concealment skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Rear contact strength | 2 commander, 2 deputy | When a contact item attacks from outside the target’s forward arc, add 1 strength, or 2 if it already had this property. The optional interpretation excludes ranged use of an extended-contact item. |
| 2 | Retreat and custody checks | 2 commander, 2 deputy | Add 2 to the departing bearer’s reflex roll for ordinary retreat. An unmodified 1 fails. At battle end, a captured bearer with a custody release kit may add 1 to the kit roll. Agree the outcome of a modified 7 before using that bonus. |
| 3 | Open-ground hit modifier | 2 commander, 2 deputy | While upright, unengaged and in the open, apply −2 to the enemy hit roll at long range or −1 at other bands. Apply only the current band’s modifier. |
| 4 | Deferred placement | 2 commander, 2 deputy | Defer placement until after ordinary deployment, before round one. Place invisible to every enemy and more than 6″ from each. If both sides defer units, roll off and alternate placements. |
| 5 | Prone targeting limit | 2 commander, 2 deputy | While prone, the bearer can only be targeted within the item’s short band. An item with no short band bypasses this limit. Apply other targeting conditions. |
| 6 | Action interruption | 2 commander, 2 deputy | When a visible enemy declares an action, an upright, unengaged, ready bearer may spend readiness to shoot it immediately. If the shot suppresses or severely injures that enemy, end its activation before the declared action. |

[`m.skill_rear_strength` · Skirmish, Book p. 244](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=244) · [`m.skill_retreat_reflex` · Skirmish, Book p. 245](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=245) · [`m.skill_custody_escape_bonus` · Skirmish, Book p. 245](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=245) · [`m.skill_open_target_penalty` · Skirmish, Book p. 246](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=246) · [`m.skill_deferred_deployment` · Skirmish, Book p. 246](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=246) · [`m.skill_short_target_only` · Skirmish, Book p. 246](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=246) · [`m.skill_interrupt_visible_action` · Skirmish, Book p. 247](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=247)

## Ranged skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Repeat ranged action | 2 deputy | A shooting action with an item that lacks the cumbersome property is repeatable at one slot per use. Ignoring a restriction on a cumbersome item leaves its property in effect. |
| 2 | Paired sidearm allocation | 2 deputy | When the bearer qualifies for the ordinary paired-sidearm procedure, omit its −1 modifier on both rolls. The bearer may assign the two items to different eligible targets. Keep other modifiers. |
| 3 | Movement and shot | 2 deputy | An upright unengaged bearer may spend both slots. Move up to twice its movement, then make a ranged attack at an additional −1 to hit. The item must lack the cumbersome property. |
| 4 | Target selection and damage | 2 deputy | Choose any eligible ranged target without the priority check. On an unmodified successful 6 with a non-circular item, double damage for its first hit only. |
| 5 | Unmodified six | 2 deputy | When the hit die shows an unmodified 6 with an item that lacks the circular-area trait, disallow the armour save for that shot. |
| 6 | Ranged accuracy in cover | 2 deputy | On an ordinary ranged hit roll, use 0 for target engagement, 0 for partial cover and −1 for full cover. Keep other modifiers. |

[`m.skill_repeat_shot` · Skirmish, Book p. 257](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=257) · [`m.skill_paired_sidearms` · Skirmish, Book p. 257](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=257) · [`m.skill_mobile_shot` · Skirmish, Book p. 34](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=34) · [`m.skill_ignore_target_priority` · Skirmish, Book p. 257](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=257) · [`m.skill_first_critical_hit` · Skirmish, Book p. 257](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=257) · [`m.skill_natural_six_save` · Skirmish, Book p. 258](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=258) · [`m.skill_cover_accuracy` · Skirmish, Book p. 258](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=258)

## Resolve skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Charge die | — | Add one contact die to the pool granted by charging, in addition to the usual charge bonus. |
| 2 | Follow-up distance | — | After a contact exchange, increase maximum follow-up movement to 4″. |
| 3 | Charge resolve check | — | An enemy charging to make a contact attack against this unit tests resolve first. Failure prevents movement and ends its activation. |
| 4 | Suppression check | — | When hit by a ranged attack, test composure. On a pass the bearer may retain its posture. Resolve all other hit effects. |
| 5 | Injury dice adjustment | — | Against a damage 1 attack, roll two injury dice and choose one. On other injury rolls, roll one fewer die. The rule specifies no minimum pool. |
| 6 | Recovery adjustment | — | Immediately before recovery roll D6. On 4+ remove one prior minor injury and restore the lost resistance point. With no prior minor injury, roll one extra recovery die and discard one. On 1–3 use ordinary recovery. |

[`m.skill_charge_extra_die` · Skirmish, Book p. 247](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=247) · [`m.skill_long_followup` · Skirmish, Book p. 248](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=248) · [`m.skill_charge_gate` · Skirmish, Book p. 247](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=247) · [`m.skill_waive_suppression` · Skirmish, Book p. 248](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=248) · [`m.skill_reduce_injury_pool` · Skirmish, Book p. 248](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=248) · [`m.skill_prepare_recovery` · Skirmish, Book p. 249](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=249)

## Logistics skills

The number before each rank identifies its faction. Each eligible officer selects one starting skill at zero credits. A dash means advancement access only.

| D6 | Skill | Founding ranks | Effect |
| --- | --- | --- | --- |
| 1 | Preparation check | — | When preparing a ranged shot, test reasoning. On a pass add 1 to the usual preparation hit bonus. |
| 2 | Additional purchase duty | — | Under the ordinary market rules gain one additional purchase duty after battle. The changing-resource campaign substitutes a different skill. |
| 3 | Reserve income | — | A bearer outside custody and injury absence earns 10 × D3 credits at the scenario reward step, including when absent from the battle. |
| 4 | Assisted recovery reroll | — | When helping with recovery, reroll each initial removal face once. Keep each replacement and apply ordinary recovery selection. |
| 5 | Supply reroll | — | After the bearer or an ally within 6″ fails a supply check, it may reroll once and must retain the replacement. |
| 6 | Market availability and cost | — | On the bearer’s primary-market duty add 1 to rare availability and reduce one eligible purchase by 20 credits. Other copies retain their price. The source specifies no price floor. The changing-resource campaign substitutes a different skill. |

[`m.skill_aim_reasoning` · Skirmish, Book p. 254](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=254) · [`m.skill_bonus_market_duty` · Skirmish, Book p. 254](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=254) · [`m.skill_available_member_income` · Skirmish, Book p. 254](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=254) · [`m.skill_assist_retry_removal` · Skirmish, Book p. 255](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=255) · [`m.skill_supply_retry_nearby` · Skirmish, Book p. 255](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=255) · [`m.skill_rare_visit_bonus` · Skirmish, Book p. 255](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=255) · [`m.skill_single_purchase_discount` · Skirmish, Book p. 256](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=256)

## Properties P01 to P06

Match the number to the selected mode. Each Skirmish entry supplies timing, eligibility and exceptions.

| Code | Property | Resolution | Skirmish · Book p. |
| --- | --- | --- | --- |
| P01 | Declare a circular effect | An attacker may target a visible board point. Place the marker centre on that point. If the centre exceeds long range, draw it straight back toward the attacker until it reaches the limit. Make the usual hit check. | [10](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=10) |
| P02 | Place a tapered effect | Place the narrow end against the attacker’s base with the whole template in its forward arc. Automatically hit every covered base that has a clear path to the attacker, including friendly bases. | [10](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=10) |
| P03 | Restore supply without testing | Restore its supply automatically for the usual reload action cost. Depletion checks during attacks still apply. | [232](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=232) |
| P04 | Bind a recipient after a successful wound check | Skip the actual wound, protection roll and injury roll. Apply the binding condition and treat the recipient as incapacitated. It cannot move or act while bound, and it makes an end-phase recovery test. | [17](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=17) |
| P05 | Test for a persistent burning condition | Roll one D6. On 4–6 apply the burning condition; on 1–3 do not apply it. | [16](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=16) |
| P06 | Select contact attacks | The attacker may turn now, applying −1 to each hit roll. Choose up to two items that carry the contact or sidearm property, or use unarmed attacks. Use no more than one item if using a cumbersome one. An unarmed hit uses the user’s unmodified strength, penetration zero and damage one. | [71](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=71) |

[`m.area_circle_declare` · Skirmish, Book p. 10](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=10) · [`m.area_taper_place` · Skirmish, Book p. 10](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=10) · [`m.automatic_reload` · Skirmish, Book p. 232](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=232) · [`m.binding_hit` · Skirmish, Book p. 17](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=17) · [`m.burn_condition_apply` · Skirmish, Book p. 16](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=16) · [`m.contact_select` · Skirmish, Book p. 71](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=71)

## Properties P07 to P12

Match the number to the selected mode. Each Skirmish entry supplies timing, eligibility and exceptions.

| Code | Property | Resolution | Skirmish · Book p. |
| --- | --- | --- | --- |
| P07 | Resolve sensory disruption | Test the recipient’s reflex rating on D6 in place of a wound check. A successful test avoids disruption. On failure, remove the unit’s ready marker if present. If it had none, omit its next round-start readiness grant. Until the affected unit next activates, only reaction attacks are allowed, and those hit only on a natural 6. | [16](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=16) |
| P08 | Move a recipient on a qualifying impact | Compare the hit roll with the target’s strength. For a circular area attack roll a separate D6 per recipient and compare that instead. At or above the target’s strength move the recipient 1 inch directly away from the attacker, or from the area centre for a circular attack. If impassable terrain or another unit prevents the full movement, move as far as possible and add 1 to this attack’s damage. | [230](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=230) |
| P09 | Automatically wound on an unmodified hit roll of six | Treat the wound check as passed without rolling a wound die. Continue through any permitted save and damage. | [234](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=234) |
| P10 | Apply the two-slot shooting cost and contact-item limit | A shot using this item consumes both action slots. When the item has the contact trait as well, using it for contact attacks occupies both hands and excludes using another item at the same time. | [236](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=236) |
| P11 | Resolve a direct injury profile | Roll D6 against the target’s resistance. A roll at least equal to resistance, or an unmodified 6, succeeds. On success roll for injury directly, preserving the target’s reserve. On failure end the hit. Skip suppression, the ordinary wound check and the save. | [228](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=228) |
| P12 | Remove a failed special supply profile | Delete the selected mode from the unit record and apply ordinary depletion to the item. To use that mode again, buy replacement stock at the primary market. Remaining modes can support an ordinary reload. | [69](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=69) |

[`m.flash_effect` · Skirmish, Book p. 16](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=16) · [`m.impact_displacement_trait` · Skirmish, Book p. 230](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=230) · [`m.profile_automatic_wound_on_hit` · Skirmish, Book p. 234](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=234) · [`m.profile_cumbersome_use` · Skirmish, Book p. 236](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=236) · [`m.profile_direct_condition` · Skirmish, Book p. 228](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=228) · [`m.profile_expendable_stock` · Skirmish, Book p. 69](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=69)

## Properties P13 to P18

Match the number to the selected mode. Each Skirmish entry supplies timing, eligibility and exceptions.

| Code | Property | Resolution | Skirmish · Book p. |
| --- | --- | --- | --- |
| P13 | Use extended contact range during activation | Choose an enemy whose base is within the profile’s long limit. The user may engage and make contact attacks against the chosen enemy from within the numerical long range without touching bases. Treat that enemy as engaged for the attack. Use only in the bearer’s activation. To react from extended distance, the target needs its own sufficient reach. | [8](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=8) |
| P14 | Track two independent supplies | Select one of its two profiles for this attack. For a supply check roll twice and keep the worse result. Apply depletion to that component. The other component remains usable if its separate supply permits. | [226](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=226) |
| P15 | Test the attacker for removal on a supply alert | Make the required supply check and roll an additional D6 for overload. On 1–3 remove the attacker as a casualty. Resolve the attack against its target even if the attacker was removed. On 4–6 the extra die causes no removal. | [236](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=236) |
| P16 | Generate a random number of wound checks from a hit | Roll one D6 to determine how many wound checks to make. Use that many wound rolls in place of the ordinary single wound roll. | [234](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=234) |
| P17 | Replace the normal wound check with a direct injury check | Roll one D6. A result at least equal to the target’s resistance or an unmodified 6 qualifies for an injury roll. Otherwise the hit causes no injury. Resolve any ordinary permitted save before rolling injury for a dash-damage profile. Apply any resulting injury without reducing the recipient’s reserve points. | [235](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=235) |
| P18 | Cross off a restricted mode after a failed supply check | Use the selected mode’s supply threshold and applicable modifiers. Finish this attack. On a failed check mark the item depleted and the selected mode unavailable for the remainder of the battle. A pass leaves its modes available. | [223](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=223) |

[`m.profile_extended_contact` · Skirmish, Book p. 8](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=8) · [`m.profile_independent_supply` · Skirmish, Book p. 226](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=226) · [`m.profile_overheat_supply_alert` · Skirmish, Book p. 236](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=236) · [`m.profile_random_wound_count` · Skirmish, Book p. 234](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=234) · [`m.profile_reserve_bypassing_injury` · Skirmish, Book p. 235](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=235) · [`m.profile_restricted_stock` · Skirmish, Book p. 223](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=223)

## Properties P19 to P24

Match the number to the selected mode. Each Skirmish entry supplies timing, eligibility and exceptions.

| Code | Property | Resolution | Skirmish · Book p. |
| --- | --- | --- | --- |
| P19 | Create and clear a three-dimensional sight obstruction | Place a marker at the impact point instead of hitting units. The obstruction extends 2½ inches from the marker’s centre and extends vertically as well as horizontally. It blocks sight and attacks into, through or out of it. Movement through the area is permitted. During the final phase roll a D6: remove the marker on 1–4; otherwise leave it. | [235](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=235) |
| P20 | Skip sentry noise and retain concealment for a quiet attack | Skip the sentry noise roll for this attack. A concealed shooter in darkness keeps concealment when firing this mode. Skip the sentry noise roll when the scenario uses that procedure. | [224](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=224) |
| P21 | Limit a dual-use profile to one contact attack | Use the profile for a ranged attack or a single attack in contact. Apply its range-band accuracy bonus for ranged use only. Omit that bonus when spending its single contact attack. | [235](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=235) |
| P22 | Resolve a limited throwing profile | Use the unit’s strength rating times the profile’s factor in inches as long range. There is no short band. Resolve the attack without a supply die. Immediately afterward make a supply check. On failure this unit loses use of this item type for the rest of the battle and cannot reload it. | [229](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=229) |
| P23 | Convert injury dice to automatic removals at zero reserve | Specialist Rifle 7 uses the short-band version. When its wound reduces reserve to zero at short range, treat each resulting injury die as a removal. | [231](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=231) |
| P24 | Use an auxiliary attack item and track its separate carrying limit | Use it alongside another contact item or sidearm to gain an additional shot or an additional contact attack. Exclude items with this property from the ordinary carried-weapon count. The unit may carry at most ten items with this property. | [227](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=227) |

[`m.profile_sight_blocking_cloud` · Skirmish, Book p. 235](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=235) · [`m.profile_silent_attack` · Skirmish, Book p. 224](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=224) · [`m.profile_single_contact_attack` · Skirmish, Book p. 235](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=235) · [`m.profile_throw_range` · Skirmish, Book p. 229](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=229) · [`m.profile_zero_reserve_casualty` · Skirmish, Book p. 231](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=231) · [`m.property_auxiliary_item` · Skirmish, Book p. 227](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=227)

## Properties P25 to P30

Match the number to the selected mode. Each Skirmish entry supplies timing, eligibility and exceptions.

| Code | Property | Resolution | Skirmish · Book p. |
| --- | --- | --- | --- |
| P25 | Use a thrown item for one contact attack against a scenery target | Elect to use the item for this attack. Replace the normal attack-dice allowance with one attack against the selected scenery. It hits automatically. | [227](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=227) |
| P26 | Prevent deflection and penalize a restrained reaction | Read the unmodified hit face. The opposing unit cannot cancel this hit by the defensive reroll property. On a natural 6, apply an additional −2 to the hit rolls of any reaction attacks made by that target. | [228](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=228) |
| P27 | Exchange an injury roll for a panic test | Make the target’s panic test with a −2 modifier and its normal bonuses for nearby eligible allies. Apply any immunity to panic tests. Instead of rolling injury dice, immediately apply panic and the compulsory shelter movement on failure. Passing avoids this panic effect. | [228](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=228) |
| P28 | Adjust attack strength from outside a target’s forward arc | Add 1 strength to an attack made from outside the target’s forward arc. | [224](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=224) |
| P29 | Test strength in place of a wound roll and slow traversal of the marker | Replace the ordinary wound roll with a D6 test for each unit against that unit’s strength. A result at or below strength passes, except that 6 always fails. Leave the resolved marker in place after firing. For the rest of this round, spend 2 inches of movement for each inch travelled through that footprint. Remove the marker in the final phase. | [229](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=229) |
| P30 | Limit a recipient’s reaction equipment | The ordinary trigger face is a natural 6. For its reaction attacks during this combat the recipient must use its unarmed attack profile. | [227](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=227) |

[`m.property_contact_scenery_throw` · Skirmish, Book p. 227](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=227) · [`m.property_entangle_response` · Skirmish, Book p. 228](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=228) · [`m.property_panic_instead_of_injury` · Skirmish, Book p. 228](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=228) · [`m.property_rear_strength` · Skirmish, Book p. 224](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=224) · [`m.property_strength_area` · Skirmish, Book p. 229](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=229) · [`m.reaction_equipment_trait` · Skirmish, Book p. 227](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=227)

## Properties P31 to P33

Match the number to the selected mode. Each Skirmish entry supplies timing, eligibility and exceptions.

| Code | Property | Resolution | Skirmish · Book p. |
| --- | --- | --- | --- |
| P31 | Determine variable hit count | Roll one or more supply dice, up to the rating. Sum their hit symbols on a successful hit roll. Check supply separately for each alert. Produce the resulting number of hits. Any failed supply check depletes the item. Two or more failures also disable the item for the rest of this battle. | [233](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=233) |
| P32 | Worsen the reflex threshold for this round | Worsen its reflex rating by two steps, stopping at 6+. The change lasts through the end of the current round. | [17](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=17) |
| P33 | Upgrade a single injury die | The attacker may roll for an upgrade. Roll D6. Succeed on a natural 6 or a result at least equal to the target’s resistance. On success the attacker may change one minor injury die to incapacitation. | [232](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=232) |

[`m.shot_variable_hits` · Skirmish, Book p. 233](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=233) · [`m.temporary_reflex_reduction` · Skirmish, Book p. 17](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=17) · [`m.upgrade_injury_face` · Skirmish, Book p. 232](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=232)

## Faction 1 full roster

Ten units, 1,250 credits, zero unspent. The cost includes recruitment and purchases. Add the issued light armour for each commander, deputy and line member. A dash means zero starting skills. Parentheses identify the attachment’s host.

| Unit | Credits | Purchased items | Starting skill |
| --- | --- | --- | --- |
| 1. Commander | 205 | Contact Item 1, Specialist Rifle 1, Custody release kit, Rifle 2, Aim optic (on Specialist Rifle 1) | Charge strength adjustment |
| 2. Deputy | 280 | Heavy Item 2, Thrown Item 2, Contact Item 7, Platform descent equipment | Contact impact |
| 3. Trainee | 50 | Sidearm 2, Contact Item 1, Light protective armour, Sidearm 1 | — |
| 4. Trainee | 60 | Contact Item 6, Disposable breathing protection, Sidearm 2, Protective armour 2 | — |
| 5. Trainee | 60 | Contact Item 7, Platform descent equipment, Contact Item 1, Sidearm 1 | — |
| 6. Line Member | 90 | Contact Item 7, Combination Item 1, Custody release kit | — |
| 7. Line Member | 75 | Contact Item 1, Contact Item 8 | — |
| 8. Line Member | 95 | Contact Item 2, Contact Item 1, Thrown Item 1 | — |
| 9. Line Member | 200 | Specialist Rifle 3, Contact Item 1, Access control kit | — |
| 10. Line Member | 135 | Combination Item 2, Rifle 2, Low-light goggles | — |

[`m.roster_standard_a_profiles` · Skirmish, Book p. 263](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=263) · [`m.roster_a_founding_prices` · Skirmish, Book p. 265](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=265) · [`m.roster_standard_a_skills` · Skirmish, Book p. 264](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=264)

## Faction 2 full roster

Ten units, 1,250 credits, zero unspent. The cost includes recruitment and purchases. Add the issued light armour for each commander, deputy and line member. A dash means zero starting skills. Parentheses identify the attachment’s host.

| Unit | Credits | Purchased items | Starting skill |
| --- | --- | --- | --- |
| 1. Commander | 255 | Sidearm 6, Rifle 4, Specialist Rifle 1, Cover optic (on Sidearm 6) | Stand on activation |
| 2. Deputy | 145 | Contact Item 5, Sidearm 1, Contact Item 4 | Repeat ranged action |
| 3. Trainee | 75 | Sidearm 1, Low-light goggles, Respirator, Custody release kit | — |
| 4. Trainee | 55 | Sidearm 4, Low-light goggles | — |
| 5. Trainee | 60 | Sidearm 4, Signature reduction attachment (on Sidearm 4), Thrown Item 8 | — |
| 6. Line Member | 140 | Contact Item 10, Rifle 4, Restraint recovery kit, Thrown Item 7 | — |
| 7. Line Member | 140 | Sidearm 3, Custody release kit, Contact Item 10, Thrown Item 6 | — |
| 8. Line Member | 135 | Restraint 1, Patrol sensor, Contact Item 4 | — |
| 9. Line Member | 110 | Specialist Rifle 1, Sidearm 5 | — |
| 10. Line Member | 135 | Sidearm 7, Disposable breathing protection | — |

[`m.roster_standard_b_profiles` · Skirmish, Book p. 269](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=269) · [`m.roster_b_founding_prices` · Skirmish, Book p. 271](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=271) · [`m.roster_standard_b_skills` · Skirmish, Book p. 270](../skirmish/ML%20Game%20-%20Skirmish.pdf#page=270)
