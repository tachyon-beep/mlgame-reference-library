# Main Street: the Basin setting on the Skirmish engine

> **Library note (28 November 2026).** Moved here with its history from the skirmish engine's repository (necro, branch `claude/project-thread-fpult3`, `rules/neutral/future/tows-skirmish-mockup.md`). Paths in the text point at the library layout. "This repository" and "the skirmish repository" mean the skirmish engine, now `engines/skirmish/`.

**Design mock-up, third pass · 28 November 2026 · working title.** A playable sketch of the setting of *The One Who Stayed* on the skirmish engine. Nothing here changes a rule, a number or a table. It is a naming, meaning and presentation layer over the Skirmish text edition.

The world this sits in is described once, without any game's rules, in the Basin setting bible (`settings/bellweather-basin/setting-bible.md` on the library's `rc2` branch, the one copy). This file is Main Street's chapter of it. The second pass was drafted by three agents and checked by two reviewers. The third pass checks the design against the bible. Changes are listed under *What changed*.

## The brief

1. **Every rule maps, including combat.** No mechanic is dropped, softened or replaced.
2. **Reinterpret as often as possible.** The dice are the same. None of it is violence in the fiction.
3. **Invariants are fixed; presentation is free.** What a state does can't change. What it is called, how it is drawn and where a piece is shown can.
4. **Don't settle for "a gang fight on Main Street".** Where a reading only works by pretending, it is listed under *Where it strains*.

Main Street shares a setting with the TOWS card game and nothing else. It proposes no change to the card game or its books, and no result here feeds anything there. Named friends on a roster are examples. What happens to them in a season is that table's story, not canon.

## Where this sits in the world

**Scale.** The card game works at the level of the station's schedule. Main Street is the same weeks seen from the street: what the setting bible calls the station's evenings "from the other side of the set, the next morning, in the places people still meet". Its register is the Lore Guide's six small scenes. "Did you see our boy?" is a Main Street moment.

**Four of the world's invariants, and how this game keeps them.** These are the four the game leans on hardest. The full list is checked under *Checked against the invariants*.

| The world's rule | On Main Street |
|---|---|
| The station has no hands outside its own building | The board is the street, a long way from that building. Nothing on the board is the station. No piece, no card, no action belongs to it. |
| It needs a yes | Every Line is after a yes. The whole attack sequence is someone being asked. |
| It works through an expectation somebody else creates | The pieces are neighbors leaning on neighbors about a card in a window. Often no desk asked them to. |
| Everyone has a good reason | Every Circle wants something decent. None of them is wrong to want it. |

**The stage of the arc is a dial for the season.** The card game counts the station's hold on the town and moves it during play. Main Street cannot, because no rule may be added. So a season is set at a stage and the stage changes only how things are told. This is presentation.

| Season set when 47 is | How a Line sounds | How a no is met |
|---|---|---|
| A novelty | An invitation. "You should come by." | Graciously. "The seat's still there." |
| A habit | An assumption. "We saved you a seat." | Kindly, again, through someone else. |
| The first call | A question about your absence. "Everyone's been asking after you." | By going around you. |

Main Street lives in the middle two. At the last stage nobody needs asking, and a street where nobody needs asking has no game on it.

## First half: fitting the concept to the engine

The engine cannot change, so the concept has to.

**Extended**

- **The town's circles get a street.** The six rosters are six usual circles in the Basin. The Crew is one of them.
- **Everyone has the same tools.** Every Circle can press, be pressed, and put a name down. That includes the Crew.
- **One street, one evening,** and then **a season of evenings**: rosters, Goodwill, Mainstays and What's Expected.

**Trimmed**

- **The station is never a side.** It has no roster, no piece and no card of its own. It is the Window, where people at zero end up, and a heading on a campaign sheet.
- **The asymmetry.** Circle against Circle, identical rules.
- **The endings.** World 10 and the Crew's canon win are not played here.
- **Anything supernatural.** Nothing needs the station to do more than be believed.

**Does TOWS need literal combat to fit? No.** Every combat rule has a reading as speech, pressure, attention or leaving.

## Working back from the end

The engine's endings are fixed. Every encounter stops when a side has nobody left on the board. What decides the winner varies by encounter, and the readings have to follow the print:

| Encounter | Fixed rule | What it means |
|---|---|---|
| Open presence | The side with any unit left wins, even an incapacitated one (`m.presence_end`, `m.presence_result`). | **The one who stayed.** You can hold the evening with one person left who is only nodding along. That win should sit badly. |
| Commander meeting | The last side wins only if its commander is on the board and not incapacitated; otherwise everyone draws (`m.conference_result`). | If your Lead has been Talked Around, nobody has Saturday. |
| Defended marker | Incapacitated units count for ending but not for winning; the marker's state decides (`m.relic_end`). | A room of people who are only nodding belongs to nobody. |
| Container collection | More secured containers wins (`m.container_victory`). | Count the boxes in each car. |

