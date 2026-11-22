# Chapter III · Campaign play and roster development

[Contents](README.md)

**Campaign and roster development index**

| Campaign or resource | Find a procedure |
| --- | --- |
| Territory campaign | [Found rosters and schedule phases](#topic-137 "Book page")<br>[Advance members, resolve injury and capture](#topic-143 "Book page")<br>[Run a battle and settle the campaign](#topic-147 "Book page")<br>[Generate holdings and apply benefits](#topic-153 "Book page") |
| Alignment campaign | [Found rosters, deal enterprises and schedule cycles](#topic-162 "Book page")<br>[Advance members, resolve injury and capture](#topic-169 "Book page")<br>[Run a battle and settle prizes](#topic-173 "Book page")<br>[Look up secondary missions and enterprise benefits](#topic-181 "Book page") |
| Faction conflict campaign | [Set allegiances, phases and resources](#topic-195 "Book page")<br>[Advance members and run a battle](#topic-204 "Book page")<br>[Determine victory and territory benefits](#topic-212 "Book page") |
| Campaign options, markets and recruits | [Generate weekly events or choose an alternate campaign](#topic-218 "Book page")<br>[Look up standard and restricted market offers](#topic-225 "Book page")<br>[Hire temporary contract units](#topic-232 "Book page")<br>[Recruit support and heavy units](#topic-243 "Book page")<br>[Equip and field attached companions](#topic-255 "Book page") |

<a id="topic-137"></a>

## Territory campaign setup, scheduling and records

Found each roster with 1,000 currency and give it a protected home. Set dates for three weeks of open claims, one week of downtime and three weeks of contests. For three to eight participants generate three pool holdings per participant. First reserve one enhanced holding for each represented affiliation, even when several rosters share it. Fill the rest by drawing without replacement. Four participants representing three affiliations therefore need three reserved holdings and nine further draws (pp. 137–141).

In the opening phase, challenge for an unclaimed holding. In the final phase, challenge for an opponent’s holding or agree to stake an unclaimed one. Exclude every protected home. At the break, settle recovery, release captives, promote eligible trainees and spend the recruitment grant before playing any optional side battle. Report the result and changes in control, removals, wealth and standing after each battle (pp. 141–142).

### Specification

<a id="m.campaign_stake_eligibility"></a>

#### Choose a stake in the active campaign phase

**When** — While a challenge is issued and accepted, before the battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the ordinary open-claims or control-contest phase.

**Choice** — The challenger nominates an eligible holding and the participants decide the stake when arranging the challenge.

**Result** — In open claims, stake exactly one uncontrolled holding. In control contests, stake one holding that the challenged opponent controls, or agree to contest an available unclaimed holding. The winner gains the stake or retains it if already the owner. There is no fixed battle count within either active phase.

**Exceptions and limits**

- A protected home cannot be staked. A side’s own holding or a third party’s holding cannot be nominated as an opponent-held stake. Hidden holdings have a separate revelation rule. A specified held benefit lets the challenged participant choose an opening-phase stake.

| Field | Value |
| --- | --- |
| stake count | 1 |
| opening owners | unclaimed |
| later owners | opponent, unclaimed |
| battle count limit | — |


**Related rules** — [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Reveal an unknown stake](03-campaigns.md#m.campaign_hidden_assets) · [Protect the home asset](03-campaigns.md#m.holding_protected) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series)

`m.campaign_stake_eligibility` · Source pp. 137, 141, 142, 147, 161

<a id="m.campaign_register_participants"></a>

#### Register the participants and open the asset-control campaign

**When** — Before the first campaign battle.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Use the ordinary fixed-duration asset-control format.

**Choice** — The organizer may add custom encounters, board layouts, independent participants or holdings.

**Result** — Set and share the start date, end date and break dates. Confirm a founded roster for each participant and select the finite pool of contested holdings. Track battle results, owners and phase timing. Close at the end of the last control-contest week and award the five distinctions.

**Exceptions and limits**

- Each ordinary side begins with a protected home. It is additional to the contested holdings. Optional break battles use their own stake and reward rules.

| Field | Value |
| --- | --- |
| required per participant | founded roster |
| close at | last contest phase end |


**Related rules** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Generate the ordinary campaign holding pool](03-campaigns.md#m.campaign_holding_pool) · [Protect the home asset](03-campaigns.md#m.holding_protected) · [Schedule the contest](03-campaigns.md#m.campaign_phase_clock) · [Assign the five asset-campaign distinctions](03-campaigns.md#m.cycle_distinctions) · [Run an optional battle after applying break effects](03-campaigns.md#m.campaign_downtime_battle)

`m.campaign_register_participants` · Source pp. 137, 138, 152

<a id="m.campaign_result_ledger"></a>

#### Report campaign results and maintain the holdings ledger

**When** — After each asset-control battle and again when the campaign closes.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The two participants report the encounter outcome and updated side information.

**Result** — For each participant count one battle, add its enemy removals and record current wealth and standing. Keep each holding’s current owner, plus which unclaimed holdings have been nominated for pending battles. Results reports also identify the parties, outcome, any holding acquired and the updated roster ratings. Use the final statistics for the five separate distinctions.

**Exceptions and limits**

- Battle count and enemy removals are running totals. Wealth, standing and ownership use current values. A tie for one final distinction leaves it unawarded.

| Field | Value |
| --- | --- |
| running totals | battles, enemy casualties |
| current values | wealth, standing, asset owners, nominated unclaimed |
| report fields | participants, outcome, asset acquired, roster rating |


**Related rules** — [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order) · [Compute roster rating and campaign wealth](03-campaigns.md#m.campaign_rating_wealth) · [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Assign the five asset-campaign distinctions](03-campaigns.md#m.cycle_distinctions) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership)

`m.campaign_result_ledger` · Source pp. 137, 140, 142, 151, 152

<a id="m.campaign_pool_affiliation"></a>

#### Assign a roster’s category for campaign setup

**When** — When founding a side for the asset-control campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Each ordinary side must count as one of the six founding categories for setup.

**Choice** — The flexible template chooses its campaign category at the start.

**Result** — Ordinary templates retain their founding category. The independent template listed on page 129 uses category one and the independent template on page 132 uses category five. The flexible template chooses one of the six for campaign setup. For its enhanced ownership benefits, use the current commander’s origin category, if any.

**Exceptions and limits**

- A flexible-template commander without an origin grants no enhancement. Page 137 allows a setup choice and page 110 gives a commander-specific condition for claiming enhancements. They can identify different categories. Other templates require their own rules. The special template on page 114 has separate rules for its home, claims and awards.

| Field | Value |
| --- | --- |
| category order by first roster page | 97, 99, 101, 103, 105, 107 |
| fixed first roster page | 129 |
| fixed fifth roster page | 132 |
| free choice template page | 110 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Roster template](appendix-a-glossary.md#t.founding_list) · [Generate the ordinary campaign holding pool](03-campaigns.md#m.campaign_holding_pool) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Replace settlement awards with a single native line recruit](02-rosters.md#m.contact_roster_territory)

`m.campaign_pool_affiliation` · Source pp. 96, 110, 114, 118, 129, 132, 133, 137

<a id="m.campaign_phase_clock"></a>

#### Schedule the contest

**When** — At campaign setup  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Using the ordinary asset-control campaign.

**Result** — Schedule three weeks of open claims, one week of downtime and three weeks of challenges for control.

**Exceptions and limits**

- If every contested holding is claimed in the first phase, start the break early without changing its length. The organizer may extend the final phase.

**Related rules** — [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.campaign_phase_clock` · Source pp. 138, 141

<a id="m.campaign_holding_pool"></a>

#### Generate the ordinary campaign holding pool

**When** — At campaign setup after the number of committed players and their categories are known.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The published table covers three through eight participants.

**Check** — Group cards with enhanced benefits by represented category. Randomly take one card per distinct represented category, then shuffle every remaining card together. Draw from that pool until the final selection reaches the required total.

**Result** — Select 9, 12, 15, 18, 21 or 24 holdings for 3, 4, 5, 6, 7 or 8 participants respectively. Include the set-aside cards in this total. Discard the unselected cards and reveal the selected pool to all participants.

**Exceptions and limits**

- Several sides of the same category guarantee only one card. Cards offering enhancements to unrepresented categories remain in the mixed draw. The hidden-holdings variant postpones revelation. No pool-size row is supplied outside the printed participant range.

| Field | Value |
| --- | --- |
| totals by participants | 3 = 9 · 4 = 12 · 5 = 15 · 6 = 18 · 7 = 21 · 8 = 24 |
| reserved per represented category | 1 |
| random without replacement | Yes |


**Related rules** — [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Assign a roster’s category for campaign setup](03-campaigns.md#m.campaign_pool_affiliation) · [Translate standard cards to distinct campaign holdings](03-campaigns.md#m.campaign_holding_card_key) · [Reveal an unknown stake](03-campaigns.md#m.campaign_hidden_assets) · [Asset series control](appendix-a-glossary.md#r.asset_series_control)

`m.campaign_holding_pool` · Source pp. 138, 139, 141

<a id="m.campaign_holding_card_key"></a>

#### Translate standard cards to distinct campaign holdings

**When** — When substituting an ordinary deck for dedicated holding cards.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Use both thirteen-rank suits specified in the substitution table.

**Result** — Keep diamonds and spades. For each suit map ace through king to the indicated holding type and its enhanced-benefit category, if any. Exclude hearts, clubs and jokers. A printed alternative deck uses equivalent suits in its ordinary four-suit correspondence.

**Exceptions and limits**

- The seven of spades refers to the selectable holding of the same type as the protected home. A side’s own protected home remains ineligible as a stake.

**by suit**

**diamonds**

| Entry | Rank | Holding type | Enhanced category | Benefit rule |
| --- | --- | --- | --- | --- |
| 1 | 1 | salvage income | 1 | [Collect salvage with a chance of one battle absence](03-campaigns.md#m.territory_salvage_absence) |
| 2 | 2 | removed member income | 1 | [Collect income from roster deletions](03-campaigns.md#m.territory_removal_income) |
| 3 | 3 | scaled income | 1 | [Collect scaled donations](03-campaigns.md#m.territory_variable_donations) |
| 4 | 4 | composure retry | 2 | [Trade a composure retry for reduced hit accuracy](03-campaigns.md#m.territory_composure_reroll) |
| 5 | 5 | suit income | 2 | [Draw a suit for income and optionally exclude an enemy](03-campaigns.md#m.territory_suit_income) |
| 6 | 6 | advance placement | 2 | [Set crew members aside for a first-round group arrival](03-campaigns.md#m.territory_delayed_deployment) |
| 7 | 7 | market reclassification | 3 | [Treat specified supplies as ordinary market goods](03-campaigns.md#m.territory_chemical_market) |
| 8 | 8 | injury retry | 3 | [Reroll or remove a lasting injury](03-campaigns.md#m.territory_injury_care) |
| 9 | 9 | linked supply income | 3 | [Increase a distribution payment when a related holding is present](03-campaigns.md#m.territory_linked_distribution) |
| 10 | 10 | production recruit | 4 | [Collect production income and enable an extra recruit roll](03-campaigns.md#m.territory_secondary_recruit) |
| 11 | 11 | temporary recruits | 4 | [Recruit two equipped contract units before battle](03-campaigns.md#m.territory_contract_pair) |
| 12 | 12 | linked processing income | 4 | [Double a linked production multiplier](03-campaigns.md#m.territory_linked_production) |
| 13 | 13 | captive labour income | 5 | [Generate additional income from assigned captives](03-campaigns.md#m.territory_captive_work) |


**spades**

| Entry | Rank | Holding type | Enhanced category | Benefit rule |
| --- | --- | --- | --- | --- |
| 1 | 1 | reserve passage | 5 | [Bring a reserve group through one of two edge entrances](03-campaigns.md#m.territory_edge_entry) |
| 2 | 2 | priority income | 5 | [Buy or grant opening priority](03-campaigns.md#m.territory_priority_trade) |
| 3 | 3 | purchase check | 6 | [Bargain for a single discounted item](03-campaigns.md#m.territory_discount_market) |
| 4 | 4 | lighting control | 6 | [Temporarily switch off battlefield lighting](03-campaigns.md#m.territory_power_control) |
| 5 | 5 | shared item property | 6 | [Grant a common trait selection to owned attack items](03-campaigns.md#m.territory_item_traits) |
| 6 | 6 | fixed die income | — | [Collect salvage using attached guides](03-campaigns.md#m.territory_guided_salvage) |
| 7 | 7 | resident recruitment | — | [Collect home income and test for a new recruit](03-campaigns.md#m.territory_protected_home) |
| 8 | 8 | medical support | — | [Recruit a medical support member](03-campaigns.md#m.territory_medical_support) |
| 9 | 9 | burning supply | — | [Grant incendiary thrown items and reroll supply checks](03-campaigns.md#m.territory_ignition_supply) |
| 10 | 10 | stake substitution | — | [Change the stake or substitute an ambush when challenged](03-campaigns.md#m.territory_stake_override) |
| 11 | 11 | gas supply | — | [Grant temporary gas-effect thrown items](03-campaigns.md#m.territory_gas_supply) |
| 12 | 12 | supply support | — | [Recruit a supply support member](03-campaigns.md#m.territory_supply_support) |
| 13 | 13 | risk income | — | [Choose a salvage risk before the income roll](03-campaigns.md#m.territory_risky_salvage) |


| Field | Value |
| --- | --- |
| excluded | hearts, clubs, joker |
| rank endpoints | ace = 1 · jack = 11 · queen = 12 · king = 13 |
| alternative deck suits in printed note order | hearts, clubs, spades, diamonds |


**Related rules** — [Generate the ordinary campaign holding pool](03-campaigns.md#m.campaign_holding_pool) · [Protect the home asset](03-campaigns.md#m.holding_protected) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect salvage with a chance of one battle absence](03-campaigns.md#m.territory_salvage_absence) · [Collect income from roster deletions](03-campaigns.md#m.territory_removal_income) · [Collect scaled donations](03-campaigns.md#m.territory_variable_donations) · [Trade a composure retry for reduced hit accuracy](03-campaigns.md#m.territory_composure_reroll) · [Draw a suit for income and optionally exclude an enemy](03-campaigns.md#m.territory_suit_income) · [Set crew members aside for a first-round group arrival](03-campaigns.md#m.territory_delayed_deployment) · [Treat specified supplies as ordinary market goods](03-campaigns.md#m.territory_chemical_market) · [Reroll or remove a lasting injury](03-campaigns.md#m.territory_injury_care) · [Increase a distribution payment when a related holding is present](03-campaigns.md#m.territory_linked_distribution) · [Collect production income and enable an extra recruit roll](03-campaigns.md#m.territory_secondary_recruit) · [Recruit two equipped contract units before battle](03-campaigns.md#m.territory_contract_pair) · [Double a linked production multiplier](03-campaigns.md#m.territory_linked_production) · [Generate additional income from assigned captives](03-campaigns.md#m.territory_captive_work) · [Bring a reserve group through one of two edge entrances](03-campaigns.md#m.territory_edge_entry) · [Buy or grant opening priority](03-campaigns.md#m.territory_priority_trade) · [Bargain for a single discounted item](03-campaigns.md#m.territory_discount_market) · [Temporarily switch off battlefield lighting](03-campaigns.md#m.territory_power_control) · [Grant a common trait selection to owned attack items](03-campaigns.md#m.territory_item_traits) · [Collect salvage using attached guides](03-campaigns.md#m.territory_guided_salvage) · [Collect home income and test for a new recruit](03-campaigns.md#m.territory_protected_home) · [Recruit a medical support member](03-campaigns.md#m.territory_medical_support) · [Grant incendiary thrown items and reroll supply checks](03-campaigns.md#m.territory_ignition_supply) · [Change the stake or substitute an ambush when challenged](03-campaigns.md#m.territory_stake_override) · [Grant temporary gas-effect thrown items](03-campaigns.md#m.territory_gas_supply) · [Recruit a supply support member](03-campaigns.md#m.territory_supply_support) · [Choose a salvage risk before the income roll](03-campaigns.md#m.territory_risky_salvage) · [Territory](appendix-a-glossary.md#t.territory)

`m.campaign_holding_card_key` · Source pp. 138, 139, 155, 156, 157, 158, 159, 160, 161

<a id="m.campaign_founder_records"></a>

#### Create the ordinary campaign roster and unit records

**When** — At founding and when persistent unit details change.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the ordinary asset-control roster. Its budget and template composition are checked separately.

**Result** — Complete an individual card for each member and track all members in the shared roster, adding sheets whenever needed. Record side identifier, category, rating, wealth, standing, holdings, reserve currency and spare equipment. Each member has a role, value, experience balance, advancement count, injuries, recovery flag and captor identity. Commanders and deputies start with one recorded skill advancement. Standing starts at one and cannot fall below one.

**Exceptions and limits**

- Injury that assigns recovery normally excludes the member from its next battle. Captivity records the holding side. Spending experience debits the balance. Repeat advancement costs follow the specific advancement rules rather than increasing every price.

| Field | Value |
| --- | --- |
| starting standing | 1 |
| standing floor | 1 |
| initial skill advancement by role | [Commander](appendix-a-glossary.md#t.commander) = 1 · [Deputy](appendix-a-glossary.md#t.deputy) = 1 |
| sheet capacity limits roster | No |


**Related rules** — [Allocate founding funds](02-rosters.md#m.roster_budget) · [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Compute roster rating and campaign wealth](03-campaigns.md#m.campaign_rating_wealth) · [Campaign unit balance](appendix-a-glossary.md#r.campaign_unit_balance) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Roster membership](appendix-a-glossary.md#r.roster_membership)

`m.campaign_founder_records` · Source pp. 137, 140, 143

<a id="m.asset_parallel_cards"></a>

#### Maintain alternative equipment sets for one roster entry

**When** — Whenever a commander or deputy creates an additional equipment card.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Create alternative equipment cards without a card-creation fee. Have a suitable model for each configuration. Keep one permanent roster entry, copy every lasting injury and improvement to every card, and record the highest single card value for the unit. Only one card for that unit can enter a battle.

**Exceptions and limits**

- A more permissive roster template can allow other ranks to maintain multiple sets.

| Field | Value |
| --- | --- |
| ordinary ranks | commander, deputy |
| extra card cost | 0 |
| unit value | maximum card value |
| roster entries | 1 |


**Related rules** — [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Retain the prior rating until the final roster-update stage](03-campaigns.md#m.asset_freeze_rating) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Persistent improvement](appendix-a-glossary.md#t.unit_upgrade)

`m.asset_parallel_cards` · Source pp. 140, 151

<a id="m.campaign_rating_wealth"></a>

#### Compute roster rating and campaign wealth

**When** — When establishing or updating asset-control or two-market roster values.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use member costs including their equipment and the value of all reserve holdings of currency or equipment.

**Result** — The founding calculation includes the costs of all alternate equipment sets. The post-battle calculation records each member once using its highest-valued configuration. Calculate both totals when they differ and select the applicable reading. Wealth combines recorded member values with reserve currency and spare equipment.

**Exceptions and limits**

- A physical item shared between cards represents one purchase. Ratings omit currency and equipment still in reserve. Page 142 abbreviates wealth tracking, while page 140 explicitly includes reserve equipment.

| Field | Value |
| --- | --- |
| rating readings | all carried items, highest card |
| wealth terms | recorded member values, reserve currency, reserve item values |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order)

`m.campaign_rating_wealth` · Source pp. 140, 142, 151, 166, 168, 178

<a id="m.campaign_standing_change"></a>

#### Resolve standing changes

**When** — When applying scenario rewards  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The asset-control scenario grants and deducts standing.

**Result** — Apply gains before losses, with a floor of one. Start a new side at one.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series)

`m.campaign_standing_change` · Source pp. 140, 149, 209

<a id="m.campaign_preassigned_variant"></a>

#### Preassign holdings

**When** — At variant setup  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Using the variant that begins with existing holdings.

**Check** — Random allocation from the selected holdings.

**Result** — Randomly allocate two pool holdings to each side, leaving the balance unclaimed. Schedule three weeks of control contests, a one-week break, then three more weeks of control contests.

**Related rules** — [Schedule the contest](03-campaigns.md#m.campaign_phase_clock) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.campaign_preassigned_variant` · Source pp. 141

<a id="m.campaign_hidden_assets"></a>

#### Reveal an unknown stake

**When** — On choosing a stake  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Using the hidden-holdings variant.

**Result** — Keep the selected holding cards concealed until contested. During open claims choose and reveal an unseen holding. In the later phase choose a revealed controlled asset or an unseen one.

**Related rules** — [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.campaign_hidden_assets` · Source pp. 141

<a id="m.campaign_contested_stake"></a>

#### Assign a contested asset

**When** — On resolving a challenge for an eligible holding  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An asset-control contest has a nominated stake.

**Result** — Transfer control to the winner. A refusal grants control to the challenger. A draw leaves a previously unclaimed holding unclaimed and preserves the holder of a controlled asset.

**Exceptions and limits**

- A side that misses the scheduled contest normally forfeits the stake. The participants may reschedule a justified absence by agreement. The organizer may enforce forfeiture for repeated nonattendance.

**Related rules** — [Holding ownership](appendix-a-glossary.md#r.holding_ownership) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Asset series control](appendix-a-glossary.md#r.asset_series_control)

`m.campaign_contested_stake` · Source pp. 141, 147, 149

<a id="m.campaign_downtime_battle"></a>

#### Run an optional battle after applying break effects

**When** — During the one-week campaign break.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — All ordinary break effects have already been applied.

**Choice** — The organizer may run one or more special battles and design a distinctive award for the victor or victors.

**Result** — Use an unusual or custom encounter if desired. Allow participants to earn experience and suffer lasting injuries. The ordinary guidance leaves holdings untouched, awards no income, currency or standing, and instead gives the organizer’s special reward to the victor or victors.

**Exceptions and limits**

- The source phrases the usual limits as guidance for these organizer-run battles. They do not replace the formal break effects.

| Field | Value |
| --- | --- |
| optional | Yes |
| max battles | — |
| ordinarily omit | holding transfer, income, currency reward, standing reward |


**Related rules** — [Settle recovery, captivity, promotion and recruitment during the break](03-campaigns.md#m.campaign_downtime_sequence) · [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Scenario](appendix-a-glossary.md#t.scenario) · [Schedule the contest](03-campaigns.md#m.campaign_phase_clock)

`m.campaign_downtime_battle` · Source pp. 141, 142, 168, 200

<a id="m.campaign_downtime_sequence"></a>

#### Settle recovery, captivity, promotion and recruitment during the break

**When** — After settling the last opening-phase battle for this side.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The campaign enters its break before any optional break battles.

**Choice** — Choose eligible immediate recruitment and any reserve supplement.

**Result** — Clear every recovery flag. Return every captive and credit its former holder half its value, rounded upward to a multiple of five per captive. Then promote trainees with at least five advancements. Finally apply the 250 recruitment allowance, spending reserve currency only for the excess. Preserve other injuries and the promoted member’s ratings and value.

**Exceptions and limits**

- The recruitment allowance buys new members or support. Any unused grant expires immediately. The preassigned variant also has a break between its two active phases.

| Field | Value |
| --- | --- |
| order | clear recovery flags, release captives, promote trainees, immediate recruitment |
| recruitment grant | 250 |
| promotion threshold | 5 |
| captive payment round up to | 5 |


**Related rules** — [Release captives during downtime](03-campaigns.md#m.custody_break_release) · [Promote an experienced trainee](03-campaigns.md#m.campaign_certify_trainee) · [Spend the recruitment grant](03-campaigns.md#m.campaign_downtime_grant) · [Schedule the contest](03-campaigns.md#m.campaign_phase_clock) · [Campaign unit balance](appendix-a-glossary.md#r.campaign_unit_balance)

`m.campaign_downtime_sequence` · Source pp. 141, 142

<a id="m.custody_break_release"></a>

#### Release captives during downtime

**When** — In the campaign downtime sequence  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Playing the asset-control or changing-resource campaign.

**Result** — Release each captured member. Credit the holding side half of the unit’s value rounded up to a multiple of five.

**Related rules** — [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Changing-resource campaign](appendix-a-glossary.md#t.scarcity_series)

`m.custody_break_release` · Source pp. 141, 200

<a id="m.campaign_certify_trainee"></a>

#### Promote an experienced trainee

**When** — During the asset-control downtime sequence  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A trainee has five or more improvements.

**Result** — Change the roster role to deputy and use its eligibility rules going forward. Preserve the unit’s characteristics and value.

**Related rules** — [Persistent improvement](appendix-a-glossary.md#t.unit_upgrade) · [Schedule the contest](03-campaigns.md#m.campaign_phase_clock)

`m.campaign_certify_trainee` · Source pp. 141, 167, 200

<a id="m.campaign_downtime_grant"></a>

#### Spend the recruitment grant

**When** — At the last post-battle sequence before downtime  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The asset-control campaign enters its break.

**Choice** — Reserve funds can supplement the grant.

**Result** — Give each side 250 currency for immediate recruitment of members or support. Forfeit any unused grant.

**Related rules** — [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Schedule the contest](03-campaigns.md#m.campaign_phase_clock)

`m.campaign_downtime_grant` · Source pp. 141, 167

<a id="m.campaign_experience_direct"></a>

#### Award direct-removal experience

**When** — When a unit’s action removes opponents from the battle  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Using asset-control campaign experience.

**Result** — Give the acting unit one experience per opposing unit its action directly removes. Add one more for each removed commander or deputy.

**Exceptions and limits**

- A delayed removal during a later procedure earns no direct-removal award. Scenario objectives may grant separate awards.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series)

`m.campaign_experience_direct` · Source pp. 142, 168, 203

<a id="m.campaign_experience_rally"></a>

#### Award return-to-action experience

**When** — After a successful rally  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Using asset-control campaign experience.

**Result** — Add one experience to the unit that rallied.

**Related rules** — [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series)

`m.campaign_experience_rally` · Source pp. 142, 168, 203

**Procedures specified elsewhere**

[Allocate founding funds](02-rosters.md#m.roster_budget) · [Assign the five asset-campaign distinctions](03-campaigns.md#m.cycle_distinctions) · [Bargain for a single discounted item](03-campaigns.md#m.territory_discount_market) · [Bring a reserve group through one of two edge entrances](03-campaigns.md#m.territory_edge_entry) · [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Buy or grant opening priority](03-campaigns.md#m.territory_priority_trade) · [Change the stake or substitute an ambush when challenged](03-campaigns.md#m.territory_stake_override) · [Choose a salvage risk before the income roll](03-campaigns.md#m.territory_risky_salvage) · [Collect home income and test for a new recruit](03-campaigns.md#m.territory_protected_home) · [Collect income from roster deletions](03-campaigns.md#m.territory_removal_income) · [Collect production income and enable an extra recruit roll](03-campaigns.md#m.territory_secondary_recruit) · [Collect salvage using attached guides](03-campaigns.md#m.territory_guided_salvage) · [Collect salvage with a chance of one battle absence](03-campaigns.md#m.territory_salvage_absence) · [Collect scaled donations](03-campaigns.md#m.territory_variable_donations) · [Double a linked production multiplier](03-campaigns.md#m.territory_linked_production) · [Draw a suit for income and optionally exclude an enemy](03-campaigns.md#m.territory_suit_income) · [End a finite asset campaign at its final scheduled contest deadline](03-campaigns.md#m.asset_scheduled_end) · [Generate additional income from assigned captives](03-campaigns.md#m.territory_captive_work) · [Grant a common trait selection to owned attack items](03-campaigns.md#m.territory_item_traits) · [Grant incendiary thrown items and reroll supply checks](03-campaigns.md#m.territory_ignition_supply) · [Grant temporary gas-effect thrown items](03-campaigns.md#m.territory_gas_supply) · [Increase a distribution payment when a related holding is present](03-campaigns.md#m.territory_linked_distribution) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Protect the home asset](03-campaigns.md#m.holding_protected) · [Recruit a medical support member](03-campaigns.md#m.territory_medical_support) · [Recruit a supply support member](03-campaigns.md#m.territory_supply_support) · [Recruit two equipped contract units before battle](03-campaigns.md#m.territory_contract_pair) · [Reroll or remove a lasting injury](03-campaigns.md#m.territory_injury_care) · [Set crew members aside for a first-round group arrival](03-campaigns.md#m.territory_delayed_deployment) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Temporarily switch off battlefield lighting](03-campaigns.md#m.territory_power_control) · [Trade a composure retry for reduced hit accuracy](03-campaigns.md#m.territory_composure_reroll) · [Treat specified supplies as ordinary market goods](03-campaigns.md#m.territory_chemical_market)

<a id="topic-143"></a>

## Progression, lasting injury and capture

Before battle, an ordinary line member on six or more experience rolls 2D6 for an improvement and spends six. For example, a member on eight who rolls 7 chooses movement or reflex, adds ten to its value and retains two experience. A specialist instead buys an eligible improvement from the cost table. On a repeat purchase of the same characteristic, add two experience for each previous purchase of it, except for trainees. Apply the profile limit before recording the change (pp. 143–144).

At wrap-up, resolve members who ended incapacitated before testing custody. If exactly one side remains, add all opposing removals to 2D6 and add one if the side includes a specialist contractor. At 13+ randomly draw one eligible removed opponent, excluding critical injury and immediate death. Count those two outcomes toward the total even though their cards cannot be drawn. Record the captive on both rosters until released (pp. 145–146).

### Specification

<a id="m.campaign_upgrade"></a>

#### Buy a chosen improvement

**When** — During pre-battle advancement  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — In the asset-control pre-battle sequence the unit is a commander, deputy, trainee or specialist. A line member requires separate eligibility for chosen purchases.

**Choice** — Select an eligible improvement. For example, +1 inch movement allowance costs 5 experience and raises value by 10 currency.

**Result** — Spend the price, apply the improvement to the unit record, increment the upgrade count and add the value increase to the unit and hence to the side rating.

**Exceptions and limits**

- Add 2 experience cost per previous increase to the same characteristic. Trainees pay base cost for repeats. All statistic caps still apply.

**Related rules** — [Campaign unit balance](appendix-a-glossary.md#r.campaign_unit_balance) · [Bound permanent improvements](03-campaigns.md#m.campaign_stat_caps) · [Look up chosen advancement cost and value](03-campaigns.md#m.upgrade_price_table) · [Apply an explicit line-member purchase permission](03-campaigns.md#m.qualified_line_purchase) · [Retain line membership after specialist promotion](03-campaigns.md#m.specialist_access) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw)

`m.campaign_upgrade` · Source pp. 143, 144

<a id="m.qualified_line_purchase"></a>

#### Apply an explicit line-member purchase permission

**When** — During pre-battle advancement.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The unit is a line member without specialist status.

**Choice** — If its profile separately authorizes chosen purchases, select one of its permitted improvements.

**Result** — For an eligible line member, apply the ordinary purchase price, repeat cost, skill access and caps, and retain its line role. Without that permission, use the campaign’s ordinary line-member table.

**Exceptions and limits**

- The table reserves the promotion to deputy for a specialist. The advancement paragraph alone grants no particular line profile eligibility.

**Related rules** — [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Purchase a chosen improvement under the reset-based campaign rules](03-campaigns.md#m.market_chosen_upgrade) · [Resolve automatic line-member progress](03-campaigns.md#m.campaign_line_upgrade) · [Set the line member’s remaining experience](03-campaigns.md#m.line_upgrade_reset) · [Line member](appendix-a-glossary.md#t.line_member) · [Specialist](appendix-a-glossary.md#t.specialist)

`m.qualified_line_purchase` · Source pp. 143, 168, 169, 204

<a id="m.upgrade_price_table"></a>

#### Look up chosen advancement cost and value

**When** — When an eligible unit spends experience on an improvement.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose a permitted rating, skill access or promotion.

**Result** — Read the base experience price and roster value increase from the parameter table. Each rating purchase improves the rating by one step. Apply repeat-purchase costs, role restrictions and profile caps before updating the record.

| Field | Value |
| --- | --- |
| columns | eligible rating or choice, base experience, value increase |


**rows**

| Field | Value |
| --- | --- |
| 1 | ([Resolve](appendix-a-glossary.md#t.resolve), [Reasoning](appendix-a-glossary.md#t.reasoning)), 3, 5 |
| 2 | ([Command](appendix-a-glossary.md#t.command), [Composure](appendix-a-glossary.md#t.composure)), 4, 10 |
| 3 | ([Reflex](appendix-a-glossary.md#t.reflex), [Movement allowance](appendix-a-glossary.md#t.movement_allowance)), 5, 10 |
| 4 | ([Contact accuracy](appendix-a-glossary.md#t.contact_accuracy), [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy)), 6, 20 |
| 5 | (random primary skill), 6, 20 |
| 6 | ([Strength](appendix-a-glossary.md#t.strength), [Resistance](appendix-a-glossary.md#t.resistance)), 8, 30 |
| 7 | (chosen primary skill), 9, 20 |
| 8 | (random secondary skill), 9, 35 |
| 9 | ([Wound reserve](appendix-a-glossary.md#t.reserve_points), [Attack count](appendix-a-glossary.md#t.attack_count)), 12, 45 |
| 10 | (specialist to deputy plus random primary skill), 12, 40 |
| 11 | (random skill any set), 15, 50 |


**Related rules** — [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Bound permanent improvements](03-campaigns.md#m.campaign_stat_caps) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Persistent improvement](appendix-a-glossary.md#t.unit_upgrade) · [Purchase a chosen improvement under the reset-based campaign rules](03-campaigns.md#m.market_chosen_upgrade)

`m.upgrade_price_table` · Source pp. 143, 144, 168, 169, 170, 203, 204, 205

<a id="m.campaign_line_upgrade"></a>

#### Resolve automatic line-member progress

**When** — During pre-battle advancement  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The asset-control campaign advancement procedure is in use. An ordinary line member without specialist status has at least 6 experience.

**Choice** — Choose an eligible statistic from the rolled pair.

**Check** — Sum 2D6.

**Result** — Deduct 6 experience. On 2 or 12 make the unit a specialist. On 3–4 improve contact or ranged accuracy (+20 value), 5–6 strength or resistance (+30), 7 movement allowance or reflex (+10), 8–9 resolve or reasoning (+5), 10–11 command or composure (+10). Improve one option by one step.

**Exceptions and limits**

- If neither offered statistic can improve, apply the 12 result. A specialist remains a line member for other rules but uses chosen advancements in future.

**Related rules** — [Campaign unit balance](appendix-a-glossary.md#r.campaign_unit_balance) · [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Bound permanent improvements](03-campaigns.md#m.campaign_stat_caps) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) · [Set the line member’s remaining experience](03-campaigns.md#m.line_upgrade_reset) · [Retain line membership after specialist promotion](03-campaigns.md#m.specialist_access)

`m.campaign_line_upgrade` · Source pp. 143, 144

<a id="m.specialist_access"></a>

#### Retain line membership after specialist promotion

**When** — After a line member gains specialist status.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A line member has become a specialist.

**Result** — Continue to count the specialist as a line member for general rules and equipment. Use the chosen advancement procedure and the specialist section of its roster’s skill access table.

**Related rules** — [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Purchase a chosen improvement under the reset-based campaign rules](03-campaigns.md#m.market_chosen_upgrade) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Line member](appendix-a-glossary.md#t.line_member) · [Specialist](appendix-a-glossary.md#t.specialist)

`m.specialist_access` · Source pp. 143, 169, 204

<a id="m.campaign_stat_caps"></a>

#### Bound permanent improvements

**When** — Before a permanent statistic improvement  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Using campaign advancement.

**Result** — Best possible contact accuracy, ranged accuracy and reflex targets are 2+. Best command, composure, resolve and reasoning targets are 3+. Limit movement allowance, strength and resistance to base +2, and wound reserve capacity and attacks to base +1.

**Exceptions and limits**

- Use the base profile for the unit’s current type.

**Related rules** — [Persistent improvement](appendix-a-glossary.md#t.unit_upgrade) · [Profile](appendix-a-glossary.md#t.profile) · [Attack count](appendix-a-glossary.md#t.attack_count) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Unit rating vector](appendix-a-glossary.md#r.unit_rating_vector)

`m.campaign_stat_caps` · Source pp. 144, 170, 205

<a id="m.campaign_absence_duration"></a>

#### Mark and clear injury absence

**When** — On receiving a lasting injury that requires time away  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A lasting injury requires temporary campaign absence.

**Result** — Mark the roster. Skip the current post-battle duties and the side’s next battle. Clear the mark at wrap-up of that next battle so the recovered unit may perform duties then.

**Exceptions and limits**

- Multiple such injuries in one battle still cost only one subsequent battle.

**Related rules** — [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Two-market campaign](appendix-a-glossary.md#t.classification_series)

`m.campaign_absence_duration` · Source pp. 145, 149, 171, 206

<a id="m.injury_persistent_bounds"></a>

#### Apply permanent statistic floors

**When** — When a lasting result worsens a statistic  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The asset-control campaign lasting injury imposes a statistic change.

**Result** — Update the affected profile immediately, without changing currency value. Worsening a success target raises its number. Contact accuracy, ranged accuracy and reflex cannot worsen beyond 6+. Command, composure, resolve and reasoning cannot worsen beyond 12+. Movement allowance, strength and resistance cannot fall below 1.

**Exceptions and limits**

- If the penalty would cross a floor, the unit still enters injury absence but suffers no further penalty to that statistic.

**Related rules** — [Injury recipient](appendix-a-glossary.md#r.injury_recipient) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Profile](appendix-a-glossary.md#t.profile) · [Apply the injury floors without loss of unit value](03-campaigns.md#m.market_injury_floors)

`m.injury_persistent_bounds` · Source pp. 145

<a id="m.injury_wrap_check"></a>

#### Resolve units incapacitated at battle end

**When** — At post-battle wrap-up  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A participating campaign unit remains incapacitated when the battle ends.

**Check** — Roll one D6 per affected unit.

**Result** — On 1 or 2 count it as removed and roll a persistent outcome. On 3–6 no additional injury occurs.

**Related rules** — [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order)

`m.injury_wrap_check` · Source pp. 145, 171, 206

<a id="m.custody_check"></a>

#### Check for a captive

**When** — After wrap-up injury checks  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Only this side has units on the field at battle end in the asset-control campaign.

**Check** — Sum 2D6 and all opposing units removed, including removals from the wrap-up check. Add 1 if the side includes a hire with the capture bonus.

**Result** — On 13+ draw one opposing removed unit at random, excluding units with critical results or immediate death. Record the captured unit on both rosters.

**Exceptions and limits**

- Critical and immediately dead units are excluded from the draw pool, not from the removal count used for the check. An empty eligible pool supplies no captive.

**Related rules** — [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Check two-market custody after a sole-side finish](03-campaigns.md#m.market_custody_check)

`m.custody_check` · Source pp. 146

<a id="m.custody_unavailability"></a>

#### Suspend a captured unit

**When** — While recorded in custody  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The unit is held by an opposing side.

**Result** — On the owned unit’s roster entry record the holding side, and in the holder’s reserve inventory record the captive’s identity. Exclude the unit from battles and post-battle duties until release. A later battle alone does not clear custody.

**Related rules** — [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty)

`m.custody_unavailability` · Source pp. 146, 172, 207

<a id="m.withdraw_elect_failure"></a>

#### Elect to fail a required side morale test

**When** — When the side must take a morale test in the applicable campaign  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The campaign uses the territory, classification or scarcity series and a test is required.

**Choice** — Accept failure in place of rolling.

**Result** — Record the failed side morale result. Choosing whole-side departure is a separate decision at the start of an action phase.

**Related rules** — [Side morale failure](appendix-a-glossary.md#t.side_morale) · [Test collective morale](01-battle.md#m.side_morale_test) · [Declare a whole-side withdrawal](03-campaigns.md#m.withdraw_declare) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Two-market campaign](appendix-a-glossary.md#t.classification_series) · [Changing-resource campaign](appendix-a-glossary.md#t.scarcity_series)

`m.withdraw_elect_failure` · Source pp. 146, 172, 207

<a id="m.withdraw_contact"></a>

#### Resolve withdrawal from engagement

**When** — When a side declares whole-side withdrawal  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — This member of the withdrawing side is engaged.

**Check** — Test its reflexes on D6.

**Result** — A pass removes the unit as fleeing. A failure makes it incapacitated on the board.

**Related rules** — [Declare a whole-side withdrawal](03-campaigns.md#m.withdraw_declare) · [Close a declared withdrawal](03-campaigns.md#m.withdraw_close) · [Flight](appendix-a-glossary.md#t.flight) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Reflex](appendix-a-glossary.md#t.reflex)

`m.withdraw_contact` · Source pp. 7, 146, 172, 207

<a id="m.withdraw_declare"></a>

#### Declare a whole-side withdrawal

**When** — As any action phase opens  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side has failed its morale test in one of the campaign variants supporting declared flight.

**Choice** — Declare that the whole side withdraws.

**Result** — All upright unengaged units and all suppressed units flee immediately. Resolve each engaged unit separately. Units already incapacitated remain for battle closure.

**Related rules** — [Elect to fail a required side morale test](03-campaigns.md#m.withdraw_elect_failure) · [Resolve withdrawal from engagement](03-campaigns.md#m.withdraw_contact) · [Flight](appendix-a-glossary.md#t.flight) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Suppressed](appendix-a-glossary.md#t.suppressed) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.withdraw_declare` · Source pp. 20, 146, 172, 207

<a id="m.withdraw_close"></a>

#### Close a declared withdrawal

**When** — After resolving flight on a whole-side withdrawal declaration  
**Actor** — [Battle](appendix-a-glossary.md#t.battle)

**Applies when** — Only incapacitated members of the withdrawing side remain on the battlefield.

**Result** — End the battle and apply the ordinary end-of-battle injury checks for the remaining incapacitated units.

**Related rules** — [Declare a whole-side withdrawal](03-campaigns.md#m.withdraw_declare) · [Resolve withdrawal from engagement](03-campaigns.md#m.withdraw_contact) · [Incapacitated](appendix-a-glossary.md#t.incapacitated) · [Lasting injury result](appendix-a-glossary.md#t.persistent_outcome) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check)

`m.withdraw_close` · Source pp. 146, 172, 207

<a id="m.custody_rescue"></a>

#### Issue a recovery challenge

**When** — When the owner initiates a recovery challenge against the holder in the two-market campaign, or when the sides next face each other in either campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An opposing side still holds one of this participant’s units.

**Choice** — Issue the challenge or play a different scenario.

**Result** — If the holder accepts, play the recovery encounter in place of ordinary scenario selection. In the two-market campaign the recovery challenge also bypasses ordinary challenge selection. Only the captive is at stake. If the holder refuses, return the captive.

**Exceptions and limits**

- If the unit remains held, the choice returns at the sides’ next meeting.

**Related rules** — [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Scenario](appendix-a-glossary.md#t.scenario) · [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Resolve two-market options for a held unit](03-campaigns.md#m.market_custody_disposition)

`m.custody_rescue` · Source pp. 146, 148, 172, 174

<a id="m.custody_sale"></a>

#### Redeem a captive after rescue opportunity

**When** — During a post-battle duty  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Using the asset-control campaign and the owner has had a rescue opportunity.

**Choice** — Retain or sell each captive.

**Result** — Choose any number of eligible captives. For each sold, credit half its roster value rounded up to a multiple of five, notify its owner and delete its roster entry.

**Exceptions and limits**

- When the owner elects a different scenario at the sides’ next meeting, sale is available in that battle’s post-battle sequence and subsequently.

**Related rules** — [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty)

`m.custody_sale` · Source pp. 146, 149

<a id="m.custody_exchange"></a>

#### Negotiate immediate return

**When** — At any time in either the asset-control or the two-market campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A captured unit is held.

**Choice** — Offer currency, a unit in custody, an item, a holding or other mutually agreed consideration. Either party may refuse.

**Result** — If both sides accept the terms, transfer the agreed compensation and release the unit immediately. It is available again.

**Exceptions and limits**

- Returning the unit to its owner requires no previous rescue attempt. Two-market transfers to a third party use a separate procedure.
- For two-market trades, a classification-one holder may trade captives with another classification-one side and may not trade a captive back to a classification-two owner. A classification-two holder can trade with either class. The receiving side must be eligible for the transfer.

**Related rules** — [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership) · [Resolve two-market options for a held unit](03-campaigns.md#m.market_custody_disposition) · [Apply class-specific market, alliance and custody rights](03-campaigns.md#m.enterprise_class_rights)

`m.custody_exchange` · Source pp. 146, 163, 172

**Procedures specified elsewhere**

[Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Add a purchase duty to ordinary post-battle actions](01-battle.md#m.skill_bonus_market_duty) · [Add a salvage duty in the late scarcity phase](01-battle.md#m.skill_bonus_salvage_duty) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) · [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Change the shot action class](01-battle.md#m.skill_repeat_shot) · [Change wielding capacity for a cumbersome item](01-battle.md#m.skill_heavy_grip) · [Choose between two persistent injury results](01-battle.md#m.skill_choose_finisher_injury) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Discount the measured width of a gap](01-battle.md#m.skill_reduce_gap_distance) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit) · [Earn income through an available roster member](01-battle.md#m.skill_available_member_income) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Extend a repeated move](01-battle.md#m.skill_second_move) · [Fire before an enemy begins its charge](01-battle.md#m.skill_interrupt_charge_shot) · [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Grant or extend a group activation by rank](01-battle.md#m.skill_rank_group_activation) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Improve a prepared shot with a reasoning check](01-battle.md#m.skill_aim_reasoning) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Increase another unit’s experience award](01-battle.md#m.skill_nearby_experience) · [Increase group activation capacity](01-battle.md#m.skill_group_capacity) · [Increase movement after inflicting an unsaved wound](01-battle.md#m.skill_contact_speed_growth) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action) · [Interrupt after an enemy charge move](01-battle.md#m.skill_react_after_charge_move) · [Look up the die face in a standard skill group](01-battle.md#m.skill_draw_outcomes) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Move twice the movement allowance and then attack](01-battle.md#m.skill_mobile_shot) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [Pass local panic checks in engagement](01-battle.md#m.skill_engaged_panic) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Raise rare-item availability on a market visit](01-battle.md#m.skill_rare_visit_bonus) · [Rally nearby panicked allies](01-battle.md#m.skill_rally_nearby) · [Record a restraint in place of a finishing action](01-battle.md#m.skill_record_restraint) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) · [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Remove a prior minor injury after wounding](01-battle.md#m.skill_contact_minor_repair) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Replace engagement and cover penalties](01-battle.md#m.skill_cover_accuracy) · [Replace the contact attack pool with one attack](01-battle.md#m.skill_single_contact_strike) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Signal a wider viewing arc](01-battle.md#m.signal_arc) · [Trade charge accuracy for extra attacks](01-battle.md#m.skill_charge_variable_attacks) · [Use any eligible target without a priority check](01-battle.md#m.skill_ignore_target_priority)

<a id="topic-147"></a>

## Territory campaign battle cycle and ending

Both participants follow these eight steps together. [Territory pre-battle sequence](#m.asset_pre_sequence "Book page") · Source pp. 147–148.

1. **Agree the stake.** Name a phase-eligible holding and arrange the battle. For a rescue, only the captive is at stake. Refusal releases the captive. [Rescue challenge](#m.custody_rescue "Book page")
2. **Buy improvements, then hires.** Finish spending experience before either side hires temporary units. When both buy, use the lower roster rating first. [Purchase order](#m.asset_buying_priority "Book page")
3. **Determine the encounter.** An accepted rescue uses the recovery encounter. Otherwise apply any encounter override or use the territory encounter table and agree the board format. [Territory encounter table](#m.asset_scenario_table "Book page")
4. **Set up the board.** Follow the encounter’s terrain instructions, using the ordinary format rules where needed.
5. **Select starting crews.** Use the encounter’s crew size and selection method.
6. **Announce holding benefits.** Tell the opponent which benefits you will use. An undeclared benefit expires for this battle.
7. **Prepare tactical cards.** Use the encounter’s hand size and its draw or selection method.
8. **Deploy.** Place crews as the encounter directs, using the ordinary format rules where needed.

After play, settle wrap-up, control of the stake, encounter rewards and holding income, in that order. The winner can collect income from the newly acquired holding. Then carry out individual duties, update the roster and report the battle. At the final deadline compare battles played, holdings, wealth, standing and enemy removals independently (pp. 149–152).

### Specification

<a id="m.asset_pre_sequence"></a>

#### Run the eight pre-battle steps in order

**When** — Before an asset-control campaign battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Both participants must be present. The challenger names a phase-eligible stake. Acceptance requires the players to agree when to meet. Refusal or enforced nonattendance resolves the stake under the linked forfeit rule. Resolve the challenge and eligible stake, buy unit improvements then temporary hires, select the scenario, construct its board, choose its starting crews, announce holding benefits, prepare the tactical hands and deploy. Follow scenario-specific board and deployment instructions; otherwise use the normal rules for the selected format. The scenario supplies the crew method and size and the number and selection method for tactical cards.

**Exceptions and limits**

- Use the eight individually numbered steps. The abbreviated count in the introduction disagrees with both the list and the detailed procedures. An agreed rescue uses the captive as its stake.

| Field | Value |
| --- | --- |
| steps | challenge, advancements then hires, scenario, board, crew, announce benefits, cards, deploy |
| both present | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Choose a stake in the active campaign phase](03-campaigns.md#m.campaign_stake_eligibility) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Order improvements and temporary hires](03-campaigns.md#m.asset_buying_priority) · [Select an encounter by holdings and a two-die table](03-campaigns.md#m.asset_scenario_table) · [Set up the open board](06-encounters.md#m.terrain_open_board) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Declare holdings that affect this battle](03-campaigns.md#m.asset_announce_benefits) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy)

`m.asset_pre_sequence` · Source pp. 147, 148

<a id="m.campaign_wrap_order"></a>

#### Resolve post-battle accounting

**When** — When an asset-control battle ends  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Both participants are present and the battle has ended.

**Result** — Resolve end effects, transfer the stake, collect scenario rewards, collect holding income, take individual post-battle duties, update the roster, then report the outcome to the organizer. Use the previous rating until the final rating update within the roster step.

**Related rules** — [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Resolve end events and release previously absent members](03-campaigns.md#m.asset_wrap_events) · [Stage equipment earned from scenario rewards](03-campaigns.md#m.asset_reward_equipment) · [Resolve the five roster-update stages in order](03-campaigns.md#m.asset_roster_sequence) · [Report campaign results and maintain the holdings ledger](03-campaigns.md#m.campaign_result_ledger)

`m.campaign_wrap_order` · Source pp. 147, 149, 150, 151

<a id="m.asset_buying_priority"></a>

#### Order improvements and temporary hires

**When** — In step two, before scenario selection.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — On an equal-rating improvement purchase, the roll-off winner chooses first or second.

**Check** — Roll one D6 per side for an order tie and repeat tied pairs.

**Result** — Finish spending unit experience on improvements before either player spends currency on temporary hires. Within each stage, the player with the lower roster rating acts first when both wish to buy. An uninterested player takes no turn in that stage.

**Exceptions and limits**

- For equal-rating hires the source refers back to the earlier rule without specifying whether an existing order is carried forward or a fresh roll-off is required. Record the method used.

| Field | Value |
| --- | --- |
| stages | advancement, hire |
| priority | lower roster rating |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Currency](appendix-a-glossary.md#t.currency) · [Roster rating](appendix-a-glossary.md#t.roster_value)

`m.asset_buying_priority` · Source pp. 10, 143, 147, 208

<a id="m.asset_editorial_rating"></a>

#### Optionally refresh rating after improvements and hires

**When** — At the end of the second pre-battle step.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — When using the editorial clarification, recalculate the roster rating with the purchased improvements and the temporary hires for this battle. This supplies the rating for later pre-battle comparisons.

| Field | Value |
| --- | --- |
| optional editorial | Yes |
| after step | 2 |


**Related rules** — [Order improvements and temporary hires](03-campaigns.md#m.asset_buying_priority) · [Retain the prior rating until the final roster-update stage](03-campaigns.md#m.asset_freeze_rating) · [Roster rating](appendix-a-glossary.md#t.roster_value)

`m.asset_editorial_rating` · Source pp. 147

<a id="m.asset_scenario_table"></a>

#### Select an encounter by holdings and a two-die table

**When** — During the third pre-battle step when no override supplies a scenario.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Sum two D6. For equal holdings in a chooser band each participant rolls a D6, repeating tied pairs.

**Result** — On 2–3 the participant with more holdings chooses the scenario. On 10–12 the one with fewer holdings chooses. An equal holding count in either band calls for a roll-off. Totals 4–5 pair the open-board border objective and walled raider encounter. Totals 6–7 pair open-board presence and walled rank-weighted removal scoring. Totals 8–9 pair open-board structure destruction and the walled patrolled objective. Use the board-format decision to select between the two options.

| Field | Value |
| --- | --- |
| dice | 2, 6 |
| greater holdings | 2, 3 |
| fewer holdings | 10, 12 |
| pairs | (4, 5, scenario.opposed_markers, scenario.variable_objective), (6, 7, scenario.open_presence, scenario.ranked_departures), (8, 9, scenario.structure_destruction, scenario.defended_marker) |


**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Agree on the board format or resolve a disagreement](03-campaigns.md#m.asset_board_choice) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Replace a challenge stake or select an ambush](03-campaigns.md#m.territory_challenge_override) · [Alternate remaining deployments before placing two markers](06-encounters.md#m.border_deploy_rest) · [Choose and draw crews on a six-tile board](06-encounters.md#m.tile_raider_setup) · [Set up the board-presence scenario](06-encounters.md#m.presence_setup) · [Select the board size and matching crews](06-encounters.md#m.tile_ranked_setup) · [Designate the structure and lay out the board](06-encounters.md#m.sabotage_setup) · [Assemble the defended-marker board](06-encounters.md#m.relic_layout)

`m.asset_scenario_table` · Source pp. 10, 147, 330, 333, 334, 337, 340, 341

<a id="m.asset_board_choice"></a>

#### Agree on the board format or resolve a disagreement

**When** — After the scenario table is consulted.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Use the participants’ agreed open or walled format. If they disagree, apply the scenario chooser’s preference. If neither selected the scenario, resolve the disagreement by roll-off and apply the winner’s preference.

| Field | Value |
| --- | --- |
| formats | open, walled |


**Related rules** — [Select an encounter by holdings and a two-die table](03-campaigns.md#m.asset_scenario_table) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Assemble the walled board](06-encounters.md#m.tile_place) · [Set up the open board](06-encounters.md#m.terrain_open_board)

`m.asset_board_choice` · Source pp. 10, 147

<a id="m.asset_scenario_roles"></a>

#### Assign attacking and defending sides by campaign phase

**When** — When the selected encounter requires asymmetric roles.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — In the claim phase the participant who chose the encounter assigns both roles. If no participant chose, the roll-off winner assigns them. In the contest phase the challenger attacks. A respondent exercising the qualified ambush benefit attacks instead. Use home-side morale advantages only when granted by the scenario.

**Exceptions and limits**

- Some encounter sheets give their own campaign role assignment. If that instruction disagrees with this campaign procedure, record the conflicting assignments and the precedence used.

| Field | Value |
| --- | --- |
| claim decider | chooser or rolloff winner |
| contest attacker | challenger |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Replace a challenge stake or select an ambush](03-campaigns.md#m.territory_challenge_override) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion) · [Improve home-side rallying](06-encounters.md#m.home_rally) · [Assign attacker and defender by play mode](06-encounters.md#m.cross_ambush_roles)

`m.asset_scenario_roles` · Source pp. 10, 147, 161, 333

<a id="m.asset_announce_benefits"></a>

#### Declare holdings that affect this battle

**When** — After starting crews have been selected and before tactical hands are prepared.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Declare to the opponent which battle benefits from currently controlled holdings are in use. An undeclared benefit cannot be applied during the coming battle.

| Field | Value |
| --- | --- |
| step | 6 |
| expires | battle end |


**Related rules** — [Run the eight pre-battle steps in order](03-campaigns.md#m.asset_pre_sequence) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Battle](appendix-a-glossary.md#t.battle)

`m.asset_announce_benefits` · Source pp. 148

<a id="m.asset_wrap_events"></a>

#### Resolve end events and release previously absent members

**When** — At the first post-battle step, before transferring the stake.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Check each member still incapacitated at battle end for a new casualty. Include new casualties when resolving the usual capture procedure. Trigger other events scheduled for battle end. Clear recovery status for units who missed this battle while recovering so that otherwise eligible returning members may carry out post-battle duties.

| Field | Value |
| --- | --- |
| step | 1 |
| capture includes new casualties | Yes |


**Related rules** — [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Check for a captive](03-campaigns.md#m.custody_check) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty)

`m.asset_wrap_events` · Source pp. 145, 146, 149, 171, 209

<a id="m.asset_reward_equipment"></a>

#### Stage equipment earned from scenario rewards

**When** — When collecting the stated scenario rewards before holding income.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Place earned equipment in the side’s reserve inventory. Equipment distribution takes place later during the roster update. Apply any scenario standing gains before losses and settle the stake separately.

| Field | Value |
| --- | --- |
| reward step | 3 |
| allocation step | 6 |


**Related rules** — [Settle earned scenario rewards for the campaign in play](03-campaigns.md#m.scenario_campaign_settlement) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.asset_reward_equipment` · Source pp. 149, 151

<a id="m.scenario_campaign_settlement"></a>

#### Settle earned scenario rewards for the campaign in play

**When** — At battle end, when the campaign resolves the scenario rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The battle uses a scenario with campaign rewards.

**Check** — Check each reward against the side’s and its units’ results in that scenario.

**Result** — Record each earned award on the roster. In the asset-control campaign use the listed scenario awards and resolve the staked holding for the winner. In the two-market campaign award normal standing to the track for the side’s classification. In the late phase of the changing-resource campaign use the currency-replacement procedure.

**Exceptions and limits**

- The asset-control procedure also resolves draws and previously unclaimed holdings. Only a scenario or campaign instruction can establish which rewards apply.

**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Roster](appendix-a-glossary.md#t.roster) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order)

`m.scenario_campaign_settlement` · Source pp. 149, 325, 329

<a id="m.campaign_holding_income"></a>

#### Pay controlled income

**When** — At post-battle income collection  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The asset-control campaign income step is active.

**Result** — Add the income of each currently held, income-generating asset to the reserve.

**Exceptions and limits**

- This mode gives each side a permanent base holding in addition to any assets it wins.

**Related rules** — [Holding ownership](appendix-a-glossary.md#r.holding_ownership) · [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order)

`m.campaign_holding_income` · Source pp. 149

<a id="m.campaign_post_duty"></a>

#### Assign post-battle duties

**When** — At the post-battle duty step  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An eligible commander or deputy is available.

**Choice** — Choose who performs which available duty and in what order.

**Result** — Each may perform one duty. Resolve them one at a time in the controlling participant’s order. Different units may repeat the same duty.

**Exceptions and limits**

- Captive or absent units cannot perform duties. An individual duty can impose an additional use limit.

**Related rules** — [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Determine rare purchase ceiling](03-campaigns.md#m.campaign_availability) · [Override captive sale and treatment prices](02-rosters.md#m.roster_custody_price_override)

`m.campaign_post_duty` · Source pp. 149, 209

<a id="m.injury_critical_care"></a>

#### Resolve critical care

**When** — During an available post-battle duty  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An eligible unit can take another member with a critical result from this battle for treatment.

**Choice** — Choose the patient and whether to pay.

**Check** — Ordinary fee is 10 times the sum of 2D6 in currency. Late scarcity changes the fee to D3 rations.

**Result** — Declining or failing to pay the full fee means the patient dies. With payment, roll one D6. On 1 remove permanently. On 2–5 roll one more D6 and apply the lasting injury numbered 50 plus that die. On 6 mark absence without a permanent penalty.

**Exceptions and limits**

- Without successful treatment a critical result is fatal. A campaign effect can further change the price.

**Related rules** — [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.injury_critical_care` · Source pp. 145, 149, 171, 176, 201, 209, 210

<a id="m.asset_roster_sequence"></a>

#### Resolve the five roster-update stages in order

**When** — At the sixth post-battle step.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Remove dead or retiring units, conduct the market visit, receive noncash holding benefits, distribute equipment, then calculate the new rating. A previous recovery mark for a member who missed the battle was cleared at wrap-up.

| Field | Value |
| --- | --- |
| steps | remove or retire, market, noncash benefits, allocate equipment, update rating |


**Related rules** — [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery) · [Promote a replacement when a commander dies or retires](03-campaigns.md#m.asset_command_succession) · [Conduct an asset-campaign market visit](03-campaigns.md#m.asset_market_visit) · [Collect qualifying noncash holding grants](03-campaigns.md#m.asset_noncash_benefits) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Retain the prior rating until the final roster-update stage](03-campaigns.md#m.asset_freeze_rating)

`m.asset_roster_sequence` · Source pp. 150, 151

<a id="m.injury_inventory_recovery"></a>

#### Recover a removed member’s equipment

**When** — During roster cleanup  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A unit has died or is voluntarily retired.

**Result** — Delete the roster entry. For a death, retain non-armour equipment in reserve only if the side had a unit present at battle end or the patient died after being taken for treatment. Otherwise that equipment is lost. On voluntary retirement return the equipment to reserve.

**Related rules** — [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Resolve critical care](03-campaigns.md#m.injury_critical_care)

`m.injury_inventory_recovery` · Source pp. 150, 210

<a id="m.asset_command_succession"></a>

#### Promote a replacement when a commander dies or retires

**When** — After deleting a dead or voluntarily retired commander.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — If different advancement counts could decide between candidates tied on command, agree whether the highest or lowest count takes priority. Choose among candidates still tied.

**Result** — First consider deputies. If none remain, pool specialists and trainees together. If neither exists, consider line members. Within the highest eligible tier select the best command rating. Break rating ties by advancements, then let the controller choose among any still tied. Change the selected member’s rank and future equipment and skill access to commander. Keep the existing characteristics.

**Exceptions and limits**

- The text gives no procedure when all three tiers are empty. The direction of the advancement comparison is an interpretation.

| Field | Value |
| --- | --- |
| tiers | (deputy), (specialist, trainee), (line) |
| command order | lowest target |
| advancement order | most, fewest |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery) · [Resolve the five roster-update stages in order](03-campaigns.md#m.asset_roster_sequence) · [Command](appendix-a-glossary.md#t.command) · [Persistent improvement](appendix-a-glossary.md#t.unit_upgrade) · [Roster](appendix-a-glossary.md#t.roster)

`m.asset_command_succession` · Source pp. 7, 150, 176, 210

<a id="m.asset_market_visit"></a>

#### Conduct an asset-campaign market visit

**When** — During the market stage of the roster update.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Choose market actions in any order and repeat them as resources permit, except for the single rare-availability search per visit. Hire a member from the roster list at its founding price subject to composition and rank limits, without buying equipment for that recruit in the hiring transaction. Support recruitment requires sufficient standing and ordinary capacity. Sell eligible reserve items, buy template-listed or common market equipment, or make the single rare search and purchase qualifying items. Credit proceeds to reserve currency and deduct purchases.

**Exceptions and limits**

- Holding-granted equipment cannot be sold. A below-ratio roster may hire only line members until it satisfies its composition requirement.

| Field | Value |
| --- | --- |
| max rare searches | 1 |
| other action caps | — |


**Related rules** — [Purchase list or common equipment](03-campaigns.md#m.market_common_purchase) · [Determine rare purchase ceiling](03-campaigns.md#m.campaign_availability) · [Sell a reserve item](03-campaigns.md#m.campaign_resale) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Validate core membership](02-rosters.md#m.roster_line_ratio) · [Limit senior recruits](02-rosters.md#m.roster_deputies) · [Allocate founding funds](02-rosters.md#m.roster_budget) · [Resolve the five roster-update stages in order](03-campaigns.md#m.asset_roster_sequence)

`m.asset_market_visit` · Source pp. 150

<a id="m.campaign_resale"></a>

#### Sell a reserve item

**When** — When visiting the market  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A saleable item is in reserve.

**Choice** — Select an item to sell.

**Check** — Roll one D6.

**Result** — Delete the item and credit max(5, item value minus 10 times the die result) to the reserve.

**Exceptions and limits**

- An item granted as a holding benefit cannot be sold.

**Related rules** — [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.campaign_resale` · Source pp. 150

<a id="m.market_common_purchase"></a>

#### Purchase list or common equipment

**When** — In the post-battle market step  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Playing an asset-control or two-market game with sufficient currency and applicable access.

**Result** — Deduct the listed price for each selected roster-list item or common primary-market item. Put purchases into reserve for later allocation.

**Exceptions and limits**

- A rare market item uses the separate availability procedure.

**Related rules** — [Market entry](appendix-a-glossary.md#t.market_offer) · [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Determine rare purchase ceiling](03-campaigns.md#m.campaign_availability) · [Apply market permissions](02-rosters.md#m.campaign_market_access)

`m.market_common_purchase` · Source pp. 150, 177

<a id="m.campaign_availability"></a>

#### Determine rare purchase ceiling

**When** — Once per visit during the asset-control market step  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side seeks rare items.

**Check** — Sum 2D6, add 2 for a commander on market duty, 1 per deputy on that duty, 1 per full 10 standing, and any rule-specific modifier.

**Result** — Set the maximum purchasable rarity to the modified total. Pay list prices for selected items at or below the ceiling and put them into reserve.

**Related rules** — [Standing score](appendix-a-glossary.md#t.standing_score) · [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty)

`m.campaign_availability` · Source pp. 150

<a id="m.asset_noncash_benefits"></a>

#### Collect qualifying noncash holding grants

**When** — After the market visit, before distributing equipment.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Resolve each applicable controlled holding’s conditions and grants. Add recruits and support to the roster as specified, and make granted equipment available for the ensuing distribution. Cash income from holdings was collected earlier.

| Field | Value |
| --- | --- |
| categories | recruit, support, equipment |


**Related rules** — [Pay controlled income](03-campaigns.md#m.campaign_holding_income) · [Resolve the five roster-update stages in order](03-campaigns.md#m.asset_roster_sequence) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.asset_noncash_benefits` · Source pp. 150, 151

<a id="m.market_template_precedence"></a>

#### Resolve competing item listings

**When** — When buying or valuing an item listed by both a founding list and market  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side has access to the item through its own roster list.

**Result** — Use the roster-list entry for that side, including a more favorable price or availability where listed. When recording the item on a unit’s profile, its roster-list value also takes precedence.

**Related rules** — [Market entry](appendix-a-glossary.md#t.market_offer) · [Roster template](appendix-a-glossary.md#t.founding_list) · [Equipment set](appendix-a-glossary.md#t.unit_loadout)

`m.market_template_precedence` · Source pp. 151, 211, 225

<a id="m.roster_alternate_set"></a>

#### Select a configuration for battle

**When** — Before drawing a random crew  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — An eligible unit has more than one equipment set.

**Check** — Shuffle the unit’s sets and take one.

**Result** — Draw one of that unit’s sets at random first. Add only that set to the crew-selection pool.

**Exceptions and limits**

- For a battle using chosen units, only one set may represent the unit. Injuries and upgrades apply to all sets.

**Related rules** — [Unit loadout membership](appendix-a-glossary.md#r.unit_loadout_membership) · [Persistent improvement](appendix-a-glossary.md#t.unit_upgrade) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample)

`m.roster_alternate_set` · Source pp. 151, 211

<a id="m.asset_freeze_rating"></a>

#### Retain the prior rating until the final roster-update stage

**When** — During post-battle accounting up to and including the final roster-update stage.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Use the previous rating in every post-battle procedure until the last roster-update stage. Then recalculate from the current members’ values and record the new rating. A unit with multiple cards has the highest single card value on its roster entry.

**Exceptions and limits**

- Page 140 also describes including the costs of all alternative weapon sets in the side’s rating. Record the valuation interpretation if the two descriptions produce different totals.

| Field | Value |
| --- | --- |
| update stage | 5 |
| postbattle step | 6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Maintain alternative equipment sets for one roster entry](03-campaigns.md#m.asset_parallel_cards) · [Compute roster rating and campaign wealth](03-campaigns.md#m.campaign_rating_wealth) · [Resolve the five roster-update stages in order](03-campaigns.md#m.asset_roster_sequence) · [Report campaign results and maintain the holdings ledger](03-campaigns.md#m.campaign_result_ledger) · [Roster rating](appendix-a-glossary.md#t.roster_value)

`m.asset_freeze_rating` · Source pp. 140, 150, 151

<a id="m.asset_scheduled_end"></a>

#### End a finite asset campaign at its final scheduled contest deadline

**When** — When the time allocated to the final contest phase runs out.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Result** — Close the campaign and evaluate all battle reports for the five independent distinctions. A finite schedule can lengthen its phases or add further claims or contests separated by downtime. The ordinary three-week active periods and one-week breaks give eleven weeks for claim, contest, contest and fifteen weeks for claim, contest, claim, contest.

**Exceptions and limits**

- Use the adjusted schedule if a phase changed length during play. Successor rosters in a later campaign use the ordinary founding limits. Additional benefits for previous awards belong to the separate partially reset format.

| Field | Value |
| --- | --- |
| default active weeks | 3 |
| default break weeks | 1 |
| printed extensions | 11, 15 |


**Related rules** — [Schedule the contest](03-campaigns.md#m.campaign_phase_clock) · [Assign the five asset-campaign distinctions](03-campaigns.md#m.cycle_distinctions) · [Found a successor roster using selected prior members](03-campaigns.md#m.cycle_successor) · [Repeat a campaign cycle](04-moderated-play.md#m.campaign_repeat_phases)

`m.asset_scheduled_end` · Source pp. 138, 141, 152

<a id="m.cycle_distinctions"></a>

#### Assign the five asset-campaign distinctions

**When** — When the asset campaign finishes and its results have been collected.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Check** — Compare all players separately on final holdings count, campaign enemy casualties caused, final wealth, campaign battles fought and final standing.

**Result** — Award each distinction to the unique highest scorer in its category. A tie leaves that distinction unawarded. One player may receive multiple distinctions.

| Field | Value |
| --- | --- |
| distinct categories | 5 |
| tied category unawarded | Yes |


**Related rules** — [Schedule the contest](03-campaigns.md#m.campaign_phase_clock) · [Carry the prior winner’s benefits into one successor campaign](04-moderated-play.md#m.cycle_successor_awards) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.cycle_distinctions` · Source pp. 152, 317

<a id="m.cycle_successor"></a>

#### Found a successor roster using selected prior members

**When** — After a completed campaign when the player elects to form a successor.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Hire one prior deputy as commander. Optionally recruit former trainees and specialists as deputies, retain former line members in their existing rank and recruit new units normally.

**Result** — Pay returning units’ full current credit values. Transfer equipment, advancements and permanent injuries with each retained unit. Apply ordinary founding budget and composition to the completed new roster.

**Exceptions and limits**

- The former commander is not named as a recruitable successor commander. The awards for a partially reset campaign are separate from the normal founding requirements.

| Field | Value |
| --- | --- |
| required promoted deputies | 1 |
| returning rank changes | deputy = commander · trainee = deputy · specialist = deputy · line = line |


**Related rules** — [Allocate founding funds](02-rosters.md#m.roster_budget) · [Validate core membership](02-rosters.md#m.roster_line_ratio) · [Limit senior recruits](02-rosters.md#m.roster_deputies) · [Carry the prior winner’s benefits into one successor campaign](04-moderated-play.md#m.cycle_successor_awards) · [Persistent improvement](appendix-a-glossary.md#t.unit_upgrade) · [Roster](appendix-a-glossary.md#t.roster)

`m.cycle_successor` · Source pp. 152, 317

**Procedures specified elsewhere**

[Allocate tactical cards](06-encounters.md#m.card_hand) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Build the tactical deck](06-encounters.md#m.card_deck) · [Choose a crew](06-encounters.md#m.crew_choose) · [Choose a stake in the active campaign phase](03-campaigns.md#m.campaign_stake_eligibility) · [Compute roster rating and campaign wealth](03-campaigns.md#m.campaign_rating_wealth) · [Draw a crew](06-encounters.md#m.crew_sample) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Maintain alternative equipment sets for one roster entry](03-campaigns.md#m.asset_parallel_cards) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale) · [Replace a challenge stake or select an ambush](03-campaigns.md#m.territory_challenge_override) · [Report campaign results and maintain the holdings ledger](03-campaigns.md#m.campaign_result_ledger) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion) · [Validate carried items](02-rosters.md#m.roster_slot_budget) · [Validate core membership](02-rosters.md#m.roster_line_ratio)

<a id="topic-153"></a>

## Territory generation and benefits

Apply benefits by category while the side controls the holding. If the owner qualifies for enhanced income, that entry replaces the ordinary income. Keep the ordinary recruit, equipment, standing and special entries unless the enhancement changes those categories too. An enhancement in a new category adds a benefit. Generated income and granted equipment have separate collection windows (p. 153).

For example, each side’s protected home adds one standing while held and pays D6 × 10 at income collection. Use its separate recruitment roll after each battle. Another holding can change that roll. Check the individual holding entry for prerequisites, choice of beneficiary, frequency and what changes on loss of control (pp. 153–161).

### Specification

<a id="m.holding_protected"></a>

#### Protect the home asset

**When** — When assigning a stake in the asset-control campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Each side has one protected home holding that cannot be staked or lost. Other eligible holdings can be won in a battle or transferred by agreement in exchange for a captive.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Negotiate immediate return](03-campaigns.md#m.custody_exchange)

`m.holding_protected` · Source pp. 153

<a id="m.holding_personalize"></a>

#### Override holding benefits by category

**When** — When determining which benefits a controlled holding grants.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side’s affiliation qualifies for a specified enhancement.

**Result** — An enhancement replaces the ordinary benefit of its category, or adds a new category. Keep all ordinary benefits in other categories. Ownership-based standing and special benefits expire if control ends.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Pay controlled income](03-campaigns.md#m.campaign_holding_income) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Asset-control campaign](appendix-a-glossary.md#t.territory_series) · [Roster template](appendix-a-glossary.md#t.founding_list)

`m.holding_personalize` · Source pp. 153

<a id="m.territory_yield"></a>

#### Resolve ordinary holding income using its active schedule

**When** — When collecting income after a battle, including the battle in which control was gained.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Check** — Use the active ordinary or enhanced entry. Roll its specified dice and apply any guide addition before the multiplier.

**Result** — Pay the resulting currency. For a roster-deletion award count deleted members on both sides. A work-site captive adds one D6. Linked holdings change the indicated die count or multiplier only for eligible owners. A double on ordinary salvage with absence still pays in full.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Currency](appendix-a-glossary.md#t.currency) · [Custody record](appendix-a-glossary.md#t.custody_record)

`m.territory_yield` · Source pp. 153, 155, 157, 158, 159, 160, 161

<a id="m.holding_recruit"></a>

#### Receive a holding recruit

**When** — When a controlled holding grants a recruit.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use the indicated role.

**Result** — Add the new member’s value to both roster rating and wealth. Charge no hiring fee. For a roster recruit, take any extra kit from reserve or pay its normal price. A contract recruit leaves when control of the granting holding ends.

**Exceptions and limits**

- In the asset-control mode, a granted support member bypasses the normal standing requirement and support cap. In the two-market mode a free recruitment still has to meet the roster composition rules.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Support member](appendix-a-glossary.md#t.support_member) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Validate core membership](02-rosters.md#m.roster_line_ratio)

`m.holding_recruit` · Source pp. 153, 187

<a id="m.holding_item"></a>

#### Assign a holding-granted item

**When** — During post-battle duties after capturing a holding that grants equipment.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Result** — Place its item in reserve and allow assignment to an eligible unit during the next post-battle step. Losing the holding withdraws the granted equipment.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Resolve post-battle accounting](03-campaigns.md#m.campaign_wrap_order) · [Territory](appendix-a-glossary.md#t.territory) · [Enterprise](appendix-a-glossary.md#t.enterprise)

`m.holding_item` · Source pp. 153, 187

<a id="m.territory_optional_features"></a>

#### Associate optional terrain hazards with the contested holding

**When** — While choosing terrain for a battle over the selected holding.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — The moderator may include listed hazards if the corresponding terrain or tiles are available.

**Result** — Use the holding-to-feature map. Each listed feature points to its normal terrain procedures. Nothing is added when the module is declined.

| Field | Value |
| --- | --- |
| risky salvage | [Cross an open pit](01-battle.md#m.cross_pit), [Apply darkness to a designated area](01-battle.md#m.terrain_local_darkness), [Test an incapacitated unit in water](01-battle.md#m.water_casualty) |
| salvage absence | [Activate a compactor from outside its hazard area](01-battle.md#m.terrain_compactor_cycle), [Escape a trapping vat or a compaction pit](01-battle.md#m.terrain_trap_pit_escape) |
| delayed deployment | [Resolve suction and entry into a turbine](01-battle.md#m.terrain_turbine_pull), [Apply darkness to a designated area](01-battle.md#m.terrain_local_darkness), [Redirect a scattering area marker toward a turbine](01-battle.md#m.terrain_turbine_scatter) |
| injury care | [Resolve exposure beside a spore patch](01-battle.md#m.terrain_spore_exposure), [Increase the detection roll near a luminous patch](01-battle.md#m.terrain_spore_detection) |
| secondary recruit | [Apply a heated pit’s fall and sight modifiers](01-battle.md#m.terrain_furnace_crossing) |
| power control | [Temporarily disable paired generators](01-battle.md#m.terrain_generator_switch) |
| item traits | [Activate a charging platform](01-battle.md#m.terrain_platform_charge) |
| ignition supply | [Resolve movement into a burned storage footprint](01-battle.md#m.terrain_fuel_storage_afterburn), [Test a hit against a fuel-storage feature](01-battle.md#m.terrain_fuel_storage_breach) |
| gas supply | [Escape a trapping vat or a compaction pit](01-battle.md#m.terrain_trap_pit_escape), [Test an incapacitated unit in water](01-battle.md#m.water_casualty), [Credit salvage when a unit climbs out of a vat](01-battle.md#m.terrain_vat_salvage) |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Cross an open pit](01-battle.md#m.cross_pit) · [Apply darkness to a designated area](01-battle.md#m.terrain_local_darkness) · [Test an incapacitated unit in water](01-battle.md#m.water_casualty) · [Activate a compactor from outside its hazard area](01-battle.md#m.terrain_compactor_cycle) · [Resolve suction and entry into a turbine](01-battle.md#m.terrain_turbine_pull) · [Resolve exposure beside a spore patch](01-battle.md#m.terrain_spore_exposure) · [Apply a heated pit’s fall and sight modifiers](01-battle.md#m.terrain_furnace_crossing) · [Temporarily disable paired generators](01-battle.md#m.terrain_generator_switch) · [Activate a charging platform](01-battle.md#m.terrain_platform_charge) · [Resolve movement into a burned storage footprint](01-battle.md#m.terrain_fuel_storage_afterburn) · [Escape a trapping vat or a compaction pit](01-battle.md#m.terrain_trap_pit_escape) · [Redirect a scattering area marker toward a turbine](01-battle.md#m.terrain_turbine_scatter) · [Increase the detection roll near a luminous patch](01-battle.md#m.terrain_spore_detection) · [Test a hit against a fuel-storage feature](01-battle.md#m.terrain_fuel_storage_breach) · [Credit salvage when a unit climbs out of a vat](01-battle.md#m.terrain_vat_salvage)

`m.territory_optional_features` · Source pp. 154

<a id="m.territory_grant_traits"></a>

#### Apply the same optional trait package to selected items

**When** — While the trait-grant holding is controlled.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — Choose any number of existing or later purchased attack items. Select ignition, radiation, seismic impact or shock. In enhanced use select two distinct options.

**Result** — Every selected item gains the same choice or pair plus instability, with no purchase price. Remove these additions when control ends.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Trait](appendix-a-glossary.md#t.trait) · [Equipment set](appendix-a-glossary.md#t.unit_loadout)

`m.territory_grant_traits` · Source pp. 155

<a id="m.territory_item_traits"></a>

#### Grant a common trait selection to owned attack items

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — For free, give any number of owned attack items one shared trait selection and instability. Future purchases are eligible. The enhanced roster uses two shared traits and gains two standing. On loss remove only these grants.

| Field | Value |
| --- | --- |
| ordinary | special = rule = [Apply the same optional trait package to selected items](03-campaigns.md#m.territory_grant_traits) · choices = 1 |
| enhanced | standing = 2 · special = rule = [Apply the same optional trait package to selected items](03-campaigns.md#m.territory_grant_traits) · choices = 2 |
| enhanced roster | roster 107 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Apply the same optional trait package to selected items](03-campaigns.md#m.territory_grant_traits)

`m.territory_item_traits` · Source pp. 155

<a id="m.territory_variable_donations"></a>

#### Collect scaled donations

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Receive five times the sum of two D6. The enhanced holder instead rolls four D6 and gains two standing.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 2 · sides = 6 · multiplier = 5 |
| enhanced | income = dice = 4 · sides = 6 · multiplier = 5 · standing = 2 |
| enhanced roster | roster 097 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield)

`m.territory_variable_donations` · Source pp. 155

<a id="m.holding_risky_income"></a>

#### Choose income risk

**When** — At income collection from the holding with a variable risk pool  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side controls this asset in the asset-control campaign.

**Choice** — Choose a pool size from two through six.

**Check** — Roll that many D6 together. On a repeat select a unit at random.

**Result** — If all faces differ, add ten times their sum to reserve. Any repeated face yields zero income and makes a random roster member take a lasting injury roll.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

`m.holding_risky_income` · Source pp. 155

<a id="m.territory_risky_salvage"></a>

#### Choose a salvage risk before the income roll

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Choose two to six D6 and multiply their sum by ten. Any repeated face cancels the whole payment and a random roster member takes a lasting injury.

| Field | Value |
| --- | --- |
| ordinary | income = rule = [Choose income risk](03-campaigns.md#m.holding_risky_income) |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Choose income risk](03-campaigns.md#m.holding_risky_income)

`m.territory_risky_salvage` · Source pp. 155

<a id="m.territory_removal_income"></a>

#### Collect income from roster deletions

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Count all units deleted from either roster during the preceding roster-update step. Roll one D6 per deletion, doubled for the enhanced roster, and multiply the total by ten. The enhanced holder also gains one standing.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 10 · per = preceding roster deletion |
| enhanced | standing = 1 · income = dice = 2 · sides = 6 · multiplier = 10 · per = preceding roster deletion |
| enhanced roster | roster 097 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield)

`m.territory_removal_income` · Source pp. 155

<a id="m.territory_composure_reroll"></a>

#### Trade a composure retry for reduced hit accuracy

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Ordinary holders can retry failed composure checks at a lasting accuracy cost. The enhanced holder instead designates three enemies at battle start to suffer a penalty to checks and tests for the battle, and gains two standing.

| Field | Value |
| --- | --- |
| ordinary | standing = 1 · special = rule = [Mark a unit that retries a failed composure check](03-campaigns.md#m.territory_composure_retry) |
| enhanced | standing = 2 · special = rule = [Impose an encounter-long penalty through a controlled asset](01-battle.md#m.holding_impose_impairment) |
| enhanced roster | roster 099 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Mark a unit that retries a failed composure check](03-campaigns.md#m.territory_composure_retry) · [Impose an encounter-long penalty through a controlled asset](01-battle.md#m.holding_impose_impairment)

`m.territory_composure_reroll` · Source pp. 156

<a id="m.territory_composure_retry"></a>

#### Mark a unit that retries a failed composure check

**When** — Immediately following a failed composure check.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — The holder may retry any failed check for the unit.

**Result** — Mark the unit when it uses a retry. Apply minus one to its hit rolls for the rest of the battle; the marker identifies affected units.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Composure](appendix-a-glossary.md#t.composure) · [Unit](appendix-a-glossary.md#t.unit)

`m.territory_composure_retry` · Source pp. 156

<a id="m.territory_contract_pair"></a>

#### Recruit two equipped contract units before battle

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Before each battle the holder may take two ordinary contract units, including their equipment, for free. Enhanced ownership adds two standing and retains that benefit.

| Field | Value |
| --- | --- |
| ordinary | recruit = kind = ordinary contract · count = 2 · includes equipment = Yes |
| enhanced | standing = 2 |
| enhanced roster | roster 103 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Receive a holding recruit](03-campaigns.md#m.holding_recruit)

`m.territory_contract_pair` · Source pp. 156

<a id="m.holding_card_income"></a>

#### Resolve suit-dependent income

**When** — When collecting income from the card-based holding  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side controls this asset and has a shuffled deck including two wildcards.

**Choice** — Name a suit before drawing.

**Check** — Draw one card. Use ranks 2–10 as printed, then 11,12,13,14 for jack, queen, king, ace.

**Result** — An exact suit match pays rank times 10. The other suit of the same colour pays rank times 5. The opposite colour pays zero. A wildcard transfers all of this side’s income for this post-battle sequence to a randomly selected campaign side.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Currency](appendix-a-glossary.md#t.currency) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.holding_card_income` · Source pp. 156

<a id="m.territory_exclude_enemy"></a>

#### Exclude a single opposing unit before play

**When** — At battle start with enhanced access to the suit-income holding.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — Optionally nominate one opposing unit.

**Result** — That unit takes no part in this battle.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Unit](appendix-a-glossary.md#t.unit)

`m.territory_exclude_enemy` · Source pp. 156

<a id="m.territory_suit_income"></a>

#### Draw a suit for income and optionally exclude an enemy

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Forecast a suit and draw from a deck containing both wildcards. Apply the suit-income procedure. Enhanced ownership retains income, gives two standing and permits excluding one opposing unit at battle start.

| Field | Value |
| --- | --- |
| ordinary | standing = 1 · income = rule = [Resolve suit-dependent income](03-campaigns.md#m.holding_card_income) |
| enhanced | standing = 2 · special = rule = [Exclude a single opposing unit before play](03-campaigns.md#m.territory_exclude_enemy) |
| enhanced roster | roster 099 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve suit-dependent income](03-campaigns.md#m.holding_card_income) · [Exclude a single opposing unit before play](03-campaigns.md#m.territory_exclude_enemy)

`m.territory_suit_income` · Source pp. 156

<a id="m.territory_blackout"></a>

#### Start darkness and check for power restoration

**When** — At the beginning of the priority phase before rolling, and at the start of each final phase before collective morale tests.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — The holder may switch off the lights before priority.

**Check** — Once dark, the holder rolls D6 before final-phase morale.

**Result** — Apply the general darkness procedure until lighting is restored. On five or six restore power immediately; otherwise darkness continues.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Round](appendix-a-glossary.md#t.round) · [Battlefield environment](appendix-a-glossary.md#t.environment_mode)

`m.territory_blackout` · Source pp. 157, 328

<a id="m.territory_power_control"></a>

#### Temporarily switch off battlefield lighting

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Announce the outage before a priority roll. Lighting may restart in any final phase. The enhanced holder also gains one standing.

| Field | Value |
| --- | --- |
| ordinary | special = rule = [Start darkness and check for power restoration](03-campaigns.md#m.territory_blackout) |
| enhanced | standing = 1 |
| enhanced roster | roster 107 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Start darkness and check for power restoration](03-campaigns.md#m.territory_blackout)

`m.territory_power_control` · Source pp. 157

<a id="m.territory_assign_captives"></a>

#### Keep assigned captives with a work site when control changes

**When** — When the holding owner chooses captive labour in place of selling captives.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — Assign captives to the work site.

**Result** — Each adds one die to the site’s income. An assigned captive cannot later be sold. Control transfers with the workers still assigned, and a rescue can be attempted at any time while they work there.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Custody record](appendix-a-glossary.md#t.custody_record) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield)

`m.territory_assign_captives` · Source pp. 157

<a id="m.territory_captive_work"></a>

#### Generate additional income from assigned captives

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Roll one D6 plus one per assigned captive and multiply the total by ten. The captive assignment restricts later sale and follows the holding on transfer. Enhanced ownership adds two standing.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 10 · extra die per = assigned captive · special = rule = [Keep assigned captives with a work site when control changes](03-campaigns.md#m.territory_assign_captives) |
| enhanced | standing = 2 |
| enhanced roster | roster 105 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield) · [Keep assigned captives with a work site when control changes](03-campaigns.md#m.territory_assign_captives)

`m.territory_captive_work` · Source pp. 157

<a id="m.territory_linked_distribution"></a>

#### Increase a distribution payment when a related holding is present

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Roll D6 and multiply by five. The enhanced holder adds one standing and doubles the multiplier when it also controls the chemical-market holding.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 5 |
| enhanced | standing = 1 · income = dice = 1 · sides = 6 · multiplier = 5 · linked = chemical market · linked multiplier = 10 |
| enhanced roster | roster 101 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield)

`m.territory_linked_distribution` · Source pp. 157

<a id="m.territory_arrival_point"></a>

#### Deploy reserved crew members around a nominated ground point

**When** — Before ordinary deployment and at the end of the first round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — Set aside up to three starting crew members. With enhanced access designate up to two groups of up to three members each before play.

**Result** — At the arrival window choose a ground-level point for each arriving group. Set every group member within two inches of its point. Reserve members come from the starting crew.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Position](appendix-a-glossary.md#t.position) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.territory_arrival_point` · Source pp. 158

<a id="m.territory_delayed_deployment"></a>

#### Set crew members aside for a first-round group arrival

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Reserve up to three starting crew members for a ground-level arrival point at the end of round one. The enhanced roster can specify two such groups before play.

| Field | Value |
| --- | --- |
| ordinary | special = rule = [Deploy reserved crew members around a nominated ground point](03-campaigns.md#m.territory_arrival_point) · groups = 1 |
| enhanced | special = rule = [Deploy reserved crew members around a nominated ground point](03-campaigns.md#m.territory_arrival_point) · groups = 2 |
| enhanced roster | roster 099 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Deploy reserved crew members around a nominated ground point](03-campaigns.md#m.territory_arrival_point)

`m.territory_delayed_deployment` · Source pp. 158

<a id="m.territory_guided_salvage"></a>

#### Collect salvage using attached guides

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Add one per attached guide to D3 before multiplying by ten for income.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 3 · multiplier = 10 · add before scaling = attached guides |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield)

`m.territory_guided_salvage` · Source pp. 158

<a id="m.territory_ignition_supply"></a>

#### Grant incendiary thrown items and reroll supply checks

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Grant free incendiary thrown items to three roster members while held. All friendly units may retry supply checks for attack items with the ignition trait.

| Field | Value |
| --- | --- |
| ordinary | equipment = kind = ignition throwable · recipients = 3 · special = rule = [Offer a supply reroll on an ignition item](03-campaigns.md#m.territory_supply_retry) |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Assign a holding-granted item](03-campaigns.md#m.holding_item) · [Offer a supply reroll on an ignition item](03-campaigns.md#m.territory_supply_retry)

`m.territory_ignition_supply` · Source pp. 158

<a id="m.territory_supply_retry"></a>

#### Offer a supply reroll on an ignition item

**When** — When any roster member takes a supply check for a burning-trait item.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — The holding controller may reroll the item’s supply check. The wording grants a retry on the check without specifying a failed result.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Supply check](appendix-a-glossary.md#t.supply_check) · [Trait](appendix-a-glossary.md#t.trait)

`m.territory_supply_retry` · Source pp. 158

<a id="m.territory_salvage_absence"></a>

#### Collect salvage with a chance of one battle absence

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Roll two D6 and multiply by five. On a double a random roster member also misses the next battle. The enhanced holder gains one standing, keeps the same income and ignores this absence risk.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 2 · sides = 6 · multiplier = 5 · duplicate = random next battle absence |
| enhanced | standing = 1 · income = dice = 2 · sides = 6 · multiplier = 5 |
| enhanced roster | roster 097 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield)

`m.territory_salvage_absence` · Source pp. 158

<a id="m.territory_medical_support"></a>

#### Recruit a medical support member

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — The controller may recruit one medical support member free using the general holding recruitment procedure.

| Field | Value |
| --- | --- |
| ordinary | recruit = kind = medical support · count = 1 |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Receive a holding recruit](03-campaigns.md#m.holding_recruit)

`m.territory_medical_support` · Source pp. 158

<a id="m.territory_protected_home"></a>

#### Collect home income and test for a new recruit

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — The holder gains one standing and collects D6 times ten currency. After each battle it may roll for a free member from its roster list. Each side’s permanent home is protected against staking and loss.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 10 · standing = 1 · recruit = rule = [Test for one free roster member after a battle](03-campaigns.md#m.territory_recruit_roll) |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield) · [Test for one free roster member after a battle](03-campaigns.md#m.territory_recruit_roll) · [Protect the home asset](03-campaigns.md#m.holding_protected)

`m.territory_protected_home` · Source pp. 159

<a id="m.territory_recruit_roll"></a>

#### Test for one free roster member after a battle

**When** — After each battle if the holding grants a recruit roll.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — The owner may decline the roll.

**Check** — Roll two D6.

**Result** — Exactly one six offers one free trainee from the owner’s roster list. Two sixes instead offer one regular line member. Any other outcome offers neither.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Receive a holding recruit](03-campaigns.md#m.holding_recruit) · [Trainee](appendix-a-glossary.md#t.trainee) · [Line member](appendix-a-glossary.md#t.line_member)

`m.territory_recruit_roll` · Source pp. 159

<a id="m.territory_secondary_recruit"></a>

#### Collect production income and enable an extra recruit roll

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Collect D6 times five currency. The enhanced holder also gains two standing and may make the free recruitment roll after each battle.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 5 |
| enhanced | standing = 2 · recruit = rule = [Test for one free roster member after a battle](03-campaigns.md#m.territory_recruit_roll) |
| enhanced roster | roster 103 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield) · [Test for one free roster member after a battle](03-campaigns.md#m.territory_recruit_roll)

`m.territory_secondary_recruit` · Source pp. 159

<a id="m.territory_gas_supply"></a>

#### Grant temporary gas-effect thrown items

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Three roster members receive gas-effect thrown items free while the holding remains controlled.

| Field | Value |
| --- | --- |
| ordinary | equipment = kind = gas throwable · recipients = 3 |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Assign a holding-granted item](03-campaigns.md#m.holding_item)

`m.territory_gas_supply` · Source pp. 159

<a id="m.territory_linked_production"></a>

#### Double a linked production multiplier

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Collect D6 times five. For the enhanced holder the multiplier becomes ten if the secondary-recruit production site is also held.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 5 |
| enhanced | income = dice = 1 · sides = 6 · multiplier = 5 · linked = secondary recruit · linked multiplier = 10 |
| enhanced roster | roster 103 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield)

`m.territory_linked_production` · Source pp. 159

<a id="m.territory_chemical_market"></a>

#### Treat specified supplies as ordinary market goods

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — The listed chemical and medical equipment and qualifying trait-bearing weapons count as common. The enhanced holder also receives one standing and pays half the price rounded up.

| Field | Value |
| --- | --- |
| ordinary | special = rule = [Set market availability and enhanced purchase price](03-campaigns.md#m.territory_chemical_price) · discount = No |
| enhanced | standing = 1 · special = rule = [Set market availability and enhanced purchase price](03-campaigns.md#m.territory_chemical_price) · discount = Yes |
| enhanced roster | roster 101 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Set market availability and enhanced purchase price](03-campaigns.md#m.territory_chemical_price)

`m.territory_chemical_market` · Source pp. 159, 160

<a id="m.territory_chemical_price"></a>

#### Set market availability and enhanced purchase price

**When** — When determining availability and price for a purchase.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — Select a chemical amplifier, medical kit, temporary stimulant, or an attack item with the gas or toxin trait.

**Result** — Treat a matching item as common. With the enhanced benefit, halve its normal price rounded up. Other purchases retain ordinary availability and cost.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Market entry](appendix-a-glossary.md#t.market_offer) · [Currency](appendix-a-glossary.md#t.currency)

`m.territory_chemical_price` · Source pp. 159, 160

<a id="m.territory_injury_care"></a>

#### Reroll or remove a lasting injury

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Ordinary care permits one lasting-injury reroll, excluding the exceptional death result. Enhanced care instead permits removing an existing injury or rerolling once including that death result. Enhanced ownership grants one standing.

| Field | Value |
| --- | --- |
| ordinary | special = rule = [Select a single injury-care intervention](03-campaigns.md#m.territory_injury_choice) · enhanced = No |
| enhanced | standing = 1 · special = rule = [Select a single injury-care intervention](03-campaigns.md#m.territory_injury_choice) · enhanced = Yes |
| enhanced roster | roster 101 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Select a single injury-care intervention](03-campaigns.md#m.territory_injury_choice)

`m.territory_injury_care` · Source pp. 160

<a id="m.territory_injury_choice"></a>

#### Select a single injury-care intervention

**When** — During post-battle resolution.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — With basic access choose one fresh lasting-injury roll to reroll, excluding the exceptional death result. With enhanced access choose either one reroll including that death result or removal of one existing lasting injury.

**Result** — Apply only the selected care option to a single injury.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Lasting injury result](appendix-a-glossary.md#t.persistent_outcome) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

`m.territory_injury_choice` · Source pp. 160

<a id="m.territory_bargain"></a>

#### Acquire a discounted item through one command action

**When** — During post-battle actions.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — Choose a commander or deputy to bargain. On a qualifying result the side may buy a single item.

**Check** — Roll two D6 and add one if the actor has the specified prestige garment.

**Result** — A result of three or less yields nothing. Four through six permits a common weapon or gear. At seven or more the rare item must match the rolled rarity exactly. Pay half the usual price rounded down and put it into reserve immediately.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Market entry](appendix-a-glossary.md#t.market_offer) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.territory_bargain` · Source pp. 160

<a id="m.territory_discount_market"></a>

#### Bargain for a single discounted item

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Collect D6 times ten and offer a command unit a bargaining action. Enhanced ownership adds one standing. Enhanced income increases to two D6 times ten if the item-trait holding is also controlled.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 10 · equipment = rule = [Acquire a discounted item through one command action](03-campaigns.md#m.territory_bargain) |
| enhanced | standing = 1 · income = dice = 1 · sides = 6 · multiplier = 10 · linked = item traits · linked dice = 2 |
| enhanced roster | roster 107 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield) · [Acquire a discounted item through one command action](03-campaigns.md#m.territory_bargain)

`m.territory_discount_market` · Source pp. 160

<a id="m.territory_priority_payment"></a>

#### Settle a paid opening priority benefit

**When** — Before a battle involving the enhanced holder or a paying campaign side.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — A side may pay the holder twenty currency to gain first-round priority in one battle against another side.

**Result** — The holder has the benefit in its own battles. The printed clarification disallows refusal even when the holder is absent. If both opposing sides pay, keep both payments and cancel the priority benefit.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Currency](appendix-a-glossary.md#t.currency) · [Round](appendix-a-glossary.md#t.round)

`m.territory_priority_payment` · Source pp. 160

<a id="m.territory_priority_trade"></a>

#### Buy or grant opening priority

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Collect D6 times five. The enhanced holder wins priority in round one and can receive payments from others for the same advantage in a single battle against another side.

| Field | Value |
| --- | --- |
| ordinary | income = dice = 1 · sides = 6 · multiplier = 5 |
| enhanced | special = rule = [Settle a paid opening priority benefit](03-campaigns.md#m.territory_priority_payment) |
| enhanced roster | roster 105 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Resolve ordinary holding income using its active schedule](03-campaigns.md#m.territory_yield) · [Settle a paid opening priority benefit](03-campaigns.md#m.territory_priority_payment)

`m.territory_priority_trade` · Source pp. 160

<a id="m.territory_edge_entry"></a>

#### Bring a reserve group through one of two edge entrances

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — Place two ground-level entrance markers on board edges. Reserve up to three starting members to enter together on a successful priority-phase roll. Enhanced holders gain one standing and can allocate up to six crew members before battle.

| Field | Value |
| --- | --- |
| ordinary | special = rule = [Place entrances and roll for grouped reserves](03-campaigns.md#m.territory_edge_reserve) · maximum = 3 |
| enhanced | standing = 1 · special = rule = [Place entrances and roll for grouped reserves](03-campaigns.md#m.territory_edge_reserve) · maximum = 6 |
| enhanced roster | roster 105 |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Place entrances and roll for grouped reserves](03-campaigns.md#m.territory_edge_reserve)

`m.territory_edge_entry` · Source pp. 161

<a id="m.territory_edge_reserve"></a>

#### Place entrances and roll for grouped reserves

**When** — Set groups aside before deployment. Test in each priority phase until they arrive.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — Choose up to three members of the starting crew, or up to six with enhanced access. Place two entrance markers, each two inches wide, on ground-level table edges.

**Check** — Roll D6; four or better brings the group on this turn.

**Result** — The group may activate together and must enter through one of the entrances. A crew member that never arrives does not participate. The enhanced text requires declaring group membership before battle but does not give subgroup capacities or whether separate arrival rolls are required.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Reserve pool](appendix-a-glossary.md#t.reserve_pool) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Round](appendix-a-glossary.md#t.round)

`m.territory_edge_reserve` · Source pp. 161

<a id="m.territory_challenge_override"></a>

#### Replace a challenge stake or select an ambush

**When** — When the holder receives a challenge.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Choice** — During claiming the challenged side may choose the stake instead of the challenger. During contesting, if the target is its own holding, it may try to choose an ambush.

**Check** — For the contest option test the roster commander’s reasoning.

**Result** — A pass permits substituting the ambush scenario for the ordinary roll, with the challenged side automatically attacking.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Commander](appendix-a-glossary.md#t.commander) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.territory_challenge_override` · Source pp. 161

<a id="m.territory_stake_override"></a>

#### Change the stake or substitute an ambush when challenged

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — In the claiming phase a challenged holder can choose the stake. In the contest phase, defending its own holding, it can test the commander’s reasoning to substitute an ambush as attacker.

| Field | Value |
| --- | --- |
| ordinary | special = rule = [Replace a challenge stake or select an ambush](03-campaigns.md#m.territory_challenge_override) |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Replace a challenge stake or select an ambush](03-campaigns.md#m.territory_challenge_override)

`m.territory_stake_override` · Source pp. 161

<a id="m.territory_supply_support"></a>

#### Recruit a supply support member

**When** — Apply each benefit in its own window while the side holds this asset.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The holding belongs to this side in the asset-control campaign.

**Result** — The controller may recruit one supply support member free using the general holding recruitment procedure.

| Field | Value |
| --- | --- |
| ordinary | recruit = kind = supply support · count = 1 |
| enhanced | ∅ |
| enhanced roster | — |


**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Override holding benefits by category](03-campaigns.md#m.holding_personalize) · [Receive a holding recruit](03-campaigns.md#m.holding_recruit)

`m.territory_supply_support` · Source pp. 161

**Procedures specified elsewhere**

[Assign a contested asset](03-campaigns.md#m.campaign_contested_stake) · [Impose an encounter-long penalty through a controlled asset](01-battle.md#m.holding_impose_impairment) · [Negotiate immediate return](03-campaigns.md#m.custody_exchange)

<a id="topic-162"></a>

## Alignment campaign foundation and cycles

Found each roster with 1,000 currency, record its classification and deal it two enterprises. For an ordinary deck, shuffle all clubs and hearts and reserve the undealt cards for expansion. Deal each enterprise as a distinct stake. The opening phase lasts up to three campaign weeks and can finish early when the pool empties. Discard unclaimed enterprises when expansion ends. The timetable places one week of downtime before a final contest of at least three weeks (pp. 162–168).

Classification controls ordinary market access, alliances and what a side can do with a captive. When a side changes class, deduct three standing, remove its old class benefits and determine its new benefits from the reduced score. Check restrictions on changing class for the chosen roster (pp. 163–168, 179).

### Specification

<a id="m.enterprise_initial_deal"></a>

#### Distribute two enterprises per side from the opening deck

**When** — At setup after fixing dates and founding all rosters.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The two-market campaign is in use.

**Choice** — Shuffle the twenty-six enterprise cards together. Without dedicated cards use clubs and hearts of a standard deck, with no wildcards.

**Result** — Deal two enterprises to each participant and record control. Keep undealt cards as the expansion pool. Six to ten sides are advised. For a larger campaign increase the supply, for example by doubling it to fifty-two physical cards. Any currently available roster may enter, subject to its own founding rules.

**Related rules** — [Side](appendix-a-glossary.md#t.side) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.enterprise_initial_deal` · Source pp. 162, 165

<a id="m.enterprise_stake_result"></a>

#### Award contested enterprise control after the result

**When** — After a contested battle.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The two-market campaign is in use.

**Result** — Award the nominated enterprise to the winner or leave it with a successful defending holder. An expansion draw leaves the stake unclaimed. A contest-phase draw leaves the old owner in control.

**Related rules** — [Reserve an unclaimed stake, issue another challenge or decline](03-campaigns.md#m.enterprise_challenge) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership)

`m.enterprise_stake_result` · Source pp. 162, 167, 168

<a id="m.enterprise_result_report"></a>

#### Maintain the enterprise-campaign results ledger

**When** — At founding and after each battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The two-market campaign is in use.

**Choice** — Report the results to the campaign manager.

**Result** — Record sides’ battle counts, current owners, pending contested unclaimed enterprises, enemy commander removals from the other classification, wealth and standing. At campaign end compare the listed distinctions and determine the classification result. On the roster record its identity, type, rating, class-marked standing, wealth, enterprises, reserve and one entry per member, expanding the sheet as needed.

**Related rules** — [Roster](appendix-a-glossary.md#t.roster) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Side classification](appendix-a-glossary.md#t.alignment_record)

`m.enterprise_result_report` · Source pp. 162, 164, 166, 168

<a id="m.enterprise_alignment"></a>

#### Record initial classification and permitted switches

**When** — At campaign founding and before any proposed change.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The two-market campaign is in use.

**Choice** — Declare one of the classifications allowed by the roster template. Enter it alongside the standing score.

**Result** — The six standard rosters and the hybrid roster on page 132 may start on either side and may switch. The rosters on pages 122 and 125 must start and stay in class two. The configurable roster on page 109 starts in class one and may switch. The patrol roster on page 113 must start and stay in class one.

**Related rules** — [Side classification](appendix-a-glossary.md#t.alignment_record) · [Change side classification](03-campaigns.md#m.campaign_class_switch)

`m.enterprise_alignment` · Source pp. 162, 163, 166

<a id="m.enterprise_roster_records"></a>

#### Initialize a two-market campaign roster and member cards

**When** — At campaign founding.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The two-market campaign is in use.

**Choice** — Choose an available roster and a permitted classification.

**Result** — Complete one card for each member. Record the roster identity, classification beside standing, its rating and wealth, controlled enterprises, reserve currency and spare items. Each member has a role, value, experience, advancement count, recovery flag, injuries and captor. Record one initial skill advancement for each commander and deputy. Start standing at one and keep it at least one. Extend the roster as necessary.

**Related rules** — [Record initial classification and permitted switches](03-campaigns.md#m.enterprise_alignment) · [Allocate founding funds](02-rosters.md#m.roster_budget) · [Compute roster rating and campaign wealth](03-campaigns.md#m.campaign_rating_wealth) · [Roster](appendix-a-glossary.md#t.roster)

`m.enterprise_roster_records` · Source pp. 162, 163, 166

<a id="m.enterprise_hire_class"></a>

#### Enforce classification when recruiting and fielding members

**When** — When hiring or fielding units.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The two-market campaign is in use.

**Choice** — Check class-specific recruitment and the member’s restricted marker.

**Result** — Restricted units may join and deploy only with class two. Class one can hire unmarked support, auxiliaries, contract units and named-profile contractors. Class two needs restricted support and auxiliaries. Its ordinary contractors acquire the marker automatically. Unique-profile contractors must already carry it. Class-two standard founding rosters cannot newly acquire their founding-specific heavy auxiliaries, companions or unique contractors. They may keep heavy auxiliaries and companions already owned.

**Related rules** — [Side classification](appendix-a-glossary.md#t.alignment_record) · [Support member](appendix-a-glossary.md#t.support_member) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Temporary hire](appendix-a-glossary.md#t.temporary_hire)

`m.enterprise_hire_class` · Source pp. 163

<a id="m.enterprise_class_rights"></a>

#### Apply class-specific market, alliance and custody rights

**When** — While a side has the indicated classification.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The two-market campaign is in use.

**Result** — Class one has ordinary access to the standard market, may form commercial alliances, and has no bounties on its members. It can claim a bounty on a class-two captive after a rescue opportunity. It may trade captives with class-one sides but cannot trade them back to class-two owners. Class two has ordinary access to the restricted market, may form alternative alliances and has bounties on all members. It may trade captives with either class. It cannot claim bounties but may dispose of captives, including an applicable special sacrifice, after a rescue opportunity. Cross-market visits use the restricted access check.

**Related rules** — [Apply market permissions](02-rosters.md#m.campaign_market_access) · [Check access to the other market](03-campaigns.md#m.market_cross_access) · [Redeem an opposing unit’s value](03-campaigns.md#m.market_class_bounty) · [External partnership](appendix-a-glossary.md#t.partnership) · [Custody record](appendix-a-glossary.md#t.custody_record)

`m.enterprise_class_rights` · Source pp. 163, 172, 179

<a id="m.market_custody_disposition"></a>

#### Resolve two-market options for a held unit

**When** — After an owner declines a rescue or a rescue attempt fails; redemption or disposal occurs in that battle’s post-battle sequence.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The unit remains held.

**Choice** — Keep holding it, arrange an owner return, choose a permitted third-party transfer, or use a classification-specific disposition.

**Result** — A classification-one holder may redeem a classification-two captive. A classification-two holder may dispose of or, where it has a sacrifice rule, sacrifice a captive of either class. A third party that can trade with the holder can receive custody by agreement after a failed rescue. A transfer to another holder keeps the unit unavailable to its owner.

**Exceptions and limits**

- The summary also allows a third-party trade after a declined rescue. The detailed transfer paragraph specifies a failed attempt. Record the chosen reading when there was only a decline. An eligible owner return by agreement remains available at any time. If still held, the owner may elect rescue at the next meeting.
- For two-market trades, a classification-one holder may trade captives with another classification-one side and may not trade a captive back to a classification-two owner. A classification-two holder can trade with either class. The receiving side must be eligible for the transfer.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Negotiate immediate return](03-campaigns.md#m.custody_exchange) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Redeem an opposing unit’s value](03-campaigns.md#m.market_class_bounty) · [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Two-market campaign](appendix-a-glossary.md#t.classification_series) · [Apply class-specific market, alliance and custody rights](03-campaigns.md#m.enterprise_class_rights)

`m.market_custody_disposition` · Source pp. 163, 172, 176, 179

<a id="m.campaign_class_switch"></a>

#### Change side classification

**When** — Between battles or when an incompatible objective is exposed  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Playing the two-market campaign with a template that permits switching.

**Choice** — A permitted voluntary switch can be declared to the organizer once per campaign.

**Result** — Update the recorded classification. Remove previously hired support members but retain combat auxiliaries. Immediately test any existing partnership with an additional +3.

**Exceptions and limits**

- A detected claim on an incompatible objective can force a switch. Some templates have a fixed classification.

**Related rules** — [Two market side](appendix-a-glossary.md#r.two_market_side) · [Resolve partnership strain](04-moderated-play.md#m.campaign_partner_test) · [Support member](appendix-a-glossary.md#t.support_member) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Recompute benefits on switching](03-campaigns.md#m.market_class_reset)

`m.campaign_class_switch` · Source pp. 163, 179

<a id="m.mission_conflict"></a>

#### Test a conflicting objective claim

**When** — At the second post-battle step of the two-market campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A claimed objective belongs to the other classification.

**Check** — For each mismatched claim roll the number of D6 given by its card. For classification one, add one die for each participating unit equipped with a restricted item of the illegal class.

**Result** — Any die showing 1 causes an immediate classification switch. If the roster cannot switch, lose five standing for each failed check.

| Field | Value |
| --- | --- |
| extra dice per participating restricted carrier in class one | 1 |
| failure face | 1 |
| fixed class loss per failed check | 5 |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Change side classification](03-campaigns.md#m.campaign_class_switch) · [Recompute benefits on switching](03-campaigns.md#m.market_class_reset) · [Side classification](appendix-a-glossary.md#t.alignment_record)

`m.mission_conflict` · Source pp. 163, 174, 175, 181

<a id="m.market_class_reset"></a>

#### Recompute benefits on switching

**When** — Immediately on changing classification  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A two-market side has changed classification.

**Result** — Deduct 3 standing, lose the old classification benefits and apply the new classification’s benefits at the updated score.

**Related rules** — [Change side classification](03-campaigns.md#m.campaign_class_switch) · [Two market side](appendix-a-glossary.md#r.two_market_side) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.market_class_reset` · Source pp. 163, 179

<a id="m.enterprise_combined_stakes"></a>

#### Choose a stake in an optionally combined campaign

**When** — When setting up the campaign and when issuing or accepting a challenge.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The two-market campaign is in use.

**Choice** — The moderator may allow both holdings and enterprises as stakes, tracking their owners separately.

**Result** — Ordinarily each battle for control has an enterprise stake. In a combined campaign a challenge may instead stake a territory. During expansion use an unclaimed asset. During the contest phase stake one owned by the challenged side. Award each asset’s own benefits. The moderator may award a thematic combination bonus, but the source sets no automatic bonus or amount.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership) · [Reserve an unclaimed stake, issue another challenge or decline](03-campaigns.md#m.enterprise_challenge) · [Territory](appendix-a-glossary.md#t.territory) · [Enterprise](appendix-a-glossary.md#t.enterprise)

`m.enterprise_combined_stakes` · Source pp. 162, 164, 167, 168

<a id="m.enterprise_phase_transition"></a>

#### Advance enterprise phases and discard unclaimed stakes

**When** — At a campaign-week boundary, or when the final unclaimed enterprise is taken during expansion.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The two-market campaign is in use.

**Result** — Schedule six active campaign weeks around one downtime week. A campaign week need not equal seven days; agree on its real duration and announce the dates. Expansion can end immediately on exhausting the pool and cannot exceed three campaign weeks. At its deadline remove remaining unclaimed enterprises. After one downtime week move to the contest phase for at least three campaign weeks. Use the campaign’s chosen ending date.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.enterprise_phase_transition` · Source pp. 165, 167, 168

<a id="m.enterprise_end_date"></a>

#### Close the finite two-market campaign and optionally extend its phases

**When** — When the allotted time for the final active phase runs out.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Close the campaign at the chosen deadline. Determine personal distinctions from the final results before totaling the classifications. To extend this format beyond its ordinary seven campaign weeks the organizers and participants may increase phase lengths.

**Exceptions and limits**

- The closing paragraph uses a phase name from the asset-control campaign. Use the two-market campaign’s scheduled final contest. The separate successor option uses a normally funded fresh roster with the indicated returning members.

| Field | Value |
| --- | --- |
| ordinary campaign weeks | 7 |
| ordinary phase lengths | 3, 1, 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Advance enterprise phases and discard unclaimed stakes](03-campaigns.md#m.enterprise_phase_transition) · [Assign five individual distinctions and tally the classifications](03-campaigns.md#m.enterprise_final_awards) · [Found a successor roster using selected prior members](03-campaigns.md#m.cycle_successor)

`m.enterprise_end_date` · Source pp. 165, 167, 180

<a id="m.enterprise_challenge"></a>

#### Reserve an unclaimed stake, issue another challenge or decline

**When** — During the active campaign weeks.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The two-market campaign is in use.

**Choice** — The challenger proposes a stake. In expansion the sides decide the unclaimed stake between them. In the contest phase the challenger names a holding of the respondent. A side can instead challenge the captor of its member for a rescue.

**Result** — The moderator sets a declared unclaimed stake aside until resolution. Each side may issue one challenge per week and may issue another with time left after all outstanding battles are played. Acceptance leads to battle. Declining ordinarily gives the challenger the stake. The second or any later challenge received in the same week may be declined without penalty if the recipient also issued a challenge of its own.

**Related rules** — [Choose a stake in an optionally combined campaign](03-campaigns.md#m.enterprise_combined_stakes) · [Award contested enterprise control after the result](03-campaigns.md#m.enterprise_stake_result) · [Custody record](appendix-a-glossary.md#t.custody_record)

`m.enterprise_challenge` · Source pp. 167, 168

<a id="m.enterprise_break_window"></a>

#### Resolve the phase-name conflict at downtime

**When** — During campaign downtime after the preceding battle’s settlement.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The two-market campaign is in use.

**Choice** — Record whether the campaign follows the printed phase sequence or the contradictory timing sentence.

**Result** — The phase sequence puts downtime after expansion, before the contest phase. The specific effects paragraph instead names the end of the contest phase. At the chosen window clear recovery, promote trainees with at least five advancements without changing value or characteristics, then spend a nonbankable 250 recruitment grant with optional reserve top-up. Optional moderator-run side battles follow these effects, yield experience and lasting injuries, and ordinarily give no income, standing or holdings. The moderator chooses a special reward for the victors.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Promote an experienced trainee](03-campaigns.md#m.campaign_certify_trainee) · [Spend the recruitment grant](03-campaigns.md#m.campaign_downtime_grant) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.enterprise_break_window` · Source pp. 167, 168

<a id="m.enterprise_battle_report"></a>

#### Report ordinary removals and separately tally opposing-class commanders

**When** — After completing the roster update, at step eight.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Report both participating sides, the winner or draw, any enterprise acquired, each side’s enemy removals and its final rating and wealth. The organizer also maintains battles, ownership, outstanding unclaimed nominations, standing and removals of enemy commanders from the other classification. Add the latter subset separately for the final distinction.

**Related rules** — [Maintain the enterprise-campaign results ledger](03-campaigns.md#m.enterprise_result_report) · [Assign five individual distinctions and tally the classifications](03-campaigns.md#m.enterprise_final_awards) · [Award contested enterprise control after the result](03-campaigns.md#m.enterprise_stake_result) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.enterprise_battle_report` · Source pp. 168, 178, 180

<a id="m.market_chosen_upgrade"></a>

#### Purchase a chosen improvement under the reset-based campaign rules

**When** — At pre-battle advancement in the two-market or faction-conflict campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The member is a commander, deputy, trainee or specialist with sufficient experience. A different profile can explicitly authorize a line member.

**Choice** — Choose an allowed rating improvement, skill acquisition or specialist promotion from the price table.

**Check** — For a random skill declare an eligible set, roll D6 and repeat for an owned or unusable result.

**Result** — Spend the listed experience and apply the improvement, add one to recorded advancements and add the listed amount to unit value and thus to the side rating. For a rating add two to the base experience price for every previous purchase of that same rating.

**Exceptions and limits**

- A trainee ignores the repeat surcharge. Apply the caps for the current profile type. Only a specialist can purchase promotion to deputy coupled with a random primary skill.
- Under the scarcity campaign, logistics slots two and six grant the corresponding salvage effects.

**Related rules** — [Apply an explicit line-member purchase permission](03-campaigns.md#m.qualified_line_purchase) · [Look up chosen advancement cost and value](03-campaigns.md#m.upgrade_price_table) · [Bound permanent improvements](03-campaigns.md#m.campaign_stat_caps) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Campaign unit balance](appendix-a-glossary.md#r.campaign_unit_balance) · [Two-market campaign](appendix-a-glossary.md#t.classification_series)

`m.market_chosen_upgrade` · Source pp. 94, 168, 169, 170, 204

**Procedures specified elsewhere**

[Allocate founding funds](02-rosters.md#m.roster_budget) · [Apply an explicit line-member purchase permission](03-campaigns.md#m.qualified_line_purchase) · [Assign five individual distinctions and tally the classifications](03-campaigns.md#m.enterprise_final_awards) · [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Award return-to-action experience](03-campaigns.md#m.campaign_experience_rally) · [Compute roster rating and campaign wealth](03-campaigns.md#m.campaign_rating_wealth) · [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Promote an experienced trainee](03-campaigns.md#m.campaign_certify_trainee) · [Resolve who may declare a side-objective claim](03-campaigns.md#m.enterprise_objective_claim) · [Run an optional battle after applying break effects](03-campaigns.md#m.campaign_downtime_battle) · [Spend the recruitment grant](03-campaigns.md#m.campaign_downtime_grant) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability)

<a id="topic-169"></a>

## Alignment campaign advancement, injury and capture

Use the advancement table for the member’s role. An ordinary line member who qualifies on six experience rolls 2D6 and resets the whole balance to zero. A member on eight therefore keeps zero in this campaign. Record injury effects separately from roster value. The floor can prevent further deterioration of a characteristic (pp. 169–171).

If only one side remains after wrap-up, add opposing removals and one per specialist contractor to 2D6. Custody succeeds on 11+. Draw from eligible opposing casualties after removing the critical-injury and immediate-death cards. Record the captor and offer the applicable rescue opportunity before a final disposition. Classification determines the available claims and trades (p. 172).

### Specification

<a id="m.line_upgrade_reset"></a>

#### Set the line member’s remaining experience

**When** — On reaching six experience in either the two-market or changing-resource campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The unit is a line member without specialist status.

**Check** — Roll the ordinary 2D6 line-member advancement table.

**Result** — Apply the rolled improvement and its value change, or promotion to specialist. Reset experience to zero.

**Exceptions and limits**

- In the asset-control version, the pre-battle procedure deducts six. A balance of eight would leave two under that version.

**Related rules** — [Resolve automatic line-member progress](03-campaigns.md#m.campaign_line_upgrade) · [Bound permanent improvements](03-campaigns.md#m.campaign_stat_caps) · [Two-market campaign](appendix-a-glossary.md#t.classification_series) · [Changing-resource campaign](appendix-a-glossary.md#t.scarcity_series) · [Retain line membership after specialist promotion](03-campaigns.md#m.specialist_access)

`m.line_upgrade_reset` · Source pp. 169, 170, 204, 205

<a id="m.market_injury_floors"></a>

#### Apply the injury floors without loss of unit value

**When** — Immediately after a lasting injury gives a permanent rating penalty.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The two-market or faction-conflict campaign injury procedure applies.

**Result** — Update the unit profile and record the injury in its roster entry. Increase accuracy or reflex success targets at most to 6+ and command, composure, resolve or reasoning targets at most to 12+. Movement allowance, strength, resistance, wound capacity and attack count have a minimum of one. Keep the unit value unchanged.

**Exceptions and limits**

- An affected statistic at its limit incurs no further penalty, but the unit still serves the injury absence.

**Related rules** — [Apply permanent statistic floors](03-campaigns.md#m.injury_persistent_bounds) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Two-market campaign](appendix-a-glossary.md#t.classification_series) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Attack count](appendix-a-glossary.md#t.attack_count)

`m.market_injury_floors` · Source pp. 171, 206

<a id="m.market_custody_check"></a>

#### Check two-market custody after a sole-side finish

**When** — At battle end after wrap-up casualties are known.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Only this side has units remaining on the battlefield.

**Check** — Add the two D6, one per opposing casualty including those from wrap-up, and one per eligible capture-bonus hire.

**Result** — On a total of at least eleven, draw one opposing casualty uniformly from the eligible pool and record it in custody.

**Exceptions and limits**

- A unit with any critical or immediate-death result is excluded from the pool. It still contributes to the check total. Nothing is captured with an empty pool. Item-specific binding can add candidates and modifiers.

**Related rules** — [Check for a captive](03-campaigns.md#m.custody_check) · [Resolve binding at battle end](01-battle.md#m.binding_wrap) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Custody parties](appendix-a-glossary.md#r.custody_parties)

`m.market_custody_check` · Source pp. 172

<a id="m.market_class_bounty"></a>

#### Redeem an opposing unit’s value

**When** — During the corresponding post-battle duty  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A classification-one side can claim for a classification-two opponent.

**Check** — For a qualifying death roll 2D6 per member.

**Result** — For each opposing immediate-death result in the preceding battle claim ten times the sum of 2D6 in currency. For an eligible captured unit claim its full value, inform the owner and delete its roster entry. At standing 10 increase a claim by half; at 20 double it.

**Exceptions and limits**

- For a captive, the owner must first have had the chance to rescue. Apply only the largest eligible increase.

**Related rules** — [Two market side](appendix-a-glossary.md#r.two_market_side) · [Custody parties](appendix-a-glossary.md#r.custody_parties) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Resolve two-market options for a held unit](03-campaigns.md#m.market_custody_disposition)

`m.market_class_bounty` · Source pp. 10, 172, 176, 179

**Procedures specified elsewhere**

[Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Add a purchase duty to ordinary post-battle actions](01-battle.md#m.skill_bonus_market_duty) · [Add a salvage duty in the late scarcity phase](01-battle.md#m.skill_bonus_salvage_duty) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) · [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Bound permanent improvements](03-campaigns.md#m.campaign_stat_caps) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Change the shot action class](01-battle.md#m.skill_repeat_shot) · [Change wielding capacity for a cumbersome item](01-battle.md#m.skill_heavy_grip) · [Choose between two persistent injury results](01-battle.md#m.skill_choose_finisher_injury) · [Close a declared withdrawal](03-campaigns.md#m.withdraw_close) · [Declare a whole-side withdrawal](03-campaigns.md#m.withdraw_declare) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Discount the measured width of a gap](01-battle.md#m.skill_reduce_gap_distance) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit) · [Earn income through an available roster member](01-battle.md#m.skill_available_member_income) · [Elect to fail a required side morale test](03-campaigns.md#m.withdraw_elect_failure) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Extend a repeated move](01-battle.md#m.skill_second_move) · [Fire before an enemy begins its charge](01-battle.md#m.skill_interrupt_charge_shot) · [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Grant or extend a group activation by rank](01-battle.md#m.skill_rank_group_activation) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Improve a prepared shot with a reasoning check](01-battle.md#m.skill_aim_reasoning) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Increase another unit’s experience award](01-battle.md#m.skill_nearby_experience) · [Increase group activation capacity](01-battle.md#m.skill_group_capacity) · [Increase movement after inflicting an unsaved wound](01-battle.md#m.skill_contact_speed_growth) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action) · [Interrupt after an enemy charge move](01-battle.md#m.skill_react_after_charge_move) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Look up chosen advancement cost and value](03-campaigns.md#m.upgrade_price_table) · [Look up the die face in a standard skill group](01-battle.md#m.skill_draw_outcomes) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Move twice the movement allowance and then attack](01-battle.md#m.skill_mobile_shot) · [Negotiate immediate return](03-campaigns.md#m.custody_exchange) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [Pass local panic checks in engagement](01-battle.md#m.skill_engaged_panic) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Purchase a chosen improvement under the reset-based campaign rules](03-campaigns.md#m.market_chosen_upgrade) · [Raise rare-item availability on a market visit](01-battle.md#m.skill_rare_visit_bonus) · [Rally nearby panicked allies](01-battle.md#m.skill_rally_nearby) · [Record a restraint in place of a finishing action](01-battle.md#m.skill_record_restraint) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) · [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Remove a prior minor injury after wounding](01-battle.md#m.skill_contact_minor_repair) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Replace engagement and cover penalties](01-battle.md#m.skill_cover_accuracy) · [Replace the contact attack pool with one attack](01-battle.md#m.skill_single_contact_strike) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Resolve two-market options for a held unit](03-campaigns.md#m.market_custody_disposition) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Resolve withdrawal from engagement](03-campaigns.md#m.withdraw_contact) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Retain line membership after specialist promotion](03-campaigns.md#m.specialist_access) · [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Signal a wider viewing arc](01-battle.md#m.signal_arc) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Trade charge accuracy for extra attacks](01-battle.md#m.skill_charge_variable_attacks) · [Use any eligible target without a priority check](01-battle.md#m.skill_ignore_target_priority)

<a id="topic-173"></a>

## Alignment campaign battle cycle, prizes and ending

Both participants follow these nine steps together. [Enterprise pre-battle sequence](#m.enterprise_pre_sequence "Book page") · Source pp. 167, 173–175, 181.

1. **Agree the stake.** In expansion agree an unclaimed enterprise. In the final contest the challenger names an enterprise the respondent holds. A rescue challenge bypasses ordinary stake selection. Only the captive is at stake, and refusal releases the captive. [Rescue challenge](#m.custody_rescue "Book page")
2. **Buy improvements, then hires.** Spend experience before recruiting temporary units. [Purchase order](#m.asset_buying_priority "Book page")
3. **Determine the encounter.** An accepted rescue uses the recovery encounter. Otherwise apply any encounter override or use the enterprise encounter table and settle board format and roles. [Enterprise encounter table](#m.enterprise_encounter_table "Book page")
4. **Draw secondary objectives.** Agree and record a visibility and claim ruling before the deal. Source p. 174 lets both players read each card and either player claim it. Source p. 181 directs players to read their own cards and names the drawer as claimant. Each participant draws three cards, reads them under the agreed ruling and leaves them face down. [Deal secondary objectives](#m.mission_deal "Book page")
5. **Set up the board.** Follow the encounter instructions and apply any board-setup effects on the objective cards.
6. **Select starting crews.** Use the encounter’s crew size and selection method.
7. **Announce battle benefits.** Declare each enterprise or standing benefit you will use. An undeclared benefit expires for this battle.
8. **Prepare tactical cards.** Use the encounter’s hand size and its draw or selection method.
9. **Deploy.** Place crews as the encounter directs, using the ordinary format rules where needed.

During play, claim an objective when its condition is met. A binding claim can trigger a classification check at settlement even if the claimant loses the encounter. [Resolve an objective claim](#m.enterprise_objective_claim "Book page")

Resolve wrap-up, classification checks, enterprise control, encounter rewards, enterprise income, individual duties, roster updates and reporting in that order. Recalculate standing benefits as thresholds change. For example, falling from ten standing to nine removes the ten-point class benefit while leaving the five-point benefit available (pp. 175–180).

### Specification

<a id="m.enterprise_pre_sequence"></a>

#### Run the nine pre-battle steps for an enterprise stake

**When** — Before an enterprise campaign battle, while both participants are present.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Resolve the challenge, spend experience then recruit temporary units, determine the encounter, draw side objectives, set up the board, select crews, declare battle benefits, prepare tactical cards and deploy, in that order. Use encounter-specific board, crew, card and deployment instructions with standard defaults where applicable. Resolve setup effects of the objective cards while building the board.

**Exceptions and limits**

- An accepted captive challenge uses the rescue encounter without an enterprise stake. A refused rescue releases the captive. The separately marked editorial ruling recalculates rating at the end of step two.

| Field | Value |
| --- | --- |
| order | challenge, advancements then hires, scenario, draw objectives, board, crew, announce benefits, cards, deploy |


**Related rules** — [Reserve an unclaimed stake, issue another challenge or decline](03-campaigns.md#m.enterprise_challenge) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Order improvements and temporary hires](03-campaigns.md#m.asset_buying_priority) · [Optionally refresh rating after improvements and hires](03-campaigns.md#m.asset_editorial_rating) · [Purchase a chosen improvement under the reset-based campaign rules](03-campaigns.md#m.market_chosen_upgrade) · [Roll for the two-market encounter](03-campaigns.md#m.enterprise_encounter_table) · [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Declare ownership and standing benefits for this battle](03-campaigns.md#m.enterprise_announce_benefits) · [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Deploy on opposite halves](06-encounters.md#m.deploy_halves) · [Deploy in opposing tile zones](06-encounters.md#m.tile_deploy)

`m.enterprise_pre_sequence` · Source pp. 167, 173, 174

<a id="m.enterprise_encounter_table"></a>

#### Roll for the two-market encounter

**When** — During the third pre-battle step when no exception determines the encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Check** — Sum two D6. In either chooser band roll off if the sides have equal numbers of enterprises.

**Result** — On 2–3 the side with more enterprises chooses. On 10–12 the side with fewer chooses. Counts tied at either extreme require a roll-off. For 4–5 use the open-board container raid or walled central ambush. For 6–7 use the open-board ambush or walled variable-objective encounter. For 8–9 use open-board opposing markers or walled guarded supplies. Apply board-format agreement and role assignment after selecting the result.

**Exceptions and limits**

- During expansion use the chooser to assign asymmetric roles, or the roll-off winner if nobody chose. During the final contest the challenger attacks, subject to the specified challenged-holder exception. A home-side advantage needs an encounter grant.

| Field | Value |
| --- | --- |
| outer bands | (2, 3, more enterprises), (10, 12, fewer enterprises) |
| middle bands | (min = 4 · max = 5 · open = scenario.container_raid · walled = scenario.central_ambush), (min = 6 · max = 7 · open = scenario.open_ambush · walled = scenario.variable_objective), (min = 8 · max = 9 · open = scenario.opposed_markers · walled = scenario.guarded_supplies) |


**Related rules** — [Agree on the board format or resolve a disagreement](03-campaigns.md#m.asset_board_choice) · [Assign attacking and defending sides by campaign phase](03-campaigns.md#m.asset_scenario_roles) · [Replace a challenge stake or select an ambush](03-campaigns.md#m.territory_challenge_override) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion) · [Improve home-side rallying](06-encounters.md#m.home_rally) · [Select the crews for a four-object raid](06-encounters.md#m.raid_initial_crews) · [Set up a five-tile cross and select crews](06-encounters.md#m.cross_ambush_setup) · [Grant a first-round activation lead](06-encounters.md#m.ambush_start) · [Choose and draw crews on a six-tile board](06-encounters.md#m.tile_raider_setup) · [Draw two crews and reserve the remaining units](06-encounters.md#m.border_crews) · [Prepare opposed crews on six tiles](06-encounters.md#m.guarded_setup)

`m.enterprise_encounter_table` · Source pp. 173, 331, 333, 336, 338, 339, 340

<a id="m.enterprise_objective_claim"></a>

#### Resolve who may declare a side-objective claim

**When** — At any point during the battle when an objective card’s criteria have been met.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Declare the claim by taking the card and identifying it as claimed. A claim is binding. For a qualifying claim by the other participant, apply the agreed source reading before assigning the reward.

**Exceptions and limits**

- The two passages disagree about a claim by the participant who did not draw the card.

| Field | Value |
| --- | --- |
| claim readings | either participant, drawer only |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Participant](appendix-a-glossary.md#t.participant)

`m.enterprise_objective_claim` · Source pp. 174, 181

<a id="m.mission_deal"></a>

#### Deal classified side objectives

**When** — At the fourth pre-battle step in the two-market campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Draw three objective cards per participant.

**Result** — Each participant draws three side-objective cards, reads the cards under the selected visibility interpretation, then leaves them face down beside the board. Apply board-setup effects at the board step. During the battle claim only when the relevant card condition is met. A declared claim cannot be withdrawn.

**Exceptions and limits**

- Page 174 directs both participants to read each card, while page 181 describes reading their own cards. Keep the chosen visibility interpretation explicit. Page 174 permits either participant to claim, while page 181 expressly names the drawer.
- Using other private-objective systems alongside these cards is discouraged.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Private objective](appendix-a-glossary.md#t.hidden_assignment) · [Two-market campaign](appendix-a-glossary.md#t.classification_series) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict)

`m.mission_deal` · Source pp. 174, 175, 181

<a id="m.enterprise_announce_benefits"></a>

#### Declare ownership and standing benefits for this battle

**When** — After selecting crews and before preparing tactical cards.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Announce each held-enterprise or standing-based benefit that will affect the coming battle. An undeclared benefit cannot be used during this game.

**Related rules** — [Determine cumulative benefits at all six standing bands](03-campaigns.md#m.enterprise_standing_benefits) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Run the nine pre-battle steps for an enterprise stake](03-campaigns.md#m.enterprise_pre_sequence)

`m.enterprise_announce_benefits` · Source pp. 174

<a id="m.enterprise_post_sequence"></a>

#### Run the eight two-market post-battle steps

**When** — After a battle in the two-market campaign, with both participants present.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Resolve end events, make classification checks, settle the enterprise stake, apply encounter rewards, collect enterprise income, perform individual duties, update the roster and report results. Resolve each stage before continuing to the next.

| Field | Value |
| --- | --- |
| order | end events, classification checks, stake, rewards, enterprise income, duties, update roster, report |


**Related rules** — [Resolve end events and use the two-market custody check](03-campaigns.md#m.enterprise_wrap_events) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Award contested enterprise control after the result](03-campaigns.md#m.enterprise_stake_result) · [Collect encounter rewards before enterprise income](03-campaigns.md#m.enterprise_scenario_rewards) · [Collect income from all currently controlled enterprises](03-campaigns.md#m.enterprise_income) · [Assign one eligible post-battle duty per senior member](03-campaigns.md#m.enterprise_duty_access) · [Run the five roster-update substeps in the two-market campaign](03-campaigns.md#m.enterprise_roster_sequence) · [Report ordinary removals and separately tally opposing-class commanders](03-campaigns.md#m.enterprise_battle_report)

`m.enterprise_post_sequence` · Source pp. 175, 176, 177, 178

<a id="m.enterprise_wrap_events"></a>

#### Resolve end events and use the two-market custody check

**When** — At post-battle step one.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Check each still-incapacitated unit for a new casualty and persistent injury, resolve the two-market custody check and all other applicable end-of-battle events. Clear the previous recovery flag for members who missed the battle, restoring eligibility for duties if no other restriction applies.

**Related rules** — [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Check two-market custody after a sole-side finish](03-campaigns.md#m.market_custody_check) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Assign one eligible post-battle duty per senior member](03-campaigns.md#m.enterprise_duty_access)

`m.enterprise_wrap_events` · Source pp. 171, 172, 175

<a id="m.enterprise_scenario_rewards"></a>

#### Collect encounter rewards before enterprise income

**When** — At post-battle step four.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Apply the encounter’s performance-dependent rewards. Put gained equipment in reserve and apply standing gains before losses, respecting the floor of one. Distribute the equipment during the roster-update distribution stage.

**Exceptions and limits**

- The rewards paragraph points to step six. The explicit ordered roster sequence instead assigns equipment distribution to step seven, substep D.

| Field | Value |
| --- | --- |
| reward step | 4 |
| printed distribution reference | 6 |
| detailed distribution step | 7D |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Run the five roster-update substeps in the two-market campaign](03-campaigns.md#m.enterprise_roster_sequence) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item)

`m.enterprise_scenario_rewards` · Source pp. 166, 175, 176, 177

<a id="m.enterprise_income"></a>

#### Collect income from all currently controlled enterprises

**When** — At post-battle step five, after settling the stake and receiving encounter rewards.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Resolve each income-granting enterprise currently held by the side. Add the total currency generated to that side’s reserve.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Award contested enterprise control after the result](03-campaigns.md#m.enterprise_stake_result)

`m.enterprise_income` · Source pp. 175

<a id="m.enterprise_duty_access"></a>

#### Assign one eligible post-battle duty per senior member

**When** — At post-battle step six.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Each eligible commander or deputy may perform one duty. Resolve duties sequentially in the controller’s chosen order. Available routes include the two market visits, eligible captive transactions and critical care. Additional duties may be granted by enterprise benefits or skills.

**Exceptions and limits**

- A member in custody or marked absent for injury cannot undertake a duty. Apply each route’s own eligibility, including a rescue opportunity before captive disposal and a qualifying critical injury in this battle for a medical escort.

| Field | Value |
| --- | --- |
| per eligible member | 1 |


**Related rules** — [Check access to the other market](03-campaigns.md#m.market_cross_access) · [Redeem an opposing unit’s value](03-campaigns.md#m.market_class_bounty) · [Resolve two-market options for a held unit](03-campaigns.md#m.market_custody_disposition) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Custody record](appendix-a-glossary.md#t.custody_record)

`m.enterprise_duty_access` · Source pp. 175, 176

<a id="m.market_two_channel_rare"></a>

#### Set rare availability for two markets

**When** — Once during the post-battle market visit  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Using the two-market campaign rare-item procedure.

**Check** — Sum 2D6, +2 for a commander on regular market duty, +1 per deputy on that duty, +1 per full 10 standing and applicable special modifiers. Subtract 2 for classification two using the primary market, or 1 for classification one using the secondary market.

**Result** — Items with rarity at most the modified total may be bought at the visited market and added to reserve.

**Exceptions and limits**

- The general duty description on page 175 also says secondary-market duty aids rare and restricted goods. The specific rare-item formula on page 177 counts regular duties.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Market entry](appendix-a-glossary.md#t.market_offer) · [Check access to the other market](03-campaigns.md#m.market_cross_access) · [Determine rare purchase ceiling](03-campaigns.md#m.campaign_availability) · [Two market side](appendix-a-glossary.md#r.two_market_side)

`m.market_two_channel_rare` · Source pp. 175, 176, 177

<a id="m.market_cross_access"></a>

#### Check access to the other market

**When** — When declaring market duty  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A commander or deputy seeks the market restricted by its side’s classification.

**Check** — Use reasoning for a classification-one unit visiting the secondary market. Use composure for classification two visiting the primary market.

**Result** — Permission to purchase there requires a successful check. Failing that duty check does not grant access.

**Related rules** — [Apply market permissions](02-rosters.md#m.campaign_market_access) · [Two market side](appendix-a-glossary.md#r.two_market_side) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty)

`m.market_cross_access` · Source pp. 163, 175, 176

<a id="m.enterprise_roster_sequence"></a>

#### Run the five roster-update substeps in the two-market campaign

**When** — At post-battle step seven, after duties and before reporting.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Remove dead or retiring members and settle succession, visit the markets, receive enterprise-granted recruits or equipment, distribute eligible equipment, then recalculate the roster rating. Use the earlier rating until this last substep. Record one member with multiple configurations at its highest single card value.

**Exceptions and limits**

- Page 166’s total rating instruction and page 178’s per-member recorded cost can yield different totals across alternate sets. Record the selected accounting interpretation.

| Field | Value |
| --- | --- |
| order | remove or retire, market, noncash benefits, allocate equipment, update rating |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery) · [Promote a replacement when a commander dies or retires](03-campaigns.md#m.asset_command_succession) · [Visit both markets during a two-market roster update](03-campaigns.md#m.enterprise_market_visit) · [Collect qualifying noncash holding grants](03-campaigns.md#m.asset_noncash_benefits) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Validate carried items](02-rosters.md#m.roster_slot_budget) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Maintain alternative equipment sets for one roster entry](03-campaigns.md#m.asset_parallel_cards) · [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set) · [Retain the prior rating until the final roster-update stage](03-campaigns.md#m.asset_freeze_rating)

`m.enterprise_roster_sequence` · Source pp. 166, 176, 177, 178

<a id="m.enterprise_market_visit"></a>

#### Visit both markets during a two-market roster update

**When** — During substep B of the post-battle roster update.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — In any order, repeat permitted transactions as funds and composition allow. Hire from the roster list at founding prices with no new equipment in that transaction. Support hires require sufficient standing. Sell eligible reserve equipment for value less D6×10, minimum five. Buy listed or common primary-market items at the listed price. Rare availability and restricted availability each have their own once-per-visit search. Add acquisitions and proceeds to reserve, deduct expenditures and apply each required access check.

**Exceptions and limits**

- Enterprise-granted equipment cannot be sold. A composition deficit can restrict further hires to ordinary line members until the required ratio is restored.

| Field | Value |
| --- | --- |
| rare searches per visit | 1 |
| restricted searches per visit | 1 |
| ordinary sale deduction | 10*D6 |
| ordinary sale floor | 5 |


**Related rules** — [Check access to the other market](03-campaigns.md#m.market_cross_access) · [Set rare availability for two markets](03-campaigns.md#m.market_two_channel_rare) · [Set restricted-item availability](03-campaigns.md#m.market_secondary_restricted) · [Purchase list or common equipment](03-campaigns.md#m.market_common_purchase) · [Sell a reserve item](03-campaigns.md#m.campaign_resale) · [Validate core membership](02-rosters.md#m.roster_line_ratio) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Enforce classification when recruiting and fielding members](03-campaigns.md#m.enterprise_hire_class)

`m.enterprise_market_visit` · Source pp. 175, 176, 177

<a id="m.market_secondary_restricted"></a>

#### Set restricted-item availability

**When** — Once during the secondary-market visit  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Using the two-market campaign restricted-item procedure.

**Check** — Sum 2D6, +2 for a commander on secondary-market duty, +1 per deputy on that duty, +1 per full 10 standing and applicable special modifiers. Subtract 2 for classification one.

**Result** — Permit purchases with restricted-item rating at most the modified total.

**Related rules** — [Market entry](appendix-a-glossary.md#t.market_offer) · [Check access to the other market](03-campaigns.md#m.market_cross_access) · [Two market side](appendix-a-glossary.md#r.two_market_side)

`m.market_secondary_restricted` · Source pp. 177

<a id="m.enterprise_standing_benefits"></a>

#### Determine cumulative benefits at all six standing bands

**When** — Whenever standing or classification changes, and at the pre-battle hiring stage.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — At standing one, class two gains ordinary secondary-market access and class one may claim bounties on class-two enemies. At five each may immediately recruit one specified support member for free. At ten class two discounts secondary-market items by ten percent and class one raises its eligible claims by half. From fifteen, in each pre-battle sequence class two may hire up to two ordinary class-two external units free and class one may hire one claim specialist free. At twenty replace the discount by 25% or the increase by 100%. At twenty-five each side may immediately gain one further specified free support member. Benefits accumulate while their thresholds remain satisfied.

**Exceptions and limits**

- A side immediately loses a threshold benefit it no longer qualifies for, including a member granted at that threshold. Percent increases and discounts take only the best rate.

| Field | Value |
| --- | --- |
| thresholds | 1, 5, 10, 15, 20, 25 |
| class one support | 5 = public claim support · 25 = partnership support |
| class two support | 5 = restricted resale support · 25 = market proxy support |
| class one temporary limit | 1 |
| class two temporary limit | 2 |


**Related rules** — [Apply classification purchase discounts](03-campaigns.md#m.market_standing_discount) · [Redeem an opposing unit’s value](03-campaigns.md#m.market_class_bounty) · [Recompute benefits on switching](03-campaigns.md#m.market_class_reset) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Apply class-specific market, alliance and custody rights](03-campaigns.md#m.enterprise_class_rights)

`m.enterprise_standing_benefits` · Source pp. 163, 179, 245, 246, 247

<a id="m.market_standing_discount"></a>

#### Apply classification purchase discounts

**When** — When buying at the secondary market  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The purchaser has classification two and sufficient standing.

**Result** — At standing 10 apply a 10% discount. At 20 apply a 25% discount instead. Round the discounted price down to a multiple of five.

**Exceptions and limits**

- Use only the best eligible discount. Benefits whose thresholds are no longer met are lost if standing falls.

**Related rules** — [Two market side](appendix-a-glossary.md#r.two_market_side) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Market entry](appendix-a-glossary.md#t.market_offer)

`m.market_standing_discount` · Source pp. 179

<a id="m.enterprise_final_awards"></a>

#### Assign five individual distinctions and tally the classifications

**When** — After the scheduled final phase, once all battle reports are complete.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the two-market campaign.

**Result** — Compare five measures independently. Award each to its sole highest side. A tied measure earns no distinction, and one side may earn several. Each earned distinction adds one point to its winner’s classification. The classification with more points prevails.

**Exceptions and limits**

- The source has no classification tie-break. Retain equal scores and leave the classification winner unresolved.

| Field | Value |
| --- | --- |
| categories | enterprises, other class commander removals, wealth, battles, standing |
| points per award | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Maintain the enterprise-campaign results ledger](03-campaigns.md#m.enterprise_result_report) · [Report ordinary removals and separately tally opposing-class commanders](03-campaigns.md#m.enterprise_battle_report) · [Close the finite two-market campaign and optionally extend its phases](03-campaigns.md#m.enterprise_end_date) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.enterprise_final_awards` · Source pp. 168, 180

**Procedures specified elsewhere**

[Allocate tactical cards](06-encounters.md#m.card_hand) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Award contested enterprise control after the result](03-campaigns.md#m.enterprise_stake_result) · [Build the tactical deck](06-encounters.md#m.card_deck) · [Change side classification](03-campaigns.md#m.campaign_class_switch) · [Check two-market custody after a sole-side finish](03-campaigns.md#m.market_custody_check) · [Choose a crew](06-encounters.md#m.crew_choose) · [Close the finite two-market campaign and optionally extend its phases](03-campaigns.md#m.enterprise_end_date) · [Draw a crew](06-encounters.md#m.crew_sample) · [Found a successor roster using selected prior members](03-campaigns.md#m.cycle_successor) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Maintain alternative equipment sets for one roster entry](03-campaigns.md#m.asset_parallel_cards) · [Order improvements and temporary hires](03-campaigns.md#m.asset_buying_priority) · [Promote a replacement when a commander dies or retires](03-campaigns.md#m.asset_command_succession) · [Purchase list or common equipment](03-campaigns.md#m.market_common_purchase) · [Recompute benefits on switching](03-campaigns.md#m.market_class_reset) · [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery) · [Redeem an opposing unit’s value](03-campaigns.md#m.market_class_bounty) · [Replace a challenge stake or select an ambush](03-campaigns.md#m.territory_challenge_override) · [Report ordinary removals and separately tally opposing-class commanders](03-campaigns.md#m.enterprise_battle_report) · [Reserve an unclaimed stake, issue another challenge or decline](03-campaigns.md#m.enterprise_challenge) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Resolve two-market options for a held unit](03-campaigns.md#m.market_custody_disposition) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set) · [Sell a reserve item](03-campaigns.md#m.campaign_resale) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Use the home-side side morale die](06-encounters.md#m.home_cohesion)

<a id="topic-181"></a>

## Secondary missions and controlled enterprises

Use diamonds and spades for the 26 secondary objectives. Clubs and hearts identify the 26 enterprises. Each objective specifies a trigger, reward, classification and number of dice for a conflicting claim. A claim is irreversible. For each claimed objective from the other class, roll its conflict dice in settlement. A class-one side adds one die per participating unit carrying an illegal item. Any 1 fails the check (pp. 175, 181–186).

Record an enterprise’s controlling side and the other enterprises it currently controls. Count the links required by that enterprise’s entry when determining the active benefit. Check each income, recruitment, equipment and special entry separately. Two entries on p. 194 omit the link threshold for enhanced service. Their individual rules retain that uncertainty (pp. 187–194).

### Specification

<a id="m.mission_deck_key"></a>

#### Map an ordinary playing-card deck to classed assignments

**When** — When preparing assignments for a two-market battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Use dedicated assignment cards or an ordinary pack.

**Result** — For an ordinary pack keep the thirteen diamonds and thirteen spades only. Use each suit and rank to look up its assignment, keeping aces low and indexing jack, queen and king as 11, 12 and 13. Either roster classification can claim cards from either suit. For a claimed card from the opposite class, use the listed base dice in the post-battle conflict check.

**cards**

| Entry | Suit | Rank | Rule | Classification | Conflict d6 |
| --- | --- | --- | --- | --- | --- |
| 1 | diamonds | 1 | [Count repeated actions in an enemy zone](01-battle.md#m.mission_visit_counter) | 2 | 1 |
| 2 | diamonds | 2 | [Count repeated actions in an enemy zone](01-battle.md#m.mission_visit_counter) | 2 | 1 |
| 3 | diamonds | 3 | [Place a delayed hazard in the opposing start zone](03-campaigns.md#m.mission_zone_hazard) | 2 | 2 |
| 4 | diamonds | 4 | [Complete a carrier-specific objective at the board centre](01-battle.md#m.mission_centre_charge) | 2 | 3 |
| 5 | diamonds | 5 | [Remove the opposing command group](03-campaigns.md#m.mission_remove_seniors) | 2 | 2 |
| 6 | diamonds | 6 | [Clear the opponent’s deployment zone](03-campaigns.md#m.mission_empty_enemy_zone) | 2 | 2 |
| 7 | diamonds | 7 | [Claim a contact objective in place of attacking](01-battle.md#m.mission_contact_collection) | 2 | 1 |
| 8 | diamonds | 8 | [Temporarily transfer a random crew member to the opponent](03-campaigns.md#m.mission_crew_reversal) | 2 | 2 |
| 9 | diamonds | 9 | [Restrict an opposing senior unit’s activation](03-campaigns.md#m.mission_isolated_senior) | 2 | 2 |
| 10 | diamonds | 10 | [Ignore minor injuries after declaration](03-campaigns.md#m.mission_ignore_minor_injury) | 2 | 3 |
| 11 | diamonds | 11 | [Return a deceased roster member](03-campaigns.md#m.mission_return_member) | 2 | 4 |
| 12 | diamonds | 12 | [Apply three temporary ability doses and gain stock](03-campaigns.md#m.mission_crew_doses) | 2 | 2 |
| 13 | diamonds | 13 | [Accumulate successful site interactions](01-battle.md#m.site_interact) | 2 | 2 |
| 14 | spades | 1 | [Record a claim beside a disabled opponent](01-battle.md#m.mission_place_evidence) | 1 | 2 |
| 15 | spades | 2 | [Offer an externally funded concession](03-campaigns.md#m.mission_sponsored_concession) | 1 | 1 |
| 16 | spades | 3 | [Count contact-trait casualties](03-campaigns.md#m.mission_contact_removals) | 1 | 2 |
| 17 | spades | 4 | [Keep an eligible feature clear of enemies](03-campaigns.md#m.mission_clear_feature) | 1 | 2 |
| 18 | spades | 5 | [Count six opposing casualties from attacks](03-campaigns.md#m.mission_six_removals) | 1 | 2 |
| 19 | spades | 6 | [Occupy the opposing deployment zone](03-campaigns.md#m.mission_zone_presence) | 1 | 2 |
| 20 | spades | 7 | [Earn standing for opposing senior casualties](03-campaigns.md#m.mission_rank_reward) | 1 | 2 |
| 21 | spades | 8 | [Follow a designated opponent](01-battle.md#m.mission_shadow_target) | 1 | 3 |
| 22 | spades | 9 | [Remove the opposing command group](03-campaigns.md#m.mission_remove_seniors) | 1 | 4 |
| 23 | spades | 10 | [Record an opposing commander and extract the recorder](01-battle.md#m.mission_record_commander) | 1 | 1 |
| 24 | spades | 11 | [Exit a designated crew member from the opposing zone](03-campaigns.md#m.mission_courier_exit) | 1 | 1 |
| 25 | spades | 12 | [Claim currency for opposing casualties](03-campaigns.md#m.mission_casualty_currency) | 1 | 4 |
| 26 | spades | 13 | [Recover a temporarily transferred opposing unit](03-campaigns.md#m.mission_extract_reversal) | 1 | 3 |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Count repeated actions in an enemy zone](01-battle.md#m.mission_visit_counter) · [Place a delayed hazard in the opposing start zone](03-campaigns.md#m.mission_zone_hazard) · [Complete a carrier-specific objective at the board centre](01-battle.md#m.mission_centre_charge) · [Remove the opposing command group](03-campaigns.md#m.mission_remove_seniors) · [Clear the opponent’s deployment zone](03-campaigns.md#m.mission_empty_enemy_zone) · [Claim a contact objective in place of attacking](01-battle.md#m.mission_contact_collection) · [Temporarily transfer a random crew member to the opponent](03-campaigns.md#m.mission_crew_reversal) · [Restrict an opposing senior unit’s activation](03-campaigns.md#m.mission_isolated_senior) · [Ignore minor injuries after declaration](03-campaigns.md#m.mission_ignore_minor_injury) · [Return a deceased roster member](03-campaigns.md#m.mission_return_member) · [Apply three temporary ability doses and gain stock](03-campaigns.md#m.mission_crew_doses) · [Accumulate successful site interactions](01-battle.md#m.site_interact) · [Record a claim beside a disabled opponent](01-battle.md#m.mission_place_evidence) · [Offer an externally funded concession](03-campaigns.md#m.mission_sponsored_concession) · [Count contact-trait casualties](03-campaigns.md#m.mission_contact_removals) · [Keep an eligible feature clear of enemies](03-campaigns.md#m.mission_clear_feature) · [Count six opposing casualties from attacks](03-campaigns.md#m.mission_six_removals) · [Occupy the opposing deployment zone](03-campaigns.md#m.mission_zone_presence) · [Earn standing for opposing senior casualties](03-campaigns.md#m.mission_rank_reward) · [Follow a designated opponent](01-battle.md#m.mission_shadow_target) · [Record an opposing commander and extract the recorder](01-battle.md#m.mission_record_commander) · [Exit a designated crew member from the opposing zone](03-campaigns.md#m.mission_courier_exit) · [Claim currency for opposing casualties](03-campaigns.md#m.mission_casualty_currency) · [Recover a temporarily transferred opposing unit](03-campaigns.md#m.mission_extract_reversal)

`m.mission_deck_key` · Source pp. 181, 182, 183, 184, 185, 186

<a id="m.mission_zone_hazard"></a>

#### Place a delayed hazard in the opposing start zone

**When** — When a crew member reaches the opposing deployment zone and acts.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side holds this assignment.

**Choice** — Take the once-per-activation action to place one hazard marker in contact with the acting unit.

**Result** — Count completed uses across the side. At two uses the side may claim two standing. At four it may claim three standing instead. Each placed marker begins affecting movement next round.

**Exceptions and limits**

- The two awards are alternative values of one card. A declared claim cannot be withdrawn.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 3 · classification = 2 · conflict d6 = 2 · page = 182) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Apply a delayed marker hit on movement](03-campaigns.md#m.mission_zone_hazard_hit) · [Once-per-activation action](appendix-a-glossary.md#t.once_action)

`m.mission_zone_hazard` · Source pp. 182

<a id="m.mission_zone_hazard_hit"></a>

#### Apply a delayed marker hit on movement

**When** — When a unit moves during a round later than marker placement.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Its path comes within three inches of the marker.

**Result** — Give the moving unit one automatic strength-three hit with zero penetration and one damage. The moving unit can be on either side.

**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Place a delayed hazard in the opposing start zone](03-campaigns.md#m.mission_zone_hazard) · [Compare impact strength and resistance](01-battle.md#m.impact_wound)

`m.mission_zone_hazard_hit` · Source pp. 182

<a id="m.mission_remove_seniors"></a>

#### Remove the opposing command group

**When** — Evaluate at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side has taken the opposing commander and every opposing deputy who participated out as casualties.

**Result** — On claim gain four standing and reduce the opponent’s standing by two.

**Exceptions and limits**

- The class-one card can only be claimed against a class-two side. Against class one its holder may instead discard it and draw a replacement. The class-two card supplies neither restriction nor replacement.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 5 · classification = 2 · conflict d6 = 2 · page = 182), (suit = spades · rank = 9 · classification = 1 · conflict d6 = 4 · page = 186) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.mission_remove_seniors` · Source pp. 182, 186

<a id="m.mission_empty_enemy_zone"></a>

#### Clear the opponent’s deployment zone

**When** — At battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — No opposing unit remains in its own deployment zone.

**Result** — The holder may claim 200 currency.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 6 · classification = 2 · conflict d6 = 2 · page = 183) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Currency](appendix-a-glossary.md#t.currency)

`m.mission_empty_enemy_zone` · Source pp. 183

<a id="m.mission_crew_reversal"></a>

#### Temporarily transfer a random crew member to the opponent

**When** — At the start of round three after priority and before readiness.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The selected unit is a member of the holder’s crew other than the commander or a deputy.

**Check** — Draw one eligible member at random.

**Result** — The selected piece changes sides until this battle ends. If a member of the original side takes it out after the switch, the holder may claim 150 currency. If the substitute becomes a casualty, skip the lasting injury roll for the original roster member.

**Exceptions and limits**

- The source gives no substitute draw when all members of the crew have excluded ranks.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 8 · classification = 2 · conflict d6 = 2 · page = 183) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.mission_crew_reversal` · Source pp. 183

<a id="m.mission_isolated_senior"></a>

#### Restrict an opposing senior unit’s activation

**When** — Select an opposing commander or deputy taking part in the battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Designate one such unit.

**Result** — The chosen opposing unit loses the ability to initiate group activations for the rest of the battle. The holder may claim three standing at battle end if that unit personally caused at least three enemy casualty removals and was never itself removed as a casualty. Give the chosen unit the skill that requires an enemy to check resolve before charging it.

**Exceptions and limits**

- The printed condition does not expressly identify whose enemies count. Supply the personal casualty count for the reading in use. A flight exit is not by itself a casualty.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 9 · classification = 2 · conflict d6 = 2 · page = 183) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy)

`m.mission_isolated_senior` · Source pp. 183

<a id="m.mission_ignore_minor_injury"></a>

#### Ignore minor injuries after declaration

**When** — During the readiness step of any priority phase.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Announce use of the assignment.

**Result** — Claim immediately. All friendly units ignore minor-injury effects for the rest of this battle and may immediately discard minor injuries already suffered.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 10 · classification = 2 · conflict d6 = 3 · page = 183) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Minor injury](appendix-a-glossary.md#t.minor_injury)

`m.mission_ignore_minor_injury` · Source pp. 183

<a id="m.mission_return_member"></a>

#### Return a deceased roster member

**When** — Declare during wrap-up. Resolve the reward in post-battle step six.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Optionally choose one member of your side who died during this campaign.

**Result** — Restore that member and its original equipment to the roster. Reduce resistance by one. Give it the skill requiring an enemy resolve check before charging it, if it does not already have it.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 11 · classification = 2 · conflict d6 = 4 · page = 184) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resistance](appendix-a-glossary.md#t.resistance) · [Roster](appendix-a-glossary.md#t.roster)

`m.mission_return_member` · Source pp. 184

<a id="m.mission_crew_doses"></a>

#### Apply three temporary ability doses and gain stock

**When** — Declare during any readiness step. Add stock in the second post-battle step.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Select three members of the current crew.

**Check** — Roll D6 for the amount added to inventory.

**Result** — Treat each selected member as immediately using one temporary-ability dose. Apply each member’s normal dose procedure. Add the die result plus one doses to reserve inventory at the later step.

**Exceptions and limits**

- If the crew contains fewer than three members, the text provides no reduced selection.

| Field | Value |
| --- | --- |
| assignment cards | (suit = diamonds · rank = 12 · classification = 2 · conflict d6 = 2 · page = 184) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Draw a temporary ability and test for instability](01-battle.md#m.consumable_draw_ability) · [Resolve the permanent effects of the temporary-ability charge](01-battle.md#m.consumable_ability_aftermath)

`m.mission_crew_doses` · Source pp. 80, 184

<a id="m.mission_sponsored_concession"></a>

#### Offer an externally funded concession

**When** — During any readiness step.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Offer the opponent 250 currency from an external source. The opponent may accept.

**Result** — On acceptance the opponent receives the payment and immediately forfeits the battle to the holder. The holder claims four standing. Do not deduct any payment from its income or wealth.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 2 · classification = 1 · conflict d6 = 1 · page = 184) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Currency](appendix-a-glossary.md#t.currency) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.mission_sponsored_concession` · Source pp. 184

<a id="m.mission_contact_removals"></a>

#### Count contact-trait casualties

**When** — During the battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Your side has taken at least three enemies out in contact combat using an item with the contact trait.

**Result** — The side may claim two standing.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 3 · classification = 1 · conflict d6 = 2 · page = 185) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Resolve a contact attack and its replies in order](01-battle.md#m.contact_sequence)

`m.mission_contact_removals` · Source pp. 185

<a id="m.mission_clear_feature"></a>

#### Keep an eligible feature clear of enemies

**When** — Nominate a terrain feature, then assess control at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The chosen feature lies at least twelve inches from your deployment zone.

**Choice** — Choose either two standing or one currently unclaimed enterprise.

**Result** — If there are no opposing units within six inches of the feature at battle end, claim the chosen reward.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 4 · classification = 1 · conflict d6 = 2 · page = 185) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Terrain piece](appendix-a-glossary.md#t.terrain_piece) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.mission_clear_feature` · Source pp. 185

<a id="m.mission_six_removals"></a>

#### Count six opposing casualties from attacks

**When** — During the battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Your side has taken six or more opposing units out, by ranged attacks or in contact combat.

**Result** — The side may claim four standing.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 5 · classification = 1 · conflict d6 = 2 · page = 185) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Resolve a contact attack and its replies in order](01-battle.md#m.contact_sequence) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

`m.mission_six_removals` · Source pp. 185

<a id="m.mission_zone_presence"></a>

#### Occupy the opposing deployment zone

**When** — At battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — At least four of your units in the opponent’s deployment zone are upright and either free or engaged.

**Result** — The side may claim 150 currency.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 6 · classification = 1 · conflict d6 = 2 · page = 185) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Upright and engaged](appendix-a-glossary.md#t.upright_engaged) · [Currency](appendix-a-glossary.md#t.currency)

`m.mission_zone_presence` · Source pp. 185

<a id="m.mission_rank_reward"></a>

#### Earn standing for opposing senior casualties

**When** — At battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Your side has taken the opposing commander or at least one opposing deputy out.

**Result** — Announce the claim. Add two standing for the commander and one per deputy taken out by the side.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 7 · classification = 1 · conflict d6 = 2 · page = 185) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.mission_rank_reward` · Source pp. 185

<a id="m.mission_courier_exit"></a>

#### Exit a designated crew member from the opposing zone

**When** — Choose one member of your crew, then assess at the end of any round.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — If that member is within the opposing deployment zone, elect to remove it.

**Result** — The exit causes no casualty. The holder may claim two standing.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 11 · classification = 1 · conflict d6 = 1 · page = 186) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Scenario exit](appendix-a-glossary.md#t.battlefield_exit) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.mission_courier_exit` · Source pp. 186

<a id="m.mission_casualty_currency"></a>

#### Claim currency for opposing casualties

**When** — At post-battle wrap-up.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The opposing side has classification two and at least one opposing unit was taken out.

**Result** — Claim 50 currency for each opposing casualty.

**Exceptions and limits**

- If facing classification one, the holder may discard and redraw.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 12 · classification = 1 · conflict d6 = 4 · page = 186) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Currency](appendix-a-glossary.md#t.currency) · [Two-market campaign](appendix-a-glossary.md#t.classification_series)

`m.mission_casualty_currency` · Source pp. 186

<a id="m.mission_extract_reversal"></a>

#### Recover a temporarily transferred opposing unit

**When** — When resolving the assignment’s selection, and again at battle end.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Draw one opposing crew member at random, excluding commander and deputies.

**Result** — Treat that unit as friendly for the rest of the battle. If it is upright and free inside your deployment zone at battle end, you may claim 150 currency. If the substitute becomes a casualty, its original roster member makes no lasting injury roll.

**Exceptions and limits**

- The card gives no specific reveal phase or fallback for an empty eligible pool.

| Field | Value |
| --- | --- |
| assignment cards | (suit = spades · rank = 13 · classification = 1 · conflict d6 = 3 · page = 186) |


**Related rules** — [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Upright and free](appendix-a-glossary.md#t.upright_free) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

`m.mission_extract_reversal` · Source pp. 186

<a id="m.enterprise_link_effects"></a>

#### Select active enterprise benefits

**When** — During control of an enterprise.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Count its specified links among controlled enterprises. Add eligible benefits at each threshold. Use only the highest available income, with individual exceptions specified by the card. Apply affiliation conversion, dormancy and exclusive partnership restrictions before collecting. Exclusive partnership contracts can instead provide the corresponding delegation under the card’s classification conditions.

**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Apply class-specific market, alliance and custody rights](03-campaigns.md#m.enterprise_class_rights) · [Receive a holding recruit](03-campaigns.md#m.holding_recruit) · [Holding bonus link](appendix-a-glossary.md#r.holding_bonus_link) · [Enterprise](appendix-a-glossary.md#t.enterprise)

`m.enterprise_link_effects` · Source pp. 187, 188, 189, 190, 191, 192, 193, 194

<a id="m.enterprise_link_income"></a>

#### Collect the applicable enterprise income

**When** — In post-battle income, starting with the battle that awarded control.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Check** — Roll the active pool, adding the specified pips before multiplying by ten.

**Result** — Collect only the highest eligible income tier. Suppress victory-dependent income after a loss or draw. The auction cancels on any duplicate. Exclusive partnerships count other controlled enterprises when modifying their roll.

**Related rules** — [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Pay controlled income](03-campaigns.md#m.campaign_holding_income)

`m.enterprise_link_income` · Source pp. 187, 188, 189, 190, 191, 192, 193, 194

<a id="m.enterprise_card_h1"></a>

#### Chemical supplies

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Treat the synthesis aid, medical kit, temporary physical booster and all gas- or toxin-property items that are weapons as common. Income is ten times one, two or three dice according to linked control.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 1 |
| links | h2, h3 |
| income d6 by link count | 1, 2, 3 |
| base | common items = synthesis aid, medical kit, physical booster · common weapon properties = gas, toxin |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Outside distribution](03-campaigns.md#m.enterprise_card_h2) · [Dose production](03-campaigns.md#m.enterprise_card_h3)

`m.enterprise_card_h1` · Source pp. 187, 188

<a id="m.linked_income"></a>

#### Resolve linked holdings income

**When** — At income collection in the two-market campaign.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Control an income-generating holding whose profile lists two linked holdings.

**Check** — For the escalating-income profile roll one, two or three D6 with zero, one or two controlled links respectively.

**Result** — For that profile add ten times the sum to reserve. Use the tier for the number of links currently held. Other profiles can assign different dice to the same link counts.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Two-market campaign](appendix-a-glossary.md#t.classification_series) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Holding bonus link](appendix-a-glossary.md#r.holding_bonus_link)

`m.linked_income` · Source pp. 187, 188

<a id="m.enterprise_card_h2"></a>

#### Outside distribution

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Receive ten currency per pip on one die, adding one die for each controlled link.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 2 |
| links | h3, h4 |
| income d6 by link count | 1, 2, 3 |
| base | ∅ |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Dose production](03-campaigns.md#m.enterprise_card_h3) · [Specialist imports](03-campaigns.md#m.enterprise_card_h4)

`m.enterprise_card_h2` · Source pp. 187, 188

<a id="m.enterprise_card_h3"></a>

#### Dose production

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Each battle, issue one free temporary power dose to each of three members. Control of one or two linked enterprises adds two or four income dice respectively.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 3 |
| links | h2, c9 |
| income d6 by link count | 0, 2, 4 |
| base | free doses per battle = 3 · per recipient = 1 · item = temporary power dose |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Outside distribution](03-campaigns.md#m.enterprise_card_h2) · [Transport corridor](03-campaigns.md#m.enterprise_card_c9)

`m.enterprise_card_h3` · Source pp. 187, 188

<a id="m.enterprise_card_h4"></a>

#### Specialist imports

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — One member may take one free item from the restricted market’s imported weapon section. Treat the whole section as common. Linked enterprises enable income.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 4 |
| links | h2, c6 |
| income d6 by link count | 0, 1, 2 |
| base | free items = 1 · recipients = 1 · common section = imported weapons |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Outside distribution](03-campaigns.md#m.enterprise_card_h2) · [Victory patron](03-campaigns.md#m.enterprise_card_c6)

`m.enterprise_card_h4` · Source pp. 187, 188

<a id="m.enterprise_card_h5"></a>

#### Contract exchange

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Before each battle choose either two basic contractors or one specialist contractor, with kit and hiring fees covered. The first link enables income. With both links every member gains the charge-deterrence skill.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 5 |
| links | h7, h8 |
| income d6 by link count | 0, 1, 1 |
| base | free equipped contract options = (2, 0), (0, 1) |
| one link | ∅ |
| two links | all members skill = charge deterrence |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Advance information](03-campaigns.md#m.enterprise_card_h7) · [Exclusive partnership with delegation 292](03-campaigns.md#m.enterprise_card_h8)

`m.enterprise_card_h5` · Source pp. 187, 189

<a id="m.enterprise_card_h6"></a>

#### Companion imports

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — The commander may take either the capture bird or the power-linked feline at no cost. Both companion types become common. One link grants one income die and two links grant two.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 6 |
| links | h2, c5 |
| income d6 by link count | 0, 1, 2 |
| base | free commander choice = capture bird, power linked feline · choices common = Yes |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Outside distribution](03-campaigns.md#m.enterprise_card_h2) · [Training arena](03-campaigns.md#m.enterprise_card_c5)

`m.enterprise_card_h6` · Source pp. 187, 189

<a id="m.enterprise_card_h7"></a>

#### Advance information

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Choose D3 additional tactical cards before battle. With one link the challenged side may select the enterprise stake. With both, when defending its own enterprise its commander may pass a reasoning check to select an ambush and take the attacker role.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 7 |
| links | h5, c13 |
| income d6 by link count | 0, 0, 0 |
| base | extra chosen cards = D3 |
| one link | challenged side may choose stake = Yes |
| two links | defending own reasoning pass = may choose ambush as attacker |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Contract exchange](03-campaigns.md#m.enterprise_card_h5) · [Initiative advisers](03-campaigns.md#m.enterprise_card_c13)

`m.enterprise_card_h7` · Source pp. 187, 189

<a id="m.enterprise_card_h8"></a>

#### Exclusive partnership with delegation 292

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Control excludes all other partnership enterprises. Class one forms the associated alliance automatically and may always include the delegation on page 292. Alternatively it may take one specialist contractor and up to two basic contractors free with equipment before battle. Class two has the contractor option. Add one pip to the income roll per other controlled enterprise before multiplying by ten.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 8 |
| links | ∅ |
| income d6 by link count | 1, 1, 1 |
| base | exclusive group = partnership · class one delegation page = 292 · contract specialist = 1 · basic contract max = 2 · equipment included = Yes |
| one link | ∅ |
| two links | ∅ |
| add pip per other | Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income)

`m.enterprise_card_h8` · Source pp. 187, 189

<a id="m.enterprise_card_h9"></a>

#### Exclusive partnership with delegation 293

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Control excludes all other partnership enterprises. Class one forms the associated alliance automatically and may always include the delegation on page 293. Alternatively it may take one specialist contractor and up to two basic contractors free with equipment before battle. Class two has the contractor option. Add one pip to the income roll per other controlled enterprise before multiplying by ten.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 9 |
| links | ∅ |
| income d6 by link count | 1, 1, 1 |
| base | exclusive group = partnership · class one delegation page = 293 · contract specialist = 1 · basic contract max = 2 · equipment included = Yes |
| one link | ∅ |
| two links | ∅ |
| add pip per other | Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income)

`m.enterprise_card_h9` · Source pp. 187, 190

<a id="m.enterprise_card_h10"></a>

#### Exclusive partnership with delegation 291

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Control excludes all other partnership enterprises. Class one forms the associated alliance automatically and may always include the delegation on page 291. Alternatively it may take one specialist contractor and up to two basic contractors free with equipment before battle. Class two has the contractor option. Add one pip to the income roll per other controlled enterprise before multiplying by ten.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 10 |
| links | ∅ |
| income d6 by link count | 1, 1, 1 |
| base | exclusive group = partnership · class one delegation page = 291 · contract specialist = 1 · basic contract max = 2 · equipment included = Yes |
| one link | ∅ |
| two links | ∅ |
| add pip per other | Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income)

`m.enterprise_card_h10` · Source pp. 187, 190

<a id="m.enterprise_card_h11"></a>

#### Exclusive partnership with delegation 294

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Control excludes all other partnership enterprises. Class one forms the associated alliance automatically and may always include the delegation on page 294. Alternatively it may take one specialist contractor and up to two basic contractors free with equipment before battle. Class two has the contractor option. Add one pip to the income roll per other controlled enterprise before multiplying by ten.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 11 |
| links | ∅ |
| income d6 by link count | 1, 1, 1 |
| base | exclusive group = partnership · class one delegation page = 294 · contract specialist = 1 · basic contract max = 2 · equipment included = Yes |
| one link | ∅ |
| two links | ∅ |
| add pip per other | Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income)

`m.enterprise_card_h11` · Source pp. 187, 190

<a id="m.enterprise_card_h12"></a>

#### Exclusive partnership with delegation 290

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Control excludes all other partnership enterprises. Class one forms the associated alliance automatically and may always include the delegation on page 290. Alternatively it may take one specialist contractor and up to two basic contractors free with equipment before battle. Class two has the contractor option. Add one pip to the income roll per other controlled enterprise before multiplying by ten.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 12 |
| links | ∅ |
| income d6 by link count | 1, 1, 1 |
| base | exclusive group = partnership · class one delegation page = 290 · contract specialist = 1 · basic contract max = 2 · equipment included = Yes |
| one link | ∅ |
| two links | ∅ |
| add pip per other | Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income)

`m.enterprise_card_h12` · Source pp. 187, 190

<a id="m.enterprise_card_h13"></a>

#### Specialist auction

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — One member may take one free item from the restricted market’s central-authority weapon section. Roll two income dice plus one per link. Any repeated face cancels the entire income.

| Field | Value |
| --- | --- |
| suit | hearts |
| rank | 13 |
| links | c3, h4 |
| income d6 by link count | 2, 3, 4 |
| base | free items = 1 · recipients = 1 · section = central authority weapons |
| one link | ∅ |
| two links | ∅ |
| cancel on repeat | Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Technical suppliers](03-campaigns.md#m.enterprise_card_c3) · [Specialist imports](03-campaigns.md#m.enterprise_card_h4)

`m.enterprise_card_h13` · Source pp. 187, 191

<a id="m.enterprise_card_c1"></a>

#### Class-dependent bounty office

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — A class-two claimant converts this enterprise into the ten of clubs. For class one, each member can add the electrical property to one contact weapon for free. One link doubles the bounty on a power user, including temporary users. With two links a commander may pass a reasoning check before claiming a captive bounty to double it.

**Exceptions and limits**

- If both income clauses apply to the same bounty, double its value once.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 1 |
| links | c2, h9 |
| income d6 by link count | 0, 0, 0 |
| base | free electrical contact weapon per member = 1 |
| one link | power user bounty multiplier = 2 |
| two links | identify captive reasoning pass multiplier = 2 |
| class two converts | c10 |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Incendiary supply network](03-campaigns.md#m.enterprise_card_c2) · [Exclusive partnership with delegation 293](03-campaigns.md#m.enterprise_card_h9)

`m.enterprise_card_c1` · Source pp. 187, 191

<a id="m.enterprise_card_c2"></a>

#### Incendiary supply network

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the two-market campaign. Check claim eligibility before acquisition and apply benefits only while this enterprise is controlled.

**Result** — Rosters 122, 125 and 132 cannot claim this enterprise. If one obtains control by another route, it remains dormant until claimed by a different roster type. Other holders may reroll failed supply checks with ignition-property weapons. Linked holdings add income.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 2 |
| links | h10, c1 |
| income d6 by link count | 0, 1, 2 |
| base | supply retry = ignition weapons |
| one link | ∅ |
| two links | ∅ |
| dormant rosters | roster 122, roster 125, roster 132 |
| cannot claim rosters | roster 122, roster 125, roster 132 |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Exclusive partnership with delegation 291](03-campaigns.md#m.enterprise_card_h10) · [Class-dependent bounty office](03-campaigns.md#m.enterprise_card_c1)

`m.enterprise_card_c2` · Source pp. 187, 191

<a id="m.enterprise_card_c3"></a>

#### Technical suppliers

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — All members may reroll failed supply checks. Treat artificial replacements as common. With both links each member can give one weapon the electrical or seismic property, plus instability. Later purchases may receive the property. Losing control withdraws the added properties.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 3 |
| links | h13, h10 |
| income d6 by link count | 0, 1, 1 |
| base | supply retry = all · common section = artificial replacements |
| one link | ∅ |
| two links | one weapon per member = electrical, seismic · also add = unstable · later purchases = Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Specialist auction](03-campaigns.md#m.enterprise_card_h13) · [Exclusive partnership with delegation 291](03-campaigns.md#m.enterprise_card_h10)

`m.enterprise_card_c3` · Source pp. 187, 192

<a id="m.enterprise_card_c4"></a>

#### Card income and debt collection

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Nominate a suit and draw from a shuffled deck. Multiply rank by ten for the same suit or five for the other suit of its colour. Other draws give zero. With a link, at battle start the holder may exclude one enemy other than a commander or deputy.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 4 |
| links | c5, h7 |
| income d6 by link count | 0, 0, 0 |
| base | card income = [Determine income from a nominated suit](03-campaigns.md#m.enterprise_suit_draw) |
| one link | exclude one enemy except = [Commander](appendix-a-glossary.md#t.commander), [Deputy](appendix-a-glossary.md#t.deputy) |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Training arena](03-campaigns.md#m.enterprise_card_c5) · [Advance information](03-campaigns.md#m.enterprise_card_h7) · [Determine income from a nominated suit](03-campaigns.md#m.enterprise_suit_draw)

`m.enterprise_card_c4` · Source pp. 187, 192

<a id="m.enterprise_suit_draw"></a>

#### Determine income from a nominated suit

**When** — During post-battle income.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Choice** — Choose a suit before drawing at random.

**Result** — For the nominated suit multiply rank by ten. For the other suit of the same colour multiply it by five. Otherwise collect nothing. The three face ranks are eleven through thirteen. If an ace has monetary effect, supply the agreed value.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Card income and debt collection](03-campaigns.md#m.enterprise_card_c4)

`m.enterprise_suit_draw` · Source pp. 192

<a id="m.enterprise_card_c5"></a>

#### Training arena

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Before battle take up to two basic equipped contractors free. With a link a commander or deputy may spend a post-battle duty on a contact-accuracy check at minus one. Success permanently awards a random skill from either the contact or physical group. A failed natural one causes one lasting injury roll. Both links grant income.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 5 |
| links | h9, h6 |
| income d6 by link count | 0, 0, 2 |
| base | basic contract max = 2 · equipment included = Yes |
| one link | training = [Resolve a training arena duty](03-campaigns.md#m.enterprise_arena_check) |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Exclusive partnership with delegation 293](03-campaigns.md#m.enterprise_card_h9) · [Companion imports](03-campaigns.md#m.enterprise_card_h6) · [Resolve a training arena duty](03-campaigns.md#m.enterprise_arena_check)

`m.enterprise_card_c5` · Source pp. 187, 192

<a id="m.enterprise_arena_check"></a>

#### Resolve a training arena duty

**When** — During post-battle duties.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Choice** — A commander or deputy may enter when the first link is held.

**Check** — Roll a contact-accuracy check with a minus-one roll modifier.

**Result** — On success gain a permanent random skill from the contact or physical group. A failure has no further effect except that a failed natural one triggers one lasting injury roll.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

`m.enterprise_arena_check` · Source pp. 192

<a id="m.enterprise_card_c6"></a>

#### Victory patron

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Gain two income dice only after winning. With one link each commander and deputy may select a free display weapon finish, fur, jewellery or formal outfit. With two links the commander also gains a free prestige companion. It stays through standing loss and leaves on loss of this enterprise.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 6 |
| links | c3, c5 |
| income d6 by link count | 2, 2, 2 |
| base | ∅ |
| one link | per officer choice = weapon finish, fur, jewellery, formal outfit |
| two links | commander companion = prestige · stays after standing loss = Yes |
| requires win | Yes |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Technical suppliers](03-campaigns.md#m.enterprise_card_c3) · [Training arena](03-campaigns.md#m.enterprise_card_c5)

`m.enterprise_card_c6` · Source pp. 187, 192

<a id="m.enterprise_card_c7"></a>

#### Ammunition suppliers

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Members may reroll failed supply checks. Items in either market with rarity at most nine become common. Links add income.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 7 |
| links | c3, c5 |
| income d6 by link count | 0, 1, 2 |
| base | supply retry = all · rarity to common max = 9 · markets = standard, restricted |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Technical suppliers](03-campaigns.md#m.enterprise_card_c3) · [Training arena](03-campaigns.md#m.enterprise_card_c5)

`m.enterprise_card_c7` · Source pp. 187, 193

<a id="m.enterprise_card_c8"></a>

#### Resident protection

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Hire one support member of the holder’s choice without a fee. Generate one income die plus one per link. Any exclusive partnership satisfies the first link.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 8 |
| links | (any of = h8, h9, h10, h11, h12), c7 |
| income d6 by link count | 1, 2, 3 |
| base | free support choice = 1 |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Exclusive partnership with delegation 292](03-campaigns.md#m.enterprise_card_h8) · [Exclusive partnership with delegation 293](03-campaigns.md#m.enterprise_card_h9) · [Exclusive partnership with delegation 291](03-campaigns.md#m.enterprise_card_h10) · [Exclusive partnership with delegation 294](03-campaigns.md#m.enterprise_card_h11) · [Exclusive partnership with delegation 290](03-campaigns.md#m.enterprise_card_h12) · [Ammunition suppliers](03-campaigns.md#m.enterprise_card_c7)

`m.enterprise_card_c8` · Source pp. 187, 193

<a id="m.enterprise_card_c9"></a>

#### Transport corridor

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Generate one income die plus one for each of the two linked enterprises.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 9 |
| links | h11, h4 |
| income d6 by link count | 1, 2, 3 |
| base | ∅ |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Exclusive partnership with delegation 294](03-campaigns.md#m.enterprise_card_h11) · [Specialist imports](03-campaigns.md#m.enterprise_card_h4)

`m.enterprise_card_c9` · Source pp. 187, 193

<a id="m.enterprise_card_c10"></a>

#### Power-dose distribution

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Treat the temporary power dose as common. Control of one link supplies two income dice and control of both supplies three.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 10 |
| links | c13, h7 |
| income d6 by link count | 0, 2, 3 |
| base | common item = temporary power dose |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Initiative advisers](03-campaigns.md#m.enterprise_card_c13) · [Advance information](03-campaigns.md#m.enterprise_card_h7)

`m.enterprise_card_c10` · Source pp. 187, 193

<a id="m.enterprise_card_c11"></a>

#### Production diversion

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Generate one income die plus one per link. Any exclusive partnership satisfies the second link.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 11 |
| links | c9, (any of = h8, h9, h10, h11, h12) |
| income d6 by link count | 1, 2, 3 |
| base | ∅ |
| one link | ∅ |
| two links | ∅ |


**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Transport corridor](03-campaigns.md#m.enterprise_card_c9) · [Exclusive partnership with delegation 292](03-campaigns.md#m.enterprise_card_h8) · [Exclusive partnership with delegation 293](03-campaigns.md#m.enterprise_card_h9) · [Exclusive partnership with delegation 291](03-campaigns.md#m.enterprise_card_h10) · [Exclusive partnership with delegation 294](03-campaigns.md#m.enterprise_card_h11) · [Exclusive partnership with delegation 290](03-campaigns.md#m.enterprise_card_h12)

`m.enterprise_card_c11` · Source pp. 187, 194

<a id="m.enterprise_card_c12"></a>

#### Fatal injury intervention

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — Once per battle replace one critical or lethal lasting injury with recovery. One link grants income. The enhanced service allows any side to pay the holder the dead member’s original equipped value plus 100 for a restoration attempt. Its paragraph omits the number of links required.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 12 |
| links | h8, c13 |
| income d6 by link count | 0, 2, 2 |
| base | replace one critical or lethal per battle = recovery |
| one link | ∅ |
| two links | ∅ |
| unspecified threshold | paid restoration = [Attempt paid restoration](03-campaigns.md#m.enterprise_restore_member) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Exclusive partnership with delegation 292](03-campaigns.md#m.enterprise_card_h8) · [Initiative advisers](03-campaigns.md#m.enterprise_card_c13) · [Attempt paid restoration](03-campaigns.md#m.enterprise_restore_member)

`m.enterprise_card_c12` · Source pp. 187, 194

<a id="m.enterprise_restore_member"></a>

#### Attempt paid restoration

**When** — When the enhanced restoration service is available.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Choice** — Any side may pay the controlling side the original cost including equipment plus 100.

**Check** — Roll two dice and sum them.

**Result** — Two fails, three to six returns the member with one permanent resilience loss, and seven or more returns the member without that loss. A restored member gains the charge-deterrence skill if needed.

**Related rules** — [Fatal injury intervention](03-campaigns.md#m.enterprise_card_c12)

`m.enterprise_restore_member` · Source pp. 194

<a id="m.enterprise_card_c13"></a>

#### Initiative advisers

**When** — While controlling the enterprise, at the window for each benefit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — A side controls the indicated enterprise in the two-market campaign.

**Result** — The holder may reroll its priority dice. One link grants income. An enhanced benefit gives the commander and every deputy a 4+ save unaffected by penetration. The paragraph conditions it on control but does not give a required number of links.

| Field | Value |
| --- | --- |
| suit | clubs |
| rank | 13 |
| links | c10, c12 |
| income d6 by link count | 0, 2, 2 |
| base | reroll priority = Yes |
| one link | ∅ |
| two links | ∅ |
| unspecified threshold | officer save = 4 · ignore penetration = Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Distribute two enterprises per side from the opening deck](03-campaigns.md#m.enterprise_initial_deal) · [Select active enterprise benefits](03-campaigns.md#m.enterprise_link_effects) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Collect the applicable enterprise income](03-campaigns.md#m.enterprise_link_income) · [Power-dose distribution](03-campaigns.md#m.enterprise_card_c10) · [Fatal injury intervention](03-campaigns.md#m.enterprise_card_c12)

`m.enterprise_card_c13` · Source pp. 187, 194

**Procedures specified elsewhere**

[Accumulate successful site interactions](01-battle.md#m.site_interact) · [Assign a holding-granted item](03-campaigns.md#m.holding_item) · [Award contested enterprise control after the result](03-campaigns.md#m.enterprise_stake_result) · [Claim a contact objective in place of attacking](01-battle.md#m.mission_contact_collection) · [Complete a carrier-specific objective at the board centre](01-battle.md#m.mission_centre_charge) · [Count repeated actions in an enemy zone](01-battle.md#m.mission_visit_counter) · [Deal classified side objectives](03-campaigns.md#m.mission_deal) · [Field the commercial representative party on page 290](04-moderated-play.md#m.commercial_delegation_290) · [Field the commercial representative party on page 291](04-moderated-play.md#m.commercial_delegation_291) · [Field the commercial representative party on page 292](04-moderated-play.md#m.commercial_delegation_292) · [Field the commercial representative party on page 293](04-moderated-play.md#m.commercial_delegation_293) · [Field the commercial representative party on page 294](04-moderated-play.md#m.commercial_delegation_294) · [Follow a designated opponent](01-battle.md#m.mission_shadow_target) · [Look up the die face in a standard skill group](01-battle.md#m.skill_draw_outcomes) · [Negotiate immediate return](03-campaigns.md#m.custody_exchange) · [Receive a holding recruit](03-campaigns.md#m.holding_recruit) · [Record a claim beside a disabled opponent](01-battle.md#m.mission_place_evidence) · [Record an opposing commander and extract the recorder](01-battle.md#m.mission_record_commander) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resolve who may declare a side-objective claim](03-campaigns.md#m.enterprise_objective_claim) · [Test a conflicting objective claim](03-campaigns.md#m.mission_conflict) · [Use the capture bird companion profile](03-campaigns.md#m.companion_profile_capture_bird) · [Use the power linked feline companion profile](03-campaigns.md#m.companion_profile_power_linked_feline) · [Use the prestige companion profile](03-campaigns.md#m.companion_profile_prestige)

<a id="topic-195"></a>

## Faction conflict campaign setup and phases

Set three early weeks, one break and three late weeks. Record permanent allegiance at founding and separately record the side each roster represents in each battle. Count victories for the battle allegiance when determining next week’s advantage. A tied week preserves the existing advantage. Allegiance one starts the opening phase with advantage and allegiance two starts the late phase with it (pp. 195–201).

During the break, recover members, return captives, promote eligible trainees and spend the recruitment allowance. At the start of the late phase ruin the remaining intact holdings. Ordinary purchases and regular hiring close, salvage becomes available, food matters at crew selection, and critical care costs D3 rations. Use the injury-alteration rules for the listed results (pp. 200–203).

### Specification

<a id="m.conflict_register"></a>

#### Register participants and publish the campaign calendar

**When** — At campaign setup.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Choice** — Players may agree to use previously played rosters. The manager sets phase boundaries and the duration represented by each campaign week.

**Result** — One participant manages the campaign, registers rosters, tracks victories, controls random events, advises the participants and reports campaign progress and the current weekly advantage. Record results for the six final distinctions independently of which allegiance prevails. Set and communicate start, break and end dates. Each player supplies a founded roster and a legal allegiance or an unaligned starting status. The suggested opening mix includes one roster of each allegiance; the campaign permits any mix, same-allegiance battles and highly unequal groups.

| Field | Value |
| --- | --- |
| minimum recommended per allegiance | 1 |
| balanced counts required | No |


**Related rules** — [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Create the changing-resource roster and persistent unit records](03-campaigns.md#m.conflict_found) · [Report a faction-conflict battle](03-campaigns.md#m.conflict_report) · [Compare six independent end-of-series scores](03-campaigns.md#m.scarcity_final_awards) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.conflict_register` · Source pp. 195, 196, 197

<a id="m.scarcity_holding_schedule"></a>

#### Select the applicable weekly holding package

**When** — At the beginning of a campaign week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls the holding.

**Choice** — Variable results may be rolled in the pre-battle sequence of the week’s first battle.

**Result** — Use exactly the intact or ruined benefit package for this holding’s current state. Ignore any benefit belonging to an inactive campaign module. Rolled effects apply immediately, allowing a new recruit to take part in that first battle.

**Exceptions and limits**

- Under the ordinary sequence deterioration lasts through campaign end. The reversed optional sequence can explicitly restore a holding. Observe each profile’s more specific pre-battle, purchase or post-battle timing.

**Related rules** — [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield) · [Run scarcity phases in reverse](03-campaigns.md#m.scarcity_reverse_sequence) · [Standing and currency holding](03-campaigns.md#m.scarcity_holding_11) · [Own-list discount holding](03-campaigns.md#m.scarcity_holding_14) · [Weekly protection holding](03-campaigns.md#m.scarcity_holding_21) · [Equipment allowance holding](03-campaigns.md#m.scarcity_holding_24) · [Equipped line-recruit holding](03-campaigns.md#m.scarcity_holding_31) · [Weekly experience holding](03-campaigns.md#m.scarcity_holding_34) · [Equipped trainee holding](03-campaigns.md#m.scarcity_holding_41) · [Recruit and high-income holding](03-campaigns.md#m.scarcity_holding_44) · [Temporary contact-item holding](03-campaigns.md#m.scarcity_holding_51) · [Early return and high-income holding](03-campaigns.md#m.scarcity_holding_54) · [Encounter-role holding](03-campaigns.md#m.scarcity_holding_61) · [High-price discount holding](03-campaigns.md#m.scarcity_holding_64) · [Single-roster exclusive home](03-campaigns.md#m.scarcity_holding_h1) · [Two-roster exclusive home](03-campaigns.md#m.scarcity_holding_h2)

`m.scarcity_holding_schedule` · Source pp. 196, 213, 222

<a id="m.scarcity_final_awards"></a>

#### Compare six independent end-of-series scores

**When** — At the end of the changing-resource campaign. Review the required counters at setup.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Choice** — The manager may disclose the criteria before play begins.

**Result** — Recognize the participant leading each category. Count scenario wins for allegiance two and for allegiance one separately, accumulated ration portions, final roster size, final standing and fewest deaths among the participant’s own members. Track victories by the allegiance for which each victory was scored.

**Exceptions and limits**

- A side may lead multiple categories. The list supplies no rule for a tied category. Preserve the joint leaders for an organizer decision.

| Field | Value |
| --- | --- |
| maximize | wins for two, wins for one, rations accumulated, final roster size, final standing |
| minimize | unit deaths |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager) · [Weekly advantage](appendix-a-glossary.md#t.campaign_influence) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Roster](appendix-a-glossary.md#t.roster) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage)

`m.scarcity_final_awards` · Source pp. 196, 211, 212

<a id="m.scarcity_phase_schedule"></a>

#### Schedule changing resource access

**When** — At campaign setup  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Playing the changing-resource campaign.

**Result** — Schedule three early weeks, one break and three late weeks. Sides receive benefits from their holdings at the start of each active week.

**Exceptions and limits**

- The group may make a campaign week longer or shorter than seven real days.

**Related rules** — [Changing-resource campaign](appendix-a-glossary.md#t.scarcity_series) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield) · [Register participants and publish the campaign calendar](03-campaigns.md#m.conflict_register) · [Settle the break and spend its expanded allowance](03-campaigns.md#m.conflict_break) · [Switch to late resource rules](03-campaigns.md#m.scarcity_open_late_phase) · [Close standard resupply and replace late-phase resource costs](03-campaigns.md#m.conflict_late_access)

`m.scarcity_phase_schedule` · Source pp. 196, 198, 200, 201

<a id="m.conflict_found"></a>

#### Create the changing-resource roster and persistent unit records

**When** — Before the first campaign week.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Spend up to 1,000 currency on legal members and their template equipment. Put the balance and spare equipment in reserve. Track identity, template, allegiance, roster rating, standing, wealth, holdings, currency and rations. Standing begins at one and has a floor of one. Give each member a card and one roster row with its rank, value, experience, advancements, alterations, recovery, hunger, injuries and captor. Commanders and deputies start with one skill advancement. Deduct spent experience when buying later improvements. The physical form imposes no roster-size limit.

**Exceptions and limits**

- Use the separate holding generator to supply the protected home and two additional holdings; multiple holdings can share a type. The founding text names another campaign in one sentence while describing this campaign’s roster.

| Field | Value |
| --- | --- |
| budget | 1000 |
| starting standing | 1 |
| standing floor | 1 |
| starting skill advancements | commander = 1 · deputy = 1 |
| starting holdings | 3 |


**Related rules** — [Allocate founding funds](02-rosters.md#m.roster_budget) · [Create the ordinary campaign roster and unit records](03-campaigns.md#m.campaign_founder_records) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Compute roster rating and campaign wealth](03-campaigns.md#m.campaign_rating_wealth) · [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield) · [Allocate the protected home and two random holdings](03-campaigns.md#m.scarcity_start_holdings) · [Changing-resource campaign](appendix-a-glossary.md#t.scarcity_series)

`m.conflict_found` · Source pp. 196, 197, 211, 212

<a id="m.conflict_alignment"></a>

#### Select the starting allegiance permitted by the roster template

**When** — When founding the campaign roster.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose among the template’s allowed starting allegiances.

**Result** — Templates indexed by pages 113 and 132 must start with allegiance one. Templates indexed by pages 122 and 125 must start with allegiance two. Other templates may start with either allegiance or remain unaligned. Record the selected allegiance on the roster. The scenario may assign a different role for an individual battle between otherwise same-side participants.

**Exceptions and limits**

- No fixed commitment week is specified for an initially unaligned roster. A scenario’s temporary assignment is separate from a permanent allegiance.

| Field | Value |
| --- | --- |
| one | roster 113, roster 132 |
| two | roster 122, roster 125 |
| other options | one, two, unaligned |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Register participants and publish the campaign calendar](03-campaigns.md#m.conflict_register) · [Optionally change permanent allegiance once](03-campaigns.md#m.conflict_switch) · [Assign opposed battle allegiances](03-campaigns.md#m.conflict_battle_roles) · [Add the allegiance-specific extra crew member](03-campaigns.md#m.conflict_extra_crew) · [Side classification](appendix-a-glossary.md#t.alignment_record)

`m.conflict_alignment` · Source pp. 113, 122, 125, 132, 197

<a id="m.conflict_switch"></a>

#### Optionally change permanent allegiance once

**When** — During the campaign if the manager enables permanent changes.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — By default rosters stay with their existing allegiance. In the optional mode a side aligned with one changes to two when at least three of its members transform through the altered-injury procedure. An allegiance-two side changes to one when at least three of its members have been captured and willingly returned by their captors. Count distinct qualifying members. A side that switches cannot return to its former allegiance.

**Exceptions and limits**

- The switch paragraph does not expressly resolve priority between the optional change and the mandatory starting affiliations stated on page 197.

| Field | Value |
| --- | --- |
| threshold | 3 |
| maximum switches | 1 |


**Related rules** — [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Side classification](appendix-a-glossary.md#t.alignment_record)

`m.conflict_switch` · Source pp. 197, 198, 202

<a id="m.conflict_reward_reroll"></a>

#### Reroll dice used for scenario currency

**When** — When an allegiance-one roster determines currency received from an encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose the eligible dice to reroll.

**Result** — The player may reroll dice used to determine the amount of the scenario currency award. Use replacement results and apply the scenario’s original arithmetic. This permission concerns scenario currency rather than all holding income.

**Exceptions and limits**

- If all component dice are required to be rerolled for a summed roll under the general rule, supply replacements for the full group.

| Field | Value |
| --- | --- |
| resource | scenario currency |
| max rerolls per die | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve a roll-off](01-battle.md#m.rolloff) · [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Currency](appendix-a-glossary.md#t.currency)

`m.conflict_reward_reroll` · Source pp. 10, 198

<a id="m.conflict_extra_crew"></a>

#### Add the allegiance-specific extra crew member

**When** — During crew selection for an encounter with attacker and defender roles.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — An allegiance-one defender may add one member beyond the scenario’s usual crew allowance. An allegiance-two attacker adds one. Other allegiance and role combinations receive no additional place from this rule.

| Field | Value |
| --- | --- |
| extra | 1 |
| one role | defender |
| two role | attacker |


**Related rules** — [Choose a crew](06-encounters.md#m.crew_choose) · [Draw a crew](06-encounters.md#m.crew_sample) · [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.conflict_extra_crew` · Source pp. 198

<a id="m.conflict_resource_bonus"></a>

#### Increase a qualifying scenario resource award

**When** — When a scenario grants the corresponding resource.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — An unaligned roster earning standing from the scenario gains one additional standing. An allegiance-two roster earning rations from the scenario adds one portion. Neither addition creates the original entitlement.

| Entry | Standing | Rations |
| --- | --- | --- |
| unaligned | 1 | · |
| two | · | 1 |


**Related rules** — [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Replace late-phase currency awards](06-encounters.md#m.scarcity_reward_override) · [Ration](appendix-a-glossary.md#t.weekly_supply)

`m.conflict_resource_bonus` · Source pp. 198

<a id="m.conflict_commander_experience"></a>

#### Grant the surviving unaligned commander extra experience

**When** — After a battle in which the unaligned roster’s commander participated.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Roll one D3.

**Result** — Give that commander an additional D3 experience if they did not become a casualty. Add it to any other experience earned.

| Field | Value |
| --- | --- |
| die | 3 |
| rolls | 1 |


**Related rules** — [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Commander](appendix-a-glossary.md#t.commander) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.conflict_commander_experience` · Source pp. 198

<a id="m.scarcity_early_decay"></a>

#### Deteriorate a controlled holding

**When** — At the end of an early campaign week  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Allegiance two gains weekly advantage.

**Choice** — Choose the affected holding.

**Result** — Each participant chooses one of their holdings to deteriorate. A deteriorated holding uses its alternate schedule for the rest of this campaign.

**Exceptions and limits**

- Page 198 says the second allegiance gains advantage, whereas page 199 distinguishes gaining from retaining it. When it retains an existing advantage, record whether deterioration also applies. If the roster has no intact holding, no further state transition can occur.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield)

`m.scarcity_early_decay` · Source pp. 198, 213

<a id="m.scarcity_weekly_advantage"></a>

#### Determine next week’s advantage

**When** — At the end of an active campaign week  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The two allegiances contest weekly advantage.

**Result** — Count scenario victories for each allegiance. More victories gives advantage next week. On a tie the current allegiance retains it.

**Exceptions and limits**

- Allegiance one starts the first week with advantage. Allegiance two automatically starts the late phase with it.

**Related rules** — [Weekly advantage](appendix-a-glossary.md#t.campaign_influence) · [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule)

`m.scarcity_weekly_advantage` · Source pp. 198, 199, 201

<a id="m.scarcity_battle_modifier"></a>

#### Generate a battle-specific modifier

**When** — During pre-battle preparation  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Playing a changing-resource campaign battle.

**Check** — The participant representing the side with weekly advantage should roll one D6.

**Result** — Read the result on the table for the allegiance with the current weekly advantage. Apply the resulting modifier to this battle and its associated accounting.

**by advantage**

**one**

| Field | Value |
| --- | --- |
| 1 | [Resolve the extra victory reward](03-campaigns.md#m.scarcity_bonus_reward) |
| 2 | [Add experience for removing an opposing senior member](03-campaigns.md#m.conflict_rank_bonus) |
| 3 | [Select two eligible casualties for a successful capture](03-campaigns.md#m.conflict_double_capture) |
| 4 | [Grant extra experience for the specified attack method](03-campaigns.md#m.conflict_attack_bonus) |
| 5 | [Reduce or waive the care fee for this battle](03-campaigns.md#m.conflict_reduced_care) |
| 6 | [Halve the post-battle hire price for line members](03-campaigns.md#m.conflict_line_discount) |


**two**

| Field | Value |
| --- | --- |
| 1 | [Increase item prices or reduce salvage opportunities](03-campaigns.md#m.conflict_resupply_shortage) |
| 2 | [Check resolve before the ordinary rally test](03-campaigns.md#m.conflict_panic_conversion) |
| 3 | [Increase end casualties and alteration risk](03-campaigns.md#m.conflict_injury_risk) |
| 4 | [Gain currency and conditional rations for permanent deaths](03-campaigns.md#m.conflict_death_yield) |
| 5 | [Grant extra experience for the specified attack method](03-campaigns.md#m.conflict_attack_bonus) |
| 6 | [Apply a random crew penalty after selection](03-campaigns.md#m.conflict_crew_hunger) |


| Field | Value |
| --- | --- |
| attack bonus kind | one 4 = ranged · two 5 = contact trait |


**Related rules** — [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Resolve the extra victory reward](03-campaigns.md#m.scarcity_bonus_reward) · [Grant extra experience for the specified attack method](03-campaigns.md#m.conflict_attack_bonus) · [Apply a random crew penalty after selection](03-campaigns.md#m.conflict_crew_hunger) · [Gain currency and conditional rations for permanent deaths](03-campaigns.md#m.conflict_death_yield) · [Select two eligible casualties for a successful capture](03-campaigns.md#m.conflict_double_capture) · [Increase end casualties and alteration risk](03-campaigns.md#m.conflict_injury_risk) · [Halve the post-battle hire price for line members](03-campaigns.md#m.conflict_line_discount) · [Check resolve before the ordinary rally test](03-campaigns.md#m.conflict_panic_conversion) · [Add experience for removing an opposing senior member](03-campaigns.md#m.conflict_rank_bonus) · [Reduce or waive the care fee for this battle](03-campaigns.md#m.conflict_reduced_care) · [Increase item prices or reduce salvage opportunities](03-campaigns.md#m.conflict_resupply_shortage)

`m.scarcity_battle_modifier` · Source pp. 199, 208

<a id="m.conflict_resupply_shortage"></a>

#### Increase item prices or reduce salvage opportunities

**When** — During the post-battle accounting associated with allegiance-two advantage result one.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Add ten currency to the purchase price of every item obtained through ordinary re-equipping. In the late regime both players reduce their number of salvage rolls by one.

**Exceptions and limits**

- When no roll is available, record the shortfall. The source supplies no future-debt procedure.

| Field | Value |
| --- | --- |
| allegiance | two |
| face | 1 |
| extra per item | 10 |
| late rolls delta | -1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Close standard resupply and replace late-phase resource costs](03-campaigns.md#m.conflict_late_access) · [Salvage roll](appendix-a-glossary.md#t.salvage_entitlement)

`m.conflict_resupply_shortage` · Source pp. 199, 201

<a id="m.conflict_panic_conversion"></a>

#### Check resolve before the ordinary rally test

**When** — Before a panicked unit tests to rally in the end phase under allegiance-two advantage result two.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Use the unit’s resolve test.

**Result** — On a passed resolve test continue to the normal rally test. On a failure clear panic and apply the loss-of-control condition for the remainder of this battle.

| Field | Value |
| --- | --- |
| allegiance | two |
| face | 2 |
| duration | battle |


**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Rally an individual unit](01-battle.md#m.panic_rally) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Resolve](appendix-a-glossary.md#t.resolve)

`m.conflict_panic_conversion` · Source pp. 199

<a id="m.conflict_injury_risk"></a>

#### Increase end casualties and alteration risk

**When** — When checking still-incapacitated units at battle end or eligible persistent injuries under allegiance-two advantage result three.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — A still-incapacitated unit becomes a casualty on an end roll of 1–3. If the altered-injury module applies, roll two D6 and retain the higher face before applying the alteration modifiers.

| Field | Value |
| --- | --- |
| allegiance | two |
| face | 3 |
| casualty max | 3 |
| risk dice | 2 |
| risk keep | highest |


**Related rules** — [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier)

`m.conflict_injury_risk` · Source pp. 199, 202

<a id="m.conflict_death_yield"></a>

#### Gain currency and conditional rations for permanent deaths

**When** — At the end of the encounter using allegiance-two advantage result four.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — For each of the side’s members killed as indicated by the persistent injury table, its side gains ten times a D6 in currency. With hunger rules active add one extra ration for each such member.

| Field | Value |
| --- | --- |
| allegiance | two |
| face | 4 |
| currency dice per member | 1 |
| multiplier | 10 |
| late additional rations | 1 |


**Related rules** — [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Ration](appendix-a-glossary.md#t.weekly_supply) · [Currency](appendix-a-glossary.md#t.currency)

`m.conflict_death_yield` · Source pp. 199

<a id="m.conflict_attack_bonus"></a>

#### Grant extra experience for the specified attack method

**When** — When a unit directly removes an enemy during this battle.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Allegiance-one advantage result four adds one experience per enemy casualty directly caused with a ranged weapon. Allegiance-two advantage result five adds one per enemy casualty caused using a weapon bearing the contact-attack trait. These awards add to ordinary casualty experience.

| Field | Value |
| --- | --- |
| entries | one 4 = ranged · two 5 = contact trait |
| per enemy | 1 |


**Related rules** — [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.conflict_attack_bonus` · Source pp. 199, 203

<a id="m.conflict_crew_hunger"></a>

#### Apply a random crew penalty after selection

**When** — After crews have been selected for allegiance-two advantage result six.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Each player randomly selects one member of its crew. Reduce that member’s strength by one for the battle. With hunger active, replace that penalty: roll D3 for the player, randomly select that many members and give each the persistent hungry condition.

**Exceptions and limits**

- When the requested random draw exceeds the crew size, the printed rule gives no replacement or cap.

| Field | Value |
| --- | --- |
| allegiance | two |
| face | 6 |
| early draws | 1 |
| early strength delta | -1 |
| late quantity die | 3 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Allocate supplies before selection](03-campaigns.md#m.campaign_ration) · [Apply the hunger strength penalty](03-campaigns.md#m.hunger_strength) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.conflict_crew_hunger` · Source pp. 199, 202

<a id="m.scarcity_bonus_reward"></a>

#### Resolve the extra victory reward

**When** — At scenario reward resolution  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The first allegiance’s battle-modifier table returned 1 and the side won.

**Check** — Roll a D6 only for the currency award.

**Result** — Add 10 times a D6 in currency to its rewards. With the salvage module active give one additional salvage roll instead.

**Related rules** — [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Salvage balance](appendix-a-glossary.md#r.salvage_balance) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_bonus_reward` · Source pp. 199

<a id="m.conflict_rank_bonus"></a>

#### Add experience for removing an opposing senior member

**When** — During a battle using allegiance-one advantage result two.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — A unit removing an enemy commander or deputy earns one extra experience in addition to any ordinary rank and removal awards.

| Field | Value |
| --- | --- |
| allegiance | one |
| face | 2 |
| bonus | 1 |
| ranks | commander, deputy |


**Related rules** — [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.conflict_rank_bonus` · Source pp. 199

<a id="m.conflict_double_capture"></a>

#### Select two eligible casualties for a successful capture

**When** — At the battle’s end when allegiance-one advantage result three is active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — If the winner makes a successful capture check it may select two eligible opposing casualties instead of the ordinary single capture. Use the normal eligibility exclusions for critical and fatal lasting outcomes.

**Exceptions and limits**

- If fewer than two eligible units exist, the replacement cannot supply two distinct captives; retain the ordinary procedure.

| Field | Value |
| --- | --- |
| allegiance | one |
| face | 3 |
| optional count | 2 |


**Related rules** — [Check for a captive](03-campaigns.md#m.custody_check) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Unit](appendix-a-glossary.md#t.unit)

`m.conflict_double_capture` · Source pp. 199, 207

<a id="m.conflict_reduced_care"></a>

#### Reduce or waive the care fee for this battle

**When** — When paying for care connected with allegiance-one advantage result five.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — With the ordinary currency treatment system in force, charge ten times one D6 in place of ten times two D6. When altered-injury rules apply the medical service is free.

**Exceptions and limits**

- Patient eligibility still comes from the underlying care action. The modifier specifies the fee rather than a new medical outcome.

| Field | Value |
| --- | --- |
| allegiance | one |
| face | 5 |
| early dice | 1 |
| multiplier | 10 |
| late fee | 0 |


**Related rules** — [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Switch to late resource rules](03-campaigns.md#m.scarcity_open_late_phase) · [Currency](appendix-a-glossary.md#t.currency)

`m.conflict_reduced_care` · Source pp. 199, 201

<a id="m.conflict_line_discount"></a>

#### Halve the post-battle hire price for line members

**When** — During the post-battle hiring step after allegiance-one advantage result six.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Charge half the ordinary hire fee, rounded upward, for a unit of the line rank or its template equivalent. Other roles and other hire windows use their usual prices.

| Field | Value |
| --- | --- |
| allegiance | one |
| face | 6 |
| divisor | 2 |
| round | up |


**Related rules** — [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Close standard resupply and replace late-phase resource costs](03-campaigns.md#m.conflict_late_access) · [Line member](appendix-a-glossary.md#t.line_member)

`m.conflict_line_discount` · Source pp. 199

<a id="m.conflict_break"></a>

#### Settle the break and spend its expanded allowance

**When** — At the end of each roster’s last early-phase post-battle sequence.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — In order, clear recovery, return all captives and pay their former captors half each member’s value rounded up to a multiple of five, promote trainees with five or more advancements to deputies without changing characteristics or value, and grant 250 currency for immediate purchases. This campaign permits new template equipment as well as new members or support. Supplement the allowance with reserve currency if needed. Unspent allowance expires. Optional moderator-run side battles follow the break settlement.

| Field | Value |
| --- | --- |
| allowance | 250 |
| eligible | template equipment, member, support |
| minimum advancements | 5 |


**Related rules** — [Settle recovery, captivity, promotion and recruitment during the break](03-campaigns.md#m.campaign_downtime_sequence) · [Release captives during downtime](03-campaigns.md#m.custody_break_release) · [Promote an experienced trainee](03-campaigns.md#m.campaign_certify_trainee) · [Spend the recruitment grant](03-campaigns.md#m.campaign_downtime_grant) · [Run an optional battle after applying break effects](03-campaigns.md#m.campaign_downtime_battle) · [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule)

`m.conflict_break` · Source pp. 141, 142, 200

<a id="m.conflict_late_access"></a>

#### Close standard resupply and replace late-phase resource costs

**When** — Throughout the late resource regime.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Suspend purchases from ordinary roster lists in post-battle re-equipping and recruitment of regular members, temporary hires and support. Salvage may grant equipment or recruits under its own table. Standard medical escort now costs D3 rations. A held unit whose owner has had the usual rescue opportunity can provide one ration instead of a sale; remove that unit from its owner’s roster when resolved.

**Exceptions and limits**

- A listed currency price does not restore permission for ordinary resupply. The rescue opportunity remains a prerequisite for captive conversion. The named post-battle duty on page 209 gives two rations or two salvage opportunities; do not combine its payout with this one-ration conversion.

| Field | Value |
| --- | --- |
| medical price die | 3 |
| captive rations | 1 |
| ordinary recruitment | No |


**Related rules** — [Switch to late resource rules](03-campaigns.md#m.scarcity_open_late_phase) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table) · [Convert an eligible roster member or captive to supplies](03-campaigns.md#m.conflict_ration_conversion) · [Ration](appendix-a-glossary.md#t.weekly_supply)

`m.conflict_late_access` · Source pp. 201, 207, 209

<a id="m.scarcity_open_late_phase"></a>

#### Switch to late resource rules

**When** — At the beginning of the late campaign phase  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Playing the changing-resource campaign.

**Result** — Deteriorate every remaining intact holding. Activate salvage, rationing and the altered persistent-injury module. Switch starting weekly advantage to allegiance two.

**Exceptions and limits**

- The ordinary re-equipment list, normal recruitment and currency payment for critical care close. The care fee becomes D3 rations. Salvage outcomes may award new members.

**Related rules** — [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule) · [Allocate supplies before selection](03-campaigns.md#m.campaign_ration) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Salvage roll](appendix-a-glossary.md#t.salvage_entitlement) · [Close standard resupply and replace late-phase resource costs](03-campaigns.md#m.conflict_late_access) · [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table)

`m.scarcity_open_late_phase` · Source pp. 201, 213

<a id="m.scarcity_bank_salvage"></a>

#### Bank and redeem salvage rolls

**When** — On earning a salvage opportunity and during post-battle resupply  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The salvage module is active.

**Choice** — Choose when to use banked rolls.

**Result** — Record earned opportunities on the roster. At resupply, the participant may redeem a chosen number up to the stored balance, including zero. Deduct one for each result generated.

**Exceptions and limits**

- Page 209 separately offers an eligible commander or deputy a late-phase duty that uses one entitlement. The text does not reconcile the two timing descriptions.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Salvage balance](appendix-a-glossary.md#r.salvage_balance) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table)

`m.scarcity_bank_salvage` · Source pp. 201, 209

<a id="m.scarcity_salvage_table"></a>

#### Resolve one salvage opportunity

**When** — When spending one salvage entitlement  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Using late-phase salvage.

**Check** — Sum 2D6, then resolve only the indicated secondary rolls.

**Result** — On 2–3 give a random roster member a lasting injury roll. On 4–5 add template items worth 3D6 currency to reserve and make the same injury roll. On 6–7 choose one template item costing at most D6 times 10. On 8–9 add template items worth D6 times 10 to reserve. On 10–11 add a line member with free template equipment worth up to 2D6 times 10. On 12 roll D6: 1–5 gives a line member, 6 a deputy, with 4D6 times 10 in template equipment.

**Exceptions and limits**

- The 4–5 and 8–9 entries give a rolled value of equipment without defining what to do if no set of template prices totals exactly that amount. If spending less than that value, record whether the roll is being treated as a ceiling.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Salvage balance](appendix-a-glossary.md#r.salvage_balance) · [Roster template](appendix-a-glossary.md#t.founding_list) · [Campaign inventory](appendix-a-glossary.md#r.campaign_inventory) · [Injury recipient](appendix-a-glossary.md#r.injury_recipient) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll)

`m.scarcity_salvage_table` · Source pp. 201

<a id="m.campaign_ration"></a>

#### Allocate supplies before selection

**When** — Before selecting the crew  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The scarcity module in the changing-resource campaign is active.

**Choice** — Decide which members to feed. A participant may withhold a ration.

**Result** — For each roster unit given one ration, consume the ration and clear hunger. Mark each unfed unit as hungry on the roster and during battles.

**Exceptions and limits**

- The condition persists until fed in pre-battle allocation or by the special in-battle action.

**Related rules** — [Ration](appendix-a-glossary.md#t.weekly_supply) · [Changing-resource campaign](appendix-a-glossary.md#t.scarcity_series)

`m.campaign_ration` · Source pp. 202

<a id="m.conflict_ration_conversion"></a>

#### Convert an eligible roster member or captive to supplies

**When** — When obtaining rations under the hunger rules.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Each voluntarily retired own member or newly salvaged recruit can provide one ration. Put all weapons and other equipment that member carried into reserve. A qualified captive also yields one ration once its owner has had the normal rescue opportunity. The captive rule does not expressly assign its equipment under the separate retirement inventory clause.

**Exceptions and limits**

- If the named late-phase duty on page 209 is used, its alternative award is two rations or two salvage opportunities per captive. A single removal cannot provide both payments.

| Field | Value |
| --- | --- |
| per member | 1 |
| sources | own retiree, salvage recruit, captive |


**Related rules** — [Close standard resupply and replace late-phase resource costs](03-campaigns.md#m.conflict_late_access) · [Exchange eligible captives for phase-specific resources](03-campaigns.md#m.conflict_captive_duty) · [Allocate supplies before selection](03-campaigns.md#m.campaign_ration) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.conflict_ration_conversion` · Source pp. 201, 202, 207, 209

<a id="m.hunger_strength"></a>

#### Apply the hunger strength penalty

**When** — When resolving a strength check or determining attack strength.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — The unit has the hunger condition.

**Result** — Use strength one below the current value for strength checks, unarmed attacks and the strength calculation of items with the contact-attack trait.

**Related rules** — [Allocate supplies before selection](03-campaigns.md#m.campaign_ration) · [Strength](appendix-a-glossary.md#t.strength) · [Test a unit rating](01-battle.md#m.characteristic_check)

`m.hunger_strength` · Source pp. 202

<a id="m.hunger_compulsion"></a>

#### Test for compelled approach

**When** — When a hungry unit activates.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — An incapacitated unit from either side is within maximum charge distance.

**Check** — Test resolve.

**Result** — On failure the active unit must charge the incapacitated unit and use the hunger-clearing action. If it cannot reach the intended unit, spend the activation getting as close to it as possible.

**Exceptions and limits**

- The downed unit may belong to either side. When multiple units qualify, the source gives no target-selection priority. Record the intended target.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Clear hunger through an interaction](01-battle.md#m.hunger_relief) · [Close into contact](01-battle.md#m.charge_in) · [Resolve](appendix-a-glossary.md#t.resolve) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.hunger_compulsion` · Source pp. 202

<a id="m.conflict_altered_injury"></a>

#### Replace specified persistent injuries with distinct profile changes

**When** — When any persistent injury is gained while altered injuries are active.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Apply D66 results 11, 12–26, 31–45 and 61–66 normally. For 46 or 51–56 roll D6 and add one each if the source unit has allegiance two, allegiance two has weekly advantage, and the recipient is hungry. On 6 or more replace the entire injury with the corresponding profile change. Otherwise resolve ordinary injury. A duplicate may be replaced with another distinct change. When the number of changes reaches resistance, transform and remove the original roster member. A template from page 122, page 125 or a roster using the associated corruption option may instead replace the removed member with the separate transformation profile.

**Exceptions and limits**

- The text gives no further distinct choice if all seven alterations are already present. The no-duplicate constraint remains binding.

| Field | Value |
| --- | --- |
| threshold | 6 |
| die | 6 |
| modifiers | 1, 1, 1 |


**map**

| Field | Value |
| --- | --- |
| 46 | [Give altered members activation precedence and senior-removal experience](03-campaigns.md#m.conflict_priority_change) |
| 51 | [Restrict the first action on a failed reasoning check](03-campaigns.md#m.conflict_first_action) |
| 52 | [Bar group activation and grant sentry sensing](03-campaigns.md#m.conflict_sensor_change) |
| 53 | [Grant an inseparable contact profile and penalize cumbersome attacks](03-campaigns.md#m.conflict_item_change) |
| 54 | [Reduce movement and roll three dice for charge distance](03-campaigns.md#m.conflict_charge_change) |
| 55 | [Apply a long-range hit penalty and remove armour access](03-campaigns.md#m.conflict_protection_change) |
| 56 | [Clear one light injury and restrict recovery aids](03-campaigns.md#m.conflict_recovery_change) |


| Field | Value |
| --- | --- |
| replacement value | 130 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Increase end casualties and alteration risk](03-campaigns.md#m.conflict_injury_risk) · [Give altered members activation precedence and senior-removal experience](03-campaigns.md#m.conflict_priority_change) · [Restrict the first action on a failed reasoning check](03-campaigns.md#m.conflict_first_action) · [Bar group activation and grant sentry sensing](03-campaigns.md#m.conflict_sensor_change) · [Grant an inseparable contact profile and penalize cumbersome attacks](03-campaigns.md#m.conflict_item_change) · [Reduce movement and roll three dice for charge distance](03-campaigns.md#m.conflict_charge_change) · [Apply a long-range hit penalty and remove armour access](03-campaigns.md#m.conflict_protection_change) · [Clear one light injury and restrict recovery aids](03-campaigns.md#m.conflict_recovery_change) · [Optionally change permanent allegiance once](03-campaigns.md#m.conflict_switch) · [Replace a transformed unit and free its original roster slot](02-rosters.md#m.ritual_roster_replacement) · [Roll six independent permanent characteristics](02-rosters.md#m.major_rolled_profile) · [Resistance](appendix-a-glossary.md#t.resistance)

`m.conflict_altered_injury` · Source pp. 128, 199, 202, 203, 206

<a id="m.conflict_priority_change"></a>

#### Give altered members activation precedence and senior-removal experience

**When** — At friendly activation selection or when the affected unit removes an enemy senior member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Activate an affected ready member before ordinary members of the crew. If several have the change the controller chooses which goes first. An affected unit earns one extra experience for removing an enemy deputy or commander.

| Field | Value |
| --- | --- |
| injury code | 46 |
| senior removal xp | 1 |


**Related rules** — [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Activation](appendix-a-glossary.md#t.activation)

`m.conflict_priority_change` · Source pp. 203

<a id="m.conflict_first_action"></a>

#### Restrict the first action on a failed reasoning check

**When** — When the affected member activates.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — Test reasoning, then roll one D6 only on failure.

**Result** — On a successful reasoning check use ordinary actions. On failure roll D6 to set the first action: 1–2 move, 3–4 shoot or fight, 5–6 no action. The row addresses the first action of this activation only.

| Field | Value |
| --- | --- |
| injury code | 51 |
| bands | (1, 2, move), (3, 4, shoot or fight), (5, 6, no action) |


**Related rules** — [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Spend the activation allowance](01-battle.md#m.action_budget) · [Reasoning](appendix-a-glossary.md#t.reasoning)

`m.conflict_first_action` · Source pp. 203

<a id="m.conflict_sensor_change"></a>

#### Bar group activation and grant sentry sensing

**When** — Whenever group activation is proposed or the altered unit acts as a sentry.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The member can neither join nor initiate a group activation, including when its rank normally allows leadership of a group. It counts as carrying the sentry sensor, allowing detection outside the forward arc and adding one to the detection die; a natural one still fails.

| Field | Value |
| --- | --- |
| injury code | 52 |
| spot modifier | 1 |
| ignore vision arc | Yes |


**Related rules** — [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Nominate a command group](01-battle.md#m.group_nominate) · [Test detection after patrol movement](06-encounters.md#m.patrol_detect) · [Activation](appendix-a-glossary.md#t.activation)

`m.conflict_sensor_change` · Source pp. 71, 203

<a id="m.conflict_item_change"></a>

#### Grant an inseparable contact profile and penalize cumbersome attacks

**When** — Whenever the altered member selects an attack profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Treat the member as equipped with the linked rear-angle contact blade profile. It cannot be disarmed or destroyed. When using a weapon with the cumbersome handling trait, apply a minus-one modifier to the applicable contact or ranged accuracy.

| Field | Value |
| --- | --- |
| injury code | 53 |
| accuracy modifier | -1 |
| inseparable profile | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) |


**Related rules** — [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy)

`m.conflict_item_change` · Source pp. 64, 203

<a id="m.conflict_charge_change"></a>

#### Reduce movement and roll three dice for charge distance

**When** — When recording the altered unit’s movement and when it charges.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Reduce its movement rating by one. When it charges, roll three D3 and add the largest single face to movement in place of the usual one D3.

| Field | Value |
| --- | --- |
| injury code | 54 |
| movement delta | -1 |
| charge dice | 3, 3 |
| keep | highest |


**Related rules** — [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Close into contact](01-battle.md#m.charge_in) · [Movement allowance](appendix-a-glossary.md#t.movement_allowance)

`m.conflict_charge_change` · Source pp. 203

<a id="m.conflict_protection_change"></a>

#### Apply a long-range hit penalty and remove armour access

**When** — When the altered member is equipped or targeted by a ranged attack.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Ranged attacks against this member take a minus-one hit modifier in the weapon’s long range band. The member cannot wear armour. Its controller may return previously equipped armour to reserve.

| Field | Value |
| --- | --- |
| injury code | 55 |
| long range modifier | -1 |
| can wear armour | No |


**Related rules** — [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.conflict_protection_change` · Source pp. 203

<a id="m.conflict_recovery_change"></a>

#### Clear one light injury and restrict recovery aids

**When** — When the altered unit activates or later makes a recovery test.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — At activation the unit may remove one minor injury marker. It cannot benefit from the injury-dice reducer, medical recovery kits or assistance from another unit when making recovery tests.

| Field | Value |
| --- | --- |
| injury code | 56 |
| optional markers cleared | 1 |
| prohibited aids | injury dice device, recovery kit, other unit |


**Related rules** — [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Activation](appendix-a-glossary.md#t.activation)

`m.conflict_recovery_change` · Source pp. 71, 203

**Procedures specified elsewhere**

[Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Award return-to-action experience](03-campaigns.md#m.campaign_experience_rally) · [Clear hunger through an interaction](01-battle.md#m.hunger_relief) · [Configure an optional campaign structure](03-campaigns.md#m.conflict_variant_setup) · [Promote an experienced trainee](03-campaigns.md#m.campaign_certify_trainee) · [Release captives during downtime](03-campaigns.md#m.custody_break_release) · [Run an optional battle after applying break effects](03-campaigns.md#m.campaign_downtime_battle)

<a id="topic-204"></a>

## Faction conflict progression and battle cycle

Apply the reset-based advancement rules. Check custody only for a sole remaining side after wrap-up. Roll 2D6, add all enemy removals and one per specialist contractor. A total of 13 or more permits a draw from eligible opposing casualties. Mark the captive unavailable. The rescue opportunity and the active resource phase determine the available disposition (pp. 204–207).

Set temporary battle allegiances before choosing the encounter. After the battle, compare the winner’s inflicted and suffered removals for a possible territory transfer, excluding morale departures. Follow the phase-specific resupply rules before recording the revised value. Track each side’s allegiance for this battle and record victory accordingly (pp. 208–211).

### Specification

<a id="m.conflict_capture_check"></a>

#### Check faction-conflict custody at thirteen with a bonus per hire

**When** — During wrap-up, with only one side remaining on the battlefield.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the faction-conflict campaign.

**Check** — Add opposing removals including wrap-up casualties, and one per specialist capture contractor, to 2D6.

**Result** — On thirteen or more draw one random opposing casualty excluding critical and lethal injury results. Record the captor on the unit and the captive in the holder’s inventory. Custody blocks battle and duties until release.

**Related rules** — [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check)

`m.conflict_capture_check` · Source pp. 207

<a id="m.conflict_rescue_choice"></a>

#### Replace the next shared encounter with a captive release attempt

**When** — When the captor and owner next meet with the member still held.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the faction-conflict campaign.

**Choice** — The owner may declare a release attempt.

**Result** — A declaration replaces both the challenge and encounter selection with the timed release encounter. If the owner declines, the captor may execute the captive in that battle’s settlement or later. If retained, the opportunity recurs when those sides next meet. Captives cannot be sold in this campaign.

**Related rules** — [Exchange eligible captives for phase-specific resources](03-campaigns.md#m.conflict_captive_duty) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Apply the optional captured-roster recovery variant](06-encounters.md#m.timed_release_roster)

`m.conflict_rescue_choice` · Source pp. 207, 383

<a id="m.conflict_captive_duty"></a>

#### Exchange eligible captives for phase-specific resources

**When** — During an eligible officer’s duty after the owners have had a rescue opportunity.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Use the faction-conflict campaign.

**Choice** — Select the disposal route, the eligible captives and the phase-appropriate reward.

**Check** — In the opening phase roll a die for each.

**Result** — Notify the owner and delete each executed member. The officer duty pays ten times one die per captive in the early phase. In the late phase the duty supplies two rations or two salvage rolls per captive. The general late-phase conversion supplies one ration instead. Apply a single route to each captive.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Replace the next shared encounter with a captive release attempt](03-campaigns.md#m.conflict_rescue_choice) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Custody record](appendix-a-glossary.md#t.custody_record)

`m.conflict_captive_duty` · Source pp. 201, 207, 209

<a id="m.conflict_cycle"></a>

#### Follow the faction-conflict battle and roster sequence

**When** — Before and after a battle with both participants present.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the faction-conflict campaign.

**Choice** — Challenge another participant who accepts or refuses.

**Result** — Before battle resolve challenge, weekly modifier, advancements and hiring, temporary battle allegiances, encounter, board, crews, tactical cards and deployment. Use encounter instructions and ordinary setup defaults. After battle resolve end events, territory capture, encounter awards, individual duties, roster updates and reporting. Apply standing gains before losses. At roster update delete dead or retiring members, resupply, allocate kit, then update rating. Reserve rewards await allocation. Each available commander or deputy can take one duty, in the owner’s order. In late scarcity a duty can spend one saved salvage roll.

**Exceptions and limits**

- An editorial suggestion calls for recalculating rating to include improvements and hires at the end of step two. Here those purchases occur in step three. To implement the stated purpose, recalculate after purchasing; the printed step reference differs.

**Related rules** — [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Order improvements and temporary hires](03-campaigns.md#m.asset_buying_priority) · [Assign opposed battle allegiances](03-campaigns.md#m.conflict_battle_roles) · [Select a faction-conflict battle from two dice](03-campaigns.md#m.conflict_encounter_table) · [Resolve end events and release previously absent members](03-campaigns.md#m.asset_wrap_events) · [Determine territory loss from the battle casualty ratio](03-campaigns.md#m.conflict_transfer) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Select phase-eligible resupply and equipment arrangements](03-campaigns.md#m.conflict_resupply) · [Report a faction-conflict battle](03-campaigns.md#m.conflict_report) · [Optionally refresh rating after improvements and hires](03-campaigns.md#m.asset_editorial_rating) · [Compare six independent end-of-series scores](03-campaigns.md#m.scarcity_final_awards)

`m.conflict_cycle` · Source pp. 208, 209, 210, 211

<a id="m.conflict_battle_roles"></a>

#### Assign opposed battle allegiances

**When** — Before selecting the encounter.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the faction-conflict campaign.

**Check** — For matching affiliations roll a die per side and reroll ties.

**Result** — Opposite affiliations keep their respective sides. Against an affiliated opponent an unaligned side takes the other role. For matching affiliations the higher roller keeps its affiliation, or chooses either when both are unaligned. Assign the other side the opposite role.

**Related rules** — [Side](appendix-a-glossary.md#t.side) · [Select a faction-conflict battle from two dice](03-campaigns.md#m.conflict_encounter_table)

`m.conflict_battle_roles` · Source pp. 208

<a id="m.conflict_encounter_table"></a>

#### Select a faction-conflict battle from two dice

**When** — After assigning each side its battle allegiance.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the faction-conflict campaign.

**Check** — Roll and total two dice.

**Result** — Totals two or three and ten through twelve allow any encounter. Four or five requires bystander collection. Six or seven offers either the quick raid or witnessed-removal encounter. Eight or nine requires area clearance. The side representing the currently leading faction chooses when the table allows a choice.

**Exceptions and limits**

- In the four-faction variant, the faction with the most wins during the previous week holds scenario choice. When the result presents a choice, the source does not identify a participating chooser if both or neither side represent that faction.

| Field | Value |
| --- | --- |
| bands | (min = 2 · max = 3 · choice = any), (min = 4 · max = 5 · encounters = scenario.bystander_collection), (min = 6 · max = 7 · encounters = scenario.quick_raid, scenario.witnessed_removal), (min = 8 · max = 9 · encounters = scenario.area_clearance), (min = 10 · max = 12 · choice = any) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Choose or roll a campaign-series encounter](06-encounters.md#m.campaign_encounter_select) · [Assign opposed battle allegiances](03-campaigns.md#m.conflict_battle_roles) · [Count weekly victories among four fixed factions](03-campaigns.md#m.conflict_four_factions)

`m.conflict_encounter_table` · Source pp. 208, 223, 372, 374, 376, 378

<a id="m.conflict_transfer"></a>

#### Determine territory loss from the battle casualty ratio

**When** — After wrap-up and before receiving encounter rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the faction-conflict campaign.

**Check** — Compare opposing removals inflicted by the winner and removals suffered by it. Exclude departures from voluntary withdrawal and failed morale.

**Result** — If the winner inflicted three times its own losses, select one of the loser’s territories randomly, excluding its protected home. With no eligible holding or no winner there is no transfer. Values above the stated ratio and a comparison against zero losses require an explicit reading.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Protect the home asset](03-campaigns.md#m.holding_protected) · [Holding ownership](appendix-a-glossary.md#r.holding_ownership)

`m.conflict_transfer` · Source pp. 209

<a id="m.conflict_resupply"></a>

#### Select phase-eligible resupply and equipment arrangements

**When** — During roster updating.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the faction-conflict campaign.

**Choice** — Perform permitted resupply transactions repeatedly and in any order while funds allow. The group may opt into the ordinary markets, particularly early in the campaign.

**Result** — Early, buy an eligible unequipped roster recruit, buy founding-list equipment into reserve at list price, or sell stored items for value minus ten times D6, minimum five. Late scarcity disables ordinary recruitment and list resupply and allows saved salvage. Allocate stored or granted equipment by template restrictions and slot costs. In this campaign any member may keep alternate equipment cards. Use the most expensive card for member value, propagate injuries and advancements to every card, and draw one random card per member before random crew selection. Retain the old rating through settlement until its final recalculation.

**Related rules** — [Conduct an asset-campaign market visit](03-campaigns.md#m.asset_market_visit) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Maintain alternative equipment sets for one roster entry](03-campaigns.md#m.asset_parallel_cards) · [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Validate carried items](02-rosters.md#m.roster_slot_budget) · [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery) · [Promote a replacement when a commander dies or retires](03-campaigns.md#m.asset_command_succession) · [Retain the prior rating until the final roster-update stage](03-campaigns.md#m.asset_freeze_rating)

`m.conflict_resupply` · Source pp. 201, 210, 211

<a id="m.conflict_report"></a>

#### Report a faction-conflict battle

**When** — After final roster recalculation.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use the faction-conflict campaign.

**Result** — Send the moderator both participants, outcome, any transferred or newly ruined territories, removals inflicted by each side, and both final ratings and wealth totals. At campaign end the moderator compares performance for the listed distinctions.

**Related rules** — [Determine territory loss from the battle casualty ratio](03-campaigns.md#m.conflict_transfer) · [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

`m.conflict_report` · Source pp. 211

**Procedures specified elsewhere**

[Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Add a purchase duty to ordinary post-battle actions](01-battle.md#m.skill_bonus_market_duty) · [Add a salvage duty in the late scarcity phase](01-battle.md#m.skill_bonus_salvage_duty) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Allocate tactical cards](06-encounters.md#m.card_hand) · [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) · [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Apply an explicit line-member purchase permission](03-campaigns.md#m.qualified_line_purchase) · [Apply the injury floors without loss of unit value](03-campaigns.md#m.market_injury_floors) · [Assign post-battle duties](03-campaigns.md#m.campaign_post_duty) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Bound permanent improvements](03-campaigns.md#m.campaign_stat_caps) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Change the shot action class](01-battle.md#m.skill_repeat_shot) · [Change wielding capacity for a cumbersome item](01-battle.md#m.skill_heavy_grip) · [Choose a crew](06-encounters.md#m.crew_choose) · [Choose between two persistent injury results](01-battle.md#m.skill_choose_finisher_injury) · [Close a declared withdrawal](03-campaigns.md#m.withdraw_close) · [Close standard resupply and replace late-phase resource costs](03-campaigns.md#m.conflict_late_access) · [Compare six independent end-of-series scores](03-campaigns.md#m.scarcity_final_awards) · [Create the changing-resource roster and persistent unit records](03-campaigns.md#m.conflict_found) · [Declare a whole-side withdrawal](03-campaigns.md#m.withdraw_declare) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Discount the measured width of a gap](01-battle.md#m.skill_reduce_gap_distance) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit) · [Draw a crew](06-encounters.md#m.crew_sample) · [Earn income through an available roster member](01-battle.md#m.skill_available_member_income) · [Elect to fail a required side morale test](03-campaigns.md#m.withdraw_elect_failure) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Extend a repeated move](01-battle.md#m.skill_second_move) · [Fire before an enemy begins its charge](01-battle.md#m.skill_interrupt_charge_shot) · [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect) · [Generate a battle-specific modifier](03-campaigns.md#m.scarcity_battle_modifier) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Grant or extend a group activation by rank](01-battle.md#m.skill_rank_group_activation) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Improve a prepared shot with a reasoning check](01-battle.md#m.skill_aim_reasoning) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Increase another unit’s experience award](01-battle.md#m.skill_nearby_experience) · [Increase group activation capacity](01-battle.md#m.skill_group_capacity) · [Increase movement after inflicting an unsaved wound](01-battle.md#m.skill_contact_speed_growth) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action) · [Interrupt after an enemy charge move](01-battle.md#m.skill_react_after_charge_move) · [Look up chosen advancement cost and value](03-campaigns.md#m.upgrade_price_table) · [Look up the die face in a standard skill group](01-battle.md#m.skill_draw_outcomes) · [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Move twice the movement allowance and then attack](01-battle.md#m.skill_mobile_shot) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [Order improvements and temporary hires](03-campaigns.md#m.asset_buying_priority) · [Pass local panic checks in engagement](01-battle.md#m.skill_engaged_panic) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Promote a replacement when a commander dies or retires](03-campaigns.md#m.asset_command_succession) · [Purchase a chosen improvement under the reset-based campaign rules](03-campaigns.md#m.market_chosen_upgrade) · [Raise rare-item availability on a market visit](01-battle.md#m.skill_rare_visit_bonus) · [Rally nearby panicked allies](01-battle.md#m.skill_rally_nearby) · [Record a restraint in place of a finishing action](01-battle.md#m.skill_record_restraint) · [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) · [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Remove a prior minor injury after wounding](01-battle.md#m.skill_contact_minor_repair) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Replace engagement and cover penalties](01-battle.md#m.skill_cover_accuracy) · [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Replace the contact attack pool with one attack](01-battle.md#m.skill_single_contact_strike) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Resolve end events and release previously absent members](03-campaigns.md#m.asset_wrap_events) · [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Resolve units incapacitated at battle end](03-campaigns.md#m.injury_wrap_check) · [Resolve withdrawal from engagement](03-campaigns.md#m.withdraw_contact) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Retain line membership after specialist promotion](03-campaigns.md#m.specialist_access) · [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal) · [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Select a configuration for battle](03-campaigns.md#m.roster_alternate_set) · [Set the line member’s remaining experience](03-campaigns.md#m.line_upgrade_reset) · [Signal a wider viewing arc](01-battle.md#m.signal_arc) · [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Trade charge accuracy for extra attacks](01-battle.md#m.skill_charge_variable_attacks) · [Use any eligible target without a priority check](01-battle.md#m.skill_ignore_target_priority) · [Validate carried items](02-rosters.md#m.roster_slot_budget)

<a id="topic-212"></a>

## Conflict campaign victory and territory benefits

Each side begins with its template’s protected home and two independently generated holdings. Duplicate profiles represent separate holdings. Protect the specific home instance if a side also draws a second instance of that profile. Record intact or ruined status for each holding (pp. 212–213).

At the beginning of the campaign week, use the applicable benefit column for each holding. Variable results can be rolled before the first battle and take effect immediately. Skip a ration or salvage benefit while its resource rules are inactive. Track the six campaign distinctions separately, including total rations acquired across play and the final number of roster members (pp. 212–217).

### Specification

<a id="m.scarcity_start_holdings"></a>

#### Allocate the protected home and two random holdings

**When** — At campaign setup.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The participating side uses a roster listed for this campaign.

**Check** — Generate two independent holding results by the manager’s chosen method.

**Result** — Give the side three separately recorded holdings. The roster fixes the first, which remains protected regardless of how many other holdings the side controls. Give roster 113 home H1, rosters 122 and 125 home H2, and the six ordinary affiliation rosters, 109 and 132 home 41. Start all three intact. Multiple instances of one profile can coexist.

**Exceptions and limits**

- Only roster 113 may own H1 and only rosters 122 and 125 may own H2. Protection attaches to the home instance, including when a second instance has the same profile.

| Field | Value |
| --- | --- |
| home by roster | roster 099 = 41 · roster 097 = 41 · roster 103 = 41 · roster 107 = 41 · roster 132 = 41 · roster 101 = 41 · roster 109 = 41 · roster 105 = 41 · roster 113 = h1 · roster 122 = h2 · roster 125 = h2 |


**Related rules** — [Draw or roll a starting holding](03-campaigns.md#m.scarcity_holding_draw) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding)

`m.scarcity_start_holdings` · Source pp. 212, 213

<a id="m.scarcity_holding_h1"></a>

#### Single-roster exclusive home

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Only roster 113 may own this profile. Intact, on 3+ optionally hire its line member free and add D6 times ten currency. Ruined, on 3+ optionally hire its trainee free and add D6 ration portions. In either state buy or supply equipment beyond the recruit’s normal base loadout.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | h1 |
| intact | recruit = minimum d6 = 3 · profile = restricted line · free own list equipment = 0 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | recruit = minimum d6 = 3 · profile = restricted trainee · free own list equipment = 0 · rations = dice = 1 · sides = 6 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_h1` · Source pp. 212, 213, 215

<a id="m.scarcity_holding_h2"></a>

#### Two-roster exclusive home

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Only rosters 122 and 125 may own this profile. Intact, on 4+ optionally hire the owner’s listed line member free; add D3 times ten currency. Ruined, on 3+ optionally hire the junior profile for roster 122 or the same line member for roster 125; add 2D6 ration portions. In either state buy or supply equipment beyond the recruit’s base loadout.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | h2 |
| intact | recruit = minimum d6 = 4 · profile = paired line · free own list equipment = 0 · currency = dice = 1 · sides = 3 · scale = 10 |
| ruined | recruit = minimum d6 = 3 · profile = paired mixed · free own list equipment = 0 · rations = dice = 2 · sides = 6 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_h2` · Source pp. 212, 213, 214

<a id="m.scarcity_holding_draw"></a>

#### Draw or roll a starting holding

**When** — When generating a random changing-resource holding.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Choice** — The manager chooses whether the participants roll the table or draw from the holding deck.

**Check** — Roll an ordered D66, or supply one randomly drawn card.

**Result** — Read the twelve ordered-dice bands in the table. The two exclusive home profiles have no D66 band. Each card represents its own profile; ownership restrictions still apply.

**Exceptions and limits**

- The table spans two pages. The source does not state how to replace a deck result its recipient cannot own.

**bands**

| Entry | Tens | Units | Profile |
| --- | --- | --- | --- |
| 1 | 1 | 1, 3 | 11 |
| 2 | 1 | 4, 6 | 14 |
| 3 | 2 | 1, 3 | 21 |
| 4 | 2 | 4, 6 | 24 |
| 5 | 3 | 1, 3 | 31 |
| 6 | 3 | 4, 6 | 34 |
| 7 | 4 | 1, 3 | 41 |
| 8 | 4 | 4, 6 | 44 |
| 9 | 5 | 1, 3 | 51 |
| 10 | 5 | 4, 6 | 54 |
| 11 | 6 | 1, 3 | 61 |
| 12 | 6 | 4, 6 | 64 |


**Related rules** — [Read a two-place table key](01-battle.md#m.paired_dice_index) · [Allocate the protected home and two random holdings](03-campaigns.md#m.scarcity_start_holdings) · [Standing and currency holding](03-campaigns.md#m.scarcity_holding_11) · [Own-list discount holding](03-campaigns.md#m.scarcity_holding_14) · [Weekly protection holding](03-campaigns.md#m.scarcity_holding_21) · [Equipment allowance holding](03-campaigns.md#m.scarcity_holding_24) · [Equipped line-recruit holding](03-campaigns.md#m.scarcity_holding_31) · [Weekly experience holding](03-campaigns.md#m.scarcity_holding_34) · [Equipped trainee holding](03-campaigns.md#m.scarcity_holding_41) · [Recruit and high-income holding](03-campaigns.md#m.scarcity_holding_44) · [Temporary contact-item holding](03-campaigns.md#m.scarcity_holding_51) · [Early return and high-income holding](03-campaigns.md#m.scarcity_holding_54) · [Encounter-role holding](03-campaigns.md#m.scarcity_holding_61) · [High-price discount holding](03-campaigns.md#m.scarcity_holding_64) · [Single-roster exclusive home](03-campaigns.md#m.scarcity_holding_h1) · [Two-roster exclusive home](03-campaigns.md#m.scarcity_holding_h2)

`m.scarcity_holding_draw` · Source pp. 212, 213

<a id="m.campaign_weekly_yield"></a>

#### Generate weekly holding benefits

**When** — At the beginning of a changing-resource campaign week  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls a holding.

**Result** — Apply only the schedule for its current state. All holdings start intact. After deterioration, that holding uses its altered benefit schedule for the rest of the campaign.

**Exceptions and limits**

- An effect belonging to an inactive module is ignored. Variable yields may be rolled before the first battle of the week and take effect immediately.

**Related rules** — [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Ration](appendix-a-glossary.md#t.weekly_supply)

`m.campaign_weekly_yield` · Source pp. 196, 213

<a id="m.scarcity_holding_51"></a>

#### Temporary contact-item holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — In either state roll D6 for every roster member. On six its owner may give one of its contact items the reserve-bypassing injury property for this campaign week. Set the affected item’s strength to unspecified while it has that property. Intact, add D6 times ten currency. Ruined, add D6 ration portions.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 51 |
| intact | contact item d6 = 6 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | contact item d6 = 6 · rations = dice = 1 · sides = 6 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury)

`m.scarcity_holding_51` · Source pp. 213, 214

<a id="m.scarcity_holding_54"></a>

#### Early return and high-income holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Intact, use the pre-battle early recovery check and add 2D6 times ten currency. Ruined, add D3 ration portions and one salvage entitlement.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 54 |
| intact | early recovery d6 = 6 · currency = dice = 2 · sides = 6 · scale = 10 |
| ruined | rations = dice = 1 · sides = 3 · scale = 1 · salvage = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Clear injury absence before a battle](03-campaigns.md#m.scarcity_holding_early_recovery)

`m.scarcity_holding_54` · Source pp. 213, 216

<a id="m.scarcity_holding_61"></a>

#### Encounter-role holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Once per week after encounter selection, attempt to choose the attacking and defending sides. The D6 threshold is three intact and two ruined. Intact, add D3 times ten currency. Ruined, add one ration portion.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 61 |
| intact | role choice d6 = 3 · currency = dice = 1 · sides = 3 · scale = 10 |
| ruined | role choice d6 = 2 · rations = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Attempt to assign attacker and defender](03-campaigns.md#m.scarcity_holding_assign_roles)

`m.scarcity_holding_61` · Source pp. 213, 217

<a id="m.scarcity_holding_64"></a>

#### High-price discount holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Intact, deduct 25 currency from weapons and equipment costing 100 or more, and add D6 times ten currency. Ruined, add one salvage entitlement and allow one salvage reroll per post-battle sequence.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 64 |
| intact | minimum price = 100 · expensive discount = 25 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | post battle salvage retry = 1 · salvage = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Apply a holding’s equipment price adjustment](03-campaigns.md#m.scarcity_holding_price) · [Retry one salvage roll after a battle](03-campaigns.md#m.scarcity_holding_salvage_retry)

`m.scarcity_holding_64` · Source pp. 213, 217

<a id="m.scarcity_holding_44"></a>

#### Recruit and high-income holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Intact, on 4+ optionally hire one appropriate trainee or equivalent at no cost. Buy extra equipment at its usual price or supply it from reserve inventory. Add 2D6 times ten currency. Ruined, add D6 ration portions and 2D3 salvage entitlements.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 44 |
| intact | recruit = minimum d6 = 4 · profile = trainee · free own list equipment = 0 · currency = dice = 2 · sides = 6 · scale = 10 |
| ruined | rations = dice = 1 · sides = 6 · scale = 1 · salvage = dice = 2 · sides = 3 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_44` · Source pp. 213, 214

<a id="m.scarcity_holding_31"></a>

#### Equipped line-recruit holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Intact, on 3+ optionally hire an appropriate line member free, including 40 currency of equipment from the roster’s own list. Add D3 times ten currency. Ruined, on 3+ optionally hire a trainee or equivalent free and add one salvage entitlement. Buy or supply equipment beyond the ruined recruit’s base profile.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 31 |
| intact | recruit = minimum d6 = 3 · profile = line · free own list equipment = 40 · currency = dice = 1 · sides = 3 · scale = 10 |
| ruined | recruit = minimum d6 = 3 · profile = trainee · free own list equipment = 0 · salvage = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_31` · Source pp. 213, 215

<a id="m.scarcity_holding_11"></a>

#### Standing and currency holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Intact, independently roll one D6 for standing and one D6 times ten for currency. Ruined, roll D6 ration portions and D3 salvage entitlements.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 11 |
| intact | standing = dice = 1 · sides = 6 · scale = 1 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | rations = dice = 1 · sides = 6 · scale = 1 · salvage = dice = 1 · sides = 3 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_11` · Source pp. 213, 215

<a id="m.scarcity_holding_24"></a>

#### Equipment allowance holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Intact, add weapons or equipment worth up to 30 from the roster’s own list to reserve inventory at no cost, and add D6 times ten currency. Ruined, add D3 ration portions and D3 salvage entitlements.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 24 |
| intact | free list equipment = 30 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | rations = dice = 1 · sides = 3 · scale = 1 · salvage = dice = 1 · sides = 3 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_24` · Source pp. 213, 215

<a id="m.scarcity_holding_14"></a>

#### Own-list discount holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Intact, reduce the price of own-list items by ten to a minimum of five and add D6 times ten currency. Ruined, add D3 ration portions and 2D3 salvage entitlements.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 14 |
| intact | own list discount = 10 · minimum cost = 5 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | rations = dice = 1 · sides = 3 · scale = 1 · salvage = dice = 2 · sides = 3 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Apply a holding’s equipment price adjustment](03-campaigns.md#m.scarcity_holding_price)

`m.scarcity_holding_14` · Source pp. 213, 216

<a id="m.scarcity_holding_price"></a>

#### Apply a holding’s equipment price adjustment

**When** — When pricing an eligible purchase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The owner controls a matching intact holding.

**Result** — Profile 14 reduces an item on the owner’s equipment list by ten currency, with a minimum final price of five. Profile 64 reduces the price of a weapon or equipment item costing at least 100 by 25.

**Exceptions and limits**

- These two profiles have different scopes and do not provide their discounts while ruined. The rules on these pages do not specify an order for combining overlapping discounts.

**Related rules** — [Own-list discount holding](03-campaigns.md#m.scarcity_holding_14) · [High-price discount holding](03-campaigns.md#m.scarcity_holding_64) · [Currency](appendix-a-glossary.md#t.currency)

`m.scarcity_holding_price` · Source pp. 216, 217

<a id="m.scarcity_holding_41"></a>

#### Equipped trainee holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — In either state, on 3+ optionally hire an appropriate trainee or equivalent free. Intact, equip the recruit with 25 currency from the roster’s own list and add D6 times ten currency. Ruined, buy or supply equipment beyond its base profile and add D6 ration portions.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 41 |
| intact | recruit = minimum d6 = 3 · profile = trainee · free own list equipment = 25 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | recruit = minimum d6 = 3 · profile = trainee · free own list equipment = 0 · rations = dice = 1 · sides = 6 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_41` · Source pp. 213, 216

<a id="m.scarcity_holding_34"></a>

#### Weekly experience holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — In either state, roll one D6 per member and grant D3 experience to each member who rolled a six. Intact, add D6 times ten currency. Ruined, add D3 ration portions.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 34 |
| intact | training d6 = 6 · currency = dice = 1 · sides = 6 · scale = 10 |
| ruined | training d6 = 6 · rations = dice = 1 · sides = 3 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_holding_34` · Source pp. 213, 216

<a id="m.scarcity_holding_early_recovery"></a>

#### Clear injury absence before a battle

**When** — At the end of pre-battle step two.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls intact profile 54. A roster member is marked for injury absence.

**Check** — Roll one D6 for each marked member.

**Result** — On six clear that member’s absence mark immediately, making it available for this battle under the injury rule.

**Related rules** — [Early return and high-income holding](03-campaigns.md#m.scarcity_holding_54) · [Injury absence](appendix-a-glossary.md#t.campaign_absence)

`m.scarcity_holding_early_recovery` · Source pp. 216

<a id="m.scarcity_holding_21"></a>

#### Weekly protection holding

**When** — At the weekly holding step, with ongoing benefits at the times specified.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls this holding. Generate only the applicable package.

**Result** — Roll one D6 per roster member for a week-long protection benefit, on a six intact or five or six ruined. Intact, add D3 times ten currency. Ruined, add D3 ration portions.

**Exceptions and limits**

- Skip portions or salvage when the corresponding resource system is inactive.

| Field | Value |
| --- | --- |
| profile | 21 |
| intact | weekly save d6 = 6 · currency = dice = 1 · sides = 3 · scale = 10 |
| ruined | weekly save d6 = 5 · rations = dice = 1 · sides = 3 · scale = 1 |


**Related rules** — [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory) · [Maintain a six-or-better armour threshold](03-campaigns.md#m.scarcity_holding_save_floor)

`m.scarcity_holding_21` · Source pp. 213, 217

<a id="m.scarcity_holding_save_floor"></a>

#### Maintain a six-or-better armour threshold

**When** — When a marked unit needs a protection check during the indicated campaign week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The weekly profile-21 check marked the member.

**Result** — Give a member with no armour save a 6+ save. A member with armour keeps its better target; penetration cannot worsen it past 6+. The mark expires at the end of the campaign week.

**Exceptions and limits**

- Apply this effect to permitted armour saves. Its limit is specifically on penetration.

**Related rules** — [Weekly protection holding](03-campaigns.md#m.scarcity_holding_21) · [Resolve one protection check](01-battle.md#m.impact_save) · [Penetration](appendix-a-glossary.md#t.penetration)

`m.scarcity_holding_save_floor` · Source pp. 217

<a id="m.scarcity_holding_salvage_retry"></a>

#### Retry one salvage roll after a battle

**When** — During each post-battle sequence.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The owner controls ruined profile 64 and the salvage rules are active.

**Choice** — Reroll one salvage result during this sequence.

**Result** — Use the replacement salvage roll. The holding also supplies one banked salvage roll at weekly generation, accounted for separately.

**Related rules** — [High-price discount holding](03-campaigns.md#m.scarcity_holding_64) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table)

`m.scarcity_holding_salvage_retry` · Source pp. 217

<a id="m.scarcity_holding_assign_roles"></a>

#### Attempt to assign attacker and defender

**When** — After the encounter-selection roll, at most once in this campaign week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side controls profile 61 and has not made this attempt during the week.

**Choice** — Elect to use the attempt.

**Check** — Roll D6. Succeed at 3+ intact or 2+ ruined.

**Result** — On success the holding side decides which side attacks and which defends. The attempt is used even on failure.

**Related rules** — [Encounter-role holding](03-campaigns.md#m.scarcity_holding_61) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.scarcity_holding_assign_roles` · Source pp. 217

**Procedures specified elsewhere**

[Compare six independent end-of-series scores](03-campaigns.md#m.scarcity_final_awards) · [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule)

<a id="topic-218"></a>

## Campaign event generation and alternate campaigns

At the start of a campaign week the organizer may choose one event or roll D66. Read the first D6 as tens and the second as units. A 3 followed by a 2 selects 32. Apply the event across that week’s games with any narrower conditions in the entry. For example, event 32 allows a temporary substitute crew within the original roster’s value and the encounter’s crew limit (pp. 218–221).

For an alternate campaign agree its changes at the outset. The six alternatives change different parts of play, including phase order, allegiance, resource supply and the measures for awards. Apply the listed replacements for the chosen structure, including any new records needed for final scoring (pp. 222–224).

### Specification

<a id="m.scarcity_event_amplified_abilities"></a>

#### Strengthen ability use and the specified independent profile

**When** — When manifesting an ability, using the ability-granting consumable or applying the specified host profile.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 11 is in effect in the changing-resource campaign.

**Check** — Add 3 to resolve rolls to manifest abilities.

**Result** — The consumable grants two powers and immediately gives its user unstable control. Increase the specified independent host’s strength by three.

| Field | Value |
| --- | --- |
| d66 | 11 |
| manifest roll bonus | 3 |
| powers | 2 |
| host strength bonus | 3 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Draw a temporary ability and test for instability](01-battle.md#m.consumable_draw_ability) · [Resolve unstable control](01-battle.md#m.unstable_activation) · [Set the complication’s difficulty and profile family](04-moderated-play.md#m.complication_class)

`m.scarcity_event_amplified_abilities` · Source pp. 80, 218, 269

<a id="m.scarcity_week_event"></a>

#### Select an optional weekly event

**When** — As a new campaign week opens  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Using the optional changing-resource campaign events.

**Choice** — Choose a fitting event or generate one randomly.

**Check** — For random selection, read successive D6 as tens and units.

**Result** — Select one effect for that week. It applies to all battles played that week unless its entry gives a narrower trigger.

**results**

| Field | Value |
| --- | --- |
| 11 | [Strengthen ability use and the specified independent profile](03-campaigns.md#m.scarcity_event_amplified_abilities) |
| 12 | [Require the external host and improve its arrival roll](03-campaigns.md#m.scarcity_event_mandatory_external) |
| 13 | [Award an additional random holding for the first battle](03-campaigns.md#m.scarcity_event_add_asset) |
| 14 | [Check for a temporary visibility and resistance hazard](03-campaigns.md#m.scarcity_event_air_check) |
| 15 | [Waive hire fees for one of two temporary groups](03-campaigns.md#m.scarcity_event_temporary_hires) |
| 16 | [Permit risky passage through solid terrain](03-campaigns.md#m.scarcity_event_passage) |
| 21 | [Set a rolled battle deadline](03-campaigns.md#m.scarcity_event_round_deadline) |
| 22 | [Empty food reserves and mark the whole roster hungry](03-campaigns.md#m.scarcity_event_empty_rations) |
| 23 | [Offer repeated post-battle assistance with a falling result](03-campaigns.md#m.scarcity_event_repeat_assistance) |
| 24 | [Check nearby units for burning whenever a unit is wounded](03-campaigns.md#m.scarcity_event_wound_ignition) |
| 25 | [Enable or intensify persistent injury alteration](03-campaigns.md#m.scarcity_event_heightened_alterations) |
| 26 | [Use the isolated-activation hazard in every battle](03-campaigns.md#m.scarcity_event_isolated_units) |
| 31 | [Exclude temporary hires and take the higher partnership die](03-campaigns.md#m.scarcity_event_bar_hires) |
| 32 | [Substitute a capped temporary roster for one battle](03-campaigns.md#m.scarcity_event_proxy_crew) |
| 33 | [Exchange an eligible holding for a randomly generated holding](03-campaigns.md#m.scarcity_event_replace_holding) |
| 34 | [Replace the hunger strength penalty and prevent ordinary relief](03-campaigns.md#m.scarcity_event_hunger_strength) |
| 35 | [Give the leading allegiance a fragile encounter advantage](03-campaigns.md#m.scarcity_event_fragile_advantage) |
| 36 | [Add a die to multi-hit ranged items](03-campaigns.md#m.scarcity_event_extra_supply_die) |
| 41 | [Award bonus experience for contact removal and transform a later injury](03-campaigns.md#m.scarcity_event_contact_experience) |
| 42 | [Fill a crew shortage with available ordinary hires](03-campaigns.md#m.scarcity_event_fill_crew) |
| 43 | [Switch to darkness and restrict walled-board doors after a rolled delay](03-campaigns.md#m.scarcity_event_timed_failure) |
| 44 | [Run an optional multiplayer cache contest](03-campaigns.md#m.scarcity_event_limited_multiplayer) |
| 45 | [Test resolve for a starting impairment](03-campaigns.md#m.scarcity_event_resolve_impairment) |
| 46 | [Test reasoning for starting unstable control](03-campaigns.md#m.scarcity_event_reasoning_instability) |
| 51 | [Bank one extra salvage opportunity after participating](03-campaigns.md#m.scarcity_event_extra_salvage) |
| 52 | [Temporarily use intact holding rewards during a plentiful week](03-campaigns.md#m.scarcity_event_intact_holdings) |
| 53 | [Offer a classification change for joining or reaffirming allegiance one](03-campaigns.md#m.scarcity_event_classification_relief) |
| 54 | [Field one specialist hire in an optional multiplayer contest](03-campaigns.md#m.scarcity_event_single_hire_contest) |
| 55 | [Improve weapon availability or choose between two salvage results](03-campaigns.md#m.scarcity_event_availability_or_salvage) |
| 56 | [Test an ability-caused casualty for substitution](03-campaigns.md#m.scarcity_event_ability_substitution) |
| 61 | [Buy early rations or receive one after a late-phase battle](03-campaigns.md#m.scarcity_event_additional_rations) |
| 62 | [Resolve a challenge to the roster commander](03-campaigns.md#m.scarcity_event_leadership_contest) |
| 63 | [Gain participation experience for a neutral or uncredited allegiance result](03-campaigns.md#m.scarcity_event_unaligned_experience) |
| 64 | [Suppress abilities and worsen mental checks](03-campaigns.md#m.scarcity_event_suppress_abilities) |
| 65 | [Inflict an area hit before removing a casualty](03-campaigns.md#m.scarcity_event_casualty_area) |
| 66 | [Apply different protective benefits to the two opposed allegiances](03-campaigns.md#m.scarcity_event_opposed_support) |


| Field | Value |
| --- | --- |
| dice | ordered 2d6 |
| duration | campaign week |


**Related rules** — [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule) · [Changing-resource campaign](appendix-a-glossary.md#t.scarcity_series) · [Strengthen ability use and the specified independent profile](03-campaigns.md#m.scarcity_event_amplified_abilities) · [Require the external host and improve its arrival roll](03-campaigns.md#m.scarcity_event_mandatory_external) · [Award an additional random holding for the first battle](03-campaigns.md#m.scarcity_event_add_asset) · [Check for a temporary visibility and resistance hazard](03-campaigns.md#m.scarcity_event_air_check) · [Waive hire fees for one of two temporary groups](03-campaigns.md#m.scarcity_event_temporary_hires) · [Permit risky passage through solid terrain](03-campaigns.md#m.scarcity_event_passage) · [Set a rolled battle deadline](03-campaigns.md#m.scarcity_event_round_deadline) · [Empty food reserves and mark the whole roster hungry](03-campaigns.md#m.scarcity_event_empty_rations) · [Offer repeated post-battle assistance with a falling result](03-campaigns.md#m.scarcity_event_repeat_assistance) · [Check nearby units for burning whenever a unit is wounded](03-campaigns.md#m.scarcity_event_wound_ignition) · [Enable or intensify persistent injury alteration](03-campaigns.md#m.scarcity_event_heightened_alterations) · [Use the isolated-activation hazard in every battle](03-campaigns.md#m.scarcity_event_isolated_units) · [Exclude temporary hires and take the higher partnership die](03-campaigns.md#m.scarcity_event_bar_hires) · [Substitute a capped temporary roster for one battle](03-campaigns.md#m.scarcity_event_proxy_crew) · [Exchange an eligible holding for a randomly generated holding](03-campaigns.md#m.scarcity_event_replace_holding) · [Replace the hunger strength penalty and prevent ordinary relief](03-campaigns.md#m.scarcity_event_hunger_strength) · [Give the leading allegiance a fragile encounter advantage](03-campaigns.md#m.scarcity_event_fragile_advantage) · [Add a die to multi-hit ranged items](03-campaigns.md#m.scarcity_event_extra_supply_die) · [Award bonus experience for contact removal and transform a later injury](03-campaigns.md#m.scarcity_event_contact_experience) · [Fill a crew shortage with available ordinary hires](03-campaigns.md#m.scarcity_event_fill_crew) · [Switch to darkness and restrict walled-board doors after a rolled delay](03-campaigns.md#m.scarcity_event_timed_failure) · [Run an optional multiplayer cache contest](03-campaigns.md#m.scarcity_event_limited_multiplayer) · [Test resolve for a starting impairment](03-campaigns.md#m.scarcity_event_resolve_impairment) · [Test reasoning for starting unstable control](03-campaigns.md#m.scarcity_event_reasoning_instability) · [Bank one extra salvage opportunity after participating](03-campaigns.md#m.scarcity_event_extra_salvage) · [Temporarily use intact holding rewards during a plentiful week](03-campaigns.md#m.scarcity_event_intact_holdings) · [Offer a classification change for joining or reaffirming allegiance one](03-campaigns.md#m.scarcity_event_classification_relief) · [Field one specialist hire in an optional multiplayer contest](03-campaigns.md#m.scarcity_event_single_hire_contest) · [Improve weapon availability or choose between two salvage results](03-campaigns.md#m.scarcity_event_availability_or_salvage) · [Test an ability-caused casualty for substitution](03-campaigns.md#m.scarcity_event_ability_substitution) · [Buy early rations or receive one after a late-phase battle](03-campaigns.md#m.scarcity_event_additional_rations) · [Resolve a challenge to the roster commander](03-campaigns.md#m.scarcity_event_leadership_contest) · [Gain participation experience for a neutral or uncredited allegiance result](03-campaigns.md#m.scarcity_event_unaligned_experience) · [Suppress abilities and worsen mental checks](03-campaigns.md#m.scarcity_event_suppress_abilities) · [Inflict an area hit before removing a casualty](03-campaigns.md#m.scarcity_event_casualty_area) · [Apply different protective benefits to the two opposed allegiances](03-campaigns.md#m.scarcity_event_opposed_support)

`m.scarcity_week_event` · Source pp. 218, 219, 220, 221

<a id="m.scarcity_event_mandatory_external"></a>

#### Require the external host and improve its arrival roll

**When** — At battle setup and at each applicable round-start external-arrival check.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Weekly event 12 is in effect in the changing-resource campaign.

**Choice** — The weekly event may be rerolled if no suitable figure represents the host.

**Check** — Roll two D6 and use the higher face on the ordinary arrival table.

**Result** — Apply the external complication featuring the host profile in every battle this week. Use the usual placement criteria and retry in later rounds when required.

| Field | Value |
| --- | --- |
| d66 | 12 |
| arrival d6 | 2 |
| select | higher |
| ordinary first round | 2 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Attempt optional independent-unit arrival](04-moderated-play.md#m.complication_arrival) · [Set the complication’s difficulty and profile family](04-moderated-play.md#m.complication_class) · [Control an independent unit at round closure](04-moderated-play.md#m.complication_control)

`m.scarcity_event_mandatory_external` · Source pp. 218, 267, 268, 269

<a id="m.scarcity_event_add_asset"></a>

#### Award an additional random holding for the first battle

**When** — After a side wins its first battle of this week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 13 is in effect in the changing-resource campaign.

**Check** — Generate a holding on the changing-resource campaign’s D66 table.

**Result** — Give the winning side that holding in addition to its ordinary rewards. In the late phase it starts deteriorated.

| Field | Value |
| --- | --- |
| d66 | 13 |
| first battle only | Yes |
| late starts deteriorated | Yes |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Draw or roll a starting holding](03-campaigns.md#m.scarcity_holding_draw) · [Scarcity holding](appendix-a-glossary.md#r.scarcity_holding) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield)

`m.scarcity_event_add_asset` · Source pp. 212, 213, 218

<a id="m.scarcity_event_air_check"></a>

#### Check for a temporary visibility and resistance hazard

**When** — At each round’s final phase in every battle, with consequences for the following round.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 14 is in effect in the changing-resource campaign.

**Check** — Roll three D6. A repeated face activates the hazard; three identical faces also activate full darkness. Affected units make resistance checks in the final phase with applicable breathing-equipment bonuses.

**Result** — During the affected following round all ranged attacks take −1 to hit. A unit failing the exposure check gains one minor injury. A triple also applies the darkness rules for the following round.

**Exceptions and limits**

- The source identifies a final phase for the resistance check without expressly resolving whether it means the triggering final phase or the affected round’s final phase. Record the timing used.

| Field | Value |
| --- | --- |
| d66 | 14 |
| d6 | 3 |
| ranged hit modifier | -1 |
| minor injuries | 1 |
| triple adds darkness | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Resistance](appendix-a-glossary.md#t.resistance) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Check low-light target eligibility](06-encounters.md#m.dark_range) · [Minor injury](appendix-a-glossary.md#t.minor_injury)

`m.scarcity_event_air_check` · Source pp. 72, 76, 218, 328

<a id="m.scarcity_event_temporary_hires"></a>

#### Waive hire fees for one of two temporary groups

**When** — When including temporary hires in a battle this week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 15 is in effect in the changing-resource campaign.

**Choice** — Choose either the ordinary group or the single specialist.

**Result** — Each side can field up to three ordinary external hires or one specialist external hire without paying their fees. The event-provided hires leave at the end of the campaign week.

| Field | Value |
| --- | --- |
| d66 | 15 |
| ordinary max | 3 |
| specialist max | 1 |
| fee | 0 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration)

`m.scarcity_event_temporary_hires` · Source pp. 218

<a id="m.scarcity_event_passage"></a>

#### Permit risky passage through solid terrain

**When** — During movement through a wall or other solid board feature this week.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 16 is in effect in the changing-resource campaign.

**Check** — Roll D6 when the unit moves through a solid feature.

**Result** — The unit may ignore the solid feature for this movement if its endpoint is outside the feature. On a one or two remove the unit as a casualty.

| Field | Value |
| --- | --- |
| d66 | 16 |
| casualty faces | 1, 2 |
| endpoint must be outside | Yes |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Position](appendix-a-glossary.md#t.position) · [Casualty removal](appendix-a-glossary.md#t.casualty)

`m.scarcity_event_passage` · Source pp. 218

<a id="m.scarcity_event_round_deadline"></a>

#### Set a rolled battle deadline

**When** — At the start of each battle.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Weekly event 21 is in effect in the changing-resource campaign.

**Check** — Roll D6 and add three.

**Result** — The total sets the round limit. At that round’s conclusion evaluate ordinary victory conditions and rewards.

| Field | Value |
| --- | --- |
| d66 | 21 |
| roll | D6+3 |
| range | 4, 9 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Round](appendix-a-glossary.md#t.round) · [Battle](appendix-a-glossary.md#t.battle) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.scarcity_event_round_deadline` · Source pp. 219

<a id="m.scarcity_event_empty_rations"></a>

#### Empty food reserves and mark the whole roster hungry

**When** — At the start of the campaign week, then when feeding hungry members in the early phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 22 is in effect in the changing-resource campaign.

**Choice** — Choose which hungry members, if any, to feed by paying in the early phase.

**Result** — Every side discards its stored rations and every member starts the week hungry. In the early phase a side may pay 30 currency per hungry member to clear that condition in the same way as using one ration.

| Field | Value |
| --- | --- |
| d66 | 22 |
| early alternative cost | 30 |
| starting rations | 0 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Allocate supplies before selection](03-campaigns.md#m.campaign_ration) · [Apply the hunger strength penalty](03-campaigns.md#m.hunger_strength) · [Currency](appendix-a-glossary.md#t.currency)

`m.scarcity_event_empty_rations` · Source pp. 219

<a id="m.scarcity_event_repeat_assistance"></a>

#### Offer repeated post-battle assistance with a falling result

**When** — After each battle during the event week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 23 is in effect in the changing-resource campaign.

**Choice** — The side may take the additional assistance opportunity.

**Check** — Use the side’s own assistance table. Subtract the number of earlier assistance rolls it has made that week, with a minimum final result of two.

**Result** — Permit a roll after each battle in place of the usual once-at-week-start opportunity. The first roll has no event penalty, the second loses one and the third loses two.

| Field | Value |
| --- | --- |
| d66 | 23 |
| minimum result | 2 |
| reduction per prior roll | 1 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Resolve optional campaign assistance](04-moderated-play.md#m.campaign_assistance_roll) · [Campaign](appendix-a-glossary.md#t.campaign)

`m.scarcity_event_repeat_assistance` · Source pp. 219, 263

<a id="m.scarcity_event_wound_ignition"></a>

#### Check nearby units for burning whenever a unit is wounded

**When** — Whenever a unit is wounded, and when checking visibility in a dark encounter.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 24 is in effect in the changing-resource campaign.

**Check** — For each unit within 2 inches apply the ordinary burning-property test as on a hit.

**Result** — Resolve the burning tests for all qualifying nearby units. A unit with any minor injury counts as revealed while the darkness rules are in use.

| Field | Value |
| --- | --- |
| d66 | 24 |
| inclusive radius | 2 |
| burn on d6 | 4, 5, 6 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Expose the acting unit](06-encounters.md#m.dark_reveal) · [Minor injury](appendix-a-glossary.md#t.minor_injury)

`m.scarcity_event_wound_ignition` · Source pp. 86, 219, 328

<a id="m.scarcity_event_heightened_alterations"></a>

#### Enable or intensify persistent injury alteration

**When** — When considering a new lasting injury during this week.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 25 is in effect in the changing-resource campaign.

**Check** — In the late phase roll two D6 at the alteration risk check and retain the higher face.

**Result** — In the early phase enable the standard injury-alteration rules. In the late phase keep the ordinary qualifying injury types and modifiers and change the risk roll to the higher of two dice.

| Field | Value |
| --- | --- |
| d66 | 25 |
| early risk d6 | 1 |
| late risk d6 | 2 |
| late select | higher |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

`m.scarcity_event_heightened_alterations` · Source pp. 202, 219

<a id="m.scarcity_event_isolated_units"></a>

#### Use the isolated-activation hazard in every battle

**When** — When a unit activates during any battle in this event week.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 26 is in effect in the changing-resource campaign.

**Check** — For an isolated unit, use the D6 result of the isolated-activation rule.

**Result** — Apply the linked eight-inch isolation procedure to every battle. Preserve its hit, restricted movement and ordinary activation results.

| Field | Value |
| --- | --- |
| d66 | 26 |
| inclusive nonisolated distance | 8 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Resolve an isolated activation](06-encounters.md#m.isolation_event)

`m.scarcity_event_isolated_units` · Source pp. 219, 332

<a id="m.scarcity_event_bar_hires"></a>

#### Exclude temporary hires and take the higher partnership die

**When** — When building a force and when a side with a partnership is called upon to test it.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 31 is in effect in the changing-resource campaign.

**Check** — If testing an existing partnership, roll two D6 and use the higher face.

**Result** — No side may use temporary hires during this week. Apply the selected die to any required partnership test.

| Field | Value |
| --- | --- |
| d66 | 31 |
| temporary hires allowed | No |
| test d6 | 2 |
| select | higher |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [External partnership](appendix-a-glossary.md#t.partnership) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Apply the alternative partnership test interval](04-moderated-play.md#m.partnership_week_window)

`m.scarcity_event_bar_hires` · Source pp. 219, 282

<a id="m.scarcity_event_proxy_crew"></a>

#### Substitute a capped temporary roster for one battle

**When** — When a side is called on to play a battle this week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 32 is in effect in the changing-resource campaign.

**Choice** — Use the original or substitute roster.

**Result** — If suitable figures are available the participant may field a substitute roster. One specialist external hire commands it, two further specialists act as deputies, and ordinary external hires fill the remaining scenario crew places. Its rating cannot exceed the replaced roster’s rating.

**Exceptions and limits**

- If the scenario cap is below three, the printed substitute composition cannot fit; no reduced composition is specified.

| Field | Value |
| --- | --- |
| d66 | 32 |
| specialist commander | 1 |
| specialist deputies | 2 |
| fill to | scenario crew limit |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.scarcity_event_proxy_crew` · Source pp. 219

<a id="m.scarcity_event_replace_holding"></a>

#### Exchange an eligible holding for a randomly generated holding

**When** — At the beginning of the campaign week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 33 is in effect in the changing-resource campaign.

**Choice** — Select the controlled nonhome holding to surrender.

**Check** — Generate the replacement using the ordinary campaign holding table.

**Result** — Each participant relinquishes one controlled holding other than the protected home and replaces it with the generated holding.

**Exceptions and limits**

- If only the protected home remains, the source specifies no eligible surrender or alternate procedure.

| Field | Value |
| --- | --- |
| d66 | 33 |
| surrender | 1 |
| replace | 1 |
| protected home eligible | No |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Draw or roll a starting holding](03-campaigns.md#m.scarcity_holding_draw) · [Allocate the protected home and two random holdings](03-campaigns.md#m.scarcity_start_holdings) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.scarcity_event_replace_holding` · Source pp. 212, 213, 219

<a id="m.scarcity_event_hunger_strength"></a>

#### Replace the hunger strength penalty and prevent ordinary relief

**When** — When applying hunger effects during this week.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 34 is in effect in the changing-resource campaign.

**Check** — Roll D3 for the strength increase.

**Result** — A hungry unit adds D3 to strength in place of the ordinary one-point decrease. Feeding it a ration or carrying out the ordinary hunger-relief interaction no longer removes hunger during this week.

**Exceptions and limits**

- The entry does not supply a reroll cadence for the D3 strength benefit. Retain the selected die for the application being resolved.

| Field | Value |
| --- | --- |
| d66 | 34 |
| strength change | D3 |
| blocked relief | ration, hunger interaction |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Apply the hunger strength penalty](03-campaigns.md#m.hunger_strength) · [Clear hunger through an interaction](01-battle.md#m.hunger_relief) · [Allocate supplies before selection](03-campaigns.md#m.campaign_ration)

`m.scarcity_event_hunger_strength` · Source pp. 202, 219

<a id="m.scarcity_event_fragile_advantage"></a>

#### Give the leading allegiance a fragile encounter advantage

**When** — When rolling the pre-battle encounter and when evaluating the leading allegiance’s losses this week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 35 is in effect in the changing-resource campaign.

**Choice** — The side with the advantage chooses the scenario-roll adjustment.

**Check** — The leading allegiance may add 2, subtract 2 or leave the encounter roll unchanged.

**Result** — Use the adjusted result on the ordinary faction-conflict encounter table. If that allegiance loses even one battle during this week it loses the advantage to its rival as if it had lost more games than it won.

**Exceptions and limits**

- The source gives no result for an adjusted total outside 2–12. Record an unresolved result if the selected modifier takes it outside the table.

| Field | Value |
| --- | --- |
| d66 | 35 |
| encounter modifiers | -2, 0, 2 |
| losses for forfeit | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Select a faction-conflict battle from two dice](03-campaigns.md#m.conflict_encounter_table) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage)

`m.scarcity_event_fragile_advantage` · Source pp. 198, 208, 219

<a id="m.scarcity_event_extra_supply_die"></a>

#### Add a die to multi-hit ranged items

**When** — When rolling the firing dice of an item with the multiple-hit property.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 36 is in effect in the changing-resource campaign.

**Result** — Roll one firing die in addition to the item’s usual number. An item rated one now rolls two and one rated two now rolls three. Apply the ordinary hit and supply-symbol effects.

| Field | Value |
| --- | --- |
| d66 | 36 |
| additional firing dice | 1 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Roll the supply die](01-battle.md#m.shot_supply) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.scarcity_event_extra_supply_die` · Source pp. 88, 219

<a id="m.scarcity_event_contact_experience"></a>

#### Award bonus experience for contact removal and transform a later injury

**When** — At each enemy removal made with a contact or extended-contact item, and after a later persistent injury to its attacker during that battle.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 41 is in effect in the changing-resource campaign.

**Check** — Roll D3 additional experience for the qualifying removal.

**Result** — Award the experience for each qualifying removal. In the late phase a subsequent lasting injury of that unit in this battle automatically becomes the corresponding alteration.

**Exceptions and limits**

- Finishing actions do not qualify. If the referenced alteration table has no corresponding entry for the later injury, the source gives no replacement result.

| Field | Value |
| --- | --- |
| d66 | 41 |
| extra xp | D3 |
| later alteration phase | late |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Award direct-removal experience](03-campaigns.md#m.campaign_experience_direct) · [Replace specified persistent injuries with distinct profile changes](03-campaigns.md#m.conflict_altered_injury) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

`m.scarcity_event_contact_experience` · Source pp. 202, 203, 220

<a id="m.scarcity_event_fill_crew"></a>

#### Fill a crew shortage with available ordinary hires

**When** — During pre-battle crew selection.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 42 is in effect in the changing-resource campaign.

**Choice** — Fill any portion of the available shortfall.

**Result** — If the side lacks enough roster members to reach the scenario crew limit, it may fill the shortfall using ordinary external hires represented by available figures. Waive their hire fees.

| Field | Value |
| --- | --- |
| d66 | 42 |
| max hires | min(shortfall,available_models) |
| fee | 0 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Starting crew](appendix-a-glossary.md#t.starting_crew)

`m.scarcity_event_fill_crew` · Source pp. 220

<a id="m.scarcity_event_timed_failure"></a>

#### Switch to darkness and restrict walled-board doors after a rolled delay

**When** — At the start of each battle and once the rolled number of rounds has been played.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 43 is in effect in the changing-resource campaign.

**Check** — Each participant rolls a D6. Use the greater of the two faces as the number of rounds before the failure.

**Result** — After that many completed rounds apply darkness for the rest of the battle. On a walled board ordinary opening and closing cease and doors must be forced.

| Field | Value |
| --- | --- |
| d66 | 43 |
| d6 per side | 1 |
| select | higher |
| duration | remaining battle |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Apply low-light concealment](06-encounters.md#m.dark_conceal) · [Check low-light target eligibility](06-encounters.md#m.dark_range) · [Force a locked passage](01-battle.md#m.door_force) · [Round](appendix-a-glossary.md#t.round)

`m.scarcity_event_timed_failure` · Source pp. 17, 220, 328

<a id="m.scarcity_event_limited_multiplayer"></a>

#### Run an optional multiplayer cache contest

**When** — When the organizer elects to stage the event battle, then after it ends.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Weekly event 44 is in effect in the changing-resource campaign.

**Choice** — The organizer may hold the contest and any side may enter.

**Check** — Each participant receives D6×10 currency. The last side standing has a 6D6×10 haul award.

**Result** — Any side may participate with no more than three crew members. Losing participants still receive the participation amount. Award the larger haul to the last side standing.

**Exceptions and limits**

- For the last side record whether the 6D6 haul is in addition to or replaces its D6 payment.

| Field | Value |
| --- | --- |
| d66 | 44 |
| crew limit | 3 |
| participation | 10*D6 |
| last side | 10*6D6 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Scenario](appendix-a-glossary.md#t.scenario) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Currency](appendix-a-glossary.md#t.currency)

`m.scarcity_event_limited_multiplayer` · Source pp. 220

<a id="m.scarcity_event_resolve_impairment"></a>

#### Test resolve for a starting impairment

**When** — During pre-battle setup for every unit in each crew.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 45 is in effect in the changing-resource campaign.

**Check** — Make a resolve check for each participating unit.

**Result** — A unit failing the check begins the battle with the impairment condition.

| Field | Value |
| --- | --- |
| d66 | 45 |
| rating | [Resolve](appendix-a-glossary.md#t.resolve) |
| failure | impairment |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Resolve](appendix-a-glossary.md#t.resolve) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Impose an encounter-long penalty through a controlled asset](01-battle.md#m.holding_impose_impairment)

`m.scarcity_event_resolve_impairment` · Source pp. 16, 220

<a id="m.scarcity_event_reasoning_instability"></a>

#### Test reasoning for starting unstable control

**When** — After crews have been selected in the pre-battle sequence.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 46 is in effect in the changing-resource campaign.

**Check** — Each participating unit makes a reasoning check.

**Result** — A unit failing begins the battle with unstable control.

| Field | Value |
| --- | --- |
| d66 | 46 |
| rating | [Reasoning](appendix-a-glossary.md#t.reasoning) |
| failure | [Unstable control](appendix-a-glossary.md#t.unstable) |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Unstable control](appendix-a-glossary.md#t.unstable) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Resolve unstable control](01-battle.md#m.unstable_activation)

`m.scarcity_event_reasoning_instability` · Source pp. 16, 220

<a id="m.scarcity_event_extra_salvage"></a>

#### Bank one extra salvage opportunity after participating

**When** — After every battle in which the side took part.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 51 is in effect in the changing-resource campaign.

**Result** — Add one salvage roll to the participant’s allowance regardless of victory or defeat.

| Field | Value |
| --- | --- |
| d66 | 51 |
| extra salvage | 1 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table)

`m.scarcity_event_extra_salvage` · Source pp. 220

<a id="m.scarcity_event_intact_holdings"></a>

#### Temporarily use intact holding rewards during a plentiful week

**When** — When determining this week’s resource rules and holding rewards.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 52 is in effect in the changing-resource campaign.

**Result** — Treat deteriorated holdings as intact for this week. If the campaign is in its late phase use the early-phase rules for the week. The early-phase clause doubles the usual quantity of rewards from every holding, including recruits.

**Exceptions and limits**

- For a week originally in the late phase, record whether the closing doubling clause is read as universal or specific to an originally early-phase week.

| Field | Value |
| --- | --- |
| d66 | 52 |
| temporary intact | Yes |
| late effective phase | early |
| quantity multiplier | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield) · [Select the applicable weekly holding package](03-campaigns.md#m.scarcity_holding_schedule)

`m.scarcity_event_intact_holdings` · Source pp. 201, 213, 220

<a id="m.scarcity_event_classification_relief"></a>

#### Offer a classification change for joining or reaffirming allegiance one

**When** — At the beginning of the campaign week.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 53 is in effect in the changing-resource campaign.

**Choice** — An eligible side chooses whether to accept.

**Result** — An eligible class-two side may join allegiance one or reaffirm that allegiance if already with it. Taking that option removes its class-two status.

**Exceptions and limits**

- The native templates on pages 122 and 125 and the converted template on page 119 are ineligible.

| Field | Value |
| --- | --- |
| d66 | 53 |
| requires classification | 2 |
| target allegiance | one |
| excluded template refs | roster 122, roster 125, converted 119 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Two-market campaign](appendix-a-glossary.md#t.classification_series) · [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Change side classification](03-campaigns.md#m.campaign_class_switch)

`m.scarcity_event_classification_relief` · Source pp. 119, 122, 125, 220

<a id="m.scarcity_event_single_hire_contest"></a>

#### Field one specialist hire in an optional multiplayer contest

**When** — At week start, if participants elect to play the event contest.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — Weekly event 54 is in effect in the changing-resource campaign.

**Choice** — Enter voluntarily. A winning participant may retain the unit.

**Result** — Each entrant creates one specialist external hire and fields that unit as a crew of one. The participant whose unit is last standing may add it to their actual roster free for the rest of the current cycle.

**Exceptions and limits**

- The cited external-rulebook page is not a local page locator. Page 349 supplies the collection’s ordinary narrow-approach encounter; the event itself specifies multiplayer entrants and one-unit crews.

| Field | Value |
| --- | --- |
| d66 | 54 |
| crew size | 1 |
| retention fee | 0 |
| expires | cycle end |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Scenario-controlled unit](appendix-a-glossary.md#t.external_unit) · [Starting crew](appendix-a-glossary.md#t.starting_crew) · [Set up the narrow board and small crews](06-encounters.md#m.narrow_approach_setup) · [Check round-end presence in the narrow encounter](06-encounters.md#m.narrow_survivor_result)

`m.scarcity_event_single_hire_contest` · Source pp. 220, 349

<a id="m.scarcity_event_availability_or_salvage"></a>

#### Improve weapon availability or choose between two salvage results

**When** — When determining weapon rarity or making a salvage roll, according to campaign phase.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 55 is in effect in the changing-resource campaign.

**Choice** — Choose one salvage result when the late-phase effect applies.

**Check** — In the late phase generate two independent salvage results and choose either.

**Result** — In the early phase reduce every weapon’s rarity by three. In the late phase apply one of the two rolled salvage results.

| Field | Value |
| --- | --- |
| d66 | 55 |
| early weapon rarity delta | -3 |
| late rolls | 2 |
| late kept | 1 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Set rare availability for two markets](03-campaigns.md#m.market_two_channel_rare) · [Resolve one salvage opportunity](03-campaigns.md#m.scarcity_salvage_table) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.scarcity_event_availability_or_salvage` · Source pp. 201, 221

<a id="m.scarcity_event_ability_substitution"></a>

#### Test an ability-caused casualty for substitution

**When** — When an ability removes a unit as a casualty.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 56 is in effect in the changing-resource campaign.

**Choice** — If a model is available choose whether to substitute; separately choose whether to retain it.

**Check** — The removed unit makes a resolve check.

**Result** — On success remove it normally and roll for lasting injury. On failure give it persistent injury result 66; if a suitable figure exists the side may replace it with the randomized independent unit under its own control. The side may retain the replacement between battles, subject to the usual control test.

| Field | Value |
| --- | --- |
| d66 | 56 |
| failed check result | 66 |
| replacement | [Roll six independent permanent characteristics](02-rosters.md#m.major_rolled_profile) |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Resolve](appendix-a-glossary.md#t.resolve) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Roll six independent permanent characteristics](02-rosters.md#m.major_rolled_profile) · [Resolve the randomized roster member’s retention after battle](02-rosters.md#m.major_wrap_restraint)

`m.scarcity_event_ability_substitution` · Source pp. 128, 206, 221

<a id="m.scarcity_event_additional_rations"></a>

#### Buy early rations or receive one after a late-phase battle

**When** — On each early-phase visit to the primary market, or after any late-phase battle.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 61 is in effect in the changing-resource campaign.

**Result** — In the early phase buy rations at ten currency each, up to one per member on the whole roster per visit. In the late phase give each participating side one extra ration after each battle regardless of the outcome.

| Field | Value |
| --- | --- |
| d66 | 61 |
| currency each | 10 |
| per visit limit | roster count |
| late extra | 1 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Allocate supplies before selection](03-campaigns.md#m.campaign_ration) · [Currency](appendix-a-glossary.md#t.currency) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_event_additional_rations` · Source pp. 221

<a id="m.scarcity_event_leadership_contest"></a>

#### Resolve a challenge to the roster commander

**When** — At the start of the week for each side.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 62 is in effect in the changing-resource campaign.

**Check** — Place the commander and selected challenger 12 inches apart. Roll for priority to determine the first activation.

**Result** — Select the highest-valued available roster member other than the commander: this is the second-highest member when the commander has highest value. Fight the contest. A last-standing commander keeps the existing arrangement; a victorious challenger becomes commander and the former commander becomes a deputy.

**Exceptions and limits**

- Another participant or the organizer is preferred to control the challenger. No rule selects among equally valuable challengers, supplies a missing challenger or resolves a contest with no winner.

| Field | Value |
| --- | --- |
| d66 | 62 |
| initial gap | 12 |
| challenger | highest other value |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Commander](appendix-a-glossary.md#t.commander) · [Deputy](appendix-a-glossary.md#t.deputy) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Priority marker](appendix-a-glossary.md#t.order_marker)

`m.scarcity_event_leadership_contest` · Source pp. 221

<a id="m.scarcity_event_unaligned_experience"></a>

#### Gain participation experience for a neutral or uncredited allegiance result

**When** — At the beginning of the early event week, or when deciding whether late-phase victories count for an allegiance.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 63 is in effect in the changing-resource campaign.

**Choice** — Choose whether to become unaligned in the early phase or to withhold victory credit in the late phase.

**Result** — In the early phase a side may become unaligned. Each participating unit from any unaligned side earns one extra experience in each battle that week. In the late phase a side may withhold its victories from its allegiance tally. If it does so, give each participating unit one extra experience.

| Field | Value |
| --- | --- |
| d66 | 63 |
| extra xp per participating unit | 1 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Select the starting allegiance permitted by the roster template](03-campaigns.md#m.conflict_alignment) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Experience balance](appendix-a-glossary.md#t.unit_experience)

`m.scarcity_event_unaligned_experience` · Source pp. 198, 221

<a id="m.scarcity_event_casualty_area"></a>

#### Inflict an area hit before removing a casualty

**When** — Whenever a unit goes out as a casualty, before lifting it from the board.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 65 is in effect in the changing-resource campaign.

**Result** — Centre a three-inch circular marker on that unit. Every unit under the marker immediately takes a strength-three hit with neutral penetration, one damage and the displacement property.

| Field | Value |
| --- | --- |
| d66 | 65 |
| diameter inches | 3 |
| strength | 3 |
| penetration | 0 |
| damage | 1 |
| displacement | Yes |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Casualty removal](appendix-a-glossary.md#t.casualty) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Apply numeric damage](01-battle.md#m.impact_damage) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.scarcity_event_casualty_area` · Source pp. 86, 221

<a id="m.scarcity_event_opposed_support"></a>

#### Apply different protective benefits to the two opposed allegiances

**When** — During the event week, when a qualifying side checks morale, command, composure or lasting injury.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Weekly event 66 is in effect in the changing-resource campaign.

**Choice** — Allegiance one may elect to reroll a lasting-injury result.

**Check** — Add two to command and composure checks for units of allegiance one.

**Result** — Allegiance one may reroll lasting-injury results for its members. Allegiance two automatically passes all its required collective morale tests. The event gives no such benefit to unaligned sides.

| Field | Value |
| --- | --- |
| d66 | 66 |
| one mental roll bonus | 2 |
| one lasting retry | Yes |
| two automatic collective pass | Yes |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Test collective morale](01-battle.md#m.side_morale_test)

`m.scarcity_event_opposed_support` · Source pp. 206, 221

<a id="m.scarcity_event_suppress_abilities"></a>

#### Suppress abilities and worsen mental checks

**When** — Throughout the event week.  
**Actor** — [Unit](appendix-a-glossary.md#t.unit)

**Applies when** — Weekly event 64 is in effect in the changing-resource campaign.

**Check** — Subtract two from all units’ command and composure check rolls.

**Result** — Units cannot use the focus abilities governed by the ability-attempt procedure. Reduce strength and resistance by two each, to a minimum of one, for designated entities and their host profiles. The host family is the first family in the independent-unit table on page 268.

**Exceptions and limits**

- The second family on that table does not qualify solely by being an independent unit.

| Field | Value |
| --- | --- |
| d66 | 64 |
| profile delta | -2 |
| profile floor | 1 |
| check modifier | -2 |


**Related rules** — [Select an optional weekly event](03-campaigns.md#m.scarcity_week_event) · [Activate a rated ability](01-battle.md#m.ability_attempt) · [Set the complication’s difficulty and profile family](04-moderated-play.md#m.complication_class) · [Command](appendix-a-glossary.md#t.command) · [Composure](appendix-a-glossary.md#t.composure) · [Strength](appendix-a-glossary.md#t.strength) · [Resistance](appendix-a-glossary.md#t.resistance) · [Ability effect](appendix-a-glossary.md#t.ability_effect)

`m.scarcity_event_suppress_abilities` · Source pp. 221, 267, 268

<a id="m.conflict_variant_awards"></a>

#### Compare each variant’s additional award measure

**When** — When the campaign ends.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator and participants use this optional faction-conflict campaign variant.

**Result** — Reversal gives an award for the highest rating among remaining second-faction sides. Open warfare compares destroyed holdings. The four-faction variant compares rating separately within each affiliation. The hunger variant compares consumed holdings, survival compares improved holdings and conversion compares infection of enemy members. Return every tied maximum for adjudication.

**Related rules** — [Configure an optional campaign structure](03-campaigns.md#m.conflict_variant_setup) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.conflict_variant_awards` · Source pp. 222, 223, 224

<a id="m.scarcity_reverse_sequence"></a>

#### Run scarcity phases in reverse

**When** — At setup and at the ends of eligible campaign weeks  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The organizer uses the reversed phase variant.

**Result** — Start with the late resource regime and every holding deteriorated. After the break switch to the early regime. During this second active phase, at weekly close when allegiance one has advantage, each participant must restore one of their holdings.

**Exceptions and limits**

- During the first active phase all holdings remain deteriorated.

**Related rules** — [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule) · [Determine next week’s advantage](03-campaigns.md#m.scarcity_weekly_advantage) · [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield)

`m.scarcity_reverse_sequence` · Source pp. 198, 201, 213, 222

<a id="m.scarcity_reverse_subsidy"></a>

#### Pay a weekly allegiance subsidy

**When** — When each campaign week begins  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The reversed changing-resource variant is active and the side has allegiance one.

**Check** — Sum 2D6.

**Result** — Add 10 times the sum of two D6 in currency to the side’s reserve.

**Related rules** — [Run scarcity phases in reverse](03-campaigns.md#m.scarcity_reverse_sequence) · [Currency](appendix-a-glossary.md#t.currency) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.scarcity_reverse_subsidy` · Source pp. 222

<a id="m.conflict_open_war"></a>

#### Fix factions, open the standard market and allow holding destruction

**When** — At founding, when acquiring gear and after taking an opposing holding.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator and participants use this optional faction-conflict campaign variant.

**Choice** — Declare for either faction. After a capture choose whether to destroy the holding.

**Result** — All sides declare at founding and keep that allegiance. Sides sharing an allegiance may fight. All standard-market items are common and may be selected at founding. Destruction permanently removes a captured holding. Count removals for the additional distinction.

**Related rules** — [Determine territory loss from the battle casualty ratio](03-campaigns.md#m.conflict_transfer) · [Compare each variant’s additional award measure](03-campaigns.md#m.conflict_variant_awards)

`m.conflict_open_war` · Source pp. 222

<a id="m.conflict_variant_setup"></a>

#### Configure an optional campaign structure

**When** — Before founding the participating sides.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator and participants use this optional faction-conflict campaign variant.

**Choice** — Choose a variant, or use these structures as inspiration for moderator-created campaigns.

**Result** — The reversed sequence begins late and finishes early. Open warfare fixes two opposing affiliations. The four-faction series and survival both run two late phases separated by downtime. The hunger variant applies food pressure in both phases. Conversion replaces the second allegiance with a group that members cannot leave. Use the variant-specific additional distinctions at closure.

**Related rules** — [Schedule changing resource access](03-campaigns.md#m.scarcity_phase_schedule) · [Run scarcity phases in reverse](03-campaigns.md#m.scarcity_reverse_sequence) · [Fix factions, open the standard market and allow holding destruction](03-campaigns.md#m.conflict_open_war) · [Count weekly victories among four fixed factions](03-campaigns.md#m.conflict_four_factions) · [Apply hunger throughout the campaign and consume captured holdings](03-campaigns.md#m.conflict_variant_hunger) · [Double salvage rewards, improve ruined assets and test unfed members](03-campaigns.md#m.conflict_variant_survival) · [Accumulate member marks and test for permanent side conversion](03-campaigns.md#m.conflict_variant_conversion) · [Compare each variant’s additional award measure](03-campaigns.md#m.conflict_variant_awards)

`m.conflict_variant_setup` · Source pp. 222, 223, 224

<a id="m.conflict_four_factions"></a>

#### Count weekly victories among four fixed factions

**When** — At founding, each weekly close and final tally.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator and participants use this optional faction-conflict campaign variant.

**Choice** — Every side chooses one of four permanent affiliations.

**Result** — Use the late regime on both sides of downtime. Ignore ordinary affiliated and unaligned benefits. For ordinary weekly advantage effects the second original faction is always favoured. For encounter choice only, use the new faction with most wins that week. Count those weeks per faction. At closure the highest week count wins the campaign, and the highest-rated roster in each faction earns its distinction.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Configure an optional campaign structure](03-campaigns.md#m.conflict_variant_setup) · [Select a faction-conflict battle from two dice](03-campaigns.md#m.conflict_encounter_table) · [Compare each variant’s additional award measure](03-campaigns.md#m.conflict_variant_awards)

`m.conflict_four_factions` · Source pp. 223

<a id="m.conflict_variant_hunger"></a>

#### Apply hunger throughout the campaign and consume captured holdings

**When** — Throughout both active phases, at settlement and when capturing a territory.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator and participants use this optional faction-conflict campaign variant.

**Choice** — During the early phase take the scenario’s ration reward in place of its currency reward if desired.

**Check** — At the standard market use rarity ten and a D3 price in tens for each ration.

**Result** — Limit purchases across each post-battle sequence to the number of members. Every captured holding is consumed and removed. For the rest of that campaign week its captor need not feed members to stave off hunger. Track consumed holdings for the additional award.

**Related rules** — [Determine territory loss from the battle casualty ratio](03-campaigns.md#m.conflict_transfer) · [Clear hunger through an interaction](01-battle.md#m.hunger_relief) · [Compare each variant’s additional award measure](03-campaigns.md#m.conflict_variant_awards)

`m.conflict_variant_hunger` · Source pp. 223

<a id="m.conflict_variant_survival"></a>

#### Double salvage rewards, improve ruined assets and test unfed members

**When** — During both late phases, at scenario reward and when food is due.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator and participants use this optional faction-conflict campaign variant.

**Choice** — A side can spend ten salvage rolls once to improve a ruined holding.

**Check** — A hungry member left unfed when food is due tests resistance.

**Result** — Ignore all allegiance rules. Double scenario salvage rewards, doubling the number of dice for a variable award. Improvement permanently doubles a holding’s ration output and persists through transfer. A failed food check deletes the member. Feeding removes hunger normally. Count improved holdings for the additional award.

**Related rules** — [Controlled asset](appendix-a-glossary.md#t.holding) · [Bank and redeem salvage rolls](03-campaigns.md#m.scarcity_bank_salvage) · [Test a unit rating](01-battle.md#m.characteristic_check) · [Compare each variant’s additional award measure](03-campaigns.md#m.conflict_variant_awards)

`m.conflict_variant_survival` · Source pp. 224

<a id="m.conflict_variant_conversion"></a>

#### Accumulate member marks and test for permanent side conversion

**When** — At founding, after contact casualties, at weekly close and at weekly opening.  
**Actor** — [Campaign organizer](appendix-a-glossary.md#t.campaign_manager)

**Applies when** — The moderator and participants use this optional faction-conflict campaign variant.

**Choice** — Ordinary changes of allegiance remain available until the side joins the replacement second faction.

**Check** — An opposing member removed in contact by the conversion faction tests resolve. On failure mark that member. Once at least three different members are marked, test the commander’s resolve at every weekly close.

**Result** — The rosters on pages 131 and 132 start with the conversion faction. Joining this faction is permanent. A failed commander test converts both roster type and allegiance under the page 131 procedure. If every side has converted at weekly opening, end the campaign and tally awards immediately. Count enemy members marked for the extra distinction.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Compare each variant’s additional award measure](03-campaigns.md#m.conflict_variant_awards)

`m.conflict_variant_conversion` · Source pp. 224

<a id="topic-225"></a>

## Standard and restricted markets

Look up the offer in the market the roster can visit. Read its price, availability class and threshold together. A matching roster-list entry takes precedence for that roster. An ammunition row can require a particular host and unlock only the listed modes. Equipment recovered into reserve can be assigned to an eligible recruit without another purchase, including previously purchased market equipment (pp. 225–231).

Check carrying slots and accessories when assigning the item. A two-slot weapon uses two of the carrier’s available choices. Mutually exclusive marked accessories cannot share one weapon. A listed implant upgrade has its own price and threshold. Use the appropriate market visit and availability procedures for the current campaign (pp. 225, 228–229).

### Specification

<a id="m.asset_return_old_gear"></a>

#### Put replaced personal equipment into reserve

**When** — When a member purchases new personal equipment.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The old gear is currently assigned to that member.

**Choice** — The participant may return previously equipped nonweapon gear to inventory.

**Result** — Remove each returned item from the member and add it to roster inventory. Retaining the old item is permitted.

**Related rules** — [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.asset_return_old_gear` · Source pp. 225

<a id="m.market_list_225"></a>

#### Look up standard market offers on page 225

**When** — During an eligible market visit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the indicated tabletop market listing.

**Choice** — Select the item and its printed configuration.

**Check** — For rare or restricted offers compare the applicable availability score with the listing.

**Result** — Use the listed cost and availability class for this offer, including explicit roster-specific rarity adjustments. Each numbered row is one offer. Special ammunition and accessories retain their host restrictions. Apply permitted template precedence and roster equipment limits before assigning purchases.

| Field | Value |
| --- | --- |
| market | standard |


**offers**

| Entry | Price | Class | Score | Row | Item | Category | Profile | Included modes | Requires host profile | Unlocks modes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15 | common | — | 1 | automatic rifle | basic | [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) | standard | · | · |
| 2 | 55 | rare | 8 | 2 | bolt rifle | basic | [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) | standard | · | · |
| 3 | 70 | rare | 7 | 3 | close scatter kit | basic | [Eight-mode profile with taper, circle and repeating attacks](01-battle.md#m.profile_catalogue_mixed_area_eight_modes) | repeating displacement, variable wound template | · | · |
| 4 | 30 | rare | 8 | 4 | close scatter ignition | basic | · | · | [Eight-mode profile with taper, circle and repeating attacks](01-battle.md#m.profile_catalogue_mixed_area_eight_modes) | burning |
| 5 | 15 | common | — | 5 | light rifle | basic | [Readily replenished long-range profile with a penetration upgrade](01-battle.md#m.profile_catalogue_long_easy_supply) | standard | · | · |
| 6 | 10 | common | — | 6 | salvaged automatic rifle | basic | [Repeating long-range profile with reduced supply](01-battle.md#m.profile_catalogue_long_reduced_supply_burst) | standard | · | · |
| 7 | 15 | common | — | 7 | short scattergun | basic | [Compact multi-hit profile and five alternate supplies](01-battle.md#m.profile_catalogue_compact_multi_hit) | standard | · | · |
| 8 | 30 | common | — | 8 | scattergun kit | basic | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | solid, spread | · | · |
| 9 | 20 | rare | 9 | 9 | scatter tracking | basic | · | · | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | long-band displacement |
| 10 | 15 | rare | 8 | 10 | scatter ignition | basic | · | · | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | burning damage |
| 11 | 10 | common | — | 11 | thrown blades | basic | [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) | standard | · | · |
| 12 | 10 | common | — | 12 | automatic sidearm | sidearm | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | standard | · | · |
| 13 | 10 | rare | 8 | 13 | sidearm fragment load | sidearm | · | · | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | penetration |
| 14 | 10 | rare | 8 | 14 | sidearm stopping load | sidearm | · | · | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | strength |
| 15 | 45 | rare | 8 | 15 | bolt sidearm | sidearm | [Two-damage sidearm and ammunition options](01-battle.md#m.profile_catalogue_high_damage) | standard | · | · |
| 16 | 65 | rare | 10 | 16 | paired auto flame | sidearm | [Primary and secondary profiles for combined equipment](01-battle.md#m.profile_catalogue_dual) | primary repeating, secondary template | · | · |
| 17 | 50 | rare | 10 | 17 | paired auto plasma | sidearm | [Primary and secondary profiles for combined equipment](01-battle.md#m.profile_catalogue_dual) | primary repeating, secondary high strength | · | · |
| 18 | 110 | rare | 11 | 18 | paired bolt flame | sidearm | [Primary and secondary profiles for combined equipment](01-battle.md#m.profile_catalogue_dual) | primary high damage, secondary template | · | · |
| 19 | 80 | rare | 11 | 19 | paired bolt plasma | sidearm | [Primary and secondary profiles for combined equipment](01-battle.md#m.profile_catalogue_dual) | primary high damage, secondary high strength | · | · |
| 20 | 40 | rare | 8 | 20 | paired light plasma | sidearm | [Primary and secondary profiles for combined equipment](01-battle.md#m.profile_catalogue_dual) | primary plentiful, secondary high strength | · | · |
| 21 | 75 | rare | 8 | 21 | flame sidearm | sidearm | [Handheld tapered-area profile](01-battle.md#m.profile_catalogue_burning) | standard | · | · |
| 22 | 10 | common | — | 22 | light sidearm | sidearm | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) | standard | · | · |
| 23 | 30 | rare | 9 | 23 | toxin sidearm | sidearm | [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) | standard | · | · |
| 24 | 50 | rare | 9 | 24 | plasma sidearm | sidearm | [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) | lower output, higher output | · | · |
| 25 | 5 | common | — | 25 | salvaged auto sidearm | sidearm | [Repeating sidearm with reduced supply](01-battle.md#m.profile_catalogue_sidearm_reduced_supply_burst) | standard | · | · |
| 26 | 5 | common | — | 26 | light slug sidearm | sidearm | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | standard | · | · |
| 27 | 5 | rare | 7 | 27 | expanding slug | sidearm | · | · | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | increased strength |
| 28 | 90 | rare | 9 | 28 | restraint sidearm | sidearm | [Quiet binding template profile](01-battle.md#m.profile_catalogue_sidearm_silent_binding) | standard | · | · |


**Related rules** — [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Restrict attachments by market category](03-campaigns.md#m.market_no_attachment_categories) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Handheld tapered-area profile](01-battle.md#m.profile_catalogue_burning) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Compact multi-hit profile and five alternate supplies](01-battle.md#m.profile_catalogue_compact_multi_hit) · [Primary and secondary profiles for combined equipment](01-battle.md#m.profile_catalogue_dual) · [Two-damage sidearm and ammunition options](01-battle.md#m.profile_catalogue_high_damage) · [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) · [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) · [Readily replenished long-range profile with a penetration upgrade](01-battle.md#m.profile_catalogue_long_easy_supply) · [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) · [Repeating long-range profile with reduced supply](01-battle.md#m.profile_catalogue_long_reduced_supply_burst) · [Eight-mode profile with taper, circle and repeating attacks](01-battle.md#m.profile_catalogue_mixed_area_eight_modes) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Repeating sidearm with reduced supply](01-battle.md#m.profile_catalogue_sidearm_reduced_supply_burst) · [Quiet binding template profile](01-battle.md#m.profile_catalogue_sidearm_silent_binding) · [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.market_list_225` · Source pp. 225

<a id="m.market_list_226"></a>

#### Look up standard market offers on page 226

**When** — During an eligible market visit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the indicated tabletop market listing.

**Choice** — Select the item and its printed configuration.

**Check** — For rare or restricted offers compare the applicable availability score with the listing.

**Result** — Use the listed cost and availability class for this offer, including explicit roster-specific rarity adjustments. Each numbered row is one offer. Special ammunition and accessories retain their host restrictions. Apply permitted template precedence and roster equipment limits before assigning purchases.

| Field | Value |
| --- | --- |
| market | standard |


**offers**

| Entry | Price | Class | Score | Row | Item | Category | Weapon slots | Roster rarity | Single use in paired launcher | Compatible with | Exclusive optic |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 110 | rare | 9 | 1 | heavy tether | heavy | 2 | · | · | · | · |
| 2 | 160 | rare | 10 | 2 | heavy bolt | heavy | 2 | · | · | · | · |
| 3 | 195 | rare | 10 | 3 | heavy flame | heavy | 2 | · | · | · | · |
| 4 | 130 | rare | 7 | 4 | heavy automatic | heavy | 2 | · | · | · | · |
| 5 | 155 | rare | 10 | 5 | heavy light | heavy | 2 | · | · | · | · |
| 6 | 125 | rare | 9 | 6 | excavation beam | heavy | 2 | roster 105 = 8 | · | · | · |
| 7 | 165 | rare | 10 | 7 | guided launcher kit | heavy | 2 | · | · | · | · |
| 8 | 180 | rare | 11 | 8 | heavy heat | heavy | 2 | · | · | · | · |
| 9 | 130 | rare | 11 | 9 | heavy plasma | heavy | 2 | · | · | · | · |
| 10 | 140 | rare | 10 | 10 | heavy seismic | heavy | 2 | · | · | · | · |
| 11 | 110 | rare | 10 | 11 | paired auto flame rifle | special | · | · | · | · | · |
| 12 | 30 | rare | 7 | 12 | paired auto fragment launcher | special | · | · | · | · | · |
| 13 | 180 | rare | 8 | 13 | paired bolt flame rifle | special | · | · | · | · | · |
| 14 | 170 | rare | 12 | 14 | paired bolt heat | special | · | · | · | · | · |
| 15 | 90 | rare | 10 | 15 | paired bolt toxin | special | · | · | · | · | · |
| 16 | 115 | rare | 10 | 16 | paired bolt plasma rifle | special | · | · | · | · | · |
| 17 | 140 | rare | 7 | 17 | flame projector | special | · | · | · | · | · |
| 18 | 120 | rare | 11 | 18 | gravity projector | special | · | · | · | · | · |
| 19 | 40 | rare | 7 | 19 | launcher vegetation | special | · | · | Yes | · | · |
| 20 | 30 | common | — | 20 | launcher signal | special | · | · | Yes | · | · |
| 21 | 65 | rare | 8 | 21 | launcher kit | special | · | · | · | · | · |
| 22 | 35 | rare | 9 | 22 | launcher choking | special | · | · | · | · | · |
| 23 | 15 | rare | 9 | 23 | launcher blinding | special | · | · | · | · | · |
| 24 | 100 | rare | 12 | 24 | launcher plasma | special | · | · | · | · | · |
| 25 | 45 | rare | 10 | 25 | launcher fear | special | · | · | · | · | · |
| 26 | 15 | common | — | 26 | launcher smoke | special | · | · | · | · | · |
| 27 | 20 | common | — | 27 | precision light | special | · | · | · | · | · |
| 28 | 30 | rare | 7 | 28 | precision rifle | special | · | · | · | · | · |
| 29 | 135 | rare | 11 | 29 | heat rifle | special | · | · | · | · | · |
| 30 | 40 | rare | 9 | 30 | toxin rifle | special | · | · | · | · | · |
| 31 | 100 | rare | 9 | 31 | plasma rifle | special | · | · | · | · | · |
| 32 | 125 | rare | 9 | 32 | restraint projector | special | · | · | · | · | · |
| 33 | 30 | rare | 7 | 33 | thrown vegetation | thrown | · | · | · | · | · |
| 34 | 35 | rare | 8 | 34 | thrown blast | thrown | · | · | · | · | · |
| 35 | 50 | rare | 9 | 35 | thrown choking | thrown | · | · | · | · | · |
| 36 | 50 | rare | 12 | 36 | thrown demolition | thrown | · | · | · | · | · |
| 37 | 20 | common | — | 37 | thrown signal | thrown | · | · | · | · | · |
| 38 | 30 | common | — | 38 | thrown fragment | thrown | · | · | · | · | · |
| 39 | 40 | common | — | 39 | thrown adhesive | thrown | · | · | · | · | · |
| 40 | 40 | rare | 7 | 40 | thrown ignition | thrown | · | · | · | · | · |
| 41 | 45 | rare | 8 | 41 | thrown penetrator | thrown | · | · | · | · | · |
| 42 | 60 | rare | 11 | 42 | thrown heat | thrown | · | · | · | · | · |
| 43 | 15 | rare | 9 | 43 | thrown blinding | thrown | · | · | · | · | · |
| 44 | 90 | rare | 10 | 44 | thrown plasma | thrown | · | · | · | · | · |
| 45 | 45 | rare | 10 | 45 | thrown fear | thrown | · | · | · | · | · |
| 46 | 15 | common | — | 46 | thrown smoke | thrown | · | · | · | · | · |
| 47 | 15 | rare | 8 | 47 | thrown stun | thrown | · | · | · | · | · |
| 48 | 20 | rare | 8 | 48 | muzzle cover | accessory | · | · | · | sidearm, basic | · |
| 49 | 20 | common | — | 49 | boosted light cell | accessory | · | · | · | compatible light weapon | · |
| 50 | 40 | rare | 8 | 50 | thermal optic | accessory | · | · | · | any ranged | Yes |
| 51 | 35 | rare | 9 | 51 | aiming projector | accessory | · | · | · | sidearm, basic, special | · |
| 52 | 35 | rare | 9 | 52 | stationary optic | accessory | · | · | · | basic, special, heavy | Yes |
| 53 | 60 | rare | 10 | 53 | heavy support | accessory | · | · | · | heavy | · |
| 54 | 25 | common | — | 54 | distance optic | accessory | · | · | · | sidearm, basic, special | Yes |


**Related rules** — [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Restrict attachments by market category](03-campaigns.md#m.market_no_attachment_categories) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.market_list_226` · Source pp. 226

<a id="m.market_list_227"></a>

#### Look up standard market offers on page 227

**When** — During an eligible market visit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the indicated tabletop market listing.

**Choice** — Select the item and its printed configuration.

**Check** — For rare or restricted offers compare the applicable availability score with the listing.

**Result** — Use the listed cost and availability class for this offer, including explicit roster-specific rarity adjustments. Each numbered row is one offer. Special ammunition and accessories retain their host restrictions. Apply permitted template precedence and roster equipment limits before assigning purchases.

| Field | Value |
| --- | --- |
| market | standard |


**offers**

| Entry | Price | Class | Score | Row | Item | Category | Compatible with | Weapon slots | Roster rarity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15 | rare | 9 | 1 | auto vegetation | ammunition | automatic rifle or sidearm including salvaged, heavy automatic, paired automatic component | · | · |
| 2 | 10 | rare | 8 | 2 | auto luminous | ammunition | automatic rifle or sidearm including salvaged, heavy automatic, paired automatic component | · | · |
| 3 | 20 | rare | 9 | 3 | auto radiation | ammunition | automatic rifle or sidearm including salvaged, heavy automatic, paired automatic component | · | · |
| 4 | 15 | rare | 9 | 4 | scatter vegetation | ammunition | standard close or short scattergun | · | · |
| 5 | 10 | rare | 8 | 5 | scatter luminous | ammunition | standard close or short scattergun | · | · |
| 6 | 20 | rare | 9 | 6 | scatter radiation | ammunition | standard close or short scattergun | · | · |
| 7 | 15 | common | — | 7 | bolt adhesive | ammunition | bolt rifle, bolt sidearm, heavy bolt, paired bolt component | · | · |
| 8 | 80 | rare | 10 | 8 | light rigid armour | armour | · | · | · |
| 9 | 100 | rare | 11 | 9 | heavy rigid armour | armour | · | · | · |
| 10 | 10 | common | — | 10 | fragment armour | armour | · | · | · |
| 11 | 20 | rare | 10 | 11 | hardened fragment | armour | · | · | · |
| 12 | 20 | rare | 8 | 12 | layered fragment | armour | · | · | · |
| 13 | 35 | rare | 11 | 13 | hardened layered fragment | armour | · | · | · |
| 14 | 10 | rare | 10 | 14 | hazard suit | armour | · | · | · |
| 15 | 15 | common | — | 15 | mesh protection | armour | · | · | · |
| 16 | 60 | rare | 11 | 16 | flash field | field | · | · | · |
| 17 | 70 | rare | 12 | 17 | displacement field | field | · | · | · |
| 18 | 50 | rare | 10 | 18 | deflection field | field | · | · | · |
| 19 | 10 | common | — | 19 | axe | contact | · | · | · |
| 20 | 20 | common | — | 20 | carving sword | contact | · | · | · |
| 21 | 45 | rare | 7 | 21 | motor cleaver | contact | · | · | · |
| 22 | 25 | common | — | 22 | short cleaver | contact | · | · | · |
| 23 | 60 | rare | 7 | 23 | motor polearm | contact | · | 2 | · |
| 24 | 30 | rare | 9 | 24 | motor axe | contact | · | · | · |
| 25 | 25 | rare | 8 | 25 | motor sword | contact | · | · | · |
| 26 | 25 | rare | 10 | 26 | wearable beam | contact | · | · | · |
| 27 | 15 | common | — | 27 | fighting blade | contact | · | · | · |
| 28 | 15 | common | — | 28 | hooked blade | contact | · | · | · |
| 29 | 20 | common | — | 29 | flail | contact | · | · | · |
| 30 | 80 | rare | 7 | 30 | heavy motor cleaver | contact | · | · | · |
| 31 | 135 | rare | 9 | 31 | industrial shear | contact | · | 2 | roster 105 = 8 · roster 103 = 8 |
| 32 | 90 | rare | 9 | 32 | industrial drill | contact | · | 2 | · |
| 33 | 120 | rare | 9 | 33 | industrial saw | contact | · | 2 | · |
| 34 | 85 | rare | 10 | 34 | beam cutter | contact | · | · | · |
| 35 | 10 | common | — | 35 | club | contact | · | · | · |
| 36 | 35 | rare | 8 | 36 | energized axe | contact | · | · | · |
| 37 | 45 | rare | 8 | 37 | energized hammer | contact | · | · | · |
| 38 | 25 | rare | 9 | 38 | energized knife | contact | · | · | · |
| 39 | 30 | rare | 8 | 39 | energized maul | contact | · | · | · |
| 40 | 40 | rare | 8 | 40 | energized pick | contact | · | · | · |
| 41 | 50 | rare | 9 | 41 | energized sword | contact | · | · | · |
| 42 | 55 | rare | 9 | 42 | rotary saw | contact | · | · | · |
| 43 | 35 | rare | 10 | 43 | powered claw | contact | · | · | · |
| 44 | 30 | rare | 8 | 44 | electrical baton | contact | · | · | · |
| 45 | 25 | rare | 9 | 45 | electrical staff | contact | · | · | · |
| 46 | 20 | rare | 9 | 46 | toxin knife | contact | · | · | · |
| 47 | 35 | rare | 9 | 47 | toxin sword | contact | · | · | · |
| 48 | 20 | rare | 6 | 48 | sword | contact | · | · | · |
| 49 | 70 | rare | 11 | 49 | impact hammer | contact | · | · | · |
| 50 | 25 | common | — | 50 | long axe | contact | · | 2 | · |
| 51 | 35 | common | — | 51 | long hammer | contact | · | 2 | · |


**Related rules** — [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Restrict attachments by market category](03-campaigns.md#m.market_no_attachment_categories) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.market_list_227` · Source pp. 227

<a id="m.market_list_228"></a>

#### Look up standard market offers on page 228

**When** — During an eligible market visit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the indicated tabletop market listing.

**Choice** — Select the item and its printed configuration.

**Check** — For rare or restricted offers compare the applicable availability score with the listing.

**Result** — Use the listed cost and availability class for this offer, including explicit roster-specific rarity adjustments. Each numbered row is one offer. Special ammunition and accessories retain their host restrictions. Apply permitted template precedence and roster equipment limits before assigning purchases.

| Field | Value |
| --- | --- |
| market | standard |


**offers**

| Entry | Price | Class | Score | Row | Item | Category | Roster rarity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 65 | rare | 13 | 1 | cardiac implant | implant | · |
| 2 | 45 | rare | 13 | 2 | optical implant | implant | · |
| 3 | 45 | rare | 13 | 3 | arm implant | implant | · |
| 4 | 25 | rare | 12 | 4 | leg implant | implant | · |
| 5 | 15 | rare | 11 | 5 | reasoning implant | implant | · |
| 6 | 30 | rare | 12 | 6 | advanced reasoning implant | implant | · |
| 7 | 20 | rare | 11 | 7 | control implant | implant | · |
| 8 | 45 | rare | 12 | 8 | advanced control implant | implant | · |
| 9 | 70 | rare | 13 | 9 | skeletal implant | implant | · |
| 10 | 60 | rare | 8 | 10 | ammo reserve | side gear | · |
| 11 | 20 | common | — | 11 | fragment trap | side gear | · |
| 12 | 40 | rare | 8 | 12 | gas trap | side gear | · |
| 13 | 50 | rare | 10 | 13 | heat trap | side gear | · |
| 14 | 120 | rare | 13 | 14 | variable device | personal | · |
| 15 | 25 | rare | 7 | 15 | protective underlayer | personal | · |
| 16 | 35 | rare | 8 | 16 | recovery booster | personal | · |
| 17 | 30 | rare | 8 | 17 | life scanner | personal | · |
| 18 | 60 | rare | 12 | 18 | warning charm | personal | · |
| 19 | 15 | rare | 12 | 19 | synthesis aid | personal | · |
| 20 | 10 | common | — | 20 | descent rig | personal | · |
| 21 | 10 | common | — | 21 | filter plugs | personal | · |
| 22 | 25 | common | — | 22 | climbing line | personal | · |
| 23 | 50 | rare | 10 | 23 | controlled descent | personal | · |
| 24 | 70 | rare | 11 | 24 | merchant map | personal | · |
| 25 | 30 | rare | 7 | 25 | advanced respirator | personal | · |
| 26 | 60 | rare | 10 | 26 | energy rod | personal | · |
| 27 | 30 | rare | 9 | 27 | medical kit | personal | · |
| 28 | 35 | rare | 9 | 28 | vision goggles | personal | · |
| 29 | 50 | rare | 9 | 29 | radiation detector | personal | · |
| 30 | 100 | rare | 9 | 30 | guide map | personal | · |
| 31 | 15 | common | — | 31 | respirator | personal | · |
| 32 | 15 | common | — | 32 | cheap intoxicant | personal | · |
| 33 | 160 | rare | 12 | 33 | full assist harness | personal | roster 105 = 11 · roster 103 = 11 · roster 107 = 10 |
| 34 | 130 | rare | 12 | 34 | partial assist harness | personal | roster 105 = 11 · roster 103 = 11 · roster 107 = 10 |
| 35 | 10 | common | — | 35 | concealed blade | personal | · |
| 36 | 30 | rare | 7 | 36 | physical booster | personal | · |
| 37 | 15 | common | — | 37 | equipment strip | personal | · |
| 38 | 40 | rare | 9 | 38 | load harness | personal | · |
| 39 | 25 | rare | 8 | 39 | restraint solvent | personal | · |
| 40 | 30 | common | — | 40 | strong intoxicant | personal | · |
| 41 | 50 | rare | 12 | 41 | display fur | status | · |
| 42 | 40 | rare | 10 | 42 | weapon finish | status | · |
| 43 | Base price × 1.25, rounded up to a multiple of 5 | rare | 10 | 43 | precision upgrade | status | · |
| 44 | 2D6 × 10 | rare | 12 | 44 | ornamental vessel | status | · |
| 45 | 80 | rare | 11 | 45 | jewellery | status | · |
| 46 | 50 | rare | 10 | 46 | formal outfit | status | · |
| 47 | 65 | rare | 12 | 47 | weapon drone | status | · |
| 48 | 80 | rare | 12 | 48 | medical drone | status | · |
| 49 | 60 | rare | 12 | 49 | sensor drone | status | · |


**Related rules** — [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Restrict attachments by market category](03-campaigns.md#m.market_no_attachment_categories) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.market_list_228` · Source pp. 228

<a id="m.market_implant_tiers"></a>

#### Select a separately priced implant tier

**When** — When selecting an implant offered in two grades  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The corresponding market entry lists ordinary and improved grades separately.

**Result** — Resolve price and availability at the selected grade. For the two paired entries here, the ordinary/improved pairs are 15/30 currency and 20/45 currency respectively. Both pairs require rarity 11 at the ordinary grade and 12 at the improved grade.

**Related rules** — [Compensating implant](appendix-a-glossary.md#t.repair_implant) · [Market entry](appendix-a-glossary.md#t.market_offer) · [Determine rare purchase ceiling](03-campaigns.md#m.campaign_availability)

`m.market_implant_tiers` · Source pp. 228

<a id="m.market_no_attachment_categories"></a>

#### Restrict attachments by market category

**When** — When fitting a purchased item upgrade  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The secondary-market item belongs to either of its two nonstandard weapon categories.

**Result** — Reject a weapon attachment for either listed category unless an explicit exception authorizes that upgrade.

**Related rules** — [Attachment option](appendix-a-glossary.md#t.attachment_option) · [Item category](appendix-a-glossary.md#t.item_category) · [Market entry](appendix-a-glossary.md#t.market_offer)

`m.market_no_attachment_categories` · Source pp. 229

<a id="m.market_list_229"></a>

#### Look up restricted market offers on page 229

**When** — During an eligible market visit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the indicated tabletop market listing.

**Choice** — Select the item and its printed configuration.

**Check** — For rare or restricted offers compare the applicable availability score with the listing.

**Result** — Use the listed cost and availability class for this offer, including explicit roster-specific rarity adjustments. Each numbered row is one offer. Special ammunition and accessories retain their host restrictions. Apply permitted template precedence and roster equipment limits before assigning purchases.

| Field | Value |
| --- | --- |
| market | restricted |


**offers**

| Entry | Price | Class | Score | Row | Item | Category | Weapon class |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 100 | rare | 13 | 1 | arc rifle | central authority weapons | basic |
| 2 | 60 | rare | 9 | 2 | stake launcher | central authority weapons | basic |
| 3 | 145 | rare | 12 | 3 | heat sidearm | central authority weapons | sidearm |
| 4 | 95 | rare | 12 | 4 | twin bolt rifle | central authority weapons | special |
| 5 | 160 | rare | 10 | 5 | automatic cannon | central authority weapons | heavy |
| 6 | 140 | rare | 10 | 6 | gravity cannon | central authority weapons | heavy |
| 7 | 100 | rare | 11 | 7 | tunnelling launcher | central authority weapons | heavy |
| 8 | 70 | rare | 11 | 8 | electrical claw | central authority weapons | contact |
| 9 | 100 | rare | 11 | 9 | powered fist | central authority weapons | contact |
| 10 | 40 | rare | 10 | 10 | luminous canister | central authority weapons | thrown |
| 11 | 30 | rare | 10 | 11 | imported precision | imported weapons | basic |
| 12 | 60 | restricted | 11 | 12 | imported razor | imported weapons | basic |
| 13 | 55 | rare | 11 | 13 | imported sling | imported weapons | basic |
| 14 | 120 | restricted | 9 | 14 | imported fusil | imported weapons | special |
| 15 | 110 | restricted | 12 | 15 | decay beam | imported weapons | special |
| 16 | 90 | restricted | 13 | 16 | neural projector | imported weapons | special |
| 17 | 150 | restricted | 15 | 17 | puzzle projector | imported weapons | special |
| 18 | 100 | restricted | 9 | 18 | imported drill | imported weapons | heavy |
| 19 | 75 | restricted | 9 | 19 | arc blade | imported weapons | contact |
| 20 | 50 | restricted | 10 | 20 | reflection shard | imported weapons | thrown |


**Related rules** — [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Restrict attachments by market category](03-campaigns.md#m.market_no_attachment_categories) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.market_list_229` · Source pp. 229

<a id="m.market_list_230"></a>

#### Look up restricted market offers on page 230

**When** — During an eligible market visit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the indicated tabletop market listing.

**Choice** — Select the item and its printed configuration.

**Check** — For rare or restricted offers compare the applicable availability score with the listing.

**Result** — Use the listed cost and availability class for this offer, including explicit roster-specific rarity adjustments. Each numbered row is one offer. Special ammunition and accessories retain their host restrictions. Apply permitted template precedence and roster equipment limits before assigning purchases.

**Exceptions and limits**

- Rows 35 and 36 sell two loads for the light slug sidearm. Its page 56 profile has no corresponding electrical or instability mode. The purchase is listed and the attack profile remains unresolved.

| Field | Value |
| --- | --- |
| market | restricted |


**offers**

| Entry | Price | Class | Score | Row | Item | Category | Weapon class | Requires host profile | Unlocks modes | Mode status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 60 | restricted | 10 | 1 | unstable bolt | altered weapons | basic | · | · | · |
| 2 | 55 | restricted | 13 | 2 | weakening sidearm | altered weapons | sidearm | · | · | · |
| 3 | 120 | restricted | 9 | 3 | altered flame | altered weapons | special | · | · | · |
| 4 | 90 | restricted | 12 | 4 | altered spear | altered weapons | special | · | · | · |
| 5 | 50 | restricted | 9 | 5 | precision needle | altered weapons | contact | · | · | · |
| 6 | 20 | restricted | 9 | 6 | draining axe | altered weapons | contact | · | · | · |
| 7 | 25 | restricted | 9 | 7 | warded blade | altered weapons | contact | · | · | · |
| 8 | 60 | restricted | 10 | 8 | dark lash | altered weapons | contact | · | · | · |
| 9 | 30 | restricted | 11 | 9 | silencing knife | altered weapons | contact | · | · | · |
| 10 | 30 | restricted | 9 | 10 | shard charge | altered weapons | thrown | · | · | · |
| 11 | 10 | common | — | 11 | toxin sidearm darts | ammunition | · | [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) | payload delivery | · |
| 12 | 10 | common | — | 12 | toxin rifle darts | ammunition | · | [Nine-inch short-band direct-injury or delivery profile](01-battle.md#m.profile_catalogue_nine_inch_direct_injury) | delivery | · |
| 13 | 30 | rare | 10 | 13 | light rifle focus | ammunition | · | [Readily replenished long-range profile with a penetration upgrade](01-battle.md#m.profile_catalogue_long_easy_supply) | penetration upgrade | · |
| 14 | 30 | rare | 10 | 14 | precision light focus | ammunition | · | [Long-band accuracy profile with two supply options](01-battle.md#m.profile_catalogue_long_replenished_accuracy) | penetration | · |
| 15 | 30 | rare | 10 | 15 | light carbine focus | ammunition | · | [Readily replenished repeating profile with a ten-inch short band](01-battle.md#m.profile_catalogue_mid_easy_supply_repeat) | penetration upgrade | · |
| 16 | 30 | rare | 10 | 16 | short carbine focus | ammunition | · | [Readily replenished repeating profile and penetration upgrade](01-battle.md#m.profile_catalogue_repeating_supply) | penetration upgrade | · |
| 17 | 30 | rare | 10 | 17 | light sidearm focus | ammunition | · | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) | penetration upgrade | · |
| 18 | 30 | rare | 10 | 18 | suppression focus | ammunition | · | [Three profiles for spread or displacement](01-battle.md#m.profile_catalogue_mixed_supply_bands) | penetrating displacement | · |
| 19 | 25 | rare | 11 | 19 | scatter gas | ammunition | · | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | area condition | · |
| 20 | 15 | rare | 9 | 20 | scatter shatter | ammunition | · | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | fragment area | · |
| 21 | 25 | rare | 11 | 21 | close scatter gas | ammunition | · | [Eight-mode profile with taper, circle and repeating attacks](01-battle.md#m.profile_catalogue_mixed_area_eight_modes) | area condition | · |
| 22 | 15 | rare | 9 | 22 | close scatter shatter | ammunition | · | [Eight-mode profile with taper, circle and repeating attacks](01-battle.md#m.profile_catalogue_mixed_area_eight_modes) | fragment area | · |
| 23 | 25 | rare | 11 | 23 | short scatter gas | ammunition | · | [Compact multi-hit profile and five alternate supplies](01-battle.md#m.profile_catalogue_compact_multi_hit) | area condition | · |
| 24 | 15 | rare | 9 | 24 | short scatter shatter | ammunition | · | [Compact multi-hit profile and five alternate supplies](01-battle.md#m.profile_catalogue_compact_multi_hit) | fragment area | · |
| 25 | 25 | rare | 11 | 25 | bolt sidearm gas | ammunition | · | [Two-damage sidearm and ammunition options](01-battle.md#m.profile_catalogue_high_damage) | area condition | · |
| 26 | 15 | rare | 9 | 26 | bolt sidearm shatter | ammunition | · | [Two-damage sidearm and ammunition options](01-battle.md#m.profile_catalogue_high_damage) | fragment area | · |
| 27 | 25 | rare | 11 | 27 | bolt rifle gas | ammunition | · | [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) | area condition | · |
| 28 | 15 | rare | 9 | 28 | bolt rifle shatter | ammunition | · | [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) | fragment area | · |
| 29 | 10 | restricted | 9 | 29 | automatic static | ammunition | · | [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) | electrical | · |
| 30 | 15 | restricted | 10 | 30 | automatic unstable | ammunition | · | [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) | instability | · |
| 31 | 10 | restricted | 9 | 31 | cannon static | ammunition | · | [Nine-inch short-band displacement profile and alternate supplies](01-battle.md#m.profile_catalogue_nine_inch_displacement) | electrical | · |
| 32 | 15 | restricted | 10 | 32 | cannon unstable | ammunition | · | [Nine-inch short-band displacement profile and alternate supplies](01-battle.md#m.profile_catalogue_nine_inch_displacement) | instability | · |
| 33 | 10 | restricted | 9 | 33 | auto sidearm static | ammunition | · | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | electrical | · |
| 34 | 15 | restricted | 10 | 34 | auto sidearm unstable | ammunition | · | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | instability | · |
| 35 | 10 | restricted | 9 | 35 | slug sidearm static | ammunition | · | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | · | listed for sale without separate host profile row |
| 36 | 15 | restricted | 10 | 36 | slug sidearm unstable | ammunition | · | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | · | listed for sale without separate host profile row |
| 37 | 10 | restricted | 10 | 37 | precision static | ammunition | · | [Long-band displacement profile with three supply options](01-battle.md#m.profile_catalogue_long_displacement_accuracy) | electrical | · |
| 38 | 20 | restricted | 11 | 38 | precision unstable | ammunition | · | [Long-band displacement profile with three supply options](01-battle.md#m.profile_catalogue_long_displacement_accuracy) | instability | · |
| 39 | 10 | restricted | 10 | 39 | heavy auto static | ammunition | · | [Long repeating profile and five special supply options](01-battle.md#m.profile_catalogue_long_repeater_options) | electrical | · |
| 40 | 20 | restricted | 11 | 40 | heavy auto unstable | ammunition | · | [Long repeating profile and five special supply options](01-battle.md#m.profile_catalogue_long_repeater_options) | instability | · |
| 41 | 20 | common | — | 41 | ablative layer | armour | · | · | · | · |
| 42 | 120 | rare | 12 | 42 | antique plate | armour | · | · | · | · |
| 43 | 20 | restricted | 9 | 43 | woven armour | armour | · | · | · | · |
| 44 | 40 | rare | 8 | 44 | ceramic shield | armour | · | · | · | · |
| 45 | 15 | common | — | 45 | patchwork cloak | armour | · | · | · | · |
| 46 | 75 | restricted | 13 | 46 | warding mantle | armour | · | · | · | · |
| 47 | 30 | rare | 8 | 47 | reflective cloak | armour | · | · | · | · |
| 48 | 15 | common | — | 48 | scrap shield | armour | · | · | · | · |
| 49 | 20 | rare | 9 | 49 | frenzy dose | consumable | · | · | · | · |
| 50 | 30 | restricted | 9 | 50 | temporary power dose | consumable | · | · | · | · |
| 51 | 35 | rare | 10 | 51 | cognition dose | consumable | · | · | · | · |
| 52 | 15 | common | — | 52 | sedative | consumable | · | · | · | · |
| 53 | 30 | restricted | 8 | 53 | vision dose | consumable | · | · | · | · |
| 54 | 30 | rare | 10 | 54 | reflex dose | consumable | · | · | · | · |
| 55 | 35 | rare | 11 | 55 | speed dose | consumable | · | · | · | · |
| 56 | 75 | rare | 13 | 56 | tissue repair | consumable | · | · | · | · |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Restrict attachments by market category](03-campaigns.md#m.market_no_attachment_categories) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Compact multi-hit profile and five alternate supplies](01-battle.md#m.profile_catalogue_compact_multi_hit) · [Two-damage sidearm and ammunition options](01-battle.md#m.profile_catalogue_high_damage) · [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) · [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) · [Long-band displacement profile with three supply options](01-battle.md#m.profile_catalogue_long_displacement_accuracy) · [Readily replenished long-range profile with a penetration upgrade](01-battle.md#m.profile_catalogue_long_easy_supply) · [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) · [Long repeating profile and five special supply options](01-battle.md#m.profile_catalogue_long_repeater_options) · [Long-band accuracy profile with two supply options](01-battle.md#m.profile_catalogue_long_replenished_accuracy) · [Readily replenished repeating profile with a ten-inch short band](01-battle.md#m.profile_catalogue_mid_easy_supply_repeat) · [Eight-mode profile with taper, circle and repeating attacks](01-battle.md#m.profile_catalogue_mixed_area_eight_modes) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Three profiles for spread or displacement](01-battle.md#m.profile_catalogue_mixed_supply_bands) · [Nine-inch short-band direct-injury or delivery profile](01-battle.md#m.profile_catalogue_nine_inch_direct_injury) · [Nine-inch short-band displacement profile and alternate supplies](01-battle.md#m.profile_catalogue_nine_inch_displacement) · [Readily replenished repeating profile and penetration upgrade](01-battle.md#m.profile_catalogue_repeating_supply) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.market_list_230` · Source pp. 230

<a id="m.market_list_231"></a>

#### Look up restricted market offers on page 231

**When** — During an eligible market visit.  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Use the indicated tabletop market listing.

**Choice** — Select the item and its printed configuration.

**Check** — For rare or restricted offers compare the applicable availability score with the listing.

**Result** — Use the listed cost and availability class for this offer, including explicit roster-specific rarity adjustments. Each numbered row is one offer. Special ammunition and accessories retain their host restrictions. Apply permitted template precedence and roster equipment limits before assigning purchases.

| Field | Value |
| --- | --- |
| market | restricted |


**offers**

| Entry | Price | Class | Score | Row | Item | Category |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 35 | rare | 9 | 1 | concealing cloak | personal |
| 2 | 500 | restricted | 14 | 2 | timing crystal | personal |
| 3 | 0 | restricted | 99 | 3 | reference item | personal |
| 4 | 35 | rare | 8 | 4 | currency sensor | personal |
| 5 | 35 | restricted | 10 | 5 | data probe | personal |
| 6 | 40 | rare | 9 | 6 | false identity | personal |
| 7 | 55 | restricted | 11 | 7 | forged seal | personal |
| 8 | 30 | rare | 9 | 8 | frenzy controller | personal |
| 9 | 90 | restricted | 11 | 9 | capture bird | personal |
| 10 | 120 | restricted | 14 | 10 | power linked feline | personal |
| 11 | 100 | restricted | 10 | 11 | altered guard companion | personal |
| 12 | 250 | restricted | 14 | 12 | revival device | personal |
| 13 | 40 | rare | 8 | 13 | pursuit drones | personal |
| 14 | 35 | rare | 10 | 14 | warding charm | personal |
| 15 | 100 | restricted | 9 | 15 | colour field | personal |
| 16 | 220 | restricted | 14 | 16 | autonomous guard | personal |
| 17 | 5 | common | — | 17 | smoke sticks | personal |
| 18 | 10 | common | — | 18 | lock tool | personal |
| 19 | 20 | common | — | 19 | manacles | personal |
| 20 | 90 | restricted | 13 | 20 | altered relic | personal |
| 21 | 100 | restricted | 12 | 21 | memory spike | personal |
| 22 | 20 | common | — | 22 | illumination implant | personal |
| 23 | 50 | restricted | 12 | 23 | power parasite | personal |
| 24 | 25 | restricted | 10 | 24 | authorization record | personal |
| 25 | 45 | restricted | 13 | 25 | thread parasites | personal |
| 26 | 80 | restricted | 12 | 26 | implanted assessor | personal |


**Related rules** — [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Restrict attachments by market category](03-campaigns.md#m.market_no_attachment_categories) · [Reserve inventory](appendix-a-glossary.md#t.reserve_inventory)

`m.market_list_231` · Source pp. 231

**Procedures specified elsewhere**

[Assign reserve equipment across eligible unit cards](02-rosters.md#m.asset_distribute_item) · [Check access to the other market](03-campaigns.md#m.market_cross_access) · [Purchase list or common equipment](03-campaigns.md#m.market_common_purchase) · [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery) · [Resolve competing item listings](03-campaigns.md#m.market_template_precedence) · [Set rare availability for two markets](03-campaigns.md#m.market_two_channel_rare) · [Set restricted-item availability](03-campaigns.md#m.market_secondary_restricted) · [Use the market listing to identify three mutually exclusive attachments](01-battle.md#m.attachment_attachment_market) · [Validate carried items](02-rosters.md#m.roster_slot_budget)

<a id="topic-232"></a>

## Temporary contract units

Recruit temporary units before battle. Make a separate card, include the hire’s value in the rating and pay for one battle. A hire earns no experience or lasting injury. Up to five ordinary hires are permitted, each at a base price of 30 with up to 60 in equipment at common availability or rarity 7 or lower. One specialist normally costs 80 before extras and has a 150 equipment allowance at common availability or rarity 10 or lower. Check the number of weapon slots separately from the spending limit (pp. 232–233).

For a predefined contract use its fixed card, price and restrictions. A listed partner may lift the normal one-specialist limit. Check each partner’s timing separately. A hit on one partner can transfer to a nearby guard, while the other partner’s return shot requires a qualifying hit and wound on the guard (pp. 234–242).

### Specification

<a id="m.hire_contract_duration"></a>

#### Hire a temporary unit for one battle

**When** — During pre-battle recruitment  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side acquires a temporary hire.

**Result** — In campaign play prepare a unit record for one battle without adding a permanent roster member. Another battle usually requires rehiring. A standalone battle buys the unit normally. In either mode include its full value in the side rating. It earns no experience or purchased improvements and can receive only its listed equipment. A casualty is removed from that battle without a lasting roll.

**Exceptions and limits**

- A specialist contract casualty is assigned the 12–26 no-lasting-effect outcome. A contract benefit or a holding can extend service.

**Related rules** — [Hired unit service](appendix-a-glossary.md#r.hired_unit_service) · [Roster rating](appendix-a-glossary.md#t.roster_value) · [Experience balance](appendix-a-glossary.md#t.unit_experience) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew)

`m.hire_contract_duration` · Source pp. 232, 233

<a id="m.hire_contract_loadout"></a>

#### Choose a hire and validate its equipment allowance

**When** — When generating a temporary hire  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side is using an ordinary or specialist hire contract.

**Result** — The ordinary contract allows up to five concurrent members, each costing 30 currency with up to 60 of equipment, common entries or rarity at most 7, three carried slots and restricted item types. The specialist contract allows one concurrent member, base cost 80, a choice of three profiles and one of two included protection items, up to 150 in additional purchases, common entries or rarity at most 10 and five carried slots.

**Exceptions and limits**

- Both contracts allow at most one cumbersome weapon, consuming two carrying slots. The ordinary contract permits sidearms, contact items and the basic ranged category; the specialist contract imposes no weapon-category restriction.
- A specialist with the carrying harness has six slots. The limit of one cumbersome weapon still applies.

| Field | Value |
| --- | --- |
| columns | movement allowance, contact accuracy, ranged accuracy, strength, resistance, reserve points, reflex, attack count, command, composure, resolve, reasoning |
| profiles | ordinary = (5, 4, 4, 3, 3, 1, 4, 1, 8, 8, 8, 8) · specialist = (5, 3, 3, 3, 3, 2, 3, 1, 7, 5, 6, 6), (3, 3, 4, 3, 4, 2, 5, 1, 5, 7, 5, 5), (4, 3, 4, 3, 4, 1, 4, 2, 7, 6, 7, 8) |


**Related rules** — [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Market entry](appendix-a-glossary.md#t.market_offer) · [Equipment set](appendix-a-glossary.md#t.unit_loadout) · [Protection item](appendix-a-glossary.md#t.protection_item) · [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) · [Increase ordinary or specialist carrying capacity](01-battle.md#m.equipment_increase_carry_capacity)

`m.hire_contract_loadout` · Source pp. 77, 228, 232, 233

<a id="m.hire_contract_skills"></a>

#### Generate temporary specialist skills

**When** — When building the specialist temporary hire  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The hire has the skill-allocation option.

**Choice** — Choose the package and a permitted skill set for each selection.

**Check** — Roll D6 for each random skill. Reroll an already held result.

**Result** — Either generate three skills at random or generate one at random and choose one. Select from the six permitted skill sets. For each random skill name its set first, roll one D6 and repeat duplicate results.

| Field | Value |
| --- | --- |
| permitted groups | mobility, physical, contact, concealment, resolve, ranged |


**Related rules** — [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Skill modifier](appendix-a-glossary.md#t.skill_modifier) · [Choose a hire and validate its equipment allowance](03-campaigns.md#m.hire_contract_loadout)

`m.hire_contract_skills` · Source pp. 233

<a id="m.hire_specialist_pair_cap"></a>

#### Apply a specialist contract pairing exception

**When** — When building the contracted crew.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Select a permitted pair.

**Result** — Ordinarily hire no more than five ordinary contracts and one specialist. Profiles 237/03 and 237/04 can be paired with each other. Profiles 241/01 and 242/01 may each be fielded alongside any other specialist. Profile 241/02 may accompany its indicated partner. These permissions allow two specialists.

**Exceptions and limits**

- The reference in 241/02 points to page 242, where the partner has no entry. Its permission is explicit but the missing partner’s cost, ratings and loadout cannot be recovered from that reference. Neither the duplicate printing on page 242 nor overlapping exceptions grants a third specialist.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Choose a hire and validate its equipment allowance](03-campaigns.md#m.hire_contract_loadout)

`m.hire_specialist_pair_cap` · Source pp. 232, 233, 237, 241, 242

<a id="m.hire_contract_death_fee"></a>

#### Collect a fee from an opposing death

**When** — When the opponent deletes a dead unit during roster update  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side employed the specialty fee-generating hire this battle.

**Result** — Pay the hiring side half the deleted unit’s value rounded upward to a multiple of five.

**Related rules** — [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Currency](appendix-a-glossary.md#t.currency) · [Recover a removed member’s equipment](03-campaigns.md#m.injury_inventory_recovery)

`m.hire_contract_death_fee` · Source pp. 233

<a id="m.hire_contract_capture_fee"></a>

#### Flag a captive for an extra fee

**When** — When receiving rewards after a capture  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The hiring side captured an enemy while employing the specialty hire.

**Check** — One D6 at reward resolution. Roll the fee die only if the marked captive is sold.

**Result** — On 3+ mark the captive in the holding side’s records. If the marked unit is later sold, the hire receives 10 times a D6 as an extra fee.

**Related rules** — [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Custody record](appendix-a-glossary.md#t.custody_record) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale)

`m.hire_contract_capture_fee` · Source pp. 233

<a id="m.hire_contract_renew"></a>

#### Decide whether a specialty hire returns

**When** — At the end of roster update  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The side employed the specialty hire with death and capture fee rules.

**Check** — Roll a single D6 only when one of the two rules was used.

**Result** — Count the distinct fee rules used in this post-battle sequence. With neither used, the hire is available free next battle. With both used, it leaves. With exactly one used it returns free on 4–6 and leaves on 1–3.

**Exceptions and limits**

- Passing up the available hire in the next battle ends its service.

**Related rules** — [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee)

`m.hire_contract_renew` · Source pp. 233

<a id="m.hire_individual_234_01"></a>

#### Individual contract profile 234/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 280. Only available to rosters 122 and 125 or an explicitly altered roster. The profile carries the classification-two marker.

**Exceptions and limits**

- A dash represents an unavailable numeric rating. The profile explicitly directs the four mental check outcomes.
- Use the heavy directional save as natural protection. This profile grants the save without equipping heavy armour or applying its encumbrance.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 280 |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = — · strength = 5 · resistance = 5 · reserve points = 4 · reflex = 5 · attack count = 4 · command = — · composure = — · resolve = — · reasoning = — |


**equipment**

| Entry | Rule | Tabletop profile | Mode |
| --- | --- | --- | --- |
| 1 | [Companion’s one-damage profile with a wound bonus](01-battle.md#m.profile_catalogue_companion_wound_damage) | ranges = —, engagement · hit modifiers = 0, 0 · strength = user · penetration = -1 · damage = 1 · supply target = — · properties = [Select contact attacks](01-battle.md#m.contact_select), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) | · |
| 2 | · | ranges = engagement, 2 · hit modifiers = 0, 0 · strength = user plus one · penetration = -2 · damage = 2 · supply target = — · properties = [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait), [Select contact attacks](01-battle.md#m.contact_select), [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) | · |
| 3 | [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) | · | heavy 3 front 4 elsewhere |


| Field | Value |
| --- | --- |
| skill slots | skill.resolve.3, skill.resolve.5, skill.resolve.6 |
| skill effects | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool), [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) |
| class two | Yes |
| availability | only altered or pair |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Restrict a predefined hire profile](03-campaigns.md#m.hire_action_whitelist) |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Companion’s one-damage profile with a wound bonus](01-battle.md#m.profile_catalogue_companion_wound_damage) · [Select contact attacks](01-battle.md#m.contact_select) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Restrict a predefined hire profile](03-campaigns.md#m.hire_action_whitelist)

`m.hire_individual_234_01` · Source pp. 234

<a id="m.hire_action_whitelist"></a>

#### Restrict a predefined hire profile

**When** — During activation or a characteristic check  
**Actor** — [Temporary hire](appendix-a-glossary.md#t.temporary_hire)

**Applies when** — The ordinary temporary-hire profile has the action-limiting trait on page 234.

**Result** — Limit the unit to ordinary movement, charging, contact attacks and finishing an incapacitated enemy. Automatically pass composure and resolve checks and fail command and reasoning checks.

**Related rules** — [Temporary hire](appendix-a-glossary.md#t.temporary_hire) · [Composure](appendix-a-glossary.md#t.composure) · [Resolve](appendix-a-glossary.md#t.resolve) · [Command](appendix-a-glossary.md#t.command) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Incapacitated](appendix-a-glossary.md#t.incapacitated)

`m.hire_action_whitelist` · Source pp. 234

<a id="m.hire_individual_234_02"></a>

#### Individual contract profile 234/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 120. The profile carries the classification-two marker.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 120 |
| ratings | movement allowance = 4 · contact accuracy = 6 · ranged accuracy = 4 · strength = 4 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 7 · composure = 7 · resolve = 8 · reasoning = 8 |
| equipment | (rule = [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · quantity = 2 · limited supply sets = 2 · available modes = standard, strength), (rule = [Adjust item availability and cost with a market document](01-battle.md#m.equipment_market_document)) |
| skill slots | skill.ranged.2, skill.command.2 |
| skill effects | [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms), [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) |
| class two | Yes |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Adjust item availability and cost with a market document](01-battle.md#m.equipment_market_document) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue)

`m.hire_individual_234_02` · Source pp. 234

<a id="m.hire_individual_234_03"></a>

#### Individual contract profile 234/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 130. The profile carries the classification-two marker.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 130 |
| ratings | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 7 · composure = 7 · resolve = 8 · reasoning = 8 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | standard |
| 2 | [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) | · |
| 3 | [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) | · |
| 4 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.2, skill.contact.4 |
| skill effects | [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses), [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect) |
| class two | Yes |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect)

`m.hire_individual_234_03` · Source pp. 234

<a id="m.hire_individual_234_04"></a>

#### Individual contract profile 234/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 150. The profile carries the classification-two marker.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 150 |
| ratings | movement allowance = 5 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 7 · composure = 6 · resolve = 8 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) | standard |
| 2 | [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) | · |
| 3 | [Ordinary defensive contact item](01-battle.md#m.profile_catalogue_defensive_basic) | · |
| 4 | [Thrown three-inch coating profile](01-battle.md#m.profile_catalogue_throw_coating) | · |
| 5 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | five plus |


| Field | Value |
| --- | --- |
| skill slots | skill.concealment.1, skill.resolve.4 |
| skill effects | [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength), [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| class two | Yes |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) · [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) · [Ordinary defensive contact item](01-battle.md#m.profile_catalogue_defensive_basic) · [Thrown three-inch coating profile](01-battle.md#m.profile_catalogue_throw_coating) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression)

`m.hire_individual_234_04` · Source pp. 234

<a id="m.hire_individual_234_05"></a>

#### Individual contract profile 234/05

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 105.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 105 |
| ratings | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attack count = 1 · command = 8 · composure = 8 · resolve = 8 · reasoning = 6 |


**equipment**

| Entry | Rule | Mode | Available modes |
| --- | --- | --- | --- |
| 1 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary | · |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard | · |
| 3 | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | · | spread, long-band displacement |
| 4 | [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) | standard | · |


| Field | Value |
| --- | --- |
| skill slots | skill.concealment.1, skill.concealment.3, skill.concealment.4 |
| skill effects | [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength), [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty), [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment)

`m.hire_individual_234_05` · Source pp. 234

<a id="m.hire_individual_235_01"></a>

#### Individual contract profile 235/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 125. The profile carries the classification-two marker.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 125 |
| ratings | movement allowance = 5 · contact accuracy = 2 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 5 · attack count = 2 · command = 8 · composure = 7 · resolve = 9 · reasoning = 9 |


**equipment**

| Entry | Tabletop profile | Rule | Mode |
| --- | --- | --- | --- |
| 1 | ranges = —, engagement · hit modifiers = 0, 0 · strength = user plus one · penetration = -1 · damage = 2 · supply target = — · properties = [Select contact attacks](01-battle.md#m.contact_select) | · | · |
| 2 | · | [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) | · |
| 3 | · | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |
| 4 | · | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.1, skill.concealment.3 |
| skill effects | [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd), [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) |
| class two | Yes |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Select contact attacks](01-battle.md#m.contact_select) · [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty)

`m.hire_individual_235_01` · Source pp. 235

<a id="m.hire_individual_235_02"></a>

#### Individual contract profile 235/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 115. The profile carries the classification-two marker.

**Exceptions and limits**

- Its classification is stated in the heading.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 115 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 5 · attack count = 2 · command = 8 · composure = 6 · resolve = 9 · reasoning = 8 |
| equipment | (rule = [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · mode = standard), (rule = [Defensive automatic-wound profile](01-battle.md#m.profile_catalogue_deflect_auto)), (rule = [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury)) |
| skill slots | skill.concealment.1, skill.resolve.5 |
| skill effects | [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength), [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) |
| class two | Yes |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Defensive automatic-wound profile](01-battle.md#m.profile_catalogue_deflect_auto) · [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool)

`m.hire_individual_235_02` · Source pp. 235

<a id="m.hire_individual_235_03"></a>

#### Individual contract profile 235/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 90.

**Exceptions and limits**

- Its first protection item is explicitly equivalent to the directional plate profile.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 90 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 3 · attack count = 1 · command = 8 · composure = 7 · resolve = 8 · reasoning = 8 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) | five front six elsewhere |
| 2 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · |
| 3 | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | standard |
| 4 | [Two-inch reach profile that restricts reactions](01-battle.md#m.profile_catalogue_reach_reaction_restriction) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.mobility.3, skill.concealment.2 |
| skill effects | [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound), [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex), [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Two-inch reach profile that restricts reactions](01-battle.md#m.profile_catalogue_reach_reaction_restriction) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus)

`m.hire_individual_235_03` · Source pp. 235

<a id="m.hire_individual_235_04"></a>

#### Individual contract profile 235/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 105. The profile carries the classification-two marker. This is an unlicensed ability user.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 105 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 2 · command = 6 · composure = 5 · resolve = 7 · reasoning = 6 |
| equipment | (rule = [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · mode = standard), (rule = [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · mode = ordinary) |
| skill slots | ∅ |
| skill effects | ∅ |
| class two | Yes |
| availability | ordinary |
| ability user status | unlicensed |
| abilities | [Resolve a ranged ability profile](01-battle.md#m.ability_ranged_profile) |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Resolve a ranged ability profile](01-battle.md#m.ability_ranged_profile) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status)

`m.hire_individual_235_04` · Source pp. 235

<a id="m.hire_individual_235_05"></a>

#### Individual contract profile 235/05

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 100.

**Exceptions and limits**

- Its protective effect is explicitly equivalent to the intermediate target-restriction headgear.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 100 |
| ratings | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 2 · command = 7 · composure = 6 · resolve = 8 · reasoning = 7 |


**equipment**

| Entry | Rule | Tabletop profile | Mode | Additional |
| --- | --- | --- | --- | --- |
| 1 | [Unique two-inch reach profile with a short-band accuracy penalty](01-battle.md#m.profile_catalogue_unique_two_inch_reach) | ranges = engagement, 2 · hit modifiers = -1, 0 · strength = user plus one · penetration = 0 · damage = 1 · supply target = — · properties = [Select contact attacks](01-battle.md#m.contact_select), [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) | · | · |
| 2 | [Apply a rank-specific save modifier or an alternative save](01-battle.md#m.variant_headgear_save) | · | intermediate | [Check resolve before two basic attack actions](01-battle.md#m.variant_headgear_target) |
| 3 | [One-damage penetrating contact profile with a wound bonus](01-battle.md#m.profile_catalogue_single_contact_wound_bonus) | · | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.momentum.2, skill.contact.5 |
| skill effects | [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher), [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Unique two-inch reach profile with a short-band accuracy penalty](01-battle.md#m.profile_catalogue_unique_two_inch_reach) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Apply a rank-specific save modifier or an alternative save](01-battle.md#m.variant_headgear_save) · [Check resolve before two basic attack actions](01-battle.md#m.variant_headgear_target) · [One-damage penetrating contact profile with a wound bonus](01-battle.md#m.profile_catalogue_single_contact_wound_bonus) · [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit)

`m.hire_individual_235_05` · Source pp. 235

<a id="m.hire_individual_236_01"></a>

#### Individual contract profile 236/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 200.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 200 |
| ratings | movement allowance = 5 · contact accuracy = 5 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 2 · command = 7 · composure = 7 · resolve = 6 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Increase resistance for a gas check with a disposable item](01-battle.md#m.equipment_disposable_gas_protection) | · |
| 2 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |
| 3 | [Mid-range profile with repeating and higher-strength modes](01-battle.md#m.profile_catalogue_repeat_or_surge) | · |
| 4 | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | standard |


| Field | Value |
| --- | --- |
| skill slots | skill.mobility.2, skill.concealment.2, skill.concealment.4 |
| skill effects | [Remove ordinary climb surcharge](01-battle.md#m.skill_climb), [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex), [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus), [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Discount a paired hire and share its renewal check](03-campaigns.md#m.hire_shared_renewal) |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Increase resistance for a gas check with a disposable item](01-battle.md#m.equipment_disposable_gas_protection) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Mid-range profile with repeating and higher-strength modes](01-battle.md#m.profile_catalogue_repeat_or_surge) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Discount a paired hire and share its renewal check](03-campaigns.md#m.hire_shared_renewal)

`m.hire_individual_236_01` · Source pp. 236

<a id="m.hire_shared_renewal"></a>

#### Discount a paired hire and share its renewal check

**When** — On purchase, in post-battle trading and at the end-of-roster contract review.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — The ordinary specialist-fee partner is profile 236/01.

**Check** — When a renewal die is required for it and 240/01 hired together, use one D6 for the pair.

**Result** — Its price falls from 200 to 100 when hired with 240/01. It independently gains the specialist death, capture and renewal rules even when hired alone. If it participated, add one to its side’s rare-equipment search roll at the standard market in that battle’s post-battle sequence.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew)

`m.hire_shared_renewal` · Source pp. 233, 236, 240

<a id="m.hire_individual_236_02"></a>

#### Individual contract profile 236/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 145. The profile carries the classification-two marker.

| Field | Value |
| --- | --- |
| contract | ordinary |
| base price | 145 |
| ratings | movement allowance = 5 · contact accuracy = 2 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 8 · composure = 7 · resolve = 8 · reasoning = 9 |


**equipment**

| Entry | Rule | Mode | Quantity | Additional | Available modes |
| --- | --- | --- | --- | --- | --- |
| 1 | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | standard | 2 | [Price and use an enhanced weapon](01-battle.md#m.status_item_quality_weapon), [Improve command and repeat a supply check](01-battle.md#m.status_item_finished_weapon) | · |
| 2 | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | · | · | · | solid, spread |
| 3 | [Ordinary defensive contact item](01-battle.md#m.profile_catalogue_defensive_basic) | · | · | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.6, skill.contact.5 |
| skill effects | [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact), [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) |
| class two | Yes |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Price and use an enhanced weapon](01-battle.md#m.status_item_quality_weapon) · [Improve command and repeat a supply check](01-battle.md#m.status_item_finished_weapon) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Ordinary defensive contact item](01-battle.md#m.profile_catalogue_defensive_basic) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit)

`m.hire_individual_236_02` · Source pp. 236

<a id="m.hire_individual_237_01"></a>

#### Individual contract profile 237/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 165. The profile carries the classification-two marker. This is an unlicensed ability user.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 165 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 2 · command = 6 · composure = 5 · resolve = 7 · reasoning = 6 |


**equipment**

| Entry | Rule | Available modes | Mode |
| --- | --- | --- | --- |
| 1 | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | standard, increased strength | · |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | · | standard |
| 3 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | · | five plus |
| 4 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · | · |
| 5 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.physical.4, skill.resolve.5 |
| skill effects | [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact), [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) |
| class two | Yes |
| availability | ordinary |
| ability user status | unlicensed |
| abilities | [Displace the target of a successful hit](01-battle.md#m.ability_displace_single), [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation), [Trigger instability near the user](01-battle.md#m.ability_proximity_instability) |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Displace the target of a successful hit](01-battle.md#m.ability_displace_single) · [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation) · [Trigger instability near the user](01-battle.md#m.ability_proximity_instability) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status)

`m.hire_individual_237_01` · Source pp. 237

<a id="m.hire_individual_237_02"></a>

#### Individual contract profile 237/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 305.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 305 |
| ratings | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 3 · reflex = 2 · attack count = 2 · command = 7 · composure = 7 · resolve = 6 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode | Available modes |
| --- | --- | --- | --- |
| 1 | [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) | standard | · |
| 2 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | five plus | · |
| 3 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · | · |
| 4 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · | · |
| 5 | [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) | standard | · |
| 6 | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | · | solid, spread, long-band displacement |
| 7 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard | · |


| Field | Value |
| --- | --- |
| skill slots | skill.ranged.3, skill.resolve.5 |
| skill effects | [Move twice the movement allowance and then attack](01-battle.md#m.skill_mobile_shot), [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Move twice the movement allowance and then attack](01-battle.md#m.skill_mobile_shot) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool)

`m.hire_individual_237_02` · Source pp. 237

<a id="m.hire_individual_237_03"></a>

#### Individual contract profile 237/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 250.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 250 |
| ratings | movement allowance = 5 · contact accuracy = 2 · ranged accuracy = 6 · strength = 3 · resistance = 3 · reserve points = 3 · reflex = 3 · attack count = 3 · command = 7 · composure = 7 · resolve = 6 · reasoning = 6 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Apply a temporary target-resistance modifier](01-battle.md#m.equipment_enhance_direct_profile) | · |
| 2 | [Resolve a displacement field](01-battle.md#m.field_displace) | · |
| 3 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | five plus |
| 4 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · |
| 5 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · |
| 6 | [Defensive direct-injury contact item](01-battle.md#m.profile_catalogue_defensive_injury) | · |
| 7 | [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.2, skill.resolve.2, skill.contact.6 |
| skill effects | [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses), [Extend a contact follow-up move](01-battle.md#m.skill_long_followup), [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap), [Move a partner’s ranged hit to the guarding unit](03-campaigns.md#m.hire_partner_redirect) |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Apply a temporary target-resistance modifier](01-battle.md#m.equipment_enhance_direct_profile) · [Resolve a displacement field](01-battle.md#m.field_displace) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Defensive direct-injury contact item](01-battle.md#m.profile_catalogue_defensive_injury) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) · [Move a partner’s ranged hit to the guarding unit](03-campaigns.md#m.hire_partner_redirect)

`m.hire_individual_237_03` · Source pp. 237

<a id="m.hire_partner_redirect"></a>

#### Move a partner’s ranged hit to the guarding unit

**When** — After 237/04 takes a ranged hit.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — 237/03 is within two inches of 237/04.

**Choice** — Optionally transfer the hit to 237/03.

**Result** — Transfer every effect of that hit together to the guarding partner.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration)

`m.hire_partner_redirect` · Source pp. 237

<a id="m.hire_individual_237_04"></a>

#### Individual contract profile 237/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 250.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 250 |
| ratings | movement allowance = 5 · contact accuracy = 6 · ranged accuracy = 2 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 1 · command = 7 · composure = 7 · resolve = 6 · reasoning = 6 |


**equipment**

| Entry | Rule | Mode | Additional | Tabletop profile |
| --- | --- | --- | --- | --- |
| 1 | [Apply a temporary target-resistance modifier](01-battle.md#m.equipment_enhance_direct_profile) | · | · | · |
| 2 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | five plus | · | · |
| 3 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · | · | · |
| 4 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · | · | · |
| 5 | [Long-band silent direct-injury profile](01-battle.md#m.profile_catalogue_long_direct_injury) | standard | [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) | ranges = 24, 48 · hit modifiers = 0, 1 · strength = — · penetration = -2 · damage = — · supply target = 6 · properties = [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |
| 6 | [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) | standard | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.concealment.4, skill.ranged.5, skill.ranged.6 |
| skill effects | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save), [Replace engagement and cover penalties](01-battle.md#m.skill_cover_accuracy) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap), [Make an immediate ranged reply to a wounded partner](03-campaigns.md#m.hire_partner_reply) |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Apply a temporary target-resistance modifier](01-battle.md#m.equipment_enhance_direct_profile) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Long-band silent direct-injury profile](01-battle.md#m.profile_catalogue_long_direct_injury) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save) · [Replace engagement and cover penalties](01-battle.md#m.skill_cover_accuracy) · [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) · [Make an immediate ranged reply to a wounded partner](03-campaigns.md#m.hire_partner_reply) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

`m.hire_individual_237_04` · Source pp. 237

<a id="m.hire_partner_reply"></a>

#### Make an immediate ranged reply to a wounded partner

**When** — Immediately after an enemy’s basic contact fight hits and wounds 237/03.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — 237/04 is not prone and sees that attacker inside its forward arc.

**Choice** — 237/04 may make one basic shooting action against that attacker.

**Result** — Resolve the optional action immediately. Existing readiness is retained and a unit without readiness can also take it.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

`m.hire_partner_reply` · Source pp. 237

<a id="m.hire_individual_238_01"></a>

#### Individual contract profile 238/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 290.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 290 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 2 · command = 6 · composure = 5 · resolve = 6 · reasoning = 5 |


**equipment**

| Entry | Rule | Mode | Tabletop profile |
| --- | --- | --- | --- |
| 1 | [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) | · | · |
| 2 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | four plus | · |
| 3 | [Unique injector profile](01-battle.md#m.profile_catalogue_unique_injector) | · | ranges = 4, 9 · hit modifiers = 2, 0 · strength = — · penetration = -1 · damage = — · supply target = 4 · properties = [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack), [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) |
| 4 | [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.3, skill.concealment.2, skill.resolve.4 |
| skill effects | [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items), [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex), [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus), [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Unique injector profile](01-battle.md#m.profile_catalogue_unique_injector) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Skip sentry noise and retain concealment for a quiet attack](01-battle.md#m.profile_silent_attack) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression)

`m.hire_individual_238_01` · Source pp. 238

<a id="m.hire_individual_238_02"></a>

#### Individual contract profile 238/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 275.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 275 |
| ratings | movement allowance = 6 · contact accuracy = 2 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 2 · command = 7 · composure = 7 · resolve = 6 · reasoning = 6 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | four plus |
| 2 | [Strength-enhanced powered profile that restricts reactions](01-battle.md#m.profile_catalogue_powered_strength_disarm) | · |
| 3 | [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) | · |
| 4 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard |
| 5 | [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.resolve.1, skill.contact.1, skill.resolve.5 |
| skill effects | [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die), [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd), [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Strength-enhanced powered profile that restricts reactions](01-battle.md#m.profile_catalogue_powered_strength_disarm) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool)

`m.hire_individual_238_02` · Source pp. 238

<a id="m.hire_individual_238_03"></a>

#### Individual contract profile 238/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 225.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 225 |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 4 · reserve points = 2 · reflex = 4 · attack count = 2 · command = 7 · composure = 6 · resolve = 7 · reasoning = 8 |


**equipment**

| Entry | Rule | Mode | Available modes |
| --- | --- | --- | --- |
| 1 | [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) | undersuit | · |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard | · |
| 3 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary | · |
| 4 | [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) | standard | · |
| 5 | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | · | solid, spread |


| Field | Value |
| --- | --- |
| skill slots | skill.logistics.4, skill.command.4, skill.command.5 |
| skill effects | [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal), [Increase another unit’s experience award](01-battle.md#m.skill_nearby_experience), [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal) · [Increase another unit’s experience award](01-battle.md#m.skill_nearby_experience) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions)

`m.hire_individual_238_03` · Source pp. 238

<a id="m.hire_individual_238_04"></a>

#### Individual contract profile 238/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 205. Only available to rosters 122 and 125 or an explicitly altered roster. The profile carries the classification-two marker.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 205 |
| ratings | movement allowance = 5 · contact accuracy = 2 · ranged accuracy = 6 · strength = 4 · resistance = 4 · reserve points = 3 · reflex = 3 · attack count = 3 · command = 7 · composure = 5 · resolve = 8 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode | Additional |
| --- | --- | --- | --- |
| 1 | [Paired contact profile with casualty conversion](01-battle.md#m.profile_catalogue_paired_contact_zero_reserve) | · | · |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard | · |
| 3 | [Apply a rank-specific save modifier or an alternative save](01-battle.md#m.variant_headgear_save) | senior | [Check resolve before two basic attack actions](01-battle.md#m.variant_headgear_target) |
| 4 | [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) | five front six elsewhere area five | · |
| 5 | [Grant nearby ready units a temporary movement increase](01-battle.md#m.equipment_group_movement_emblem) | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.momentum.1, skill.momentum.5, skill.momentum.6 |
| skill effects | [Remove a prior minor injury after wounding](01-battle.md#m.skill_contact_minor_repair), [Replace the contact attack pool with one attack](01-battle.md#m.skill_single_contact_strike), [Increase movement after inflicting an unsaved wound](01-battle.md#m.skill_contact_speed_growth) |
| class two | Yes |
| availability | only altered or pair |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Paired contact profile with casualty conversion](01-battle.md#m.profile_catalogue_paired_contact_zero_reserve) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Apply a rank-specific save modifier or an alternative save](01-battle.md#m.variant_headgear_save) · [Check resolve before two basic attack actions](01-battle.md#m.variant_headgear_target) · [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) · [Grant nearby ready units a temporary movement increase](01-battle.md#m.equipment_group_movement_emblem) · [Remove a prior minor injury after wounding](01-battle.md#m.skill_contact_minor_repair) · [Replace the contact attack pool with one attack](01-battle.md#m.skill_single_contact_strike) · [Increase movement after inflicting an unsaved wound](01-battle.md#m.skill_contact_speed_growth)

`m.hire_individual_238_04` · Source pp. 238

<a id="m.hire_individual_238_05"></a>

#### Individual contract profile 238/05

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 270.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 270 |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 4 · reserve points = 2 · reflex = 5 · attack count = 1 · command = 5 · composure = 7 · resolve = 5 · reasoning = 5 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) | undersuit |
| 2 | [Reduce the first injury roll](01-battle.md#m.injury_buffer) | · |
| 3 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard |
| 4 | [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) | standard |
| 5 | [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) | five front six elsewhere |
| 6 | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) | standard |
| 7 | [Improve assisted recovery](01-battle.md#m.recovery_kit) | · |
| 8 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.physical.6, skill.resolve.4, skill.resolve.5 |
| skill effects | [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense), [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression), [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Improve assisted recovery](01-battle.md#m.recovery_kit) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool)

`m.hire_individual_238_05` · Source pp. 238

<a id="m.hire_individual_238_06"></a>

#### Individual contract profile 238/06

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 290.

**Exceptions and limits**

- One composite mobility item supplies the descent, transit and safe-drop rules together.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 290 |
| ratings | movement allowance = 6 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 2 · command = 8 · composure = 7 · resolve = 8 · reasoning = 10 |


**equipment**

| Entry | Rule | Mode | Additional | Single composite item |
| --- | --- | --- | --- | --- |
| 1 | [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) | body layer | · | · |
| 2 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary | · | · |
| 3 | [Move off a platform with assisted descent](01-battle.md#m.equipment_platform_descent) | combined | [Use direct movement equipment](01-battle.md#m.straight_transit), [Descend after a fall or jump without damage](01-battle.md#m.equipment_safe_vertical_drop) | Yes |
| 4 | [Pulling profile with hit continuation](01-battle.md#m.profile_catalogue_pull_through_target) | · | · | · |
| 5 | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | standard | · | · |
| 6 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.mobility.1, skill.mobility.2, skill.mobility.4, skill.mobility.6 |
| skill effects | [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance), [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture), [Remove ordinary climb surcharge](01-battle.md#m.skill_climb), [Discount the measured width of a gap](01-battle.md#m.skill_reduce_gap_distance), [Extend a repeated move](01-battle.md#m.skill_second_move) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Move off a platform with assisted descent](01-battle.md#m.equipment_platform_descent) · [Use direct movement equipment](01-battle.md#m.straight_transit) · [Descend after a fall or jump without damage](01-battle.md#m.equipment_safe_vertical_drop) · [Pulling profile with hit continuation](01-battle.md#m.profile_catalogue_pull_through_target) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Discount the measured width of a gap](01-battle.md#m.skill_reduce_gap_distance) · [Extend a repeated move](01-battle.md#m.skill_second_move)

`m.hire_individual_238_06` · Source pp. 238

<a id="m.hire_individual_239_01"></a>

#### Individual contract profile 239/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 235.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 235 |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 4 · strength = 4 · resistance = 4 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 5 · composure = 6 · resolve = 6 · reasoning = 6 |


**equipment**

| Entry | Rule | Mode | Available modes |
| --- | --- | --- | --- |
| 1 | [Contact accuracy and deflection with a wound bonus](01-battle.md#m.profile_catalogue_boosted_contact_deflect_damage) | · | · |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard | · |
| 3 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary | · |
| 4 | [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) | · | · |
| 5 | [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) | · | solid, spread |


| Field | Value |
| --- | --- |
| skill slots | skill.resolve.1, skill.physical.1, skill.resolve.3 |
| skill effects | [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die), [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus), [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Contact accuracy and deflection with a wound bonus](01-battle.md#m.profile_catalogue_boosted_contact_deflect_damage) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate)

`m.hire_individual_239_01` · Source pp. 239

<a id="m.hire_individual_239_02"></a>

#### Individual contract profile 239/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 280.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 280 |
| ratings | movement allowance = 3 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 4 · reserve points = 3 · reflex = 5 · attack count = 1 · command = 5 · composure = 7 · resolve = 5 · reasoning = 5 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) | undersuit |
| 2 | [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) | standard |
| 3 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |
| 4 | [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) | standard |
| 5 | [Strength-enhanced powered profile with two damage](01-battle.md#m.profile_catalogue_powered_two_damage_contact) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.1, skill.physical.6, skill.resolve.4 |
| skill effects | [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd), [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense), [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) · [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Strength-enhanced powered profile with two damage](01-battle.md#m.profile_catalogue_powered_two_damage_contact) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression)

`m.hire_individual_239_02` · Source pp. 239

<a id="m.hire_individual_239_03"></a>

#### Individual contract profile 239/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 310. The profile carries the classification-two marker. This is an unlicensed ability user.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 310 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 4 · strength = 4 · resistance = 3 · reserve points = 3 · reflex = 3 · attack count = 3 · command = 7 · composure = 6 · resolve = 5 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode | Tabletop profile | Additional |
| --- | --- | --- | --- | --- |
| 1 | [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) | standard | · | · |
| 2 | [Three-damage innate contact profile](01-battle.md#m.profile_catalogue_innate_damage) | · | ranges = —, engagement · hit modifiers = 0, 0 · strength = user plus one · penetration = -2 · damage = 3 · supply target = — · properties = [Select contact attacks](01-battle.md#m.contact_select), [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) | · |
| 3 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | hardened | · | [Apply the hardened armour modifier against an enemy ranged attack](01-battle.md#m.protection_ranged_penetration_limit) |
| 4 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.physical.3, skill.resolve.3, skill.physical.5, skill.mobility.5 |
| skill effects | [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die), [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate), [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision), [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) |
| class two | Yes |
| availability | ordinary |
| ability user status | unlicensed |
| abilities | [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push), [Limit an opponent’s next activation](01-battle.md#m.single_move_limit), [Compel a unit to make an immediate ranged attack](01-battle.md#m.ability_compel_shot) |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Three-damage innate contact profile](01-battle.md#m.profile_catalogue_innate_damage) · [Select contact attacks](01-battle.md#m.contact_select) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Apply the hardened armour modifier against an enemy ranged attack](01-battle.md#m.protection_ranged_penetration_limit) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) · [Limit an opponent’s next activation](01-battle.md#m.single_move_limit) · [Compel a unit to make an immediate ranged attack](01-battle.md#m.ability_compel_shot) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status)

`m.hire_individual_239_03` · Source pp. 239

<a id="m.hire_individual_239_04"></a>

#### Individual contract profile 239/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 210. Restricted to roster 097.

**Exceptions and limits**

- It may initiate group activation with the same nomination allowance and restrictions as a deputy.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 210 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 6 · strength = 4 · resistance = 3 · reserve points = 3 · reflex = 3 · attack count = 3 · command = 7 · composure = 7 · resolve = 6 · reasoning = 9 |
| equipment | (rule = [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · mode = four plus), (rule = [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost)), (rule = [Cumbersome strength-enhanced contact item](01-battle.md#m.profile_catalogue_twohand_strong)) |
| skill slots | skill.contact.2, skill.resolve.3, skill.command.2, skill.contact.6 |
| skill effects | [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses), [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue), [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) |
| class two | No |
| availability | roster 097 |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Nominate a command group](01-battle.md#m.group_nominate) |
| group activation as | deputy |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) · [Cumbersome strength-enhanced contact item](01-battle.md#m.profile_catalogue_twohand_strong) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Nominate a command group](01-battle.md#m.group_nominate)

`m.hire_individual_239_04` · Source pp. 239

<a id="m.hire_individual_240_01"></a>

#### Individual contract profile 240/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 340.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 340 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 2 · strength = 3 · resistance = 3 · reserve points = 3 · reflex = 2 · attack count = 3 · command = 7 · composure = 5 · resolve = 6 · reasoning = 6 |


**equipment**

| Entry | Quantity | Tabletop profile | Rule | Mode |
| --- | --- | --- | --- | --- |
| 1 | 2 | ranges = 8, 12 · hit modifiers = 1, 0 · strength = 4 · penetration = -1 · damage = 1 · supply target = 2 · properties = [Restore supply without testing](01-battle.md#m.automatic_reload), [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack), [Price and use an enhanced weapon](01-battle.md#m.status_item_quality_weapon) | · | · |
| 2 | · | ranges = —, engagement · hit modifiers = 0, 1 · strength = user · penetration = -2 · damage = 1 · supply target = — · properties = [Select contact attacks](01-battle.md#m.contact_select), [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) | · | · |
| 3 | · | · | [Increase resistance for a gas check with a disposable item](01-battle.md#m.equipment_disposable_gas_protection) | · |
| 4 | · | · | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |
| 5 | · | · | [Modify two specific access checks](01-battle.md#m.equipment_access_bonus) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.2, skill.ranged.2, skill.command.2, skill.mobility.5, skill.contact.5 |
| skill effects | [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses), [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms), [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue), [Offer a free stand on activation](01-battle.md#m.skill_stand_offer), [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Discount a paired hire and share its renewal check](03-campaigns.md#m.hire_shared_renewal), [Use personal protection and test area coverage](03-campaigns.md#m.hire_personal_protection) |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Price and use an enhanced weapon](01-battle.md#m.status_item_quality_weapon) · [Select contact attacks](01-battle.md#m.contact_select) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Increase resistance for a gas check with a disposable item](01-battle.md#m.equipment_disposable_gas_protection) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Modify two specific access checks](01-battle.md#m.equipment_access_bonus) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Discount a paired hire and share its renewal check](03-campaigns.md#m.hire_shared_renewal) · [Use personal protection and test area coverage](03-campaigns.md#m.hire_personal_protection)

`m.hire_individual_240_01` · Source pp. 240

<a id="m.hire_personal_protection"></a>

#### Use personal protection and test area coverage

**When** — When profile 240/01 is covered by a circular marker or tapered template, or takes a permitted save.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — For coverage the attacker rolls D6. Only four through six hit. For protection use a 3+ save unaffected by penetration.

**Result** — An area miss bypasses the attack against this unit. When hit, resolve its permitted protection independently.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Resolve one protection check](01-battle.md#m.impact_save) · [Declare a circular effect](01-battle.md#m.area_circle_declare)

`m.hire_personal_protection` · Source pp. 240, 256, 257, 261

<a id="m.hire_individual_240_02"></a>

#### Individual contract profile 240/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 240. Restricted to roster 101.

**Exceptions and limits**

- The printed loadout gives a plural number of the direct-injury knives without a numeric count.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 240 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 3 · reflex = 3 · attack count = 2 · command = 6 · composure = 5 · resolve = 6 · reasoning = 6 |


**equipment**

| Entry | Rule | Mode | Additional | Quantity |
| --- | --- | --- | --- | --- |
| 1 | [Apply a temporary target-resistance modifier](01-battle.md#m.equipment_enhance_direct_profile) | · | · | · |
| 2 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | five plus | · | · |
| 3 | [Long-band accuracy profile with two supply options](01-battle.md#m.profile_catalogue_long_replenished_accuracy) | standard | [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) | · |
| 4 | [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) | standard | · | · |
| 5 | [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) | · | · | · |
| 6 | [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) | · | · | plural unspecified |


| Field | Value |
| --- | --- |
| skill slots | skill.concealment.4, skill.ranged.5, skill.contact.5 |
| skill effects | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save), [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) |
| class two | No |
| availability | roster 101 |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Apply a temporary target-resistance modifier](01-battle.md#m.equipment_enhance_direct_profile) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Long-band accuracy profile with two supply options](01-battle.md#m.profile_catalogue_long_replenished_accuracy) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit)

`m.hire_individual_240_02` · Source pp. 240

<a id="m.hire_individual_240_03"></a>

#### Individual contract profile 240/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 220.

**Exceptions and limits**

- The heading gives an affiliation. This entry states no exclusive hiring restriction.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 220 |
| ratings | movement allowance = 4 · contact accuracy = 3 · ranged accuracy = 4 · strength = 3 · resistance = 4 · reserve points = 2 · reflex = 4 · attack count = 2 · command = 7 · composure = 4 · resolve = 7 · reasoning = 4 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) | undersuit |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard |
| 3 | [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) | five front six elsewhere |
| 4 | [Nine-inch short-band displacement profile and alternate supplies](01-battle.md#m.profile_catalogue_nine_inch_displacement) | standard |


| Field | Value |
| --- | --- |
| skill slots | skill.physical.4, skill.command.2, skill.logistics.5 |
| skill effects | [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact), [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue), [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |
| affiliation description only | roster 103 |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) · [Nine-inch short-band displacement profile and alternate supplies](01-battle.md#m.profile_catalogue_nine_inch_displacement) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby)

`m.hire_individual_240_03` · Source pp. 240

<a id="m.hire_individual_240_04"></a>

#### Individual contract profile 240/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 330. This is a licensed ability user.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 330 |
| ratings | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 3 · attack count = 2 · command = 7 · composure = 7 · resolve = 6 · reasoning = 6 |
| equipment | (rule = [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · mode = ordinary), (rule = [Resolve a field with a burnout risk](01-battle.md#m.field_burnout)), (rule = [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · mode = standard) |
| skill slots | skill.concealment.2 |
| skill effects | [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex), [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) |
| class two | No |
| availability | ordinary |
| ability user status | licensed |
| abilities | [Gain a temporary contact item](01-battle.md#m.ability_contact_profile), [Gain a temporary template item](01-battle.md#m.ability_template_profile), [Displace the target of a successful hit](01-battle.md#m.ability_displace_single) |
| additional rules | [Resolve a pulse before removing its source](03-campaigns.md#m.hire_departure_pulse) |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Gain a temporary contact item](01-battle.md#m.ability_contact_profile) · [Gain a temporary template item](01-battle.md#m.ability_template_profile) · [Displace the target of a successful hit](01-battle.md#m.ability_displace_single) · [Resolve a pulse before removing its source](03-campaigns.md#m.hire_departure_pulse) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status)

`m.hire_individual_240_04` · Source pp. 240

<a id="m.hire_departure_pulse"></a>

#### Resolve a pulse before removing its source

**When** — Immediately before removing the emitting unit.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — For contract profile 240/04, that unit must be a casualty. For the sensor companion, its owner must have become a casualty within three inches of it.

**Check** — Roll one D6 for the radius in inches.

**Result** — Each opposing unit within that radius takes one automatic strength-one hit with the forced-suppression property. Apply the property’s ordinary additional effects where applicable.

**Exceptions and limits**

- No damage or penetration characteristic is printed for this hit.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Override suppression avoidance and prevent saves on a wound face](01-battle.md#m.profile_forced_suppression) · [Use the sensor companion profile](03-campaigns.md#m.companion_profile_sensor)

`m.hire_departure_pulse` · Source pp. 240, 257

<a id="m.hire_individual_241_01"></a>

#### Individual contract profile 241/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 250. This is a licensed ability user.

**Exceptions and limits**

- The profile lists skills and abilities without a separate equipment list.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 250 |
| ratings | movement allowance = 4 · contact accuracy = 5 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 6 · composure = 7 · resolve = 5 · reasoning = 5 |
| equipment | ∅ |
| skill slots | skill.resolve.3 |
| skill effects | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) |
| class two | No |
| availability | ordinary |
| ability user status | licensed |
| abilities | [Grant a protection check unaffected by penetration](01-battle.md#m.ability_protected_save), [Prevent individual and group activation](01-battle.md#m.ability_block_activation), [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) |
| additional rules | [Resolve unrestricted level changes for a flying hire](03-campaigns.md#m.hire_flight_path), [Require one opposing unit to start on the board](03-campaigns.md#m.hire_designate_enemy), [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Grant a protection check unaffected by penetration](01-battle.md#m.ability_protected_save) · [Prevent individual and group activation](01-battle.md#m.ability_block_activation) · [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) · [Resolve unrestricted level changes for a flying hire](03-campaigns.md#m.hire_flight_path) · [Require one opposing unit to start on the board](03-campaigns.md#m.hire_designate_enemy) · [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status)

`m.hire_individual_241_01` · Source pp. 241

<a id="m.hire_designate_enemy"></a>

#### Require one opposing unit to start on the board

**When** — Before the game begins.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose an opposing commander, deputy, trainee, specialist or equivalent.

**Result** — Include the target in the opposing crew regardless of selection method and deploy it at the start. For this battle give every shooting attack against it +1 to hit. Disable its deferred deployment and restricted-prone-targeting skills.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Check an ordinary ranged hit](01-battle.md#m.shot_roll)

`m.hire_designate_enemy` · Source pp. 241

<a id="m.hire_flight_path"></a>

#### Resolve unrestricted level changes for a flying hire

**When** — During movement by 241/01.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Ignore ordinary terrain and freely change levels without falling. Walls and impassable terrain still block the path. The base cannot end on an obstacle or another unit’s base.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration)

`m.hire_flight_path` · Source pp. 241, 256, 257, 259, 262

<a id="m.hire_individual_241_02"></a>

#### Individual contract profile 241/02

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 315.

**Exceptions and limits**

- Its identified partner has no profile at the cited location.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 315 |
| ratings | movement allowance = 5 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 1 · command = 7 · composure = 7 · resolve = 8 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Thrown five-inch displacement profile](01-battle.md#m.profile_catalogue_throw_large_displacement) | · |
| 2 | [Five-inch displacement marker profile](01-battle.md#m.profile_catalogue_marker_displacement) | · |
| 3 | [Five-inch high-penetration marker profile](01-battle.md#m.profile_catalogue_marker_short_property) | · |
| 4 | [Single-use thrown profile with a five-inch area](01-battle.md#m.profile_catalogue_throw_one_use_large_area) | · |
| 5 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |
| 6 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard |


| Field | Value |
| --- | --- |
| skill slots | skill.concealment.3, skill.concealment.5 |
| skill effects | [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty), [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Place a specialist hire’s pre-battle hazard markers](03-campaigns.md#m.hire_place_three_markers), [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Thrown five-inch displacement profile](01-battle.md#m.profile_catalogue_throw_large_displacement) · [Five-inch displacement marker profile](01-battle.md#m.profile_catalogue_marker_displacement) · [Five-inch high-penetration marker profile](01-battle.md#m.profile_catalogue_marker_short_property) · [Single-use thrown profile with a five-inch area](01-battle.md#m.profile_catalogue_throw_one_use_large_area) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Place a specialist hire’s pre-battle hazard markers](03-campaigns.md#m.hire_place_three_markers) · [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap)

`m.hire_individual_241_02` · Source pp. 241

<a id="m.hire_place_three_markers"></a>

#### Place a specialist hire’s pre-battle hazard markers

**When** — During pre-battle setup, after the board is set and before units deploy.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — Choose zero through three markers in any mix of its two listed types.

**Result** — Place each chosen marker using ordinary pre-deployment hazard placement and trigger rules. If both sides place markers use the ordinary defender-first or roll-off ordering.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Place equipment hazard markers before crews](01-battle.md#m.equipment_deploy_hazard_marker) · [Select the one-use area profile of an equipment hazard](01-battle.md#m.equipment_hazard_area_profiles)

`m.hire_place_three_markers` · Source pp. 63, 71, 241

<a id="m.hire_individual_241_03"></a>

#### Individual contract profile 241/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 360. Restricted to roster 105.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 360 |
| ratings | movement allowance = 5 · contact accuracy = 2 · ranged accuracy = 3 · strength = 3 · resistance = 4 · reserve points = 3 · reflex = 3 · attack count = 3 · command = 4 · composure = 5 · resolve = 4 · reasoning = 5 |


**equipment**

| Entry | Rule | Mode | Included unit |
| --- | --- | --- | --- |
| 1 | [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) | five plus | · |
| 2 | [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) | standard | · |
| 3 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · | · |
| 4 | [Strength-enhanced powered profile with two damage](01-battle.md#m.profile_catalogue_powered_two_damage_contact) | · | · |
| 5 | [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) | · | · |
| 6 | · | · | [Individual contract profile 241/04](03-campaigns.md#m.hire_individual_241_04) |


| Field | Value |
| --- | --- |
| skill slots | skill.resolve.3, skill.command.3, skill.resolve.4 |
| skill effects | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus), [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |
| class two | No |
| availability | roster 105 |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Strength-enhanced powered profile with two damage](01-battle.md#m.profile_catalogue_powered_two_damage_contact) · [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) · [Individual contract profile 241/04](03-campaigns.md#m.hire_individual_241_04) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression)

`m.hire_individual_241_03` · Source pp. 241

<a id="m.hire_individual_241_04"></a>

#### Individual contract profile 241/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. It joins the owner’s contract as included equipment with no separate hire price.

| Field | Value |
| --- | --- |
| contract | included companion |
| base price | — |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = — · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 4 · attack count = 2 · command = 7 · composure = 6 · resolve = 8 · reasoning = 9 |
| equipment | (rule = [Innate reaction-disabling profile](01-battle.md#m.profile_catalogue_innate_disarm) · tabletop profile = ranges = —, engagement · hit modifiers = 0, 0 · strength = user · penetration = -2 · damage = 1 · supply target = — · properties = [Select contact attacks](01-battle.md#m.contact_select), [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait)) |
| skill slots | skill.contact.1 |
| skill effects | [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | [Modify an owner’s sentry checks and protect against finishing actions](03-campaigns.md#m.hire_owner_guard) |


**Related rules** — [Individual contract profile 241/03](03-campaigns.md#m.hire_individual_241_03) · [Innate reaction-disabling profile](01-battle.md#m.profile_catalogue_innate_disarm) · [Select contact attacks](01-battle.md#m.contact_select) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Modify an owner’s sentry checks and protect against finishing actions](03-campaigns.md#m.hire_owner_guard)

`m.hire_individual_241_04` · Source pp. 241, 258

<a id="m.hire_owner_guard"></a>

#### Modify an owner’s sentry checks and protect against finishing actions

**When** — When the included companion’s owner is a sentry or the target of an enemy finishing action.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Check** — A sentry owner may spot outside its arc and adds one to its spotting D6; a natural one still fails.

**Result** — While the companion is upright, free or engaged, and within three inches of its owner, enemies cannot finish that owner.

**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Remove an incapacitated opponent](01-battle.md#m.finish_injured)

`m.hire_owner_guard` · Source pp. 241, 257, 258

<a id="m.hire_individual_242_01"></a>

#### Individual contract profile 242/01

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 285. This is an unlicensed ability user.

**Exceptions and limits**

- Two consecutive identical printed entries represent this same individual.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 285 |
| ratings | movement allowance = 5 · contact accuracy = 5 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 1 · command = 7 · composure = 7 · resolve = 6 · reasoning = 7 |
| equipment | (rule = [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection)) |
| skill slots | skill.resolve.3 |
| skill effects | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) |
| class two | No |
| availability | ordinary |
| ability user status | unlicensed |
| abilities | [Gain a temporary template item](01-battle.md#m.ability_template_profile), [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation), [Trigger instability near the user](01-battle.md#m.ability_proximity_instability) |
| additional rules | [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) |
| printed positions | 1, 2 |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Gain a temporary template item](01-battle.md#m.ability_template_profile) · [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation) · [Trigger instability near the user](01-battle.md#m.ability_proximity_instability) · [Apply a specialist contract pairing exception](03-campaigns.md#m.hire_specialist_pair_cap) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status)

`m.hire_individual_242_01` · Source pp. 242

<a id="m.hire_individual_242_03"></a>

#### Individual contract profile 242/03

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 305. Unavailable to rosters 122, 125 and altered rosters. The profile carries the classification-two marker.

**Exceptions and limits**

- This classification-two hire rejects both specified formation rosters and any altered roster.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 305 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 3 · strength = 4 · resistance = 4 · reserve points = 3 · reflex = 3 · attack count = 3 · command = 7 · composure = 5 · resolve = 6 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode | Additional |
| --- | --- | --- | --- |
| 1 | [Patrol repeating profile with a penetration option](01-battle.md#m.profile_catalogue_patrol_long_high_damage) | · | · |
| 2 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard | · |
| 3 | [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) | heavy 3 front 4 elsewhere | [Apply the heavy rigid suit’s mobility penalties](01-battle.md#m.protection_heavy_charge) |
| 4 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · | · |
| 5 | [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) | · | · |


| Field | Value |
| --- | --- |
| skill slots | skill.physical.3, skill.resolve.3, skill.physical.5, skill.mobility.5 |
| skill effects | [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die), [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate), [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision), [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) |
| class two | Yes |
| availability | exclude altered or pair |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Patrol repeating profile with a penetration option](01-battle.md#m.profile_catalogue_patrol_long_high_damage) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) · [Apply the heavy rigid suit’s mobility penalties](01-battle.md#m.protection_heavy_charge) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer)

`m.hire_individual_242_03` · Source pp. 242

<a id="m.hire_individual_242_04"></a>

#### Individual contract profile 242/04

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 230.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 230 |
| ratings | movement allowance = 4 · contact accuracy = 4 · ranged accuracy = 2 · strength = 3 · resistance = 4 · reserve points = 2 · reflex = 3 · attack count = 1 · command = 7 · composure = 5 · resolve = 7 · reasoning = 7 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) | standard |
| 2 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |
| 3 | [Long-band accuracy profile with two supply options](01-battle.md#m.profile_catalogue_long_replenished_accuracy) | standard |
| 4 | [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) | · |
| 5 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · |
| 6 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · |


| Field | Value |
| --- | --- |
| skill slots | skill.concealment.4, skill.ranged.4, skill.concealment.6 |
| skill effects | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Use any eligible target without a priority check](01-battle.md#m.skill_ignore_target_priority), [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit), [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Long-band accuracy profile with two supply options](01-battle.md#m.profile_catalogue_long_replenished_accuracy) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Use any eligible target without a priority check](01-battle.md#m.skill_ignore_target_priority) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action)

`m.hire_individual_242_04` · Source pp. 242

<a id="m.hire_individual_242_05"></a>

#### Individual contract profile 242/05

**When** — At recruitment or when an included companion is fielded.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Use this profile’s contract class, roster restriction and fixed record.

**Result** — Use the fixed ratings, equipment and rules on this card. Its fixed hire value is 230.

**Exceptions and limits**

- The heading gives an affiliation. This entry states no exclusive hiring restriction.

| Field | Value |
| --- | --- |
| contract | specialist |
| base price | 230 |
| ratings | movement allowance = 5 · contact accuracy = 3 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 2 · reflex = 3 · attack count = 2 · command = 7 · composure = 5 · resolve = 6 · reasoning = 6 |


**equipment**

| Entry | Rule | Mode |
| --- | --- | --- |
| 1 | [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) | ordinary |
| 2 | [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) | standard |
| 3 | [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) | · |
| 4 | [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) | · |
| 5 | [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) | · |
| 6 | [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) | standard |


| Field | Value |
| --- | --- |
| skill slots | skill.contact.2, skill.resolve.3, skill.contact.4 |
| skill effects | [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses), [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect) |
| class two | No |
| availability | ordinary |
| ability user status | — |
| abilities | ∅ |
| additional rules | ∅ |
| affiliation description only | roster 101 |


**Related rules** — [Hire a temporary unit for one battle](03-campaigns.md#m.hire_contract_duration) · [Apply classification restrictions to support and contract members](02-rosters.md#m.classification_hire_permissions) · [Collect a fee from an opposing death](03-campaigns.md#m.hire_contract_death_fee) · [Flag a captive for an extra fee](03-campaigns.md#m.hire_contract_capture_fee) · [Decide whether a specialty hire returns](03-campaigns.md#m.hire_contract_renew) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect)

`m.hire_individual_242_05` · Source pp. 242

**Procedures specified elsewhere**

[Activate a once-per-game rating boost and resolve its end-phase risk](01-battle.md#m.equipment_temporary_round_boost) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Adjust item availability and cost with a market document](01-battle.md#m.equipment_market_document) · [Adjust resistance for a breathing item](01-battle.md#m.equipment_breathing_protection) · [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) · [Allow movement after a finishing action](01-battle.md#m.skill_follow_finisher) · [Apply a rank-specific save modifier or an alternative save](01-battle.md#m.variant_headgear_save) · [Apply a temporary target-resistance modifier](01-battle.md#m.equipment_enhance_direct_profile) · [Apply an obscuration optic](01-battle.md#m.attachment_cover_optic) · [Apply the hardened armour modifier against an enemy ranged attack](01-battle.md#m.protection_ranged_penetration_limit) · [Apply the heavy rigid suit’s mobility penalties](01-battle.md#m.protection_heavy_charge) · [Apply the three targeting and sensory benefits of goggles](01-battle.md#m.equipment_low_light_goggles) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Bypass armor on a natural six](01-battle.md#m.skill_natural_six_save) · [Bypass ordinary elevation costs](01-battle.md#m.ability_ignore_elevation) · [Change the injury dice rolled for this unit](01-battle.md#m.skill_reduce_injury_pool) · [Check for alarm after a ranged attack](06-encounters.md#m.alarm_noise) · [Check resolve before two basic attack actions](01-battle.md#m.variant_headgear_target) · [Combine a protective underlayer with eligible armour](01-battle.md#m.protection_armoured_underlayer) · [Companion’s one-damage profile with a wound bonus](01-battle.md#m.profile_catalogue_companion_wound_damage) · [Compel a unit to make an immediate ranged attack](01-battle.md#m.ability_compel_shot) · [Contact accuracy and deflection with a wound bonus](01-battle.md#m.profile_catalogue_boosted_contact_deflect_damage) · [Cumbersome strength-enhanced contact item](01-battle.md#m.profile_catalogue_twohand_strong) · [Defensive automatic-wound profile](01-battle.md#m.profile_catalogue_deflect_auto) · [Defensive direct-injury contact item](01-battle.md#m.profile_catalogue_defensive_injury) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Descend after a fall or jump without damage](01-battle.md#m.equipment_safe_vertical_drop) · [Direct-injury contact item](01-battle.md#m.profile_catalogue_direct_injury) · [Direct-injury profile with strength-scaled range bands](01-battle.md#m.profile_catalogue_strength_scaled_direct_injury) · [Discount the measured width of a gap](01-battle.md#m.skill_reduce_gap_distance) · [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) · [Displace the target of a successful hit](01-battle.md#m.ability_displace_single) · [Double damage on a qualifying hit](01-battle.md#m.skill_first_critical_hit) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Extend a repeated move](01-battle.md#m.skill_second_move) · [Five-inch displacement marker profile](01-battle.md#m.profile_catalogue_marker_displacement) · [Five-inch high-penetration marker profile](01-battle.md#m.profile_catalogue_marker_short_property) · [Gain a temporary contact item](01-battle.md#m.ability_contact_profile) · [Gain a temporary template item](01-battle.md#m.ability_template_profile) · [Gain an additional defensive hit reroll](01-battle.md#m.skill_contact_deflect) · [Give an ally an immediate action allowance](01-battle.md#m.direct_actions) · [Grant a protection check unaffected by penetration](01-battle.md#m.ability_protected_save) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Grant nearby ready units a temporary movement increase](01-battle.md#m.equipment_group_movement_emblem) · [Ignore crowding and assist while engaged](01-battle.md#m.skill_contact_crowd) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Improve an equipped escape attempt](01-battle.md#m.skill_custody_escape_bonus) · [Improve assisted recovery](01-battle.md#m.recovery_kit) · [Improve command and repeat a supply check](01-battle.md#m.status_item_finished_weapon) · [Improve the bearer’s retreat test](01-battle.md#m.skill_retreat_reflex) · [Increase another unit’s experience award](01-battle.md#m.skill_nearby_experience) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Increase movement after inflicting an unsaved wound](01-battle.md#m.skill_contact_speed_growth) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Increase resistance for a gas check with a disposable item](01-battle.md#m.equipment_disposable_gas_protection) · [Injection profile and payload-delivery option](01-battle.md#m.profile_catalogue_injection) · [Innate reaction-disabling profile](01-battle.md#m.profile_catalogue_innate_disarm) · [Interrupt a declared enemy action with one shot](01-battle.md#m.skill_interrupt_visible_action) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Limit a recipient’s reaction equipment](01-battle.md#m.reaction_equipment_trait) · [Limit an opponent’s next activation](01-battle.md#m.single_move_limit) · [Long-band accuracy profile with two supply options](01-battle.md#m.profile_catalogue_long_replenished_accuracy) · [Long-band silent direct-injury profile](01-battle.md#m.profile_catalogue_long_direct_injury) · [Long-range repeating profile with six ammunition modes](01-battle.md#m.profile_catalogue_long_burst_options) · [Mid-range profile with repeating and higher-strength modes](01-battle.md#m.profile_catalogue_repeat_or_surge) · [Modify two specific access checks](01-battle.md#m.equipment_access_bonus) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Move off a platform with assisted descent](01-battle.md#m.equipment_platform_descent) · [Move twice the movement allowance and then attack](01-battle.md#m.skill_mobile_shot) · [Multi-hit and displacement profiles with ten supply options](01-battle.md#m.profile_catalogue_mixed_spread_supply) · [Nine-inch short-band displacement profile and alternate supplies](01-battle.md#m.profile_catalogue_nine_inch_displacement) · [Nominate a command group](01-battle.md#m.group_nominate) · [Offer a free stand on activation](01-battle.md#m.skill_stand_offer) · [One-damage penetrating contact profile with a wound bonus](01-battle.md#m.profile_catalogue_single_contact_wound_bonus) · [Ordinary defensive contact item](01-battle.md#m.profile_catalogue_defensive_basic) · [Paired contact profile with casualty conversion](01-battle.md#m.profile_catalogue_paired_contact_zero_reserve) · [Patrol repeating profile with a penetration option](01-battle.md#m.profile_catalogue_patrol_long_high_damage) · [Penetrating contact profile with a rear-arc strength bonus](01-battle.md#m.profile_catalogue_rear_contact_penetration) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Permit repeated contact actions](01-battle.md#m.skill_repeat_contact) · [Prevent individual and group activation](01-battle.md#m.ability_block_activation) · [Price and use an enhanced weapon](01-battle.md#m.status_item_quality_weapon) · [Pulling profile with hit continuation](01-battle.md#m.profile_catalogue_pull_through_target) · [Readily replenished sidearm and penetration upgrade](01-battle.md#m.profile_catalogue_supply) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Reduce the first injury roll](01-battle.md#m.injury_buffer) · [Reduce the side morale total](01-battle.md#m.skill_side_morale_bonus) · [Relocate an adjacent opponent](01-battle.md#m.skill_contact_relocate) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Remove a prior minor injury after wounding](01-battle.md#m.skill_contact_minor_repair) · [Remove one prior minor injury or improve recovery](01-battle.md#m.skill_prepare_recovery) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Remove the paired-item penalty and allow different targets](01-battle.md#m.skill_paired_sidearms) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Replace engagement and cover penalties](01-battle.md#m.skill_cover_accuracy) · [Replace the contact attack pool with one attack](01-battle.md#m.skill_single_contact_strike) · [Replace the normal wound check with a direct injury check](01-battle.md#m.profile_reserve_bypassing_injury) · [Replenishable sidearm with a shorter, stronger option](01-battle.md#m.profile_catalogue_sidearm_variable_strength) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Reroll a successful opposing contact hit](01-battle.md#m.contact_deflection_trait) · [Resolve a displacement field](01-battle.md#m.field_displace) · [Resolve a field with a burnout risk](01-battle.md#m.field_burnout) · [Resolve a ranged ability profile](01-battle.md#m.ability_ranged_profile) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Resolve contact during forced relocation](01-battle.md#m.skill_relocation_collision) · [Restore a depleted item](01-battle.md#m.supply_reload) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal) · [Select a directional plate threshold before suppression](01-battle.md#m.protection_directional_plates) · [Select base or area protection for reinforced light armour](01-battle.md#m.protection_area_layers) · [Select contact attacks](01-battle.md#m.contact_select) · [Short-range repeating profile and ammunition options](01-battle.md#m.profile_catalogue_burst) · [Single-use thrown profile with a five-inch area](01-battle.md#m.profile_catalogue_throw_one_use_large_area) · [Strength-enhanced powered profile that restricts reactions](01-battle.md#m.profile_catalogue_powered_strength_disarm) · [Strength-enhanced powered profile with two damage](01-battle.md#m.profile_catalogue_powered_two_damage_contact) · [Three-damage innate contact profile](01-battle.md#m.profile_catalogue_innate_damage) · [Thrown five-inch displacement profile](01-battle.md#m.profile_catalogue_throw_large_displacement) · [Thrown three-inch coating profile](01-battle.md#m.profile_catalogue_throw_coating) · [Thrown three-inch displacement profile](01-battle.md#m.profile_catalogue_throw_small_displacement) · [Trigger instability near the user](01-battle.md#m.ability_proximity_instability) · [Two power settings for a high-damage sidearm](01-battle.md#m.profile_catalogue_sidearm_variable_output) · [Two-damage repeating profile with three alternate modes](01-battle.md#m.profile_catalogue_long_high_damage_options) · [Two-inch reach profile that restricts reactions](01-battle.md#m.profile_catalogue_reach_reaction_restriction) · [Unique injector profile](01-battle.md#m.profile_catalogue_unique_injector) · [Unique two-inch reach profile with a short-band accuracy penalty](01-battle.md#m.profile_catalogue_unique_two_inch_reach) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Use any eligible target without a priority check](01-battle.md#m.skill_ignore_target_priority) · [Use direct movement equipment](01-battle.md#m.straight_transit) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Use the fixed protection threshold for a light rigid suit or mesh](01-battle.md#m.protection_fixed_targets)

<a id="topic-243"></a>

## Support and heavy units

Purchase support and combat auxiliaries from reserve during the roster update. Both share a limit of one place below five standing, two at five to nine and one additional place per five standing thereafter. Also apply the individual profile limit. A drop below the required standing calls for the removal of excess members. These members do not enter the line-member composition count (p. 243).

Combat auxiliaries enter normal crew selection and advance as specialists. For ordinary support on home ground roll a D6 per support member before selecting the crew. A 1–3 requires its inclusion. Support cannot advance and leaves if a lasting injury would change its card. Individual profiles can replace this deployment rule. Choose equipment options at recruitment and use the local rating and attack tables for the chosen configuration (pp. 243–254).

### Specification

<a id="m.auxiliary_recruit"></a>

#### Hire a support member or combat auxiliary

**When** — During the post-battle roster update.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Purchase an eligible profile and its selected equipment options from reserve currency. Make a unit card and roster entry. Apply the combined standing allowance and separate per-type limits, including shared pools. If a later standing loss makes the roster exceed capacity, the controller removes enough qualifying members. Neither kind counts toward the ordinary membership or line-rank ratio. Apply the appropriate roster template and campaign classification restrictions.

| Field | Value |
| --- | --- |
| ordinary capacity | 1 + floor(standing / 5) |
| equipment decision | at recruitment |
| counts toward line ratio | No |


**Related rules** — [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Enforce classification when recruiting and fielding members](03-campaigns.md#m.enterprise_hire_class) · [Validate core membership](02-rosters.md#m.roster_line_ratio) · [Apply an alternate support limit](02-rosters.md#m.roster_template_support_cap)

`m.auxiliary_recruit` · Source pp. 133, 163, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254

<a id="m.campaign_support_capacity"></a>

#### Enforce combined auxiliary capacity

**When** — When hiring auxiliaries or after campaign standing drops  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — Using campaign support membership.

**Choice** — Choose which excess members to remove.

**Result** — Limit support members and combat auxiliaries together to 1 + floor(standing / 5). Respect individual type limits too. Remove excess members on a drop below the required standing.

**Exceptions and limits**

- Both categories are excluded from the line-member ratio. Under the independent event convention, losses of standing between games do not dismiss purchased auxiliaries.

**Related rules** — [Support member](appendix-a-glossary.md#t.support_member) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Standing score](appendix-a-glossary.md#t.standing_score) · [Assign independent-game standing](05-standalone.md#m.event_standing)

`m.campaign_support_capacity` · Source pp. 243, 320

<a id="m.auxiliary_service"></a>

#### Resolve service and advancement by auxiliary type

**When** — At crew selection, advancement, after a persistent injury, or upon capture.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Support members cannot gain experience or advancements. Remove a support member if a persistent injury would change its card. Combat auxiliaries deploy by ordinary crew selection, advance like specialists and remain on the roster under the ordinary injury rules. Both types use only their listed equipment. Either may be captured, rescued or sold under the campaign’s ordinary custody rules.

| Field | Value |
| --- | --- |
| support advancement | No |
| combat progression | specialist |
| equipment | listed |


**Related rules** — [Select home support](03-campaigns.md#m.campaign_support_presence) · [Buy a chosen improvement](03-campaigns.md#m.campaign_upgrade) · [Issue a recovery challenge](03-campaigns.md#m.custody_rescue) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table)

`m.auxiliary_service` · Source pp. 243, 244

<a id="m.campaign_support_presence"></a>

#### Select home support

**When** — Before choosing a battle crew  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — Campaign rules apply and the scenario gives the side home advantage.

**Check** — One D6 per support member.

**Result** — Roll separately for each support member. On 1–3 that member must be included in the crew.

**Exceptions and limits**

- Combat auxiliaries use normal crew selection. In the separate independent-game home-defense option, roll D3 and the defender may include up to that many free support members.

**Related rules** — [Support member](appendix-a-glossary.md#t.support_member) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Scenario](appendix-a-glossary.md#t.scenario)

`m.campaign_support_presence` · Source pp. 243

<a id="m.auxiliary_profile_mobile_platform"></a>

#### Recruit the mobile heavy-item platform

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 240 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

| Field | Value |
| --- | --- |
| price | 240 |
| cap | 1 |
| attributes | movement = 4 · contact accuracy = 4 · ranged accuracy = 4 · strength = 5 · resistance = 4 · reserve points = 4 · reflex = 4 · attacks = 2 · command = 9 · composure = 8 · resolve = 9 · reasoning = 8 |
| starting equipment | heavy club, heavy automatic |


**options**

| Entry | Price | Add | Remove | Attacks delta | Exclusion |
| --- | --- | --- | --- | --- | --- |
| extended contact | 0 | reach pole | heavy club | 0 | — |
| double feed | 40 | paired heavy automatic | heavy automatic | 0 | main |
| flame | 70 | heavy flame | heavy automatic | 0 | main |
| protection | 10 | fragment armour | — | 0 | — |


| Field | Value |
| --- | --- |
| shared cap | mobile platform |
| template | roster 097 |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Permit immediate retries of four failed mental checks](03-campaigns.md#m.auxiliary_mental_retry), [Resolve a platform’s single-action cumbersome shot](03-campaigns.md#m.auxiliary_mobile_fire), [Reroll selected supply-symbol dice for a ranged attack](03-campaigns.md#m.auxiliary_repeat_supply_dice) |
| skill access | mobility = unavailable · physical = primary · contact = secondary · concealment = secondary · resolve = unavailable · command = unavailable · ranged = unavailable · logistics = primary |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heavy club | — | engagement | 0 | 0 | user modifier = 0 | 0 | 2 | — | contact |
| reach pole | engagement | 2 | 0 | 0 | user modifier = 1 | 0 | 1 | — | contact, cumbersome, extended contact |
| heavy automatic | 20 | 40 | 0 | -1 | 4 | -1 | 1 | 4 | burst 2, cumbersome |
| paired heavy automatic | 20 | 40 | 0 | -1 | 4 | -1 | 2 | 4 | burst 3, cumbersome |
| heavy flame | — | template | 0 | 0 | 5 | -2 | 1 | 5 | burning, template, cumbersome |


**property rules**

| Field | Value |
| --- | --- |
| burning | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) |
| burst 2 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) |
| burst 3 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) |
| contact | [Select contact attacks](01-battle.md#m.contact_select) |
| cumbersome | [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |
| extended contact | [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |
| template | [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Place a tapered effect](01-battle.md#m.area_taper_place) · [Permit immediate retries of four failed mental checks](03-campaigns.md#m.auxiliary_mental_retry) · [Resolve a platform’s single-action cumbersome shot](03-campaigns.md#m.auxiliary_mobile_fire) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Reroll selected supply-symbol dice for a ranged attack](03-campaigns.md#m.auxiliary_repeat_supply_dice) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Starting unit profiles for ordinary roster A](02-rosters.md#m.roster_standard_a_profiles) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw)

`m.auxiliary_profile_mobile_platform` · Source pp. 243, 248

<a id="m.auxiliary_profile_flying_user"></a>

#### Recruit the flying ability user

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 190 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. This profile uses the unlicensed ability-user status and its three listed abilities. It has no weapon and may make unarmed contact attacks.

**Exceptions and limits**

- The price line at page 249 gives no numerical cap for this profile. The combined standing limit still applies. Do not infer a specific repeat-hire limit.

| Field | Value |
| --- | --- |
| price | 190 |
| cap | — |
| attributes | movement = 6 · contact accuracy = 6 · ranged accuracy = 6 · strength = 3 · resistance = 4 · reserve points = 4 · reflex = 3 · attacks = 1 · command = 5 · composure = 5 · resolve = 4 · reasoning = 6 |
| starting equipment | ∅ |
| options | field = price = 50 · add = displacement field · remove = — · attacks delta = 0 · exclusion = — |
| shared cap | flying user |
| template | roster 099 |
| restricted class | No |
| kind | combat auxiliary |


**rule refs**

| Field | Value |
| --- | --- |
| 1 | [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) |
| 2 | [Award a profile bounty](01-battle.md#m.ability_user_bounty) |
| 3 | [Value a captured ability user](01-battle.md#m.ability_user_sale) |
| 4 | [Test nearby enemies for panic](01-battle.md#m.ability_area_panic) |
| 5 | [Resolve a mental check and suppression](01-battle.md#m.ability_resolve_impact) |
| 6 | [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) |
| 7 | [Ignore ordinary terrain and level changes while moving](03-campaigns.md#m.auxiliary_flight) |


| Field | Value |
| --- | --- |
| skill access | mobility = secondary · physical = unavailable · contact = unavailable · concealment = secondary · resolve = unavailable · command = unavailable · ranged = unavailable · logistics = primary |
| local attack profiles | ∅ |
| ability status | unlicensed |
| unarmed contact only | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Test nearby enemies for panic](01-battle.md#m.ability_area_panic) · [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) · [Resolve a mental check and suppression](01-battle.md#m.ability_resolve_impact) · [Award a profile bounty](01-battle.md#m.ability_user_bounty) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) · [Value a captured ability user](01-battle.md#m.ability_user_sale) · [Ignore ordinary terrain and level changes while moving](03-campaigns.md#m.auxiliary_flight) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Starting unit profiles for ordinary roster B](02-rosters.md#m.roster_standard_b_profiles) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw)

`m.auxiliary_profile_flying_user` · Source pp. 243, 249

<a id="m.auxiliary_profile_restorative"></a>

#### Recruit the restorative combat auxiliary

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 220 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. One close-combat die may be designated before hit rolls for the listed strength and damage bonus. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

| Field | Value |
| --- | --- |
| price | 220 |
| cap | 1 |
| attributes | movement = 6 · contact accuracy = 4 · ranged accuracy = 4 · strength = 4 · resistance = 5 · reserve points = 3 · reflex = 3 · attacks = 3 · command = 8 · composure = 7 · resolve = 7 · reasoning = 8 |
| starting equipment | circular breath, standard claws |
| options | template = price = 80 · add = gas breath · remove = circular breath · attacks delta = 0 · exclusion = — · claws = price = 30 · add = improved claws · remove = standard claws · attacks delta = 0 · exclusion = — · protection = price = 10 · add = fragment armour · remove = — · attacks delta = 0 · exclusion = — |
| shared cap | restorative |
| template | roster 101 |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Recover one wound through an action](03-campaigns.md#m.auxiliary_regeneration), [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) |
| skill access | mobility = secondary · physical = unavailable · contact = secondary · concealment = unavailable · resolve = primary · command = unavailable · ranged = unavailable · logistics = unavailable |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| circular breath | 6 | 12 | 1 | 0 | 3 | -1 | 1 | — | area 3 |
| gas breath | — | template | 0 | 0 | — | 0 | — | — | gas, template |
| standard claws | — | engagement | 0 | 0 | user modifier = 0 | -1 | 2 | — | contact, injury escalation |
| improved claws | — | engagement | 0 | 0 | user modifier = 1 | -2 | 3 | — | contact, critical damage |


**property rules**

| Field | Value |
| --- | --- |
| area 3 | [Declare a circular effect](01-battle.md#m.area_circle_declare) |
| contact | [Select contact attacks](01-battle.md#m.contact_select) |
| critical damage | [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) |
| gas | [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) |
| injury escalation | [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) |
| template | [Place a tapered effect](01-battle.md#m.area_taper_place) |


**Related rules** — [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Place a tapered effect](01-battle.md#m.area_taper_place) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Recover one wound through an action](03-campaigns.md#m.auxiliary_regeneration) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Resolve a direct injury profile](01-battle.md#m.profile_direct_condition) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Increase damage on an unmodified wound roll of six](01-battle.md#m.profile_six_wound_damage) · [Starting unit profiles for ordinary roster C](02-rosters.md#m.roster_standard_c_profiles) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face)

`m.auxiliary_profile_restorative` · Source pp. 243, 249

<a id="m.auxiliary_profile_variable_attacks"></a>

#### Recruit the variable-attack contact auxiliary

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 210 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

**Exceptions and limits**

- The optional enhanced fist set is described as an addition. No sentence expressly removes the two original fists; treat its exact replacement status as unresolved when relevant.

| Field | Value |
| --- | --- |
| price | 210 |
| cap | 1 |
| attributes | movement = 4 · contact accuracy = 3 · ranged accuracy = 6 · strength = 6 · resistance = 5 · reserve points = 3 · reflex = 5 · attacks = 3 · command = 7 · composure = 6 · resolve = 8 · reasoning = 10 |
| starting equipment | displacing fist, displacing fist |
| options | extended contact = price = 70 · add = extended fists · remove = — · attacks delta = 0 · exclusion = — · plate = price = 10 · add = frontal plate · remove = — · attacks delta = 0 · exclusion = — · booster = price = 20 · add = physical booster · remove = — · attacks delta = 0 · exclusion = — |
| shared cap | variable attacks |
| template | roster 103 |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Optionally change attack count when chosen for an action](03-campaigns.md#m.auxiliary_variable_attacks), [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) |
| skill access | mobility = unavailable · physical = primary · contact = secondary · concealment = unavailable · resolve = secondary · command = unavailable · ranged = unavailable · logistics = unavailable |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| displacing fist | — | engagement | 0 | 0 | user modifier = 0 | -1 | 1 | — | displacement, contact |
| extended fists | engagement | 2 | 0 | 0 | user modifier = 1 | -2 | 2 | — | displacement, contact, injury escalation, extended contact |


| Field | Value |
| --- | --- |
| property rules | contact = [Select contact attacks](01-battle.md#m.contact_select) · displacement = [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · extended contact = [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · injury escalation = [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Optionally change attack count when chosen for an action](03-campaigns.md#m.auxiliary_variable_attacks) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Starting unit profiles for ordinary roster D](02-rosters.md#m.roster_standard_d_profiles) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face)

`m.auxiliary_profile_variable_attacks` · Source pp. 243, 250

<a id="m.auxiliary_profile_self_repair"></a>

#### Recruit the self-repairing combat auxiliary

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 220 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. The member has an inherent 3+ save. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

| Field | Value |
| --- | --- |
| price | 220 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 4 · strength = 5 · resistance = 5 · reserve points = 3 · reflex = 5 · attacks = 2 · command = 8 · composure = 4 · resolve = 8 · reasoning = 8 |
| starting equipment | powered crushing claw, burst cannon |
| options | ∅ |
| shared cap | self repair |
| template | — |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression), [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Test for loss of control and permanent removal independently](03-campaigns.md#m.auxiliary_instability), [Recover a lost wound and select a recovery test result](03-campaigns.md#m.auxiliary_repair) |
| skill access | mobility = unavailable · physical = primary · contact = secondary · concealment = unavailable · resolve = unavailable · command = unavailable · ranged = unavailable · logistics = unavailable |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| powered crushing claw | — | engagement | 0 | 0 | user modifier = 0 | -1 | 2 | — | contact, powered, injury escalation |
| burst cannon | 12 | 24 | 1 | 0 | 5 | -1 | 1 | 6 | burst 2, restricted stock |


| Field | Value |
| --- | --- |
| native save | 3 |


**property rules**

| Field | Value |
| --- | --- |
| burst 2 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) |
| contact | [Select contact attacks](01-battle.md#m.contact_select) |
| injury escalation | [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) |
| restricted stock | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) |
| powered | [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) |


**Related rules** — [Test for loss of control and permanent removal independently](03-campaigns.md#m.auxiliary_instability) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Recover a lost wound and select a recovery test result](03-campaigns.md#m.auxiliary_repair) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

`m.auxiliary_profile_self_repair` · Source pp. 243, 250

<a id="m.auxiliary_profile_contact_assistant"></a>

#### Recruit the contact-assisting combat auxiliary

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 210 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. Use the two-die contact impact skill. Its general skill entry supplies one damage for the self-hit on failure. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

| Field | Value |
| --- | --- |
| price | 210 |
| cap | 2 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 5 · strength = 5 · resistance = 5 · reserve points = 3 · reflex = 4 · attacks = 2 · command = 7 · composure = 6 · resolve = 8 · reasoning = 9 |
| starting equipment | boosted fist, boosted fist |
| options | burning contact = price = 70 · add = burning contact · remove = boosted fist · attacks delta = 0 · exclusion = — · plate = price = 15 · add = frontal plate · remove = — · attacks delta = 0 · exclusion = — |
| shared cap | contact assistant |
| template | — |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact), [Double the contact assistance bonus and exclude grouped activation](03-campaigns.md#m.auxiliary_contact_assistance) |
| skill access | mobility = unavailable · physical = primary · contact = secondary · concealment = unavailable · resolve = secondary · command = unavailable · ranged = unavailable · logistics = unavailable |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| boosted fist | — | engagement | 0 | 0 | user modifier = 1 | -1 | 2 | — | contact, displacement |
| burning contact | — | engagement | 0 | 0 | user modifier = 2 | -3 | 3 | — | burning, contact |


| Field | Value |
| --- | --- |
| property rules | burning = [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · contact = [Select contact attacks](01-battle.md#m.contact_select) · displacement = [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) |


**Related rules** — [Double the contact assistance bonus and exclude grouped activation](03-campaigns.md#m.auxiliary_contact_assistance) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact)

`m.auxiliary_profile_contact_assistant` · Source pp. 243, 251

<a id="m.auxiliary_profile_excavator"></a>

#### Recruit the convertible excavation auxiliary

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 215 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

| Field | Value |
| --- | --- |
| price | 215 |
| cap | 2 |
| attributes | movement = 4 · contact accuracy = 3 · ranged accuracy = 5 · strength = 5 · resistance = 5 · reserve points = 3 · reflex = 5 · attacks = 2 · command = 8 · composure = 6 · resolve = 8 · reasoning = 9 |
| starting equipment | dual claw, dual claw, light rigid armour |
| options | gravity = price = 70 · add = dual gravity · remove = dual claw · attacks delta = 0 · exclusion = — |
| shared cap | excavator |
| template | — |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment), [Disable a combat limiter until wrap-up](03-campaigns.md#m.auxiliary_disable_limiter), [Add one die to a controlled worksite’s income](03-campaigns.md#m.auxiliary_work_income), [Sell or retain an unrecovered excavation auxiliary](03-campaigns.md#m.auxiliary_captive_transfer) |
| skill access | mobility = unavailable · physical = secondary · contact = secondary · concealment = unavailable · resolve = primary · command = unavailable · ranged = unavailable · logistics = unavailable |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dual claw contact | — | engagement | 0 | 0 | user modifier = 0 | -1 | 2 | — | contact |
| dual claw ranged | 4 | 8 | 0 | 0 | 6 | -2 | 2 | 5 | short range removal, restricted stock, sidearm |
| dual gravity contact | — | engagement | 0 | 0 | user modifier = 0 | -1 | 2 | — | contact, injury escalation |
| dual gravity ranged | 6 | 12 | 1 | 0 | strength test | -1 | 2 | 5 | area 3, strength area, reflex penalty |


**property rules**

| Field | Value |
| --- | --- |
| area 3 | [Declare a circular effect](01-battle.md#m.area_circle_declare) |
| contact | [Select contact attacks](01-battle.md#m.contact_select) |
| injury escalation | [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) |
| restricted stock | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) |
| reflex penalty | [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) |
| short range removal | [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) |
| sidearm | [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) |
| strength area | [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area) |


**Related rules** — [Declare a circular effect](01-battle.md#m.area_circle_declare) · [Sell or retain an unrecovered excavation auxiliary](03-campaigns.md#m.auxiliary_captive_transfer) · [Disable a combat limiter until wrap-up](03-campaigns.md#m.auxiliary_disable_limiter) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Add one die to a controlled worksite’s income](03-campaigns.md#m.auxiliary_work_income) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Automated unit’s contact and ranged modes](01-battle.md#m.profile_catalogue_twin_purpose) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Limit a dual-use profile to one contact attack](01-battle.md#m.profile_single_contact_attack) · [Convert injury dice to automatic removals at zero reserve](01-battle.md#m.profile_zero_reserve_casualty) · [Test strength in place of a wound roll and slow traversal of the marker](01-battle.md#m.property_strength_area) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Worsen the reflex threshold for this round](01-battle.md#m.temporary_reflex_reduction) · [Upgrade a single injury die](01-battle.md#m.upgrade_injury_face) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

`m.auxiliary_profile_excavator` · Source pp. 243, 252

<a id="m.auxiliary_profile_cargo_platform"></a>

#### Recruit the cargo-mounted ranged platform

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 230 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

**Exceptions and limits**

- A contact-item stat line appears in the local table, but neither the default inventory nor the purchase options explicitly award it. Keep the line queryable without automatically assigning the item.

| Field | Value |
| --- | --- |
| price | 230 |
| cap | 1 |
| attributes | movement = 4 · contact accuracy = 5 · ranged accuracy = 4 · strength = 5 · resistance = 5 · reserve points = 3 · reflex = 5 · attacks = 2 · command = 7 · composure = 5 · resolve = 9 · reasoning = 8 |
| starting equipment | heavy tether, light rigid armour |


**options**

| Entry | Price | Add | Remove | Attacks delta | Exclusion |
| --- | --- | --- | --- | --- | --- |
| bolt | 50 | heavy bolt | heavy tether | 0 | main |
| flame | 85 | heavy flame | heavy tether | 0 | main |
| automatic | 20 | heavy automatic | heavy tether | 0 | main |
| armour | 20 | heavy rigid armour | light rigid armour | 0 | — |
| optic | 25 | stationary optic | — | 0 | — |


| Field | Value |
| --- | --- |
| shared cap | cargo platform |
| template | roster 105 |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Resolve a platform’s single-action cumbersome shot](03-campaigns.md#m.auxiliary_mobile_fire), [Allow a reload retry only for a failed natural one](03-campaigns.md#m.auxiliary_feed_retry) |
| skill access | mobility = unavailable · physical = secondary · contact = secondary · concealment = unavailable · resolve = unavailable · command = unavailable · ranged = primary · logistics = unavailable |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heavy tether | 6 | 18 | 2 | 0 | 5 | -3 | 1 | 5 | pull, continue hit line, restricted stock |
| heavy bolt | 18 | 36 | 1 | 0 | 5 | -2 | 2 | 6 | burst 2, cumbersome |
| heavy flame | — | template | 0 | 0 | 5 | -2 | 1 | 5 | burning, template, cumbersome |
| heavy automatic | 20 | 40 | 0 | -1 | 4 | -1 | 1 | 4 | burst 2, cumbersome |
| cargo contact | — | engagement | 0 | 0 | user modifier = 0 | -1 | 1 | — | displacement, contact |


**property rules**

| Field | Value |
| --- | --- |
| burning | [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) |
| burst 2 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) |
| contact | [Select contact attacks](01-battle.md#m.contact_select) |
| continue hit line | [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line) |
| cumbersome | [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) |
| displacement | [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) |
| restricted stock | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) |
| pull | [Pull a surviving recipient after resolving an attack](01-battle.md#m.property_pull_after_hit) |
| template | [Place a tapered effect](01-battle.md#m.area_taper_place) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place a tapered effect](01-battle.md#m.area_taper_place) · [Allow a reload retry only for a failed natural one](03-campaigns.md#m.auxiliary_feed_retry) · [Resolve a platform’s single-action cumbersome shot](03-campaigns.md#m.auxiliary_mobile_fire) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Test for a persistent burning condition](01-battle.md#m.burn_condition_apply) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Move a recipient on a qualifying impact](01-battle.md#m.impact_displacement_trait) · [Continue a successful hit along a line of further recipients](01-battle.md#m.profile_continue_hit_line) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Pull a surviving recipient after resolving an attack](01-battle.md#m.property_pull_after_hit) · [Starting unit profiles for ordinary roster E](02-rosters.md#m.roster_standard_e_profiles) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

`m.auxiliary_profile_cargo_platform` · Source pp. 243, 253

<a id="m.auxiliary_profile_multiple_array"></a>

#### Recruit the multiple-item ranged platform

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 240 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Use ordinary battle selection and specialist advancement. Apply this row’s primary and secondary skill access; the other listed families are unavailable. The local attack table gives both range bands, their hit adjustments, strength, penetration, damage, supply target and properties for every printed mode.

**Exceptions and limits**

- Each of the two different item conversions replaces one of four arms and reduces the attack rating by one. Each option is listed once; no repeat price or explicit repeat permission is supplied.

| Field | Value |
| --- | --- |
| price | 240 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 4 · strength = 5 · resistance = 4 · reserve points = 3 · reflex = 4 · attacks = 4 · command = 5 · composure = 5 · resolve = 8 · reasoning = 6 |
| starting equipment | paired light carbine, reach arm, reach arm, reach arm, reach arm, light rigid armour |
| options | radiation = price = 60 · add = radiation projector · remove = reach arm · attacks delta = -1 · exclusion = — · plasma = price = 60 · add = plasma rifle · remove = reach arm · attacks delta = -1 · exclusion = — · armour = price = 20 · add = heavy rigid armour · remove = light rigid armour · attacks delta = 0 · exclusion = — |
| shared cap | multiple array |
| template | roster 107 |
| restricted class | No |
| kind | combat auxiliary |
| rule refs | [Reroll selected supply-symbol dice for a ranged attack](03-campaigns.md#m.auxiliary_repeat_supply_dice), [Ignore the additional minor injury from a specified property](03-campaigns.md#m.auxiliary_trait_immunity), [Use two repeatable attacks](03-campaigns.md#m.auxiliary_repeat_shot) |
| skill access | mobility = unavailable · physical = secondary · contact = unavailable · concealment = unavailable · resolve = secondary · command = unavailable · ranged = primary · logistics = unavailable |


**local attack profiles**

| Entry | Short range inches | Long range inches | Short hit modifier | Long hit modifier | Strength | Penetration | Damage | Ammo target | Properties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paired light carbine | 15 | 30 | 1 | 0 | 4 | 0 | 1 | 4 | easy reload, burst 3 |
| radiation projector | — | template | 0 | 0 | 2 | -2 | 1 | 4 | minor injury, template |
| plasma low | 12 | 24 | 2 | 0 | 5 | -1 | 2 | 5 | burst 1, restricted stock |
| plasma high | 12 | 24 | 1 | 0 | 7 | -2 | 3 | 5 | restricted stock, unstable |
| reach arm | engagement | 3 | 0 | 1 | user modifier = 0 | 0 | 1 | — | contact, extended contact |


**property rules**

| Field | Value |
| --- | --- |
| burst 1 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) |
| burst 3 | [Determine variable hit count](01-battle.md#m.shot_variable_hits) |
| contact | [Select contact attacks](01-battle.md#m.contact_select) |
| easy reload | [Restore supply without testing](01-battle.md#m.automatic_reload) |
| extended contact | [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) |
| minor injury | [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) |
| restricted stock | [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock) |
| template | [Place a tapered effect](01-battle.md#m.area_taper_place) |
| unstable | [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Place a tapered effect](01-battle.md#m.area_taper_place) · [Restore supply without testing](01-battle.md#m.automatic_reload) · [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Use two repeatable attacks](03-campaigns.md#m.auxiliary_repeat_shot) · [Reroll selected supply-symbol dice for a ranged attack](03-campaigns.md#m.auxiliary_repeat_supply_dice) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Ignore the additional minor injury from a specified property](03-campaigns.md#m.auxiliary_trait_immunity) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select contact attacks](01-battle.md#m.contact_select) · [Use extended contact range during activation](01-battle.md#m.profile_extended_contact) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Interpret special range entries](01-battle.md#m.profile_range_encoding) · [Starting unit profiles for ordinary roster F](02-rosters.md#m.roster_standard_f_profiles) · [Determine variable hit count](01-battle.md#m.shot_variable_hits) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

`m.auxiliary_profile_multiple_array` · Source pp. 243, 254

<a id="m.auxiliary_profile_holding_recruiter"></a>

#### Recruit the holding recruitment adviser

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 30 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 30 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 6 · composure = 7 · resolve = 7 · reasoning = 8 |
| starting equipment | light sidearm |
| options | solid sidearm = price = 0 · add = light slug sidearm · remove = light sidearm · attacks delta = 0 · exclusion = — |
| shared cap | holding recruiter |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue), [Declare a result-dependent standing wager](03-campaigns.md#m.support_public_claim), [Choose either of two free-recruit results](03-campaigns.md#m.support_holding_recruit) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Choose either of two free-recruit results](03-campaigns.md#m.support_holding_recruit) · [Declare a result-dependent standing wager](03-campaigns.md#m.support_public_claim)

`m.auxiliary_profile_holding_recruiter` · Source pp. 244

<a id="m.support_public_claim"></a>

#### Declare a result-dependent standing wager

**When** — Before this encounter, when the roster has either claim adviser.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Choice** — The controller may declare before the battle.

**Result** — A declared claim grants D3 extra standing on a win or deducts one extra standing on a loss. The entry supplies no adjustment for a draw.

**Exceptions and limits**

- Neither entry specifies stacking the same declaration from both profiles.

| Field | Value |
| --- | --- |
| win die | 3 |
| loss | -1 |
| draw | 0 |


**Related rules** — [Resolve standing changes](03-campaigns.md#m.campaign_standing_change) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.support_public_claim` · Source pp. 244, 246

<a id="m.support_holding_recruit"></a>

#### Choose either of two free-recruit results

**When** — When a controlled holding calls for a roll to receive a free member.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The controller may roll the holding’s recruitment result twice and select either outcome. This does not add a roll to an ordinary paid hire.

| Field | Value |
| --- | --- |
| rolls | 2 |
| keep | 1 |


**Related rules** — [Generate weekly holding benefits](03-campaigns.md#m.campaign_weekly_yield) · [Controlled asset](appendix-a-glossary.md#t.holding) · [Support member](appendix-a-glossary.md#t.support_member)

`m.support_holding_recruit` · Source pp. 244

<a id="m.auxiliary_profile_maintenance"></a>

#### Recruit the supply maintenance member

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 50 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 50 |
| cap | 3 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 3 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 5 · attacks = 1 · command = 9 · composure = 7 · resolve = 6 · reasoning = 7 |
| starting equipment | bolt rifle, energized hammer, mesh protection |
| options | scatter = price = 0 · add = close scatter kit · remove = bolt rifle · attacks delta = 0 · exclusion = — · blade = price = 0 · add = energized sword · remove = energized hammer · attacks delta = 0 · exclusion = — |
| shared cap | maintenance |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby), [Scale supply rerolls with available support](03-campaigns.md#m.support_supply_rerolls) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) · [Scale supply rerolls with available support](03-campaigns.md#m.support_supply_rerolls)

`m.auxiliary_profile_maintenance` · Source pp. 244

<a id="m.support_supply_rerolls"></a>

#### Scale supply rerolls with available support

**When** — When a side member makes a supply check  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The roster includes available support members of the maintenance type.

**Result** — With one, allow a reroll on a natural 1. With two, allow rerolling failed checks on natural 1 or 2. With three, allow rerolling failed checks on natural 1, 2 or 3.

**Exceptions and limits**

- Presence in the deployed crew is unnecessary. A member unavailable due to injury absence or custody cannot supply the benefit.

**Related rules** — [Supply check](appendix-a-glossary.md#t.supply_check) · [Support member](appendix-a-glossary.md#t.support_member) · [Injury absence](appendix-a-glossary.md#t.campaign_absence) · [Custody record](appendix-a-glossary.md#t.custody_record)

`m.support_supply_rerolls` · Source pp. 244

<a id="m.auxiliary_profile_field_maintenance"></a>

#### Recruit the deployable supply maintenance member

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 100 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Apply the linked roster service and the member’s listed skills. Use ordinary chosen or random crew selection, including the reserve pool. Count this member against the shared maintenance limit.

**Exceptions and limits**

- This variant shares the ordinary three-member maintenance cap. The entry describes one particular individual and supplies no separate numerical limit on copies of this variant.

| Field | Value |
| --- | --- |
| price | 100 |
| cap | — |
| attributes | movement = 3 · contact accuracy = 4 · ranged accuracy = 3 · strength = 3 · resistance = 4 · reserve points = 1 · reflex = 5 · attacks = 1 · command = 9 · composure = 7 · resolve = 6 · reasoning = 7 |
| starting equipment | scattergun kit, club, thrown fragment, thrown penetrator, respirator, light rigid armour |
| options | ∅ |
| shared cap | maintenance |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Scale supply rerolls with available support](03-campaigns.md#m.support_supply_rerolls), [Select deployable maintenance support and optional supply caches](03-campaigns.md#m.support_field_service) |
| skill access | ∅ |
| local attack profiles | ∅ |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Select deployable maintenance support and optional supply caches](03-campaigns.md#m.support_field_service) · [Scale supply rerolls with available support](03-campaigns.md#m.support_supply_rerolls)

`m.auxiliary_profile_field_maintenance` · Source pp. 244

<a id="m.support_field_service"></a>

#### Select deployable maintenance support and optional supply caches

**When** — When preparing crews and deploying the specified maintenance variant.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Treat the unit as a line member for chosen and random starting crews and reserve crews. If it is actually deployed in the starting crew the controller may deploy D3 supply caches. Retain the ordinary support restrictions on experience, advancement and departure after a card-changing injury.

| Field | Value |
| --- | --- |
| cache quantity die | 3 |
| requires starting deployment | Yes |


**Related rules** — [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Scale supply rerolls with available support](03-campaigns.md#m.support_supply_rerolls) · [Supply cache](appendix-a-glossary.md#t.supply_cache)

`m.support_field_service` · Source pp. 244

<a id="m.auxiliary_profile_casualty_broker"></a>

#### Recruit the casualty resource broker

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 20 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 20 |
| cap | 1 |
| attributes | movement = 4 · contact accuracy = 4 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 8 · composure = 6 · resolve = 7 · reasoning = 8 |
| starting equipment | motor axe |
| options | ∅ |
| shared cap | casualty broker |
| template | — |
| restricted class | Yes |
| kind | support |
| rule refs | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate), [Recover value from eligible permanent casualties](03-campaigns.md#m.support_casualty_yield) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Enforce classification when recruiting and fielding members](03-campaigns.md#m.enterprise_hire_class) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Recover value from eligible permanent casualties](03-campaigns.md#m.support_casualty_yield)

`m.auxiliary_profile_casualty_broker` · Source pp. 245

<a id="m.support_casualty_yield"></a>

#### Recover value from eligible permanent casualties

**When** — After an eligible death or during post-battle settlement in the changing-resource campaign.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — A permanent ordinary member who dies from an immediate fatal injury or an untreated critical injury may produce D3 times ten currency. Exclude temporary hires, support, combat auxiliaries and exotic companions. Separately, with this support member the changing-resource campaign grants one extra ration in the post-battle sequence.

| Field | Value |
| --- | --- |
| currency multiplier | 10 |
| die | 3 |
| extra rations | 1 |


**Related rules** — [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Apply a lasting injury result](01-battle.md#m.injury_persistent_table) · [Currency](appendix-a-glossary.md#t.currency) · [Ration](appendix-a-glossary.md#t.weekly_supply)

`m.support_casualty_yield` · Source pp. 245

<a id="m.auxiliary_profile_container_guide"></a>

#### Recruit the container search guide

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 20 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 20 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 5 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 3 · attacks = 1 · command = 10 · composure = 9 · resolve = 7 · reasoning = 8 |
| starting equipment | light sidearm, fighting blade |
| options | solid sidearm = price = 0 · add = light slug sidearm · remove = light sidearm · attacks delta = 0 · exclusion = — · axe = price = 0 · add = axe · remove = fighting blade · attacks delta = 0 · exclusion = — |
| shared cap | container guide |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only), [Optionally replace a container contents roll](03-campaigns.md#m.support_container_retry) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Optionally replace a container contents roll](03-campaigns.md#m.support_container_retry)

`m.auxiliary_profile_container_guide` · Source pp. 245

<a id="m.support_container_retry"></a>

#### Optionally replace a container contents roll

**When** — When a friendly member opens a loot container.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The controller may reroll the contents D6. If rerolled, accept the second face even if less desirable.

| Field | Value |
| --- | --- |
| die | 6 |
| max rerolls | 1 |


**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Support member](appendix-a-glossary.md#t.support_member)

`m.support_container_retry` · Source pp. 245

<a id="m.auxiliary_profile_agreement_adviser"></a>

#### Recruit the partnership adviser

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 50 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 50 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 7 · composure = 5 · resolve = 8 · reasoning = 7 |
| starting equipment | bolt sidearm, mesh protection |
| options | ∅ |
| shared cap | agreement adviser |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Earn income through an available roster member](01-battle.md#m.skill_available_member_income), [Modify partnership tests or prevent a classification change](03-campaigns.md#m.support_agreement_advice) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Earn income through an available roster member](01-battle.md#m.skill_available_member_income) · [Modify partnership tests or prevent a classification change](03-campaigns.md#m.support_agreement_advice)

`m.auxiliary_profile_agreement_adviser` · Source pp. 245

<a id="m.support_agreement_advice"></a>

#### Modify partnership tests or prevent a classification change

**When** — When a linked side tests a partnership, or when its own actions would change its classification to two.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The side can subtract two from its partnership test total. When the side would otherwise become classification two through its actions, its controller can permanently remove the adviser to prevent that change.

| Field | Value |
| --- | --- |
| test modifier | -2 |
| dismissal optional | Yes |


**Related rules** — [Change side classification](03-campaigns.md#m.campaign_class_switch) · [Apply class-specific market, alliance and custody rights](03-campaigns.md#m.enterprise_class_rights) · [Support member](appendix-a-glossary.md#t.support_member)

`m.support_agreement_advice` · Source pp. 245

<a id="m.auxiliary_profile_observer"></a>

#### Recruit the deployment observer

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 20 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 20 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 5 · ranged accuracy = 4 · strength = 2 · resistance = 3 · reserve points = 1 · reflex = 3 · attacks = 1 · command = 9 · composure = 7 · resolve = 5 · reasoning = 7 |
| starting equipment | light sidearm, fighting blade |
| options | solid sidearm = price = 0 · add = light slug sidearm · remove = light sidearm · attacks delta = 0 · exclusion = — · axe = price = 0 · add = axe · remove = fighting blade · attacks delta = 0 · exclusion = — |
| shared cap | observer |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty), [Modify a role roll or defender detection rolls](03-campaigns.md#m.support_observation) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Modify a role roll or defender detection rolls](03-campaigns.md#m.support_observation)

`m.auxiliary_profile_observer` · Source pp. 245

<a id="m.support_observation"></a>

#### Modify a role roll or defender detection rolls

**When** — During role determination or when a defending patrol tries to spot an intruder.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The side may add one to its roll deciding the attacking and defending roles. If this side defends in an encounter using the stealth rules, add one to all rolls for sentry detection.

| Field | Value |
| --- | --- |
| role modifier | 1 |
| detection modifier | 1 |


**Related rules** — [Test detection after patrol movement](06-encounters.md#m.patrol_detect) · [Resolve a roll-off](01-battle.md#m.rolloff) · [Support member](appendix-a-glossary.md#t.support_member)

`m.support_observation` · Source pp. 245

<a id="m.auxiliary_profile_item_modifier"></a>

#### Recruit the temporary item modifier

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 40 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

**Exceptions and limits**

- The heading, equipment and effect identify an item-modifying specialist, while the 0–1 price line repeats the previous page’s observer label. The numerical price and cap are associated with the enclosing entry.

| Field | Value |
| --- | --- |
| price | 40 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 9 · composure = 7 · resolve = 7 · reasoning = 5 |
| starting equipment | mesh protection, gravity projector |
| options | plasma = price = 0 · add = plasma rifle · remove = gravity projector · attacks delta = 0 · exclusion = — |
| shared cap | item modifier |
| template | — |
| restricted class | Yes |
| kind | support |
| rule refs | [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby), [Add one chosen property and one compulsory drawback](03-campaigns.md#m.support_modify_weapon) |
| skill access | ∅ |
| local attack profiles | ∅ |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Enforce classification when recruiting and fielding members](03-campaigns.md#m.enterprise_hire_class) · [Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) · [Add one chosen property and one compulsory drawback](03-campaigns.md#m.support_modify_weapon)

`m.auxiliary_profile_item_modifier` · Source pp. 246

<a id="m.support_modify_weapon"></a>

#### Add one chosen property and one compulsory drawback

**When** — After pre-battle step five, once the starting crew is available.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Choose one crew member and one weapon it carries. For this battle give the weapon one of burning, reflex penalty, powered contact, additional minor injury or automatic wounding on a qualifying hit. Also add instability, except that an item with the contact trait gains indiscriminate targeting in its place. Remove both changes at battle end.

| Field | Value |
| --- | --- |
| selected properties | burning, reflex penalty, powered, minor injury, automatic wound |
| extra ranged | unstable |
| extra contact | indiscriminate |


**Related rules** — [Automatically wound on an unmodified hit roll of six](01-battle.md#m.profile_automatic_wound_on_hit) · [Test the attacker for removal on a supply alert](01-battle.md#m.profile_overheat_supply_alert) · [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Restrict deflection and increase damage on a hit roll of six](01-battle.md#m.profile_powered_contact_hit) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.support_modify_weapon` · Source pp. 246

<a id="m.auxiliary_profile_scenario_adviser"></a>

#### Recruit the scenario selection adviser

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 30 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 30 |
| cap | 2 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 7 · composure = 6 · resolve = 9 · reasoning = 9 |
| starting equipment | fighting blade |
| options | ∅ |
| shared cap | scenario adviser |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only), [Cancel opposing selection advisers and modify the scenario roll](03-campaigns.md#m.support_scenario_shift) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Cancel opposing selection advisers and modify the scenario roll](03-campaigns.md#m.support_scenario_shift)

`m.auxiliary_profile_scenario_adviser` · Source pp. 246

<a id="m.support_scenario_shift"></a>

#### Cancel opposing selection advisers and modify the scenario roll

**When** — After rolling for the scenario during pre-battle preparation.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Cancel equal numbers of advisers across the opposing sides. A remaining adviser can increase or decrease the result by one. Two remaining advisers can instead increase or decrease it by two. Leave the roll unchanged if the controller does not use the option.

**Exceptions and limits**

- Neither clipping the modified total to the scenario table nor choosing a magnitude of one with two advisers is specified.

| Field | Value |
| --- | --- |
| per type cap | 2 |
| one | 1 |
| two | 2 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Scenario](appendix-a-glossary.md#t.scenario) · [Support member](appendix-a-glossary.md#t.support_member)

`m.support_scenario_shift` · Source pp. 246

<a id="m.auxiliary_profile_trainee_recruiter"></a>

#### Recruit the trainee recruitment adviser

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 30 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 30 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 4 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 6 · composure = 7 · resolve = 7 · reasoning = 8 |
| starting equipment | light sidearm |
| options | solid sidearm = price = 0 · add = light slug sidearm · remove = light sidearm · attacks delta = 0 · exclusion = — |
| shared cap | trainee recruiter |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue), [Declare a result-dependent standing wager](03-campaigns.md#m.support_public_claim), [Check for an additional free trainee](03-campaigns.md#m.support_trainee_recruit) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Declare a result-dependent standing wager](03-campaigns.md#m.support_public_claim) · [Check for an additional free trainee](03-campaigns.md#m.support_trainee_recruit)

`m.auxiliary_profile_trainee_recruiter` · Source pp. 246

<a id="m.support_trainee_recruit"></a>

#### Check for an additional free trainee

**When** — When a new trainee or equivalent is added to the roster.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Roll a D6. On a six add one more unit of the same rank for free.

**Exceptions and limits**

- If the triggering member itself came from this benefit, identify the recursive or single-award interpretation before making another roll.

| Field | Value |
| --- | --- |
| success | 6 |
| additional | 1 |
| price | 0 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Roster](appendix-a-glossary.md#t.roster) · [Trainee](appendix-a-glossary.md#t.trainee)

`m.support_trainee_recruit` · Source pp. 246

<a id="m.auxiliary_profile_intermediary"></a>

#### Recruit the restricted market intermediary

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 25 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 25 |
| cap | 1 |
| attributes | movement = 5 · contact accuracy = 5 · ranged accuracy = 5 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 7 · composure = 8 · resolve = 7 · reasoning = 6 |
| starting equipment | light slug sidearm |
| options | light sidearm = price = 0 · add = light sidearm · remove = light slug sidearm · attacks delta = 0 · exclusion = — |
| shared cap | intermediary |
| template | — |
| restricted class | Yes |
| kind | support |
| rule refs | [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty), [Use a restricted roster’s intermediary for market or partnership access](03-campaigns.md#m.support_intermediary_access) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Enforce classification when recruiting and fielding members](03-campaigns.md#m.enterprise_hire_class) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Use a restricted roster’s intermediary for market or partnership access](03-campaigns.md#m.support_intermediary_access)

`m.auxiliary_profile_intermediary` · Source pp. 247

<a id="m.support_intermediary_access"></a>

#### Use a restricted roster’s intermediary for market or partnership access

**When** — When the eligible restricted side sells a captive, visits the primary market, forms a commercial or governing partnership, or must test that partnership.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — For each sale or market use roll D6. On five or six that operation fails. For either permitted new partnership roll before formation. On six the agreement fails and remove the intermediary; otherwise form normally. A later required partnership test ends it automatically.

| Field | Value |
| --- | --- |
| sale or market failure | 5, 6 |
| formation failure | 6 |
| required test ends agreement | Yes |


**Related rules** — [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale) · [Apply class-specific market, alliance and custody rights](03-campaigns.md#m.enterprise_class_rights) · [Enforce classification when recruiting and fielding members](03-campaigns.md#m.enterprise_hire_class) · [Support member](appendix-a-glossary.md#t.support_member)

`m.support_intermediary_access` · Source pp. 163, 247

<a id="m.auxiliary_profile_clinical"></a>

#### Recruit the medical support member

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 50 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Select any compatible listed options at recruitment, apply each price and record the resulting items and rating changes. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 50 |
| cap | 2 |
| attributes | movement = 5 · contact accuracy = 5 · ranged accuracy = 5 · strength = 2 · resistance = 3 · reserve points = 1 · reflex = 4 · attacks = 1 · command = 9 · composure = 8 · resolve = 7 · reasoning = 5 |
| starting equipment | light sidearm, medical kit |
| options | solid sidearm = price = 0 · add = light slug sidearm · remove = light sidearm · attacks delta = 0 · exclusion = — |
| shared cap | clinical |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal), [Obtain additional critical care](03-campaigns.md#m.support_clinic) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal) · [Obtain additional critical care](03-campaigns.md#m.support_clinic)

`m.auxiliary_profile_clinical` · Source pp. 247

<a id="m.support_clinic"></a>

#### Obtain additional critical care

**When** — During post-battle duties  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The roster contains support members offering the no-fee care option.

**Result** — Take one additional care duty per such member without using a commander or deputy duty. This visit costs no currency. Resolve standard care with a 6 treated like the usual 2–5 stabilization result.

**Related rules** — [Resolve critical care](03-campaigns.md#m.injury_critical_care) · [Support member](appendix-a-glossary.md#t.support_member) · [Currency](appendix-a-glossary.md#t.currency)

`m.support_clinic` · Source pp. 149, 247

<a id="m.auxiliary_profile_resale"></a>

#### Recruit the secondary-market resale member

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 40 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 40 |
| cap | 1 |
| attributes | movement = 4 · contact accuracy = 5 · ranged accuracy = 4 · strength = 3 · resistance = 3 · reserve points = 1 · reflex = 5 · attacks = 1 · command = 7 · composure = 8 · resolve = 8 · reasoning = 6 |
| starting equipment | scattergun kit |
| options | ∅ |
| shared cap | resale |
| template | — |
| restricted class | Yes |
| kind | support |


**rule refs**

| Field | Value |
| --- | --- |
| 1 | [Raise rare-item availability on a market visit](01-battle.md#m.skill_rare_visit_bonus) |
| 2 | [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) |
| 3 | [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) |
| 4 | [Reduce the resale deduction for restricted goods](03-campaigns.md#m.support_resale_service) |
| 5 | [Permit a secondary-market support member to trade](03-campaigns.md#m.support_secondary_duty) |


| Field | Value |
| --- | --- |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Enforce classification when recruiting and fielding members](03-campaigns.md#m.enterprise_hire_class) · [Raise rare-item availability on a market visit](01-battle.md#m.skill_rare_visit_bonus) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) · [Reduce the resale deduction for restricted goods](03-campaigns.md#m.support_resale_service) · [Permit a secondary-market support member to trade](03-campaigns.md#m.support_secondary_duty)

`m.auxiliary_profile_resale` · Source pp. 247

<a id="m.support_resale_service"></a>

#### Reduce the resale deduction for restricted goods

**When** — When selling a restricted item during post-battle processing  
**Actor** — [Side](appendix-a-glossary.md#t.side)

**Applies when** — The side has the support member specializing in the secondary market.

**Check** — Roll one D3.

**Result** — Credit the item value minus 10 times a D3, floored at 5, for this sale.

**Related rules** — [Sell a reserve item](03-campaigns.md#m.campaign_resale) · [Set restricted-item availability](03-campaigns.md#m.market_secondary_restricted) · [Support member](appendix-a-glossary.md#t.support_member)

`m.support_resale_service` · Source pp. 177, 247

<a id="m.support_secondary_duty"></a>

#### Permit a secondary-market support member to trade

**When** — During post-battle duties while visiting the secondary market.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The resale specialist may perform a trade duty if available and outside recovery. Use its distinct resale procedure for an illegal item and the appropriate campaign version of its shopping skill.

| Field | Value |
| --- | --- |
| requires secondary market | Yes |
| recovering eligible | No |


**Related rules** — [Suspend a captured unit](03-campaigns.md#m.custody_unavailability) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) · [Reduce the resale deduction for restricted goods](03-campaigns.md#m.support_resale_service)

`m.support_secondary_duty` · Source pp. 247

<a id="m.auxiliary_profile_provisioner"></a>

#### Recruit the recovery provisioner

**When** — When hiring or looking up this roster profile.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Pay 20 currency for the base configuration. Record the twelve ratings and starting equipment shown in the parameters. Apply the linked roster service and the member’s listed skills.

| Field | Value |
| --- | --- |
| price | 20 |
| cap | 1 |
| attributes | movement = 4 · contact accuracy = 4 · ranged accuracy = 4 · strength = 2 · resistance = 3 · reserve points = 1 · reflex = 3 · attacks = 1 · command = 9 · composure = 9 · resolve = 5 · reasoning = 7 |
| starting equipment | fighting blade |
| options | ∅ |
| shared cap | provisioner |
| template | — |
| restricted class | No |
| kind | support |
| rule refs | [Check every recovering member before crew selection](03-campaigns.md#m.support_early_recovery) |
| skill access | ∅ |
| local attack profiles | ∅ |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Resolve service and advancement by auxiliary type](03-campaigns.md#m.auxiliary_service) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Select home support](03-campaigns.md#m.campaign_support_presence) · [Check every recovering member before crew selection](03-campaigns.md#m.support_early_recovery)

`m.auxiliary_profile_provisioner` · Source pp. 247

<a id="m.support_early_recovery"></a>

#### Check every recovering member before crew selection

**When** — At the end of pre-battle experience spending.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Roll one D6 per unit marked absent for injury. A six clears that unit’s injury absence before this battle.

| Field | Value |
| --- | --- |
| die | 6 |
| success face | 6 |


**Related rules** — [Mark and clear injury absence](03-campaigns.md#m.campaign_absence_duration) · [Roster](appendix-a-glossary.md#t.roster)

`m.support_early_recovery` · Source pp. 247

<a id="m.auxiliary_mental_retry"></a>

#### Permit immediate retries of four failed mental checks

**When** — Immediately after a failed mental characteristic check by the platform.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The unit may immediately reroll a failed command, composure, resolve or reasoning check. Apply the ordinary rule against rerolling a reroll.

| Field | Value |
| --- | --- |
| eligible | command, composure, resolve, reasoning |


**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Command](appendix-a-glossary.md#t.command) · [Composure](appendix-a-glossary.md#t.composure) · [Reasoning](appendix-a-glossary.md#t.reasoning) · [Resolve](appendix-a-glossary.md#t.resolve)

`m.auxiliary_mental_retry` · Source pp. 10, 248

<a id="m.auxiliary_mobile_fire"></a>

#### Resolve a platform’s single-action cumbersome shot

**When** — When a qualifying platform fires a cumbersome ranged item.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — For cumbersome ranged fire, the page 248 platform may choose a basic action with minus one to hit or use the normal double action. The page 253 platform uses a basic action with no extra hit penalty.

| Field | Value |
| --- | --- |
| hit modifier | mobile platform = -1 · cargo platform = 0 |
| action slots | 1 |


**Related rules** — [Spend the activation allowance](01-battle.md#m.action_budget) · [Apply the two-slot shooting cost and contact-item limit](01-battle.md#m.profile_cumbersome_use) · [Declare an ordinary ranged attack](01-battle.md#m.shot_declare)

`m.auxiliary_mobile_fire` · Source pp. 248, 253

<a id="m.auxiliary_repeat_supply_dice"></a>

#### Reroll selected supply-symbol dice for a ranged attack

**When** — When the paired-item platform makes a qualifying ranged attack.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The controller may reroll any subset of the supply-symbol dice for this attack and must use each new face. This is separate from rerolling the subsequent supply check.

**Exceptions and limits**

- For a different ranged item record whether the heading confines the reroll or the broader operative sentence applies.

| Field | Value |
| --- | --- |
| select any subset | Yes |
| max rerolls per die | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Restore a depleted item](01-battle.md#m.supply_reload) · [Attack profile](appendix-a-glossary.md#t.attack_profile)

`m.auxiliary_repeat_supply_dice` · Source pp. 10, 248, 254

<a id="m.auxiliary_flight"></a>

#### Ignore ordinary terrain and level changes while moving

**When** — When this flying unit moves or would fall.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Ignore traversable terrain and move freely between elevations. The unit cannot fall. Walls and impassable terrain still block its path. The final base position cannot overlap an obstacle or another unit’s base.

| Field | Value |
| --- | --- |
| fall | No |
| cross walls | No |
| cross impassable | No |


**Related rules** — [Measure a distance](01-battle.md#m.distance) · [Battle](appendix-a-glossary.md#t.battle) · [Unit](appendix-a-glossary.md#t.unit)

`m.auxiliary_flight` · Source pp. 249

<a id="m.auxiliary_regeneration"></a>

#### Recover one wound through an action

**When** — During the combat auxiliary’s activation  
**Actor** — [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary)

**Applies when** — The unit has the restorative action and is not marked as burning.

**Check** — Roll one D6.

**Result** — Spend a repeatable action. On 4+ restore one lost wound to the unit.

**Related rules** — [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Wound reserve](appendix-a-glossary.md#t.reserve_points) · [Condition](appendix-a-glossary.md#t.condition)

`m.auxiliary_regeneration` · Source pp. 249

<a id="m.auxiliary_variable_attacks"></a>

#### Optionally change attack count when chosen for an action

**When** — Whenever the affected combat auxiliary is selected to perform an action.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — If the controller elects this effect, roll D3. On two or three add the rolled number of attacks until the end of the turn. On a natural one, set the attack rating to one instead until the round’s end phase.

**Exceptions and limits**

- The resolver applies one chosen use to the supplied pre-use rating. Record how simultaneous bonuses are treated if the unit makes repeated uses.

| Field | Value |
| --- | --- |
| die | 3 |
| bad face | 1 |
| bad rating | 1 |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Activation](appendix-a-glossary.md#t.activation) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary)

`m.auxiliary_variable_attacks` · Source pp. 250

<a id="m.auxiliary_instability"></a>

#### Test for loss of control and permanent removal independently

**When** — When the self-repairing auxiliary activates or becomes a casualty.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — On each activation roll D6; a one applies loss of control. If removed as a casualty roll D6 before any persistent injury roll. On one delete the unit from the roster; otherwise resolve ordinary persistent injury.

| Field | Value |
| --- | --- |
| activation face | 1 |
| casualty deletion face | 1 |


**Related rules** — [Roll for each removal result](01-battle.md#m.injury_persistent_roll) · [Activation](appendix-a-glossary.md#t.activation) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary)

`m.auxiliary_instability` · Source pp. 250

<a id="m.auxiliary_repair"></a>

#### Recover a lost wound and select a recovery test result

**When** — During the recovery phase, or when the unit makes a recovery test.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Roll D6 during recovery. On six or higher restore one lost wound. For a recovery test the unit may add one extra injury die, choose one observed result to resolve and discard the other.

| Field | Value |
| --- | --- |
| heal threshold | 6 |
| heal amount | 1 |
| extra recovery die | 1 |
| keep | 1 |


**Related rules** — [Assist a nearby recovery](01-battle.md#m.recovery_assist) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Wound reserve](appendix-a-glossary.md#t.reserve_points)

`m.auxiliary_repair` · Source pp. 250

<a id="m.auxiliary_contact_assistance"></a>

#### Double the contact assistance bonus and exclude grouped activation

**When** — When the auxiliary assists a friendly contact attack or would join a group activation.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The assisted friendly unit adds two to hit instead of the usual one from this assistant. The assisting auxiliary may never activate as part of a group.

| Field | Value |
| --- | --- |
| hit bonus | 2 |
| group eligible | No |


**Related rules** — [Nominate a command group](01-battle.md#m.group_nominate) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy)

`m.auxiliary_contact_assistance` · Source pp. 251

<a id="m.auxiliary_disable_limiter"></a>

#### Disable a combat limiter until wrap-up

**When** — At the start of any round and while the auxiliary’s limiter is off.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The owner may turn the limiter off. Until wrap-up its attacks rating becomes D3+1 and it gains the additional charging-attack skill. While upright and engaged it must divide attacks amongst all bases it touches, including friendly units. The owner cannot restore the ordinary profile before wrap-up.

**Exceptions and limits**

- Supply the observed variable attack count appropriate to the current attack. The source gives no complete allocation method when contacts outnumber available attacks.

| Field | Value |
| --- | --- |
| die | 3 |
| offset | 1 |
| reset window | wrap up |
| include friendly | Yes |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Select contact attacks](01-battle.md#m.contact_select) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary)

`m.auxiliary_disable_limiter` · Source pp. 252

<a id="m.auxiliary_work_income"></a>

#### Add one die to a controlled worksite’s income

**When** — When generating income from the specified worksite while the side owns the excavation auxiliary.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Add one D6 to the worksite’s income generation. The worksite procedure applies its normal currency multiplier.

**Exceptions and limits**

- The text does not state a stacking rule for multiple excavation auxiliaries.

| Field | Value |
| --- | --- |
| additional d6 | 1 |


**Related rules** — [Generate additional income from assigned captives](03-campaigns.md#m.territory_captive_work) · [Currency](appendix-a-glossary.md#t.currency) · [Controlled asset](appendix-a-glossary.md#t.holding)

`m.auxiliary_work_income` · Source pp. 157, 252

<a id="m.auxiliary_captive_transfer"></a>

#### Sell or retain an unrecovered excavation auxiliary

**When** — When an opposing side holds this auxiliary and it has not been rescued.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The captor may sell it as an ordinary captive or, if it has enough standing for an additional auxiliary, keep it and transfer it to its roster without paying a recruitment cost. Apply ordinary per-profile roster limits.

| Field | Value |
| --- | --- |
| transfer price | 0 |
| requires capacity | Yes |


**Related rules** — [Hire a support member or combat auxiliary](03-campaigns.md#m.auxiliary_recruit) · [Enforce combined auxiliary capacity](03-campaigns.md#m.campaign_support_capacity) · [Redeem a captive after rescue opportunity](03-campaigns.md#m.custody_sale)

`m.auxiliary_captive_transfer` · Source pp. 252

<a id="m.auxiliary_feed_retry"></a>

#### Allow a reload retry only for a failed natural one

**When** — When the cargo platform makes a supply check.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — The unit may reroll a failed supply check whose original face was one. It receives no retry from this rule for another failed face.

| Field | Value |
| --- | --- |
| natural face | 1 |
| requires failed | Yes |


**Related rules** — [Restore a depleted item](01-battle.md#m.supply_reload) · [Supply check](appendix-a-glossary.md#t.supply_check)

`m.auxiliary_feed_retry` · Source pp. 253

<a id="m.auxiliary_trait_immunity"></a>

#### Ignore the additional minor injury from a specified property

**When** — When the multiple-item platform is hit by a weapon with the additional minor-injury property.  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Result** — Ignore the extra minor injury caused by that property. Resolve the rest of the attack normally.

| Field | Value |
| --- | --- |
| immune only to extra marker | Yes |


**Related rules** — [Check an additional injury after hit resolution](01-battle.md#m.profile_posthit_minor_injury) · [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary)

`m.auxiliary_trait_immunity` · Source pp. 254

<a id="m.auxiliary_repeat_shot"></a>

#### Use two repeatable attacks

**When** — When activating the multiple-ranged-item combat auxiliary  
**Actor** — [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary)

**Applies when** — The profile grants repeatable shooting.

**Result** — Permit two repeatable shooting actions in the activation instead of a single once-per-activation shot. Each may use a different item against a different enemy, with normal target-priority rules applied each time.

**Related rules** — [Combat auxiliary](appendix-a-glossary.md#t.combat_auxiliary) · [Repeatable action](appendix-a-glossary.md#t.repeatable_action) · [Once-per-activation action](appendix-a-glossary.md#t.once_action) · [Declared ranged attack](appendix-a-glossary.md#t.shot) · [Ranged item](appendix-a-glossary.md#t.ranged_item)

`m.auxiliary_repeat_shot` · Source pp. 254

**Procedures specified elsewhere**

[Allow a failed supply check to be retried](01-battle.md#m.skill_supply_retry_nearby) · [Award a profile bounty](01-battle.md#m.ability_user_bounty) · [Deploy a unit out of sight before round one](01-battle.md#m.skill_deferred_deployment) · [Displace nearby enemies away from the user](01-battle.md#m.ability_radial_push) · [Earn income through an available roster member](01-battle.md#m.skill_available_member_income) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Extend a contact follow-up move](01-battle.md#m.skill_long_followup) · [Modify a salvage outcome roll](01-battle.md#m.skill_salvage_result_adjustment) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Raise rare-item availability on a market visit](01-battle.md#m.skill_rare_visit_bonus) · [Record an ability user’s status on its profile](01-battle.md#m.ability_user_profile_status) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Reduce the price of one purchased item](01-battle.md#m.skill_single_purchase_discount) · [Replace a nearby failed composure result](01-battle.md#m.skill_composure_rescue) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resolve a mental check and suppression](01-battle.md#m.ability_resolve_impact) · [Resolve a skill-based contact impact](01-battle.md#m.skill_contact_impact) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Retry removal faces when helping recovery](01-battle.md#m.skill_assist_retry_removal) · [Test nearby enemies for panic](01-battle.md#m.ability_area_panic) · [Value a captured ability user](01-battle.md#m.ability_user_sale)

<a id="topic-255"></a>

## Attached companions

A commander or deputy records the purchased companion as equipment and gives it its own card. When selecting the owner, the participant may also deploy the companion above the encounter’s crew limit. If fielded, the pair activates together. Check separation when the companion finishes its activation. Beyond three inches it takes a panic check unless its profile extends the distance. A panicked companion heads toward its owner and normally rallies automatically on finishing within three inches (p. 255).

Remove the companion when its owner leaves the battlefield for any reason. Its departure never counts toward the side’s withdrawal test. It gains experience and lasting injuries as a line member, can become a specialist, and uses only the attacks on its profile. Captivity permits rescue or sale but a captive companion cannot work a holding (pp. 255–262).

### Specification

<a id="m.campaign_link_deploy"></a>

#### Deploy linked units

**When** — When an owner is selected for a battle  
**Actor** — [Participant](appendix-a-glossary.md#t.participant)

**Applies when** — A commander or deputy owns a linked unit.

**Choice** — Include or leave out the linked unit.

**Result** — The linked unit may deploy alongside the owner, even above the scenario limit. If taken, it activates when the owner does.

**Related rules** — [Companion owner](appendix-a-glossary.md#r.companion_owner) · [Activation](appendix-a-glossary.md#t.activation)

`m.campaign_link_deploy` · Source pp. 255

<a id="m.campaign_link_distance"></a>

#### Check owner separation

**When** — At the end of the linked unit’s activation  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The linked unit is deployed.

**Check** — The companion must end its activation within 3 inches of its owner. If it ends farther away, make a panic check.

**Result** — A failed check causes panic. During a compulsory shelter move, the panicked companion moves toward its owner. It rallies automatically when it finishes an activation within 3 inches of the owner.

**Exceptions and limits**

- Two profiles permit nine inches of separation. For a panicked companion ending more than three and at most nine inches away, applying the profile distance to rally ends panic. Applying the separately printed rally distance leaves the companion panicked and returning toward its owner.

*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Companion owner](appendix-a-glossary.md#r.companion_owner) · [Activation](appendix-a-glossary.md#t.activation) · [Test individual morale after a nearby casualty](01-battle.md#m.panic_nearby) · [Use the capture bird companion profile](03-campaigns.md#m.companion_profile_capture_bird) · [Use the fall feline companion profile](03-campaigns.md#m.companion_profile_fall_feline)

`m.campaign_link_distance` · Source pp. 255, 259, 261

<a id="m.campaign_link_exit"></a>

#### Remove a dependent unit

**When** — Whenever an owner leaves the battlefield  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The owner’s linked unit is present.

**Result** — Remove the linked unit too. Any removal of that linked unit is excluded from the side’s withdrawal-test count.

**Related rules** — [Companion owner](appendix-a-glossary.md#r.companion_owner) · [Battle](appendix-a-glossary.md#t.battle)

`m.campaign_link_exit` · Source pp. 255

<a id="m.companion_skill_access"></a>

#### Advance a linked unit with its reduced skill groups

**When** — When a linked member gains a new skill.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Choice** — Select an eligible group.

**Check** — Roll D3 on the companion’s three-row table.

**Result** — Linked members earn experience and suffer persistent injuries as line members and can become specialists. Use the primary or secondary groups on the companion’s entry. The limited skill rows replace the ordinary six-row draw. Companions use their own card and only its built-in attacks, with no additional gear. Record the purchase on the commander or deputy owner’s card. Custody allows rescue or ordinary sale where the campaign permits; captive companions cannot work a territory.

**Exceptions and limits**

- Use D3 to follow the instruction above the table. Its D6 heading would leave rolls of four through six unresolved.

| D3 | Mobility | Physical | Contact | Concealment | Resolve |
| --- | --- | --- | --- | --- | --- |
| 1 | [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) and [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) | [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) | [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) | [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) | [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) |
| 2 | [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) | [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) | [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) | [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) | [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) |
| 3 | [Extend a repeated move](01-battle.md#m.skill_second_move) | [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) | [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) | [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) | [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) |


*Qualified ruling.* See the stated limits and the source pages below.

**Related rules** — [Resolve automatic line-member progress](03-campaigns.md#m.campaign_line_upgrade) · [Retain line membership after specialist promotion](03-campaigns.md#m.specialist_access) · [Determine a newly acquired skill](01-battle.md#m.skill_access_draw) · [Companion owner](appendix-a-glossary.md#r.companion_owner) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Extend a repeated move](01-battle.md#m.skill_second_move) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression)

`m.companion_skill_access` · Source pp. 255

<a id="m.companion_profile_prestige"></a>

#### Use the prestige companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — The commander may attract this companion through an exceptional market result. Its presence modifies standing and it may leave following a loss. It flies, attacks unarmed, protects the owner and has personal foresight. Its 3+ save ignores penetration. When an area or tapered attack covers it, the attacker needs 4+ on a die to hit it; it stays in place. In flight ignore terrain, level changes and falls. Impassable features, walls and overlapping endpoints still block the move.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 5 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 2 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 2 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 2 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 7 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 8 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 8 |


| Field | Value |
| --- | --- |
| price | 0 |
| listed limit | 1 |
| eligible roster or role | commander |
| availability | rare 15 |
| primary | mobility |
| secondary | concealment |
| owner radius | 3 |
| attacks | ∅ |
| unarmed only | Yes |
| extra | flight = Yes · personal save = 3 · area hit minimum = 4 |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Resolve a commander’s standing-linked companion](03-campaigns.md#m.companion_prestige) · [Avoid one successful hit on a nearby owner per turn](03-campaigns.md#m.companion_owner_dodge) · [Resolve unrestricted level changes for a flying hire](03-campaigns.md#m.hire_flight_path) · [Use personal protection and test area coverage](03-campaigns.md#m.hire_personal_protection)

`m.companion_profile_prestige` · Source pp. 255, 256

<a id="m.companion_profile_sensor"></a>

#### Use the sensor companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It flies, improves nearby owner reasoning, assists the owner’s sentry spotting, and emits a seismic pulse just before removal if its owner became a casualty within three inches. In flight ignore terrain, level changes and falls. Impassable features, walls and overlapping endpoints still block the move.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 5 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 5 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 4 |


| Field | Value |
| --- | --- |
| price | 100 |
| listed limit | 1 |
| eligible roster or role | roster 099 |
| availability | rare 11 |
| primary | concealment |
| secondary | mobility |
| owner radius | 3 |
| attacks | (range = reach 2 · strength = strength+1 · penetration = 0 · damage = 1 · ammo target = — · properties = electrical, extended contact) |
| unarmed only | No |
| extra | flight = Yes · sentry spot modifier = 1 · pulse strength = 1 · pulse radius = D6 |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Discard one die from an assisted reasoning check](03-campaigns.md#m.companion_sensor) · [Resolve unrestricted level changes for a flying hire](03-campaigns.md#m.hire_flight_path) · [Resolve a pulse before removing its source](03-campaigns.md#m.hire_departure_pulse) · [Modify an owner’s sentry checks and protect against finishing actions](03-campaigns.md#m.hire_owner_guard)

`m.companion_profile_sensor` · Source pp. 255, 257

<a id="m.companion_profile_ritual_guard"></a>

#### Use the ritual guard companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It attacks unarmed, climbs at full rate, protects the owner and has personal foresight. A power-using owner can reroll a failed casting resolve check once per round. Its 3+ save ignores penetration. When an area or tapered attack covers it, the attacker needs 4+ on a die to hit it; it stays in place.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 2 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 2 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 2 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 7 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 7 |


| Field | Value |
| --- | --- |
| price | 25 |
| listed limit | 2 |
| eligible roster or role | roster 125 |
| availability | common |
| primary | concealment |
| secondary | contact |
| owner radius | 3 |
| attacks | ∅ |
| unarmed only | Yes |
| extra | full rate climb = Yes · personal save = 3 · area hit minimum = 4 |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Avoid one successful hit on a nearby owner per turn](03-campaigns.md#m.companion_owner_dodge) · [Reroll the owner’s failed power check once per round](03-campaigns.md#m.companion_power_retry) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Use personal protection and test area coverage](03-campaigns.md#m.hire_personal_protection)

`m.companion_profile_ritual_guard` · Source pp. 255, 257

<a id="m.companion_profile_guard"></a>

#### Use the guard companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It assists a sentry owner’s spotting. When upright and free or engaged within three inches, opponents cannot finish its owner.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 3 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 6 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 8 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 8 |


| Field | Value |
| --- | --- |
| price | 100 |
| listed limit | 3 |
| eligible roster or role | roster 105 |
| availability | rare 10 |
| primary | contact |
| secondary | resolve |
| owner radius | 3 |
| attacks | (range = contact · strength = strength · penetration = -2 · damage = 1 · ammo target = — · properties = disarm) |
| unarmed only | No |
| extra | sentry spot modifier = 1 · protect finisher = Yes |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Modify an owner’s sentry checks and protect against finishing actions](03-campaigns.md#m.hire_owner_guard)

`m.companion_profile_guard` · Source pp. 255, 258

<a id="m.companion_profile_climbing_guard"></a>

#### Use the climbing guard companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It climbs at full speed, deters charges and can grant the same skill to its owner while active nearby. It cannot be captured.

**Exceptions and limits**

- For charge deterrence resolve the local rule in m.companion_share_fear.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 5 |
| [Strength](appendix-a-glossary.md#t.strength) | 2 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 2 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 2 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 8 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 8 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 8 |


| Field | Value |
| --- | --- |
| price | 75 |
| listed limit | 3 |
| eligible roster or role | roster 107 |
| availability | rare 10 |
| primary | concealment |
| secondary | mobility |
| owner radius | 3 |
| attacks | (range = contact · strength = — · penetration = 0 · damage = 1 · ammo target = — · properties = toxin), (range = template · strength = 2 · penetration = 0 · damage = — · ammo target = 6 · properties = [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock), binding) |
| unarmed only | No |
| extra | full rate climb = Yes · charge deterrence = Yes · capture immune = Yes |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Apply the linked unit’s charge deterrence and custody immunity](03-campaigns.md#m.companion_share_fear) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Cross off a restricted mode after a failed supply check](01-battle.md#m.profile_restricted_stock)

`m.companion_profile_climbing_guard` · Source pp. 255, 258

<a id="m.companion_profile_capture_bird"></a>

#### Use the capture bird companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It flies and uses a nine-inch owner radius. After a claw hit its subsequent attacks on that target can hit automatically. In flight ignore terrain, level changes and falls. Impassable features, walls and overlapping endpoints still block the move.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 8 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 2 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 2 |
| [Command](appendix-a-glossary.md#t.command) | 9 |
| [Composure](appendix-a-glossary.md#t.composure) | 7 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 9 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 9 |


| Field | Value |
| --- | --- |
| price | 90 |
| listed limit | 2 |
| eligible roster or role | all |
| availability | restricted 11 |
| primary | mobility |
| secondary | contact |
| owner radius | 9 |
| attacks | (range = contact · strength = 3 · penetration = -1 · damage = 1 · ammo target = — · properties = disarm, entangle) |
| unarmed only | No |
| extra | flight = Yes |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Resolve subsequent claw attacks on an already hit target](03-campaigns.md#m.companion_repeat_grapple) · [Resolve unrestricted level changes for a flying hire](03-campaigns.md#m.hire_flight_path)

`m.companion_profile_capture_bird` · Source pp. 255, 259

<a id="m.companion_profile_power_linked_feline"></a>

#### Use the power linked feline companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It narrows the set of enemies that may target it and reduces incoming ranged accuracy. At battle start generate one power using its own table.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 7 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 4 |
| [Strength](appendix-a-glossary.md#t.strength) | 2 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 2 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 2 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 9 |
| [Composure](appendix-a-glossary.md#t.composure) | 6 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 7 |


| Field | Value |
| --- | --- |
| price | 120 |
| listed limit | 1 |
| eligible roster or role | all |
| availability | restricted 14 |
| primary | mobility |
| secondary | concealment |
| owner radius | 3 |
| attacks | (range = contact · strength = 2 · penetration = 0 · damage = 1 · ammo target = — · properties = ∅) |
| unarmed only | No |


**extra**

**powers**

| Field | Value |
| --- | --- |
| 1 | [Move a visible enemy or obstacle after a successful ability hit](04-moderated-play.md#m.major_displace) |
| 2 | [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) |
| 3 | [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap) |
| 4 | [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) |
| 5 | [Force a penalized panic test](01-battle.md#m.ability_induce_panic) |
| 6 | [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Restrict enemy selection of a small companion](03-campaigns.md#m.companion_feline_target) · [Generate a battle-specific power for a linked unit](03-campaigns.md#m.companion_feline_power) · [Move a visible enemy or obstacle after a successful ability hit](04-moderated-play.md#m.major_displace) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) · [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) · [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap)

`m.companion_profile_power_linked_feline` · Source pp. 255, 259

<a id="m.companion_profile_altered_guard"></a>

#### Use the altered guard companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — On activation a natural one causes mental impairment. If removed before activating, it still completes an activation that round before leaving.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 3 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 4 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 8 |
| [Composure](appendix-a-glossary.md#t.composure) | 6 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 8 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 8 |


| Field | Value |
| --- | --- |
| price | 100 |
| listed limit | 1 |
| eligible roster or role | all |
| availability | restricted 10 |
| primary | contact |
| secondary | resolve |
| owner radius | 3 |
| attacks | (range = contact · strength = strength · penetration = -1 · damage = 1 · ammo target = — · properties = rending) |
| unarmed only | No |
| extra | ∅ |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Check impairment or defer a guard’s removal](03-campaigns.md#m.companion_guard_glitch)

`m.companion_profile_altered_guard` · Source pp. 255, 260

<a id="m.companion_profile_hazard_guard"></a>

#### Use the hazard guard companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — Incoming ranged attacks take minus one to hit. It is excluded from stray hits, has a 4+ penetration-independent save, and helps its owner resist environmental damage.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 10 |
| [Composure](appendix-a-glossary.md#t.composure) | 8 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 10 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 9 |


| Field | Value |
| --- | --- |
| price | — |
| listed limit | — |
| eligible roster or role | — |
| availability | — |
| primary | concealment |
| secondary | mobility |
| owner radius | 3 |
| attacks | (range = contact · strength = 3 · penetration = 0 · damage = 1 · ammo target = — · properties = rear bonus) |
| unarmed only | No |
| extra | self save = 4 · incoming ranged modifier = -1 · eligible for stray = No |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Resolve special saves and sacrifice against environmental damage](03-campaigns.md#m.companion_environment_guard)

`m.companion_profile_hazard_guard` · Source pp. 255, 260

<a id="m.companion_profile_fall_feline"></a>

#### Use the fall feline companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It uses a nine-inch owner radius. Reduce the strength of any impact from its fall by two.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 7 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 3 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 3 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 2 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 2 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 8 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 7 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 8 |


| Field | Value |
| --- | --- |
| price | 120 |
| listed limit | 2 |
| eligible roster or role | roster 101 |
| availability | rare 12 |
| primary | mobility |
| secondary | concealment |
| owner radius | 9 |
| attacks | (range = contact · strength = strength · penetration = -1 · damage = 2 · ammo target = — · properties = injury upgrade) |
| unarmed only | No |
| extra | fall impact strength modifier = -2 |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access)

`m.companion_profile_fall_feline` · Source pp. 255, 261

<a id="m.companion_profile_hybrid_guard"></a>

#### Use the hybrid guard companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It attacks unarmed, climbs at full speed and has both foresight defenses. Halve fall and downward jump distances, rounding up. If a fall leaves it neither incapacitated nor removed, a successful reflex check lets it stay upright. Its 3+ save ignores penetration. When an area or tapered attack covers it, the attacker needs 4+ on a die to hit it; it stays in place.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 5 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 2 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 2 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 2 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 1 |
| [Command](appendix-a-glossary.md#t.command) | 7 |
| [Composure](appendix-a-glossary.md#t.composure) | 7 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 6 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 7 |


| Field | Value |
| --- | --- |
| price | 25 |
| listed limit | 3 |
| eligible roster or role | roster 132 |
| availability | common |
| primary | concealment |
| secondary | mobility |
| owner radius | 3 |
| attacks | ∅ |
| unarmed only | Yes |
| extra | full rate climb = Yes · personal save = 3 · area hit minimum = 4 · fall skill = [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Avoid one successful hit on a nearby owner per turn](03-campaigns.md#m.companion_owner_dodge) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Use personal protection and test area coverage](03-campaigns.md#m.hire_personal_protection)

`m.companion_profile_hybrid_guard` · Source pp. 255, 261

<a id="m.companion_profile_charging_bird"></a>

#### Use the charging bird companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It flies. Its owner tests resolve on activation to restrain a charge at the nearest enemy and can sometimes recall it at the end of its own activation. In flight ignore terrain, level changes and falls. Impassable features, walls and overlapping endpoints still block the move.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 6 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 4 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | 6 |
| [Strength](appendix-a-glossary.md#t.strength) | 3 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 2 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 1 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 3 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 2 |
| [Command](appendix-a-glossary.md#t.command) | 8 |
| [Composure](appendix-a-glossary.md#t.composure) | 7 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 8 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 9 |


| Field | Value |
| --- | --- |
| price | 90 |
| listed limit | 2 |
| eligible roster or role | roster 097 |
| availability | rare 12 |
| primary | resolve |
| secondary | mobility |
| owner radius | 3 |
| attacks | (range = contact · strength = strength · penetration = -1 · damage = 2 · ammo target = — · properties = rending) |
| unarmed only | No |
| extra | flight = Yes |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Test for a forced charge or an optional return toward the owner](03-campaigns.md#m.companion_bird_orders) · [Resolve unrestricted level changes for a flying hire](03-campaigns.md#m.hire_flight_path)

`m.companion_profile_charging_bird` · Source pp. 255, 262

<a id="m.companion_profile_counter_guard"></a>

#### Use the counter guard companion profile

**When** — When equipping a roster or using this companion in play.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — It has a 5+ save and can intercept an enemy that has just charged its owner, once per round.

**ratings**

| Field | Value |
| --- | --- |
| [Movement allowance](appendix-a-glossary.md#t.movement_allowance) | 4 |
| [Contact accuracy](appendix-a-glossary.md#t.contact_accuracy) | 3 |
| [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy) | — |
| [Strength](appendix-a-glossary.md#t.strength) | 4 |
| [Resistance](appendix-a-glossary.md#t.resistance) | 4 |
| [Wound reserve](appendix-a-glossary.md#t.reserve_points) | 2 |
| [Reflex](appendix-a-glossary.md#t.reflex) | 6 |
| [Attack count](appendix-a-glossary.md#t.attack_count) | 2 |
| [Command](appendix-a-glossary.md#t.command) | 8 |
| [Composure](appendix-a-glossary.md#t.composure) | 6 |
| [Resolve](appendix-a-glossary.md#t.resolve) | 7 |
| [Reasoning](appendix-a-glossary.md#t.reasoning) | 11 |


| Field | Value |
| --- | --- |
| price | 130 |
| listed limit | 1 |
| eligible roster or role | roster 103 |
| availability | rare 11 |
| primary | physical |
| secondary | resolve |
| owner radius | 3 |
| attacks | (range = contact · strength = strength · penetration = -1 · damage = 1 · ammo target = — · properties = rending) |
| unarmed only | No |
| extra | save = 5 |


**Related rules** — [Check owner separation](03-campaigns.md#m.campaign_link_distance) · [Advance a linked unit with its reduced skill groups](03-campaigns.md#m.companion_skill_access) · [Interrupt a charge after movement and before attacks](03-campaigns.md#m.companion_interrupt_charge)

`m.companion_profile_counter_guard` · Source pp. 255, 262

<a id="m.companion_prestige"></a>

#### Resolve a commander’s standing-linked companion

**When** — Following a rare search, standing loss, death or abandonment.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Check** — On a modified availability result of at least fifteen, roll 2D6 plus standing. Twenty or more attracts the companion.

**Result** — There is no purchase fee. While it accompanies the commander, gain one standing. On death or abandonment reduce standing by two. When standing drops, roll one die minus standing lost: one or less causes departure, except a natural six always stays. The enterprise that grants this companion can override standing-loss departure.

**Related rules** — [Victory patron](03-campaigns.md#m.enterprise_card_c6) · [Standing score](appendix-a-glossary.md#t.standing_score)

`m.companion_prestige` · Source pp. 256

<a id="m.companion_owner_dodge"></a>

#### Avoid one successful hit on a nearby owner per turn

**When** — Immediately after a successful hit roll on the owner.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Choice** — When within three inches, try once per successful avoidance per turn.

**Check** — Test the owner’s resolve.

**Result** — Success discards the owner’s hit. On failure the hit stands. Place area and tapered markers normally to resolve hits on other units.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Companion owner](appendix-a-glossary.md#r.companion_owner)

`m.companion_owner_dodge` · Source pp. 256, 257, 261

<a id="m.companion_sensor"></a>

#### Discard one die from an assisted reasoning check

**When** — Whenever the owner checks reasoning.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Choice** — If within three inches roll one additional die and choose a die to discard.

**Result** — Use the remaining dice to resolve the owner’s check.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check)

`m.companion_sensor` · Source pp. 257

<a id="m.companion_power_retry"></a>

#### Reroll the owner’s failed power check once per round

**When** — After a power-using owner fails a casting resolve check.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Choice** — Use the retry if still available.

**Result** — Reroll the failed casting check and consume this round’s opportunity.

**Related rules** — [Activate a rated ability](01-battle.md#m.ability_attempt)

`m.companion_power_retry` · Source pp. 257

<a id="m.companion_share_fear"></a>

#### Apply the linked unit’s charge deterrence and custody immunity

**When** — When a charge targets the unit or its owner, or when resolving custody.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — The companion has the charge-deterrence skill permanently and the owner has it while an active companion of this type is within three inches. A charging enemy targeting a protected unit first tests resolve and loses the action without moving on failure. Exclude this companion from capture.

**Exceptions and limits**

- Use this guard’s local charge wording for itself and a protected owner. A failed resolve test prevents movement and ends the charge action. The general skill on page 92 uses a narrower trigger and ends the entire activation.

**Related rules** — [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Check for a captive](03-campaigns.md#m.custody_check)

`m.companion_share_fear` · Source pp. 258

<a id="m.companion_repeat_grapple"></a>

#### Resolve subsequent claw attacks on an already hit target

**When** — During later activations or reaction attacks after the initial claw hit.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — Against that unit, omit subsequent hit rolls. For disarm and entanglement resolve these as natural sixes.

**Related rules** — [Use the capture bird companion profile](03-campaigns.md#m.companion_profile_capture_bird)

`m.companion_repeat_grapple` · Source pp. 259

<a id="m.companion_feline_target"></a>

#### Restrict enemy selection of a small companion

**When** — When choosing a ranged or contact attack target.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Result** — Ranged attacks can target this unit only when it is closest and take minus one to hit. Contact attacks can target it only when no other enemy is engaged with the attacker.

**Related rules** — [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Companion owner](appendix-a-glossary.md#r.companion_owner) · [Ranged accuracy](appendix-a-glossary.md#t.ranged_accuracy)

`m.companion_feline_target` · Source pp. 259

<a id="m.companion_feline_power"></a>

#### Generate a battle-specific power for a linked unit

**When** — At battle start.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Check** — Roll D6.

**Result** — Use the profile’s six outcomes. One makes an immediate visible ranged attack up to twelve inches, moving a hit enemy or obstacle D3 inches. Two is a maintained once-per-activation action adding ignition to a carried ranged item. Three is a double action limiting everyone within twelve inches to one action on activation for the rest of this round. Four forces an enemy within eighteen inches to test supply for a chosen weapon. Five forces an enemy within eighteen inches to check panic at minus three. Six grants the maintained movement and accuracy enhancement.

**Related rules** — [Use the power linked feline companion profile](03-campaigns.md#m.companion_profile_power_linked_feline) · [Move a visible enemy or obstacle after a successful ability hit](04-moderated-play.md#m.major_displace) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) · [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) · [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap)

`m.companion_feline_power` · Source pp. 259

<a id="m.companion_guard_glitch"></a>

#### Check impairment or defer a guard’s removal

**When** — At activation or when the companion is removed before acting.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Check** — At activation roll one die.

**Result** — One causes mental impairment. If removed before it has activated this round, leave it in play until it completes that activation, then remove it.

**Related rules** — [Companion owner](appendix-a-glossary.md#r.companion_owner)

`m.companion_guard_glitch` · Source pp. 260

<a id="m.companion_environment_guard"></a>

#### Resolve special saves and sacrifice against environmental damage

**When** — When determining stray hits, the companion’s save or environmental damage to its owner.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Choice** — The owner may sacrifice one owned companion of this type instead of testing its special save.

**Result** — Never select this unit for a stray hit. Its personal 4+ save ignores penetration. An owner with one or more has a 5+ save against environmental damage before all other saves. Sacrifice deletes one from the roster and prevents that damage.

**Related rules** — [Resolve an intervening recipient](01-battle.md#m.shot_stray) · [Companion owner](appendix-a-glossary.md#r.companion_owner)

`m.companion_environment_guard` · Source pp. 260

<a id="m.companion_bird_orders"></a>

#### Test for a forced charge or an optional return toward the owner

**When** — When the owner activates or at the end of the bird’s activation.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Choice** — At activation end an upright free or suppressed owner may try to recall it.

**Check** — Test owner resolve.

**Result** — When the owner activates, failure compels a charge at the closest enemy. At the optional end check success gives a free simple move directly toward the owner, or a free basic retreat directly toward it when engaged. Failure gives no extra movement.

**Related rules** — [Test a unit rating](01-battle.md#m.characteristic_check) · [Companion owner](appendix-a-glossary.md#r.companion_owner)

`m.companion_bird_orders` · Source pp. 262

<a id="m.companion_interrupt_charge"></a>

#### Interrupt a charge after movement and before attacks

**When** — When an enemy charge engages the owner.  
**Actor** — [Linked unit](appendix-a-glossary.md#t.linked_companion)

**Applies when** — The applicable linked companion is in use.

**Choice** — Once per round, an upright active companion may immediately activate and charge that attacker.

**Result** — Finish the interrupting charge and make its usual attack if engagement is reached. Then resume the enemy action.

**Related rules** — [Close into contact](01-battle.md#m.charge_in) · [Companion owner](appendix-a-glossary.md#r.companion_owner)

`m.companion_interrupt_charge` · Source pp. 262

**Procedures specified elsewhere**

[Add a contact die after charging](01-battle.md#m.skill_charge_extra_die) · [Add reaction dice for unsuccessful attacks](01-battle.md#m.skill_reply_to_misses) · [Avoid a wound or move clear of an area](01-battle.md#m.skill_avoid_wound) · [Enhance a contact item on a charge](01-battle.md#m.skill_charge_contact_bonus) · [Enhance one designated contact die](01-battle.md#m.skill_contact_nominated_die) · [Evade one contact hit from an opponent](01-battle.md#m.skill_contact_evade_hit) · [Extend a repeated move](01-battle.md#m.skill_second_move) · [Force a penalized panic test](01-battle.md#m.ability_induce_panic) · [Give a carried ranged item the burning property](01-battle.md#m.harvest_ranged_condition) · [Grant a reaction-equipment restriction](01-battle.md#m.skill_contact_strip_items) · [Improve an attack from outside the target arc](01-battle.md#m.skill_rear_strength) · [Increase movement and improve three checks](01-battle.md#m.ability_improve_mobility) · [Increase resistance against an unarmed contact attack](01-battle.md#m.skill_unarmed_defense) · [Limit nearby activations for the rest of this round](01-battle.md#m.harvest_action_cap) · [Modify an owner’s sentry checks and protect against finishing actions](03-campaigns.md#m.hire_owner_guard) · [Move a visible enemy or obstacle after a successful ability hit](04-moderated-play.md#m.major_displace) · [Permit a unit to decline suppression](01-battle.md#m.skill_waive_suppression) · [Reduce effective descent height](01-battle.md#m.skill_reduce_fall_distance) · [Reduce ranged accuracy against an exposed unit](01-battle.md#m.skill_open_target_penalty) · [Remain upright after a fall](01-battle.md#m.skill_keep_fall_posture) · [Remove ordinary climb surcharge](01-battle.md#m.skill_climb) · [Require an immediate supply check](01-battle.md#m.ability_force_supply_check) · [Require resolve before charging this unit](01-battle.md#m.skill_charge_gate) · [Resolve a pulse before removing its source](03-campaigns.md#m.hire_departure_pulse) · [Resolve unrestricted level changes for a flying hire](03-campaigns.md#m.hire_flight_path) · [Restrict targeting of a prone unit](01-battle.md#m.skill_short_target_only) · [Use personal protection and test area coverage](03-campaigns.md#m.hire_personal_protection)
