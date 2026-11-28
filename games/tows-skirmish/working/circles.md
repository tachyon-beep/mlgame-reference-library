# The six circles

Draft for *Main Street*, framing 3. Nothing here changes a rule or a number. Every figure is from `02-rosters.html` (rosters A to F, `m.roster_standard_a_profiles` … `_f_`), `team-catalogue.json`, or the Skirmish text at the rule ID given.

## What actually separates the six lists

All six share the same four roles, the same Room (2/2/1/1, one exception) and mostly Pull 3, Backbone 3. They differ in four places: ratings at the edges, which skill groups are open, what Reason comes free, and which items only they can buy.

| List | Ratings that stand out (Lead / Second / Regular / Tagalong) | Primary skill groups | Closed to them | Free Reason | Cost of the four roles |
|---|---|---|---|---|---|
| A | Lead 4+/5+; Will 5+ at the top | Physical, Contact, Command | Concealment, Ranged | 6+, or 5+ against a group | 105 / 95 / 45 / 20 (cheapest) |
| B | Nerve 6+/6+/6+/7+; Lead only 6+/7+/7+/9+; Footing 3+ at the top | Concealment (every role), Mobility, Ranged | Physical, Resolve | same as A | 110 / 95 / 50 / 25 |
| C | Footing 2+/2+/3+/2+; Say 3 at the top; Tagalong Close 4+ but Pull 2; Nerve 6+/7+/8+/9+ | Mobility (every role), Contact | Physical, Ranged, Logistics | same as A | 120 / 95 / 50 / 20 |
| D | Pace 4″; Pull 4, Backbone 4; Nerve 4+/5+/5+/5+; Will 8+/8+/9+/10+ | Physical, Resolve | Concealment, Logistics | directional plate | 145 / 110 / 60 / 25 |
| E | Lead 4+/5+/6+/7+; Lead's Room 3; Nerve, Will and Sense all 5+ at the top | Resolve, Command, Logistics | Mobility, Contact, Concealment | fixed 5+ | 120 / 95 / 55 / 30 |
| F | Carry 2+/2+/3+/4+; Sense 4+/5+/6+/7+; Pace 4″; Footing 5+/4+/5+/4+ | Ranged, Logistics, Command | Physical, Resolve | underlayer, Tagalong included | 130 / 110 / 65 / 35 (dearest rank and file) |

The campaign backs this up. Each list is a founding category (`m.campaign_pool_affiliation`), each has its own Tonight cards (the "Roster 097" to "Roster 107" decks in Chapter VIII), and each has holdings that pay it better than anyone else (`m.holding_personalize`).

## The circles

The lore guide says what is scarce in the Basin is "somebody outside your usual circle". So a Circle is a usual circle. Each one wants the town at its thing tonight. None of them is wrong to.

### A · The Crew
**Who.** The friends and whoever they Called In. **Tonight.** They want people to know they don't have to go to any of it. **How the numbers read.** Cheapest list, best at "Come on, you three", no access to Concealment or Ranged skills. They do nothing behind your back or through a channel. They walk up and say it. Their own cards let more friends turn up after setup (`m.card_crew_expansion`, D3 extra units) and let them simply pass a Calling It a Night test (`m.card_phase_morale_pass`). They are the list built to stay.
**Roles.** The One Who Asked · Old Friend · Called In · Came Along.

| Name | Kind | Engine item | Numbers |
|---|---|---|---|
| "You Don't Have To" | Line | Reference Automatic Firearm 1 | 10 cr · 8″/24″ · +1/0 · Pull 3 · supply 5+ · And Another Thing 1 |
| A Ride Home | carried | Group command equipment | 40 cr · one per side · one more ready friend within 3″ joins the group (three for a Lead, two for a Second) |
| "Known You Since" | History | Reference Contact Item 9 | 60 cr · reach 2″ · −1 in contact, 0 at reach · Pull +2 · Reason −2 · damage 2 · Needs Setting Up |
| The Spare Key | carried | Access control kit | 15 cr · +2 to the Sense check at a door terminal or a container lock |