So the game is about **staying**, not removing. Four fixed rules carry that:

- **Wound reserve is Room:** how much of tonight you have left in you. Every Line is a reason to leave.
- **An incapacitated unit is still present.** Someone Talked Around is still standing there. A friend within 1 inch, upright and not in conversation, adds a die to their recovery (`m.recovery_assist`). Looking after your own people matters as much as pressing theirs.
- **The finishing action removes an incapacitated unit, adjacent, for one slot, with no roll** (`m.finish_injured`). **Put Their Name Down** is the only act that takes a person off the street on purpose. It is small, close and chosen.
- **Collective morale ends most evenings.** Once a side fails (D6 plus its people down, over its starting size), the failure lasts the game and every unit tests Nerve at the start of each round or goes home (`m.side_morale_test`, `m.flight_checks`). A Lead who passes holds friends within 12 inches.

In a campaign a side may **call it**: elect to fail a morale test that is due, which needs someone already down, and then declare a whole-side departure as a later round opens (`m.withdraw_elect_failure`, `m.withdraw_declare`). Anyone still in conversation tests Footing and is left behind Talked Around on a failure. It usually costs Standing and often hands over the result. Staying has a price and so does leaving.

## Showing zero: the Window

A removed piece only has to stop counting. So nobody vanishes.

- **A piece removed as a casualty goes to the Window.** They are outside the TV shop with the others, reading the card in the glass. The setting bible has the TV shop and its window on the street already. They are fine. They are not coming back tonight.
- **A piece that fled went home.** That is a different thing and is shown differently: the piece simply leaves.

**The sheet.** A campaign may keep a sheet of who has been at the Window, as names written down. It is never added up, it has no threshold and nothing in play looks at it. In the world it is Booking's sheet of who took part and who turned up. People at the Window are fine, were never taken, and nothing there belongs to the station.

On a table the Window is a marked spot at the board edge where the TV shop front meets it, outside the playable area. On screen a piece can stay where it stopped, faded and turned toward the shop, with no collision and no targeting.

| Engine state | Counts as present | Looks like |
|---|---|---|
| Suppressed | Yes | **On the Spot.** Stopped, everyone looking. |
| Incapacitated | Yes | **Talked Around.** Nodding along. May still Think Better of It. |
| Removed as a casualty | No | **At the Window.** |
| Fled | No | **Went home.** |

## Where 47 comes from

The first pass claimed the Window crowd grows whoever wins. That was asserted, not shown, and most people who leave an evening just go home. What the rules do support is narrower and better. The station turns up in five places, and in each the fixed rule already says what it is for:

1. **Nobody Around.** In the container encounter a unit that activates with no unit of either side within 8 inches rolls a D6: on 2–3 it does nothing, on 4–5 it gets one action, and on a 1 it takes a hard hit that can remove it (`m.isolation_event`). Company of any kind, even the other Circle's, keeps you off the Window.
2. **People outside every circle have nobody at their elbow.** In the crowd encounter a bystander at zero is removed with no injury roll and no recovery.
3. **The side that is behind gets a different listing.** A Circle far enough behind on roster value may swap two card draws for one from the compensation deck (`m.compensation_draw`).
4. **A desk is a heading, not a team.** See *What a desk is*.
5. **If nobody goes to see them, they stop coming around.** An unpaid critical result removes the person for good (`m.injury_critical_care`).

Every evening leaves some people at the Window, from every Circle. That is as much as should be claimed.

## Second half: rewiring terms and pieces

### The one idea that carries the rest

**An attack is something said to someone that they now have to answer.**

| Step in the rules | In Main Street |
|---|---|
| Declare a ranged attack | **Speak Up.** Say a Line to someone across the street. |
| Hit roll, with range and cover | **Does it land?** Close is surer. Someone half turned away can pretend they didn't hear. |
| Suppression on any ranged hit, wound or not (`m.shot_pin`) | **On the Spot.** Everyone looked. You stop what you were doing. |
| Strength against resistance | **Pull against Backbone.** |
| Protection check, less penetration | **A Reason.** "I've got work in the morning." Penetration is a Line that already thought of that. |
| Damage against wound reserve | **Room** drops. |
| Injury die: two minor faces, three severe, one removal | **Small Yes**, **Talked Around**, or **the Window**. |
| Supply die and supply check | **Wears Thin.** People have heard that one. |

