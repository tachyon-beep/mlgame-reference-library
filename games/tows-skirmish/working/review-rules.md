# Rules-fidelity review: mock-up, circles, evenings, shogun

Checked against `/tmp/claude-0/sk.txt` (rule IDs quoted) and `team-catalogue.json`. Every rule ID cited in the three drafts exists in the engine text; none is invented. Verdict counts: **WRONG 17 · UNSUPPORTED 5 · CONFIRMED CORRECT 30**.

"Mock-up" = `tows-skirmish-mockup.md`.

## WRONG

1. **Mock-up, sample round step 7 (charge dice).** Claim: the charging Second fights with "two Say dice".
   Engine: `m.contact_dice` — "Use the attack rating, +1 for two qualifying items, **+1 for charging**."
   Fix: three dice (Say 2, +1 for the charge). Also say he fights unarmed (he carries no contact item or sidearm; `m.contact_select`: "An unarmed hit uses the user's unmodified strength, penetration zero and damage one"), which is why Pull is 3.

2. **Mock-up, sample round step 6 (panic timing).** Claim: the Tagalong is Rattled "and will head for the laundromat doorway when activated".
   Engine: `m.panic_trigger` — "Immediately on acquiring panic … Make the compulsory two-slot cover move immediately. Remove any readiness marker." `m.panic_move`: upright and free rolls "2D6 for movement in inches".
   Fix: the Tagalong moves at once (2D6 inches, toward cover) and loses its ready marker; it does not wait for its activation. The test itself (2D6 vs Nerve 7+, +1 for the Second within 3″, 5+1=6 fails) is correct per `m.panic_nearby`.

3. **Mock-up, sample round as a whole (patrol state ignored).** Claim: "Use the patrol encounter with a single defended marker from Chapter VI as printed", then Booking's Second "activates" and charges as in ordinary play, and no alarm roll follows Mara's Line.
   Engine: `m.alarm_noise` — "Immediately after an attacker resolves a ranged attack during patrol play … Add profile strength to 2D6 … A total of at least 10 raises the general alarm." `m.patrol_draw` — before the alarm the defender's activation is "Shuffle the remaining patrol cards and draw one"; `m.patrol_move` — "Both participants roll a D6 … the higher roller may take one ordinary repeatable move with the patrol unit."
   Fix: after step 2 roll 2D6+3 for the alarm (needs 7+ on the dice). Either show it succeeding (then `m.alarm_transition`: every patrol unit gets a ready marker and step 7 is legal) or replace step 7 with a patrol draw and roll-off move. As written the round is an ordinary-play round, not the named encounter.

4. **Mock-up, sample round step 8 (home advantage omitted).** Claim: "Booking rolls 3" on one D6; Tagalong rallies on a plain 9.
   Engine: `m.relic_crews` — "The defender receives the two home-side test benefits." `m.home_cohesion` — "Roll two D6 and use the lower one as the ordinary side morale die." `m.home_rally` — "Add 1 to its rally result."
   Fix: Booking (defender) rolls two dice and keeps the lower; the rally gets +1. The outcome shown does not change. Also "against a starting six" is doubtful here: the defender's starting patrol is five drawn units (`m.relic_crews`, "draw five"), the rest are reserves.

5. **Mock-up, "Trimmed: Neutral townspeople" and "Approaches considered" 3.** Claims: "Anyone on the board belongs to a side. The unaligned town is trimmed to the patrol procedure"; neutral townspeople are "a third party the rules don't have".
   Engine: `m.crowd_deploy_bystander` — "Roll one D6 and add six to determine the population"; `m.crowd_result` — "Bystanders are outside both competing crews." `m.scenario_convert_bystander` — "recruit … an uncommitted target, mark it as belonging to the actor's side." `m.complication_control` — the optional independent unit "treats all other units, including the controller's own units, as enemies."
   Fix: say unaligned pieces exist in three printed places (crowd encounter, recruitment contest, optional independent unit) and nowhere else. shogun.md's correction is right.

6. **Mock-up, "Working back from the end" (ending generalised).** Claims: "The engine's ending is fixed: an evening is over when one side has nobody left on the board"; "The side that wins is the side that is still there"; "A side can hold the evening with one person left who is only nodding along".
   Engine: true only for the board-presence scenario (`m.presence_result` — "The side with any unit remaining wins"; `m.presence_end` — "An incapacitated unit still on the board counts as present"). The mock-up's own chosen evening is different: `m.relic_end` — "count all on-board units to test termination, then exclude incapacitated units when testing victory … A defender with a qualifying unit wins if its marker is intact. An attacker … wins if that marker was disabled. Any other ordinary ending is a draw." Container collection is won on containers (`m.container_victory`); the commander meeting needs the commander "on the board and … not incapacitated" (`m.conference_result`).
   Fix: scope the "one who stayed" claim to the Open presence encounter (and the recruitment contest, `m.recruit_result`), or change the sample evening to Open presence. In "What's in the window" the last piece standing does not win unless the marker state agrees, and a nodding piece does not qualify.