### B · The library volunteers
**Who.** The people who keep the Bellweather library's one heated room open. **Tonight.** A seat filled at the library's evening. **How the numbers read.** Concealment is primary for every role and the top Lead rating (6+) is the worst of the six. Nobody is in charge and nobody raises their voice. Steady Nerve. Their items are the quiet ones: Said Quietly, Roped In, Goes Around You. Their cheapest standard Line (10 cr) is the one that asks your mother instead.
**Roles.** Keyholder · Desk · Volunteer · Page.

| Name | Kind | Engine item | Numbers |
|---|---|---|---|
| "We Saved You a Seat" | Line | Reference Automatic Firearm 2 | 15 cr · 8″/24″ · +1/0 · Pull 3 · supply 4+ · And Another Thing 1 |
| "I Mentioned It to Your Mother" | Line | Reference Rifle 3 | 10 cr · short 2× own Pull, long 4× · 0/−1 · Reason −1 · supply 5+ · Said Quietly · Goes Around You |
| The Sign-Up Sheet | Line | Reference Specialist Rifle 5 | 115 cr · template · strength 5 · supply 5+ · Said Quietly · Roped In |
| Indoor Voice | carried | Signature reduction attachment | 10 cr · the Line skips the alarm roll and leaves a hidden speaker hidden After Hours |

### C · A Canal Street family
**Who.** One family, related to half the street. **Tonight.** Everybody at the birthday. **How the numbers read.** Mobility is primary for every role, Footing is 2+, the head of the table has Say 3. They are everywhere and always In Conversation. The kids are good at it (Tagalong Close 4+) but can't insist (Pull 2). Their items go around you and unsettle rather than press. Nerve is the worst of the six: when one of them gives in, the rest scatter. Their cards make a friend at your shoulder worth +2 for a round (`m.card_double_assist_bonus`).
**Roles.** Head of the Table · Aunt or Uncle · Cousin · Kid.

| Name | Kind | Engine item | Numbers |
|---|---|---|---|
| "Between Us" | Line | Injection profile (`m.profile_catalogue_injection`) | 25 cr · 4″ (+2) / 9″ (0) · strength 4 · Reason −1 · supply 6+ · Said Quietly · Goes Around You |
| "Don't Take That Tone" | History | Defensive direct-injury contact item | 30 cr · contact · Reason −1 · rerolls one of their successful hits · Goes Around You |
| Knows What You're Like | carried | `m.equipment_enhance_direct_profile` | 15 cr · pass Sense at the start of the activation; your Rumors treat Backbone as 1 lower |
| What People Are Saying | thrown | Reference Thrown Item 9 | 40 cr · range 3× Pull · 3″ circle · supply 6+ · A Rumor that leaves you Rattled in place of an injury |

### D · The early shift
**Who.** The crew from the warehouse across the water. **Tonight.** The benefit supper for one of their own. **How the numbers read.** Slow, few (145 for a Lead), Pull 4 and Backbone 4, and the best Nerve in the game down to the newest hire. Hard to refuse, hard to move, not easily Rattled. Will is 8+ to 10+: they take what they are told as told. Their items Steer you Aside.
**Roles.** Foreman · Lead Hand · Hand · New Hire.

| Name | Kind | Engine item | Numbers |
|---|---|---|---|
| "Scoot Over" | History | `m.profile_catalogue_small_push` | 15 cr · contact · Pull +1 · damage 1 · Steered Aside |
| "Hey! Over Here!" | Line | `m.profile_catalogue_nine_inch_displacement` | 20 cr · 9″ (0) / 18″ (0) · strength 5 · damage 1 · supply 3+ · Steered Aside |
| One More Coffee | carried | `m.equipment_temporary_round_boost` | 25 cr · once a game: drop one Small Yes, +2 Pace, Pull and Backbone to round end; on a D6 of 1 in the final phase, roll one injury die |
| "I'm On at Five" | Reason | Directional plate (`m.protection_directional_plates`) | free with the role (10 cr bought) · better from the front than from the side |

### E · The co-op regulars
**Who.** The people who run things from a counter and keep a ledger. **Tonight.** The members' meeting. **How the numbers read.** Logistics is primary, Lead is good down to the last member, the Lead has Room 3, and everyone starts with a 5+ Reason. Organised, resourced, patient. No Mobility, Contact or Concealment skills: they stay put and you come to them. Their favoured holding earns from people Helping Out (`m.territory_captive_work`, one extra D6 × 10 per captive).
**Roles.** Counter · Board · Member · Summer Help.