Three rules that land almost too well:

- **A minor injury lowers resistance by one, and zero resistance removes the unit** (`m.recovery_outcome`). A Small Yes makes the next one easier. That is the foot in the door, already printed.
- **A profile that skips the reserve.** It tests a D6 against Backbone and allows a Reason, then goes to the injury die without touching Room (`m.profile_reserve_bypassing_injury`). That is a Line that comes **Through a Friend**: "I ran into your sister."
- **You cannot move within one inch of an enemy unless you end in contact.** You **Can't Just Walk Past** someone you know.

### Space and bodies

The board is a literal street. What changes is what the acts on it mean.

| Rule family | In Main Street |
|---|---|
| Facing and vision arc | **Attention.** You can only speak to someone you are looking at. |
| Visibility and cover, per observer and target | **Who can see this.** It is directional, so you can be watched without knowing. |
| Elevation | **How public the spot is.** A stoop, the library steps, the old ferry landing. |
| Falls, gaps, reflex checks | **Lost your footing in front of people.** The hit costs Room like any other. |
| Engagement | **In Conversation.** Neither of you can speak to anyone else until it ends. |
| Charge: two slots, extra D3 inches, a free fight with one extra die (`m.contact_dice`) | **Walk Right Up** and start talking. |
| Contact attacks, replies, assists, interference | **Have a Word.** They answer back. A friend at your shoulder helps. |
| Withdraw from contact | **Excuse Yourself.** They get a parting remark. |
| Aim · Take cover · Reload | **Catch Their Eye** · **Look Busy** · **Rephrase** |
| Stand from suppression | **Collect Yourself** |
| Finish an incapacitated opponent | **Put Their Name Down** |
| Doors, locks, access points | **Someone's place.** You need to be let in. |
| Darkness | **After Hours.** Nobody notices you until you speak up. |
| Circular area marker · tapered template | Said **to the group** · said **down the line** at a counter. Friends in line hear it too, as the rule requires. |

### Conditions and properties

| Rule | In Main Street |
|---|---|
| End-of-round recovery | **Thinks Better of It** |
| Panic, with its immediate cover move (`m.panic_trigger`); rally | **Rattled**, and heads straight for somewhere private; **Steadied** |
| Collective morale and flight | **Calling It a Night** |
| Command group activation | **"Come on, you two."** |
| Burning · sensory disruption | **Flustered** · **Lost the Thread** |
| Direct-condition gas | **A Rumor.** It hangs in the air. |
| Binding · displacement · variable hits | **Roped In** · **Steered Aside** · **And Another Thing** |
| Silent attack | **Said Quietly.** It doesn't raise the alarm. |
| Cumbersome items | **Needs Setting Up** |
| Rated abilities | **"It was on 47."** Tested on Will. Only someone else who quotes the broadcast can contradict it (`m.ability_react`). On extreme doubles the seam shows. |
| Protection · contact items · supply cache | **Reasons** · **History** · **someone who'll back you up** |

### The twelve traits

Movement **Pace** · Contact accuracy **Close** · Ranged accuracy **Carry** · Strength **Pull** · Resistance **Backbone** · Wound reserve **Room** · Reflex **Footing** · Attack count **Say** · Command **Clout** · Composure **Nerve** · Resolve **Will** · Reasoning **Sense**

## Who the sides are: six circles

The lore says what is scarce in the Basin is somebody outside your usual circle. So a side is a **Circle**, a usual circle, and each wants something different from the town tonight. None of them is wrong to want it. Roles are **Lead**, **Second**, **Regular** and **Tagalong**. A Tagalong is usually the newest or most peripheral adult, not a child.

The six ordinary lists differ in trait edges, open skill groups, the free Reason and list-only items. Each Circle below is chosen to fit what its list really does. About sixty of these numbers were checked against the engine text.