7. **Mock-up, "Working back" table (withdrawal).** Claim: "A side may elect to fail its morale test or declare a whole-side withdrawal."
   Engine: these are two steps in sequence, campaign only. `m.withdraw_elect_failure` — "When the side must take a morale test in the applicable campaign … Accept failure in place of rolling … Choosing whole-side departure is a separate decision at the start of an action phase." `m.withdraw_declare` — "Applies when — The side has failed its morale test in one of the campaign variants supporting declared flight."
   Fix: "In a campaign, a side that must test may choose to fail, and a side that has failed may then declare a withdrawal as an action phase opens." It cannot be done before someone is down, and not in a one-off game. evenings.md states this correctly.

8. **Mock-up, sample round step 5 (suppression on the hit skipped).** The step list goes hit → wound → save → injury with no On the Spot.
   Engine: `m.shot_pin` — "Immediately on a ranged hit, before resolving injury … Place the recipient prone and suppressed, even if no wound follows."
   Fix: add "On the Spot" between steps 2 and 4. The end state is unchanged because she is then incapacitated, but the mock-up's own table lists this step and the sample drops it.

9. **Mock-up, "Goes Around You" ("goes straight to the injury die").**
   Engine: `m.profile_reserve_bypassing_injury` — "Roll one D6. A result at least equal to the target's resistance or an unmodified 6 qualifies for an injury roll. Otherwise the hit causes no injury … Resolve any ordinary permitted save before rolling injury."
   Fix: "skips Room, not Backbone: a D6 at or over your Backbone, then your Reason, then the injury die."

10. **Mock-up and circles.md, rated abilities ("they can say they missed that one" / "anyone within 18″ can say they missed that one").**
    Engine: `m.ability_react` — "Actor — Ability user … The responding ability user opposes the originator and lies within 18 inches of it. The responder is upright and free of engagement, or prone and suppressed."
    Fix: only another ability user can counter. Also "doubles show the seam" is too wide: `m.ability_attempt` — only "Failed double 1" and "Successful double 6" add a risk roll.

11. **circles.md, list E ("everyone starts with a 5+ Reason").**
    Engine: `m.roster_standard_e_profiles` — included protection: Commander, Deputy, Line member "fixed 5+ layer"; "Trainee none".
    Fix: "everyone but the Summer Help". The same holds for A to D (Trainee: none); only F includes the Trainee, which the table does say.

12. **circles.md, list D ("Pull 4, Backbone 4"; "Pace 4″") and list F ("Pace 4″").** Stated without exception.
    Engine: `m.roster_standard_d_profiles` — Strength 4 4 4 **3**, Resistance 4 4 4 **3**, Movement 4 4 4 **5**. `m.roster_standard_f_profiles` — Movement 4 4 4 **5**.
    Fix: add "(Tagalong 3/3, Pace 5″)" for D and "(Tagalong 5″)" for F.

13. **circles.md, "What a desk is" (Booking holding; "Any Circle can hold any of these").** Claim: "opening priority bought and sold is Booking (`m.territory_priority_trade`)".
    Engine: `m.territory_priority_trade` — "Collect D6 times five. The **enhanced holder** wins priority in round one and can receive payments from others for the same advantage … enhanced roster roster 105."
    Fix: for any list but E (roster 105) this holding only pays D6 × 5. The priority trade exists only for list E. The other four pairings work for any holder (base benefits confirmed in `m.territory_removal_income`, `_variable_donations`, `_power_control`, `_contract_pair`).

14. **circles.md, hired units (rule citation).** `m.campaign_support_capacity` is cited for hired units.
    Engine: that rule limits "support members and combat auxiliaries together to 1 + floor(standing / 5)". It is about auxiliaries, not temporary hires. `m.hire_contract_renew` applies only to "the specialty hire with death and capture fee rules".
    Fix: cite `m.hire_contract_duration` alone for "one evening only, never Gets Known, no Standing Commitment" ("earns no experience … A casualty is removed from that battle without a lasting roll").

15. **evenings.md, withdrawal ("It costs 1 Standing in each encounter above").**
    Engine: true for Defended marker (`m.relic_standing` — "For each side that failed side morale subtract 1") and Container collection (`m.collection_standing` — "Deduct one"). `m.conference_standing` prints only "one standing for attendance … two more … another three"; no morale deduction.
    Fix: "in the first two encounters".