| Name | Kind | Engine item | Numbers |
|---|---|---|---|
| "While You're Here" | Line | `m.profile_catalogue_pull_through_target` | 110 cr · 6″ (+2) / 18″ (0) · strength 5 · Reason −3 · damage 1 · supply 5+ · pulls you D3″ closer on a D6 at or over your Pull, and carries on down the line |
| "You Owe Us One" | History | `m.profile_catalogue_double_damage` | 30 cr · contact · Pull +2 · damage 2 |
| The Annual Appeal | thrown | `m.profile_catalogue_throw_one_use_large_area` | 45 cr · range 2× Pull · strength 6 · Reason −3 · damage 3 · 5″ circle · one use |
| "It's in the Book" | Reason | Protective armour 2 | free with the role (15 cr bought) · holds on 5+ |

### F · The supper circle
**Who.** A congregation's midweek supper crowd, mostly older. **Tonight.** The supper. **How the numbers read.** Slow, unsteady on the steps, and their word carries further than anyone's (Carry 2+). The best Sense in the game. Everyone has a Reason, including the youngest. They speak to the whole room. Their reach is the bulletin and the phone list, not a raised voice.
**Roles.** Convener · Usher · Regular Seat · Youth Group.

| Name | Kind | Engine item | Numbers |
|---|---|---|---|
| "We'll See You All Wednesday" | Line | `m.profile_catalogue_minor_injury_circle` | 130 cr · 16″ (0) / 32″ (−1) · strength 2 · Reason −2 · damage 1 · supply 4+ · 5″ circle · then a D6 each: 4+ is a Small Yes (`m.profile_posthit_minor_injury`) · Needs Setting Up |
| The Bulletin | carried | `m.attachment_cost_reduction` | 60 cr · a two-slot Line costs one slot, once per activation |
| "We Missed You Sunday" | Line | `m.profile_catalogue_mid_easy_supply_repeat` | 20 cr · 10″ (+1) / 24″ (0) · Pull 3 · damage 1 · supply 4+ · rephrases itself · And Another Thing 1 |
| Raised Right | Reason | Protective underlayer (`m.protection_armoured_underlayer`) | free with every role · 6+ alone, or one better on another Reason |

"We'll See You All Wednesday" is the list in one item: weak pull, said to everyone, and half the room leaves with a Small Yes.

## The two starter Circles, remade

Same six pieces, same 460 credits each, same ratings and items as `starter_teams`. Ratings in the mock-up's order.

**The Crew** (faction_1, list A)