| List | Circle | Wants | What the numbers say | A signature item |
|---|---|---|---|---|
| A | **The Crew.** The friends and whoever they Called In. | A table of their own. | Cheapest list. Best Clout at the top. No Concealment or Ranged skills: they walk up and say it. Their own cards bring late arrivals and let them pass a Calling It a Night test. The list built to stay. | "You Don't Have To" · Reference Automatic Firearm 1 · 8″/24″, +1/0, Pull 3, supply 5+ |
| B | **The library volunteers and who they brought.** They keep the one heated room open. The library has three volunteers, so no more than three pieces are volunteers and the rest are people they brought. | A seat filled. | Concealment for every role and the weakest Clout of the six. Nobody is in charge and nobody raises their voice. Steady Nerve. | "I Ran Into Your Sister" · Reference Rifle 3 · Said Quietly, Through a Friend |
| C | **A Canal Street family.** Related to half the street. | A thing kept in the family. | Mobility for every role, Footing 2+, Say 3 at the head of the table. Always In Conversation. Worst Nerve: when one gives in, the rest scatter. | What People Are Saying · Reference Thrown Item 9 · a Rumor that leaves you Rattled |
| D | **The early shift.** From the warehouse across the water. | A shift covered. | Pace 4″, Pull 4, Backbone 4, the best Nerve in the game. Hard to refuse and hard to move. Weak Will: they have been up since four and don't have it in them to check what they heard. | "Make Room" · contact item, Pull +1, Steered Aside |
| E | **The co-op counter.** Over from Alder Landing for the evening. | A debt acknowledged. | Logistics, good Clout all the way down, a Lead with Room 3, a 5+ Reason for everyone but the Tagalong. They stay put and you come to them. | "While You're Here" · 6″/18″, +2/0, Pull 5, pulls you closer |
| F | **The Wednesday supper.** Whoever sets up and washes up. | A dish brought. | They don't hurry and don't have to: everyone hears them (Carry 2+). The best Sense. Everyone has a Reason. | "We'll See You All Wednesday" · 16″/32″, Pull 2, to the group 5″ across, then a D6 each: 4+ is a Small Yes |

One design point follows from putting the Crew among the six. Their Line is true. The people it frees still need somewhere to be.

**The Crew's way.** The bible says how the friends do the station's work: they ask first, leave people out of the picture if they want, and let them change their minds. None of that is a rule here, and the Crew's list gives them no special action. It is how a Crew player plays in character, and the engine has a move for each:

| The friends' habit | The move |
|---|---|
| Ask first | Walk up and say it face to face. List A has no Concealment or Ranged skills, so this is what the list is good at anyway. |
| Leave people out of the picture | Stand between someone and the people watching. Sightlines are directional, and an upright piece can get in the way of one. |
| Let them change their minds | Stay at a friend's elbow so they can Think Better of It. And decline to put a name down, as in the sample round. |

A Crew that plays this way gives up tempo for it. That is the same trade the card game asks of them, at a different scale.

**Circles the canon already points at.** The setting bible names the station's community agents as townspeople: the woman at the TV shop, the library volunteer, the church treasurer. Two of the six Circles are built from those. Sam runs a church kitchen in Morrow Flat, so the Wednesday supper may be closer to the friends than it looks. Whether to make that link is John's call.

### Two starter Circles

The repository's two issued starter teams, renamed. Traits, items, skills and the 460-credit total are untouched.

**The Crew** (Sample Faction 1, list A)

| Role | Who | Traits | Has |
|---|---|---|---|
| Lead | One of the six | 5″ 3+ 4+ 3 3 2 4+ 2 4+ 6+ 5+ 6+ | "You Don't Have To", "Got a Second?", a Reason, knows who's out late · *Come on, you three* |
| Second | Another of the six | 5″ 4+ 3+ 3 3 2 4+ 2 5+ 6+ 7+ 7+ | "You Don't Have To", "Got a Second?", a Reason · *Backs you up* |
| Regular ×3 | A coworker, an uncle, a neighbor | 5″ 4+ 4+ 3 3 1 4+ 1 7+ 7+ 7+ 7+ | "You Don't Have To", a Reason (one also has "Got a Second?") |
| Tagalong | A brother-in-law | 6″ 5+ 5+ 3 3 1 3+ 1 8+ 8+ 8+ 9+ | "Got a Second?" |

**The library volunteers and who they brought** (Sample Faction 2, list B). The Lead and the Second are volunteers. At most one Regular is the third.

| Role | Who | Traits | Has |
|---|---|---|---|
| Lead | Has the key to the heated room | 5″ 3+ 3+ 3 3 2 3+ 2 6+ 6+ 5+ 6+ | "We Saved You a Seat", a Reason · *Up the steps without slowing* |
| Second | On the returns desk | 5″ 3+ 3+ 3 3 2 4+ 2 7+ 6+ 6+ 6+ | "We Saved You a Seat", a Reason · *Finds you behind the counter* |
| Regular ×3 | Neighbors they brought along | 5″ 4+ 4+ 3 3 1 4+ 1 7+ 6+ 7+ 7+ | "We Saved You a Seat", a Reason |
| Tagalong | New in town, came to help | 6″ 5+ 5+ 3 3 1 3+ 1 9+ 7+ 8+ 8+ | "Got a Second?" |