16. **evenings.md, Evening 2 isolation reading ("On a 1 you wander out to see what's on").**
    Engine: `m.isolation_event` — "On 1, apply a strength-6 hit with penetration modifier −1 and damage 2. Incapacitation from it removes the unit." The hit still takes a wound check and a save.
    Fix: "on a 1 you take the hardest Line in the building, and if it talks you round you are gone". The engine column in the draft is correct; only the reading overstates.

17. **Mock-up, sample round step 7 (reaction, sidearm supply).** Mara "answers with her two dice".
    Engine: two dice is right (`m.contact_reaction`; no charge bonus on a reply), but `m.contact_dice` — "A sidearm accepts at most one die … Resolve supply separately for each sidearm used, regardless of its hit result."
    Fix: one die with A Quick Word (roll its supply die), one unarmed.

## UNSUPPORTED

18. **Mock-up, "What's in the window" on the street map.** The Defended marker board is "seven walled 12-inch tiles" (`m.relic_layout` — "total tiles 7"; the chapter lists it under "Five more walled encounter variants"). Nothing in the text lets it be played on an open board with a ^2 bandstand. evenings.md flags the same doubt. Fix: stage it indoors, or use Open presence (`m.presence_setup` — "Use the ordinary open board") for the street.

19. **circles.md, list A "best at 'Come on, you three'".** Group size comes from rank (`m.group_nominate`: commander +2, deputy +1), the Group coordination skill and Group command equipment (40 cr, in A's price list). No rating makes A better; E and F have equal or better Lead. Supported only as "A's list sells the group equipment and its starter Lead has the skill".

20. **evenings.md, "a person who Calls It a Night appears to roll no lasting result".** `t.casualty` says only "A flight can count as a casualty for scenario scoring without triggering every campaign injury rule." But `m.injury_persistent_roll` says "Immediately upon any casualty removal in a campaign battle, regardless of cause." The text does not settle it. Keep the hedge and move it to the Unsure list.

21. **circles.md, roster D's plate and roster F's underlayer values.** The draft already declines to give D's number. `m.protection_directional_plates` prints 3+/4+ (heavy) and 5+/6+ (lighter) and the roster entry says only "directional plate". Keep as open.

22. **Mock-up, "A Reason … 5+ against something said to the group".** Engine: `m.protection_area_layers` — "5+ area save" against "circular markers or projected flame templates". The mock-up maps "to the group" to the circular marker only; flame templates are "down the line". Reword to cover both.

## CONFIRMED CORRECT

Priority (a): the drafts' contradictions of the mock-up

23. **shogun.md — recruitment contest.** `m.scenario_convert_bystander`: "within 3 inches of a recruitable scenario unit … Test the actor's command … mark it as belonging to the actor's side … becomes ready at the start of the next round." Opposing recruit: "resolve check … adding 1 per friendly unit within 3 inches. A pass permits an immediate free ranged attack on the actor. On failure the recruit switches sides … It can change sides repeatedly." Twelve recruits: `m.recruit_setup`.
24. **shogun.md — crowd encounter.** `m.crowd_deploy_bystander` (D6+6), `m.crowd_drift` ("Roll a direction die separately for each bystander"), `m.crowd_reaction` ("1–2 take one ranged action … against the nearest unit. On 3–4 do nothing. On 5–6 gain panic"), `m.crowd_result` ("no more than half the population is affected, that side wins"), `m.crowd_damage` ("remove the bystander as a casualty and skip the injury roll").
25. **shogun.md — other loss-of-control rules.** `m.unstable_activation` ("3–4: an opponent may treat this unit as its own"), `m.ability_compel_shot`, `m.complication_control`, `m.private_follow_target` (12 inches, D6 standing), `m.assistance_hire_flight` (optional), `m.recruit_result`, `m.recruit_resources` (D3 × 10 per recruit).
26. **evenings.md — `m.isolation_event`** numbers (8 inches; 1 / 2–3 / 4–5 / 6) and that Container collection uses it (chapter text: "Isolated units risk a hazard when activated").
27. **evenings.md — `m.home_cohesion`, `m.home_rally`** as quoted in finding 4.
28. **evenings.md — `m.relic_end`**: termination, victory, draw and the voluntary-flight override all as printed.
29. **evenings.md — `m.relic_crews`**: "Shuffle eligible non-withheld defenders and draw five"; reserves; home side.
30. **evenings.md — `m.alarm_noise`**, `m.alarm_marker`, `m.alarm_late` (round 5, die of 1–2), `m.alarm_transition`.
31. **evenings.md — withdrawal sequence** `m.withdraw_elect_failure` → `m.withdraw_declare` → `m.withdraw_contact` (reflex on D6, failure leaves it incapacitated) → `m.withdraw_close`.
32. **evenings.md and mock-up — `m.custody_check`**: "Only this side has units on the field … Sum 2D6 and all opposing units removed … On 13+ draw one opposing removed unit at random."
33. **evenings.md — `t.casualty`** quoted accurately; `m.flight_checks` ("regardless of its state"; "count these as removed casualties"), `m.flight_command` (12 / 6 inches).

Priority (b): sample round steps that match

34. Step 1 priority; step 2 action costs and hit roll (`m.shot_roll`: partial cover −1; AF1 short +1 to 8″; Carry 4+).
35. Step 3 supply die (`m.shot_supply`: "A 1 signals a supply check … Rolls of 2–3 carry one symbol").
36. Step 4 wound 4+ at equal strength (`m.impact_wound`), save 6+, Room 1 → 0 and one injury die (`m.impact_damage`).
37. Step 5 injury 4 = severe (`m.injury_outcome`: 1–2 minor, 3–5 severe, 6 removal).
38. Step 7 charge move (`m.charge_in`: "Add D3 inches … may immediately fight for free") and that a reply follows (`m.contact_reaction`).
39. Step 8 order and arithmetic (`m.side_morale_test`: D6 + incapacitated or removed, "strictly above the starting size"; then `m.recovery_roll`, `m.recovery_outcome`: minor "reduces resistance by one and changes incapacitated to suppressed"; helper must be "within 1 inch"; then `m.panic_rally`).

Other mock-up claims

40. One-inch rule (`m.enemy_spacing`), finishing action (`m.finish_injured`: "repeatable action", "within 1 inch and in arc"), fire while suppressed at −2 for both slots (`m.suppressed_fire`), darkness exposure (`m.dark_reveal`), template hits friends (`m.area_taper_place`: "including friendly bases"), patrol roll-off, six rosters, 2,388 mechanics (count of distinct `m.` IDs is 2,388).
41. Both starter rosters: all 96 ratings match `team-catalogue.json`; both total 460 (355 + 105 kit; 380 + 80 kit).

Priority (c): numbers sampled from circles.md (all match)

42. Role costs for all six lists (A 105/95/45/20 … F 130/110/65/35).
43. Ratings rows for C, D, E, F against `m.roster_standard_c…f_profiles` (apart from finding 12).
44. AF1 10 cr, 8″/24″, +1/0, S3, supply 5+; AF2 15 cr, supply 4+; Sidearm 1 5 cr, 6″/12″, +2/0, supply 4+.
45. Group command equipment 40 cr; Contact Item 9 60 cr, 2″, −1/0, +2, −2, damage 2; Access kit 15 cr, +2.
46. Rifle 3 10 cr, 2×/4× strength, 0/−1, −1, supply 5+; Specialist Rifle 5 115 cr, S5, 5+; quiet attachment 10 cr.
47. List C: injection 25 cr, 4″(+2)/9″(0), S4, −1, 6+; defensive injury 30 cr; resistance device 15 cr; Thrown Item 9 40 cr, 3× strength, 3″, 6+.
48. List D: small push 15 cr, +1, damage 1; nine-inch displacement 20 cr, 9″/18″, S5, 3+; round boost 25 cr (+2 move, strength, resistance; D6 of 1); plate 10 cr.
49. List E: pull-through 110 cr, 6″(+2)/18″, S5, −3, 5+ (`m.property_pull_after_hit`: D6 "at least equal to the recipient's strength", D3 inches); double damage 30 cr; one-use throw 45 cr, 2×, S6, −3, damage 3, 5″; armour 2 15 cr, 5+.
50. List F: minor-injury circle 130 cr, 16″/32″(−1), S2, −2, 4+, 5″, 4+ extra minor; action-cost attachment 60 cr; mid easy supply 20 cr, 10″(+1)/24″, 4+; underlayer "6+ alone" and +1 with other armour.

Priority (d): six-list characterisations

51. Supported by the text: A closed to Concealment and Ranged, cheapest; B Concealment primary in every role, worst top Lead (6+), items silent / binding / reserve-bypass; C Mobility primary in every role, Footing 2+, Say 3, worst Nerve below the Lead; D best Nerve (4+/5+/5+/5+), Will 8+ to 10+, displacement items; E Logistics primary, Room 3, Lead 4+ to 7+, captive-work holding enhanced for roster 105; F Carry 2+, best Sense, underlayer on every role. Roster decks: 097 = A (`m.card_crew_expansion`, `m.card_phase_morale_pass`), 101 = C (`m.card_double_assist_bonus`).
52. evenings.md season: `m.campaign_wrap_order` (seven steps), `m.asset_pre_sequence` (eight), `m.injury_wrap_check` (1–2), every row of `m.injury_persistent_table`, `m.injury_critical_care` (10 × 2D6; 1 / 2–5 / 6), custody sale, exchange, break release, `m.campaign_availability`, `m.campaign_standing_change`, home holding D6 × 10 (chapter text, Source p. 153), all three encounters' setup, scoring, income and standing numbers.