| Role | Who | Ratings | Carries |
|---|---|---|---|
| The One Who Asked | Mara | 5″ 3+ 4+ 3 3 2 4+ 2 4+ 6+ 5+ 6+ | "You Don't Have To", A Quick Word, a Reason, low-light goggles (knows who's out late) · Group coordination |
| Old Friend | one of the other five | 5″ 4+ 3+ 3 3 2 4+ 2 5+ 6+ 7+ 7+ | "You Don't Have To", A Quick Word, a Reason · Contact assistance |
| Called In ×3 | a coworker, an uncle, a neighbour | 5″ 4+ 4+ 3 3 1 4+ 1 7+ 7+ 7+ 7+ | "You Don't Have To", a Reason (one also has A Quick Word) |
| Came Along | a cousin | 6″ 5+ 5+ 3 3 1 3+ 1 8+ 8+ 8+ 9+ | A Quick Word |

**The library volunteers** (faction_2, list B)

| Role | Who | Ratings | Carries |
|---|---|---|---|
| Keyholder | has the key to the heated room | 5″ 3+ 3+ 3 3 2 3+ 2 6+ 6+ 5+ 6+ | "We Saved You a Seat", a Reason · Climbing (up the steps without slowing) |
| Desk | on the returns desk | 5″ 3+ 3+ 3 3 2 4+ 2 7+ 6+ 6+ 6+ | "We Saved You a Seat", a Reason · Ranged accuracy in cover (finds you behind the counter) |
| Volunteer ×3 | neighbours doing a shift | 5″ 4+ 4+ 3 3 1 4+ 1 7+ 6+ 7+ 7+ | "We Saved You a Seat", a Reason |
| Page | somebody's kid with the flyers | 6″ 5+ 5+ 3 3 1 3+ 1 9+ 7+ 8+ 8+ | A Quick Word |

A Quick Word is Reference Sidearm 1 (5 cr, 6″/12″, +2/0, Pull 3, supply 4+). A Reason is Light protective armour (6+, or 5+ against a group).

## What a desk is

The station is never a side. It has no roster, no piece and no card of its own. There is one Window and no Bench. With three or more Circles on the street, order of play is `m.priority_multiple`.

**A desk is a heading on a Circle's campaign sheet.** It is the name the players give to four things the rules already record, once a Circle has started taking calls.

| Existing mechanic | Rule IDs | Under the heading |
|---|---|---|
| Holdings (Regular Things) | `m.campaign_holding_pool`, `m.campaign_holding_income`, `m.territory_yield`, `m.holding_personalize` | A Regular Thing a Circle holds is one that now gets listed. The desk is named by what the holding does: opening priority bought and sold is Booking (`m.territory_priority_trade`); income for every name deleted from either roster is the Archive (`m.territory_removal_income`); scaled donations are the Call-In Line (`m.territory_variable_donations`); switching off the lighting is Engineering (`m.territory_power_control`); two contract units who turn up free before each game is the local desk (`m.territory_contract_pair`). |
| Tonight cards | `m.card_deck`, `m.compensation_draw` | What was on 47 before you left the house. A Circle 400 or more behind on rating may swap two draws for one from the compensation deck. The side that is behind gets a different listing. |
| Rated abilities | `m.ability_attempt`, `m.ability_react`, `m.ability_risk` | "It was on 47." Will on 2D6; anyone within 18″ can say they missed that one; doubles show the seam. |
| Hired units | `m.hire_contract_duration`, `m.hire_contract_renew`, `m.campaign_support_capacity` | Someone who isn't in your circle and came because it was listed. One evening only. They never Get Known and never take a Standing Commitment. The woman at the TV shop is the pattern. The one hire I found who can quote the broadcast is `m.hire_individual_237_01` (165 cr). |

Any Circle can hold any of these, the Crew included, and a Circle can have several headings at once. That is the point. Nobody joins the station. A Circle wins a few evenings, picks up a Regular Thing, and finds it runs better when it's listed.

## Calls made

- The mock-up suggested a hall committee, boosters and a church group. The lore guide says the Bellweather hall has closed and names no school teams there, so I used what it does name: the library, the warehouse across the water, the co-op, congregations.
- The mock-up had list B as "Booking's people". Here B is the library volunteers, and Booking is a heading any Circle can carry.
- I left the Crew's Second unnamed. The mock-up named Devon; the lore gives no reason it should be him.

## Unsure / could not verify

- **The co-op is in Alder Landing in canon**, not Bellweather. Circle E works as a Basin circle in town for the evening, or the board's "CO-OP" building needs another name. Owner's call.
- **List C against list A for the Crew.** C (fast, talkative, no reach, easily Rattled) is the other honest fit for six friends in their twenties. I kept A because its own cards are about staying.
- **Roster D's plate.** The rule gives 5+ front / 6+ otherwise for "lighter directional plates" and 3+ / 4+ for heavy. I could not find which one roster D's included "directional plate" is, so the table gives no number.
- **Roster F's underlayer.** The rule covers a "fitted" and an "ordinary" underlayer with the same save effect. I could not confirm which roster F has.
- **Rated abilities on ordinary lists.** I found none in the six lists' profiles or skill tables and one hired "unlicensed ability user". I did not check every hire profile, auxiliary or item for other routes.
- **Holding-to-desk pairings are my naming.** Each of those holdings is also "enhanced" for one roster (source pages 105, 97, 97, 107, 103 in the order listed, so lists E, A, A, F, D). I have not read the full holding table, only these entries.
- **Partnerships** (`m.campaign_partner_contract`, `m.campaign_partner_test`) look like the closest existing fit for "taking calls": benefits, obligations, and a strain test where benefits stop and obligations continue on 5 to 6. I read only those two rules, not the partner terms on source pp. 283 to 288, so I left it out of the definition.
- Item prices are founding prices from each list's table. Items for lists C to F are not in `team-catalogue.json`; their numbers come from the Skirmish profile rules cited. Display names for those items are mine; the engine gives them only descriptive labels.
- The church supper is a light touch on a real institution. The lore's tone table has a "families and congregations" row, but check it sits right.