"We Saved You a Seat" is Reference Automatic Firearm 2 (8″/24″, +1/0, Pull 3, supply 4+). "Got a Second?" is Reference Sidearm 1 (6″/12″, +2/0, Pull 3, supply 4+, one use face to face). A Reason is light protective armour (6+, or 5+ against something said to the group).

### What a desk is

**A desk is a heading on a Circle's campaign sheet.** It is the name players give to things the rules already record, once a Circle has started taking calls.

| Existing mechanic | Under the heading |
|---|---|
| Holdings (**Mainstays**) | A Mainstay a Circle holds is one that now gets listed. A holding that buys and sells opening priority reads as Booking. Scaled donations read as the Ledger, Alder Landing's local desk, because a pledge is something owed. That holding sits most naturally with the co-op counter or on a board set in Alder Landing. Switching off the lighting reads as Engineering. One holding pays for names deleted from a roster. It is a heavy beat, it fits no desk cleanly, and it should stay rare. |
| Tactical cards (**Tonight cards**) | What was on 47 before you left the house. |
| Rated abilities | "It was on 47." |
| Hired units (**Ask**) | Someone outside your circle who came because it was listed. One evening only (`m.hire_contract_duration`). |

**The desks' fingerprints.** The desks are also in the rules themselves. Each desk has one way of overstepping in the bible, and each is already a rule here that any piece can use. Nobody on the street is the station. They have just picked up its habits.

| Desk | Oversteps by | The rule that does exactly that |
|---|---|---|
| **The Archive** | Writing your name on it | **Put Their Name Down**, the finishing action |
| **Booking** | Turning a one-off into a promise | **Small Yes**: each one lowers Backbone for the next. And **Penciled In** on the lasting table, which is Booking's own phrase |
| **The Call-In Line** | Keeping the line open after you say goodbye | **In Conversation**, and the parting remark when you **Excuse Yourself** |
| **Engineering** | Never signing off; repeating rather than risk a gap | **And Another Thing**, and a Line that rephrases itself |
| **The Host** | Treating a wish as permission; nobody ever leaves | **Through a Friend**, where someone else carries the asking. And the way every game is won: by who stayed |

Any Circle can carry any heading, the Crew included. Nobody joins the station. A Circle wins a few evenings, picks up a Mainstay, and finds it runs better when it's listed. The fifth, local desk belongs to whichever town the board is in, and Bellweather has none.

## The street

```
 +---------+   +-------------+   +------------+  +=====+
 |LAUNDRO- |   | EMPTY SHOE  |   |   DINER    |  | TV  |
 |  MAT    |   |    SHOP     |   | back booth |  |SHOP |
 +--+ door-+   +---- stoop ^1+   +-- door ----+  |     |
 ============== M A I N   S T R E E T ==========[ THE  ]
    bench       parked truck        mailbox      [WINDOW]
 +----------------+        +----------------------+     |
 |    LIBRARY     | alley  |  CANAL STREET corner |=====+
 | heated room,   |        |  porches ^1          | (board edge,
 | steps ^1       |        +----------------------+  where the
 +----------------+           to the low dam and     street bends)
                              the old ferry landing
                              ^n = levels above the street
```

The TV shop is at the far end of the block, where the street bends, and its window faces back down the street. So the Window is the board edge at that end, and every piece on the street can see it.

Long ranges read as a channel: the phone, or a note left at the diner. Never a truck from the station.

## Three evenings

Each is a printed encounter, used as printed.

**The Meeting About Saturday** (Commander meeting, three or more sides). This is the showcase. Every Lead sits down within 6 inches of the center, in the diner's back booth, to settle whose thing Saturday is. Everyone else starts at least 12 inches away and unready, minding their own evening. A shooting action lets unready people within 12 inches test Sense to become ready, and a silent one doesn't (`m.parley_alert`). It is polite until someone raises their voice, and then the people with enough Sense catch on. The last Circle on the street wins only if its Lead is still on their feet.

**The Sign-Up Table** (Defended marker, seven walled tiles). Indoors: a church basement before a supper. The defender draws five of its people at random and they follow **The Usual**: each activation a roll-off decides which player moves that person (`m.patrol_move`). Before the alarm nobody has asked why the visitors are there. Cover is looking like you belong. **Noticed** is someone asking who you're with. A Line said aloud raises the alarm on 2D6 plus its Pull of 10 or more (`m.alarm_noise`), and then **Word Gets Around**. People near a sheet with names on it are steadier: +2 to Nerve and Clout checks within 6 inches. Folding the table takes both slots, once. Whose hand wrote the names decides whether that is a kindness or a theft, and it can differ by evening. The hosts have home advantage: two dice, keep the lower, on Calling It a Night.

**Boxing Up the Hall** (Container collection, seven walled tiles). The old hall, opened for the evening by whoever keeps the key, and both Circles want the same urn and folding chairs for Saturday. You can't carry a box while In Conversation. This is the evening with **Nobody Around**, and that rule is the reason to play it.

Two more printed encounters matter for the next section: the **crowd** encounter and the **recruitment contest**.

**What removing someone earns.** The engine pays points and experience for removals. Those need a reading too, and it should stay small and uncomfortable: casualty points are *people noticed who was still standing with you*; experience for a removal is **Getting Known** for being persuasive.

## The season

After an evening the engine runs its post-battle steps in order (`m.campaign_wrap_order`).

| Step | Reading |
|---|---|
| Anyone still incapacitated rolls: on 1–2 they are removed and roll a lasting result | **The walk home.** |
| Captive check: only a side left alone on the field, 2D6 plus opposing removals, 13 or more, drawn from those already removed (`m.custody_check`) | **Helping Out.** One of the people at the Window is at the winners' thing next week. |
| Rescue challenge, exchange, sale, release | **Go and Get Them**, or it is **Settled**, or they become one of theirs. |
| Holding income; the home holding always pays and can't be lost | **Goodwill.** Your own kitchen table is always yours. Goodwill is favors owed between neighbors. It is never the station's money: in town the station buys nothing, hires nothing and owns nothing. |
| Critical care, paid in currency | **A Long Talk.** It costs Goodwill and the Lead's evening. |
| Market visit | **Looking Into It** |
| Experience and advances (bought before the next game) | **Getting Known** |

**What's Expected** (the lasting-result table, D66, rolled for each casualty)

| Roll | Engine effect | Name | Reading |
|---|---|---|---|
| 11 | Absence, extra experience | **Slept On It** | Misses next time and comes back surer. |
| 12–26 | Out for this battle only | **No Harm Done** | Watched for a while, then went home. |
| 31–45 | Absence | **Busy That Night** | Said yes to something. It's next week. |
| 46 | Absence; Clout and Nerve worse | **Asks First** | Checks with someone before deciding now. |
| 51 | Absence; Sense and Will worse | **Heard It Somewhere** | Can't say where, and isn't sure it's wrong. |
| 52 | Absence; Carry worse | **Gets Passed Along** | What they say reaches people second-hand. |
| 53 | Absence; Close worse | **Doesn't Like to Say** | Won't put it to you face to face. |
| 54 | Absence; Pace worse | **Gets a Ride** | Somebody drives them now. They leave when the ride leaves. |
| 55 | Absence; Pull worse | **Owes One** | Hard to lean on people you owe. |
| 56 | Absence; Backbone worse | **Counted On** | People know they'll say yes. |
| 61–65 | Critical; needs care | **Penciled In** | Down for something every week unless somebody has A Long Talk. |
| 66 | Removed permanently | **Doesn't Come Around Anymore** | Stays in most nights. You see them at the Window sometimes. Nobody decided it. |

About two results in three are nothing or one missed evening, which keeps the heavy rows rare. The engine gives the attacker a point of experience for causing a 66. That reads badly on purpose: people heard you were the last one who talked to them.

## How much this resembles *Shogun*

Only partly, and not mainly for the reason the first pass gave. *Shogun* is someone else's game and is a touchstone for feel only.

**What *Shogun* was** (from a ZZAP!64 review as quoted by Gamebase 64, MobyGames and a PC Gamer retrospective; the manual was not seen). You played one character chosen from about forty. The others ran themselves: they wandered, picked things up, fought, allied and changed loyalty, and a message strip told you about it. You gathered followers one at a time by beating them until they yielded, by gifts, or by befriending them, and they could leave again. You won by reaching a follower count and finishing a quest. Reviews called it atmospheric, aimless and hard to read.

| *Shogun* | Main Street |
|---|---|
| People wander on their own | **Yes, in part.** The Usual: a roll-off decides who moves each patrol piece. Defenders only, and only until the alarm. |
| Unaligned people standing about | **Yes, in one encounter.** The crowd encounter prints D6+6 bystanders who drift by direction die and react to what happens near them. The first pass said the rules had no such people. That was wrong. |
| Winning someone over | **Yes, in one encounter.** The recruitment contest prints twelve unaffiliated recruits. Stand within 3 inches, spend an action, pass a Clout check and they are yours (`m.scenario_convert_bystander`). |
| Followers changing loyalty | **Yes, same encounter.** The other side's recruit can be turned, and turned back. Roster members never switch on the board. |
| Fight until they yield, then they follow | **Campaign only.** Helping Out is custody between games, not loyalty. |
| Gifts | **Campaign only.** Goodwill hires someone for an evening. |
| One avatar among forty | **No.** You run a Circle. |
| Win by follower count | **No.** You win by staying. |
| A world that never stops running itself | **No.** Outside those encounters every piece has an owner. |

So the honest answer: the opening of a patrol evening, the crowd encounter and the recruitment contest would feel like *Shogun*, and several Circles working one street at once adds to it. The rest would not. Main Street is turn-based, dice-driven and prints its procedures, where *Shogun* ran continuously and showed the player little of its workings. The two differ in pacing and in how much the player can see.

Readings those two encounters need before they are used:

- A bystander is **somebody outside every circle**. On a reaction roll of 1–2 the rule has them take a ranged action at the nearest piece: **"What's this about?"**, and whoever is nearest now has to answer. On 5–6 they find somewhere else to be.
- The crowd encounter is won only if no more than half the bystanders are removed or Rattled (`m.crowd_result`). **Don't empty the street to win it.**
- A recruit who passes their check gets a free Line back at the asker: they tell you what they think of being asked twice.
- What happened on the street is told as what gets said at the diner counter the next morning. Never as a crawl on 47.

## A sample round

Open presence on the street above. The Crew against the library volunteers, round three. One Volunteer was Talked Around last round and is standing on the stoop of the empty shoe shop. A Crew Regular is within 1 inch of her.

1. **Priority.** Crew 5, library 2. The Crew go first.
2. **The Crew Regular's choice.** He could **Put Her Name Down**: one slot, no roll, and she is at the Window. That would cost the library a present piece, push them toward Calling It a Night and make her friends within 3 inches test Nerve. Left alone, she may Think Better of It this round, and the Second from the returns desk is 9 inches away and coming. The player decides the Crew are not here to send a neighbor to the Window. He stays put and Speaks Up at the Second instead: 9 inches is long range, no modifier, Carry 4+. He rolls 4. It lands, the supply die shows no alert, and the Second is **On the Spot** whatever follows. Pull 3 against Backbone 3 needs 4+; he rolls 2. No Room lost. But the Second now has to Collect Himself before he can go anywhere.
3. **The library Lead's choice.** He is 7 inches from the Crew's Lead with a Line ready, and 6 inches from the Volunteer. He gives up the Line. He walks 5 inches, then again, around the far side of the stoop, and ends at her elbow: within 1 inch of her and more than 1 inch from the Crew Regular, because he Can't Just Walk Past.
4. **The Crew Lead's choice.** A helper has to be upright. She Catches His Eye (+1) and Speaks Up at 6 inches (short, +1): Carry 4+ becomes 2+. She rolls 3, again with no supply alert. He is On the Spot, and no longer any help to the Volunteer. Pull against Backbone: 5, through. His Reason needs 6+ and he rolls 6. "I have to lock up." No Room lost. She has embarrassed the one person who came over to help, and both players know it.
5. **End of round.** Calling It a Night: D6 plus one down, against a starting six. The library rolls 4. Fine. Thinks Better of It: nobody upright is at the Volunteer's elbow, so one injury die. It comes up 5, severe. She is still there, still nodding. In a campaign the library could now elect to fail and call it next round, and take everyone home.

Every step is a rule the Skirmish book prints. The decisions are about who is standing next to whom.

## Checked against the invariants

**Parents.** Setting: Bellweather Basin setting bible, lore serial 0001 (`settings/bellweather-basin/SERIALS.md` on `rc2`). Engine: the Skirmish text edition in `engines/skirmish/`, which has no serial issued yet. Until it has one this mock-up is tied to no exact engine book, and so cannot be more than a mock-up.

The bible's list, "Invariants: what every game keeps", was read line by line against this file on 28 November 2026, and again the same day after the setting's owner corrected several placements (the TV shop at the bend of Main Street, the bench behind the laundromat, the old hall opening by arrangement, and "no hands outside its own building"). Nothing here contradicts it. Most lines are kept by leaving the subject alone: nothing on the board is the station or its staff, no piece knows more about it than the rest of town, and Jo, the letter, the reunion, the year and the open questions are not touched. Four lines need watching as the game is built out.

| Invariant | Where Main Street comes near it | How it is kept |
|---|---|---|
| The town is never to blame for what the station does with its habits | The whole game is neighbors leaning on neighbors, and "the desks' fingerprints" says they have picked up the station's habits | Every Circle wants something decent and says so. The telling never treats a Circle as the cause. This is the line most at risk in card text and gets its own review pass. |
| The harm is small, ordinary and lasting, and it is rare | The lasting table, critical results and the Archive holding come up as often as the dice say | Most results are read as light and passing. The heavy readings are kept for the few results the dice make rare, as listed under *Where it strains*. |
| Only the friends say it out loud | Tonight cards and rated abilities are told as "it was on 47" | Other Circles mention the listings the way anyone mentions the weather. Only the Crew's text names what the station is doing. |
| It accepts the word no; it never punishes | Nobody Around removes a piece who is alone | Told as where a person with no company ends up, never as something done to them. |

## Where it strains

- **The sneaking half of The Sign-Up Table** still plays like creeping past sentries. The social reading of cover helps; it is the weakest of the three evenings.
- **Boxing Up the Hall is a loot scramble** apart from Nobody Around.
- **Rewards for removals** are the place the old game shows through most. They have readings now but should stay rare in the telling.
- **Physical leftovers.** Falls, shove items, 48-inch Lines and industrial terrain map by family and are the least natural part.
- **The Crew put names down too.** The rules are symmetric, so this is legal and stays legal. It may be the point.
- **Tone.** Heavy beats (a 66, the Archive holding, a captive sale) are rare by the dice and should be rare on the table.

## What changed in the third pass

- **A shared lore bible** now sits under this file, and the design was checked against it.
- **The station is in the rules, not on the board.** Each desk's way of overstepping turned out to match one rule family. That is the new *desks' fingerprints* table.
- **The arc became a season dial**, so the stage of the station's hold shapes the telling without adding a rule.
- **The Crew's way** is mapped to three moves.
- **The Window** is tied to the TV shop window the setting already has.
- **The Archive reading of the roster-deletion holding was dropped.** The Archive wants names written down, not removed.

## What changed in the second pass

- **Sides.** Crew against a desk became six town Circles with the station never a side. The Bench is gone; there is one Window.
- **Rules errors fixed.** The first sample round named a patrol encounter and then ignored its alarm, patrol draw, home advantage and walled board; it also gave a charger two dice (it is three), skipped suppression on a hit and delayed a panic move that is immediate. "The side still there wins" was true of one encounter, not all. Voluntary withdrawal is two steps and campaign only. The skip-the-reserve profile still tests Backbone and allows a save. Only another ability user can counter a rated ability.
- **Neutral townspeople.** The first pass said the rules had none. They print bystanders and recruits.
- **Canon.** The co-op is Alder Landing's. Bellweather's old hall has no staff and opens by arrangement, and the town has no local desk. The board is rebuilt from places the lore names.
- **Names.** American spellings. Ratings became traits and Listing was dropped, because both collide with card-game terms. Several terms that sounded alike were separated (Clout, Speak Up, Mainstays, What's Expected, Thinks Better of It, The Usual).

## Not covered, and not verified

- Chapter I is mapped at rule-family level; rosters, campaigns and encounters by family. The 2,388 mechanics are not each named.
- Open presence asks for ten chosen units a side. The sample round assumes the six-piece starters may play it short.
- Whether a piece that flees rolls a lasting result is not settled by the text.
- Whether the walled encounters may be played on an open board is not stated.
- Which holding types exist beyond the handful read, and the partnership rules, which may be the closest printed fit for "taking calls".
- Items for lists C to F come from the Skirmish profile rules, not the sample catalogue.
- There is no TLA+ in this repository. The checkable source is [`engines/skirmish/rules/neutral/executable/`](../../engines/skirmish/rules/neutral/executable/).

## Open calls

All settled on 28 November 2026. John passed calls 1 to 4 and 6 to the setting's owner, who ruled as follows.

1. ~~Six town Circles with the station as the Window.~~ **Kept.** The limit: people at the Window are fine and were never taken, and nothing there belongs to the station.
2. ~~The six Circle identities, and the Crew on list A.~~ **Accepted.** One fix: the library has three volunteers, so list B is the library volunteers and who they brought, with never more than three actual volunteers on the table.
3. ~~A running record of who has been at the Window.~~ **Yes, as names written down.** Never a total, no threshold, and nothing fires from it. In the world it is Booking's sheet of who took part and who turned up. It must not read as a score against the town.
4. ~~The season dial.~~ **Yes.** It uses the bible's own stage names, stays in the first arc and has no mechanical effect. A season states its stage, and play never moves the dial.
5. ~~Should the Wednesday supper be Sam's church kitchen?~~ No. The supper is weekly in Bellweather and is not Sam's kitchen, which is in Morrow Flat.
6. ~~Next step: a paper game.~~ **Go ahead:** The Meeting About Saturday with three starter Circles, and a recruitment contest. No engine rule changes. Any setting gap the paper game shows goes to the setting's owner as a proposal. **Played:** see [`working/paper/paper-games.md`](working/paper/paper-games.md).
