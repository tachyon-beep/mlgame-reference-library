"""Split the Lore Guide into a setting bible (no game in it) and a card-game chapter.

The Lore Guide stays the canon and is not changed. This script reads it and writes two new
files. Every rewrite below names the exact Lore Guide text it replaces, so if the Lore Guide
changes under it the script stops and says which passage moved.

    python3 rc2/tools/split_lore.py
"""
from pathlib import Path
import re

THEME = Path(__file__).resolve().parents[2]
GUIDE = THEME / "edition/lore-guide/lore-guide.md"
BIBLE = THEME.parent.parent / "settings/bellweather-basin/setting-bible.md"
CHAPTER = THEME / "edition/lore-guide/card-game-chapter.md"

CARD_SECTIONS = {
    "### Reading the final score", "### Points are not verdicts", "### How the score works, in plain terms",
    "## 6. How a program plays out", "### Where most games start: the last clean copy",
    "### Evening one: Vee's repair show", "### Evening two: the night bus", "### Evening three: the Summer Special",
    "### Evening four: the farewell Jo never filmed", "### Where the seams show",
    "### Story words and their rules terms", "### Tone calibration", "### How program endings carry weight",
    "### The opening: Before the Schedule", "### Desks, card factions and World fixtures",
}

# (Lore Guide text, setting-bible text). Each left side must occur exactly once in the setting half.
BIBLE_EDITS = [
    ("# The One Who Stayed — Lore Guide\n",
     "# Bellweather Basin — Setting Bible\n\n"
     "**This book is the setting and nothing else: the history, the station, the people, the towns and the tone.** "
     "It has no rules in it and belongs to no one game. It does not assume cards, a board, turns or two opponents. "
     "What it describes are situations and outcomes that can happen in this world, and a game of any kind takes them as true and adds a chapter of its own. "
     "It sets out to describe the Basin as fully as is practical, well past what any one game uses, so that when a game needs a street, a name or an ordinary Tuesday, it is already here.\n"),
    ("**The One Who Stayed is a two-player game about a small-town TV station that has started helping people a little too well.** One player is six old friends, the Crew. The other runs the station, Channel 47, and is called the World.",
     "**The One Who Stayed is the story of a small-town TV station that has started helping people a little too well, and of six old friends who go back to it.**"),
    ("Over a game it goes from a novelty to the first call anyone makes, and in all that time it can do nothing unless a person agrees to do it. It asks, it reminds, and it lets the neighbors know who was asked. Beyond the game, once the whole town leans on it,",
     "Over a season or two it goes from a novelty to the first call anyone makes, and in all that time it can do nothing unless a person agrees to do it. It asks, it reminds, and it lets the neighbors know who was asked. After that, once the whole town leans on it,"),
    ("**What each player wants.**\n", "**What the station wants, and what the friends want.**\n"),
    ("- The **World** player runs Channel 47's programs and wants them to air, be watched and bring people back. Each World point is the town saying, “Put 47 on. Let's have more of this.”",
     "- **The station** wants its programs to air, be watched and bring people back. An evening that goes its way is the town saying, “Put 47 on. Let's have more of this.”"),
    ("- The **Crew** player is six friends who watched the show as children: Mara, Devon, Nadia, Heather, Sam and Travis. They give up their own evenings to crew the station themselves. Channel 47 doesn't mind who does the work; it only wants to be watched. So each night the friends take on one program and do it their way: they ask first, leave people out of the picture if they want, and let them change their minds. Each Crew point is the town saying, “That's more like how it used to be.”",
     "- **The friends** are six people who watched the show as children: Mara, Devon, Nadia, Heather, Sam and Travis. They give up their own evenings to crew the station themselves. Channel 47 doesn't mind who does the work; it only wants to be watched. So the friends take on its programs and do them their way: they ask first, leave people out of the picture if they want, and let them change their minds. An evening that goes their way is the town saying, “That's more like how it used to be.”"),
    ("**The stakes in one sentence.** If the Crew wins, the friends have done the station's work well enough that it stops doing things its own way, and from then on somebody has to keep doing that work, because the town still needs it done. If the World wins, the town learns to call the station first,",
     "**Two ways it can go.** If the friends hold, they have done the station's work well enough that it stops doing things its own way, and from then on somebody has to keep doing that work, because the town still needs it done. If the station has the town, the town learns to call the station first,"),
    ("In a Crew win, it is also the six friends, who stay because somebody has to.",
     "If the friends hold, it is also the six of them, who stay because somebody has to."),
    ("**How to use this guide.** Sections 1 to 3 cover the history, what the station is now and what is at stake. Section 4 introduces the friends and section 5 the four towns. Section 6 shows how one program plays out, with worked evenings. Section 7 follows one possible future. Section 8 is reference: who's who and the rules words. A short appendix for designers closes the book.",
     "**How to use this book.** Sections 1 to 3 cover the history, what the station is now and what is at stake. Section 4 introduces the friends and section 5 the four towns. Section 6 follows one possible future. Section 7 is reference: who's who, tone, what is left open and notes for writers."),
    ("**What is fixed and what is an example.** Sections 1 to 5 are the setting's facts: its history, what the station is, the stakes, the friends and the towns. Treat them as true in every game. Section 6's evenings are examples of how a program *can* play out; any game may go differently. Section 7 is one possible future after a World win, not what happens.",
     "**What is fixed and what is an example.** Sections 1 to 5 are the setting's facts: its history, what the station is, the stakes, the friends and the towns. Treat them as true in every game. Section 6 is one possible future in which the station has the town, not what happens."),
    ("The game is set about ten years later, in the mid-2000s.", "The story is set about ten years later, in the mid-2000s."),
    (" The World player plays the whole station, not any single desk.", ""),
    (" The cards in this edition stay centered on Bellweather. Each of the other three towns is held for a later set of its own, with its local desk as that set's World fixture and its people as the cast.", ""),
    ("Most of the people on the World's side of the table, its helpers and specialists, are townspeople who said yes, each one a desk's agent in the community.",
     "Most of the people who do the station's work are townspeople who said yes, each one a desk's agent in the community."),
    ("A desk cannot open a door, move a parcel or stop a car during the game. It can only make a small, ordinary-looking thing appear where a station's work would put it, and wait for a person to treat it as real. That limit is what goes at World 10.",
     "A desk cannot open a door, move a parcel or stop a car. It can only make a small, ordinary-looking thing appear where a station's work would put it, and wait for a person to treat it as real. That limit is what goes once the station is indispensable."),
    ("**What the World score counts.** The woman at the TV shop is the pattern for the whole town. She does a small piece of the station's work when it asks, she watches what it puts on, and she doesn't wonder who was on the phone. Each World point is more of the community becoming like her, and more of Channel 47 becoming familiar. At 3 the station is a novelty people mention to each other. At 5 it is a habit, and people say “it's on 47” the way they would name a shop. At 7 it is the first call, and “call Booking” or “the Call-In Line will know” are things neighbors say without thinking. At 10 nobody remarks on it at all. So the climb isn't the station getting stronger hands. It is the station needing them less, because more people are already doing what a listing says before anyone asks, which is why even a kind airing counts. At 10 there is nobody left whose yes it has to wait for, and a thing the whole town acts on is, for every practical purpose, true.",
     "**What the station's growth is.** The woman at the TV shop is the pattern for the whole town. She does a small piece of the station's work when it asks, she watches what it puts on, and she doesn't wonder who was on the phone. Every step the station climbs is more of the community becoming like her, and more of Channel 47 becoming familiar. First it is a novelty people mention to each other. Then it is a habit, and people say “it's on 47” the way they would name a shop. Then it is the first call, and “call Booking” or “the Call-In Line will know” are things neighbors say without thinking. Once it is indispensable nobody remarks on it at all. So the climb isn't the station getting stronger hands. It is the station needing them less, because more people are already doing what a listing says before anyone asks, which is why even a kind program counts. At the top there is nobody left whose yes it has to wait for, and a thing the whole town acts on is, for every practical purpose, true."),
    ("By the time the game starts, a normal evening on Channel 47 runs from about seven until two.",
     "By the time the friends go back, a normal evening on Channel 47 runs from about seven until two."),
    ("These local jobs are the **program cards** in the game. Up to five are on the board at once, each being prepared over several evenings. If none of them is ready, viewers just see a rerun. Both players can see which programs are coming next. Three bigger productions sit to one side of the schedule from the first evening: the reunion, Jo's farewell and payday. The friends can see what the station is saving well before anyone knows which one it will run, or on which night. The World player can even pull an ordinary production forward in the schedule.",
     "The station has a handful of these local jobs in hand at once, each being prepared over several evenings. If none of them is ready, viewers just see a rerun. The listings show what is coming next. Three bigger productions sit to one side of the schedule from the start: the reunion, Jo's farewell and payday. The friends can see what the station is saving well before anyone knows which one it will run, or on which night. The station can even pull an ordinary production forward in the schedule."),
    ("Those programs carry the **Familiar** mark. When the friends stop one,", "When the friends stop one of those,"),
    ("If the World climbs, the sign-on keeps creeping earlier, into the early-evening news slot and then the afternoon. By the time the town is fully brought in, at 10, it no longer signs off at all.",
     "If the station keeps climbing, the sign-on keeps creeping earlier, into the early-evening news slot and then the afternoon. By the time the town is fully brought in, it no longer signs off at all."),
    ("What changes with the World's score is what it does next, and how much of the station joins in.",
     "What changes as the station climbs is what it does next, and how much of the station joins in."),
    ("| World score | What the Host does | How the rest of the station backs it |", "| When the station is | What the Host does | How the rest of the station backs it |"),
    ("| 0 to 3 | **Accepts graciously.**", "| A novelty | **Accepts graciously.**"),
    ("| 4 to 6 | **Asks again, kindly, through someone else.**", "| A habit | **Asks again, kindly, through someone else.**"),
    ("| 7 to 9 | **Asks who else was there.**", "| The first call | **Asks who else was there.**"),
    ("| 10 | **No longer needs a yes.**", "| Indispensable | **No longer needs a yes.**"),
    ("**The game asks who the Basin learns to rely on: each other, or one helpful desk at the station.**",
     "**The question is who the Basin learns to rely on: each other, or one helpful desk at the station.**"),
    ("The station's story runs in two arcs of ten. The game only goes to 10 and covers the first arc; the second is backdrop that is never played.",
     "The station's story runs in two arcs. The first is the one the friends live through. The second is backdrop: what the first is the start of."),
    ("| Stage | World points | What the station is doing |\n| --- | --- | --- |\n| The return | Before play | The station",
     "| Stage | What the station is doing |\n| --- | --- |\n| The return | The station"),
    ("| **The game: a station the town is glad to have** | 1 to 10 | The station grows",
     "| **The first arc: a station the town is glad to have** (a novelty, then a habit, then the first call) | The station grows"),
    ("| Indispensable | 10 (a World win, end of the game) | The town turns", "| Indispensable (the end of the first arc) | The town turns"),
    ("| **After the game: it stops asking** | 11 to 20 (backdrop, not played) | The station no longer", "| **The second arc: it stops asking** (backdrop) | The station no longer"),
    ("| The end state | 20 (backdrop) | The station arranges", "| The far end (backdrop) | The station arranges"),
    ("The friends' job is to stop the town reaching 10: to get the good done in ways that leave people relying on each other instead.",
     "The friends' job is to keep the town from getting that far: to get the good done in ways that leave people relying on each other instead."),
    ("### Partway up: Bellweather at 3, 5, 7 and 10\n\nThis shows the town partway through a game, so an airing at 3 points reads differently from one at 9. Each rung builds on the one before it. Use it with the tone ladder in section 8.",
     "### Partway up: Bellweather at each stage\n\nThis shows the town partway up, so the same program reads differently early and late. Each rung builds on the one before it. Use it with the tone ladder in section 7."),
    ("| World score | An ordinary evening in Bellweather |", "| Stage | An ordinary evening in Bellweather |"),
    ("| **3: a welcome novelty** |", "| **A welcome novelty** |"),
    ("| **5: a habit** |", "| **A habit** |"),
    ("| **7: the first call** |", "| **The first call** |"),
    ("| **10: indispensable** |", "| **Indispensable** |"),
    ("Both players can want tonight's show to air and still disagree about its last five seconds.",
     "The friends and the station can both want tonight's show to air and still disagree about its last five seconds."),
    ("|  | If the Crew wins | If the World wins |", "|  | If the friends hold | If the station has the town |"),
    ("### What a Crew win means\n\nReaching 10 is how the Crew wins. What it means is that the friends have done the station's work well enough,",
     "### What it means if the friends hold\n\nThe friends hold when they have done the station's work well enough,"),
    ("So the win is real, and it has no end date. Somebody has to keep turning up. The Handover in the Comprehensive Rulebook tells the same story at the table: a rota taped inside the booth door, and a good arrangement that holds for as long as somebody keeps it.",
     "So the win is real, and it has no end date. Somebody has to keep turning up: a rota taped inside the booth door, and a good arrangement that holds for as long as somebody keeps it."),
    ("### The first evening after a Crew win\n", "### The first evening after\n"),
    ("**The Crew are six adults who watched *The Lantern Room* as children and now have ordinary jobs, old unfinished conversations and good reasons to stay up.** Each night the Crew player picks one program to visit and which friends go. The ones left at home still have calls to make, shifts to work and reasons of their own.",
     "**The friends are six adults who watched *The Lantern Room* as children and now have ordinary jobs, old unfinished conversations and good reasons to stay up.** On any night some of them go in and some stay home. The ones at home still have calls to make, shifts to work and reasons of their own."),
    ("| Friend | Day job and habit | Good at (card) | Unfinished business |", "| Friend | Day job and habit | Good at | Unfinished business |"),
    ("| Signal 2, Memory 1 |", "| Getting through to people, and remembering |"),
    ("| Memory 2, Hands 1 |", "| The record, and practical work |"),
    ("| Hands 2, Voice 1 |", "| Practical work, and saying what needs saying |"),
    ("| Wiring 2, Signal 1 |", "| Making equipment work, and getting a signal out |"),
    ("| Voice 2, Privacy 1 |", "| Saying what needs saying, and keeping a confidence |"),
    ("| Privacy 2, Wiring 1 |", "| Keeping things private, and making equipment work |"),
    ("**What a bad night costs.** Three rules terms have plain meanings in the town. *Fatigue* is lost sleep: someone opens the bakery on three hours. *Overrun* is the evening spilling into the day job: a late shift, a missed handover, a friend covering. *Withdraw* is a friend who stays home for a week and doesn't say why. None of these is dramatic,",
     "**What a bad night costs.** Lost sleep: someone opens the bakery on three hours. The evening spilling into the day job: a late shift, a missed handover, a friend covering. A friend who stays home for a week and doesn't say why. None of these is dramatic,"),
    ("Whether she ever learns the truth is left open, and it is the kind of secret a program card could turn over.",
     "Whether she ever learns the truth is left open, and it is the kind of secret one evening at the station could turn over."),
    ("*Menace, by the World's score:* at low scores it is overcautious and a little comforting. In the middle it goes live", "*Menace, as the station climbs:* early on it is overcautious and a little comforting. In the middle it goes live"),
    ("Near 10 a closure becomes the town's default state,", "Near the top a closure becomes the town's default state,"),
    ("*Menace, by the World's score:* at low scores it gives overdue thanks, which is genuinely moving.", "*Menace, as the station climbs:* early on it gives overdue thanks, which is genuinely moving."),
    ("Near 10 every kindness in Alder Landing has a balance,", "Near the top every kindness in Alder Landing has a balance,"),
    ("This is one possible evening, separate from any game.", "This is one possible evening."),
    ("## 7. One future: the station wins\n\n**This is one possible history in which the World wins, followed by a thought experiment about how far a winning station could go.** It is a story to help writers and players picture the stakes. At the table, follow the programs the two players actually finished.",
     "## 6. One future: the station has the town\n\n**This is one possible history in which the station has the town, followed by a thought experiment about how far it could go from there.** It is a story to help writers picture the stakes, not a prediction."),
    ("**Mara, after a World win.**", "**Mara, once the station has the town.**"),
    ("**The clearest picture of a town at 10.** For the whole of the game the schedule has been the station's way of working.", "**The clearest picture of a town with an indispensable station.** All the way up, the schedule has been the station's way of working."),
    ("A listing is also something a person can check, argue with and decline. At 10 the town trusts", "A listing is also something a person can check, argue with and decline. Now the town trusts"),
    ("a person still has to pick up the phone and turn the key. Past 10 it will not need even that.", "a person still has to pick up the phone and turn the key. Past this point it will not need even that."),
    ("### Beyond the game: if the count kept going\n\nA World win at 10 points is not the end of the station's story. By then the town asks the booth before it asks anyone else, and the station no longer has to go through a person who could say no. From there it changes what is there. Call the far end of that **twenty**. The game stops at 10 because what comes after would be a different game. The codas read after a World win in the Comprehensive Rulebook are the first night of it. This guide follows the arc all the way to its end so that players know what a World win is the start of.",
     "### The second arc: if it kept going\n\nBeing indispensable is not the end of the station's story. By then the town asks the booth before it asks anyone else, and the station no longer has to go through a person who could say no. From there it changes what is there. This book follows the arc all the way to its far end so that writers know what an indispensable station is the start of."),
    ("At twenty, each voice no longer works only through people's choices.", "At the far end, each voice no longer works only through people's choices."),
    ("| Voice | At ten (end of a winning game) | At twenty (imagined) |", "| Voice | Indispensable | At the far end (imagined) |"),
    ("## 8. Reference\n", "## 7. Reference\n"),
    ("- **The station's arc.** Over the game's 1 to 10 the station grows from a novelty into the town's first call, and every step goes through a person who agreed to it. From 11 to 20, which is backdrop only, it no longer needs the agreement. It changes what is there, and by 20 it arranges the Basin for the town's total, never for any one person. Do not write 20 as happiness; one person's loss is acceptable to it if many others gain. The game itself only goes to 10.",
     "- **The station's arc.** Over the first arc the station grows from a novelty into the town's first call, and every step goes through a person who agreed to it. In the second arc, which is backdrop only, it no longer needs the agreement. It changes what is there, and at the far end it arranges the Basin for the town's total, never for any one person. Do not write the far end as happiness; one person's loss is acceptable to it if many others gain."),
    ("- **One station, many desks.** The World player represents the station as one thing. Even where", "- **One station, many desks.** The station is one thing. Even where"),
    ("- **The Crew win.** The friends volunteer their evenings so that the station doesn't do the work its own way. A Crew win means they do it well enough that the station leaves the work with them.",
     "- **If the friends hold.** The friends volunteer their evenings so that the station doesn't do the work its own way. Holding means they do it well enough that the station leaves the work with them."),
    (" Section 3 and the Rulebook's Handover tell this one story. Write the station after a Crew win as warm and glad to see them.", " Write the station afterward as warm and glad to see them."),
    ("American English, as a deliberate exception for this game.", "American English."),
    # --- world facts, not the card game's counts (review of 28 Nov) ---
    ("Three bigger productions sit to one side of the schedule from the start: the reunion, Jo's farewell and payday. The friends can see what the station is saving well before anyone knows which one it will run, or on which night.",
     "Three bigger productions are known to be waiting to one side of the schedule: the reunion, Jo's farewell and payday. Those are the three the friends can see. The other desks will have plans of their own that nobody has listed. The friends can see what the station is saving well before anyone knows which it will run, or when."),
    ("It clears a place in the schedule for one of the three it has been saving,", "It clears a place in the schedule for one of the productions it has been saving,"),
    ("Then come the three opening programs: things that need doing,", "Then come its first small jobs, three that anyone remembers. What the other desks were starting on that week, nobody recorded. They are things that need doing,"),
    ("Every later request it makes of her has the same catch in it.",
     "Every later request it makes of her has the same catch in it. The station needs a person to say yes to each thing it asks. It has never needed anyone to agree to being the one it asks."),
    ("The second is backdrop: what the first is the start of.",
     "The second is what the first is the start of. Most stories sit in the first arc, and nothing here stops one from being set in the second."),
    ("| **The second arc: it stops asking** (backdrop) |", "| **The second arc: it stops asking** |"),
    ("| The far end (backdrop) |", "| The far end |"),
    ("In the second arc, which is backdrop only, it no longer needs the agreement.", "In the second arc it no longer needs the agreement."),
    ("**What is fixed and what is an example.** Sections 1 to 5 are the setting's facts: its history, what the station is, the stakes, the friends and the towns. Treat them as true in every game. Section 6 is one possible future in which the station has the town, not what happens.",
     "**What is fixed and what is an example.** The history, what the station is, the friends and the towns are the setting's facts. Treat them as true in every game. A passage that begins with “imagine”, “one possible evening” or “if” is a possibility: something that can happen here, not something that did. Section 6 is one possible future in which the station has the town, not what happens. The short list of what every game keeps is in section 7."),
    ("The friends spent ten evenings holding a line. From the booth they were ten evenings on air, some fuller than others.",
     "The friends spent their evenings holding a line. From the booth they were evenings on air, some fuller than others."),
    ("At twenty the station no longer arranges lucky coincidences.", "At the far end the station no longer arranges lucky coincidences."),
    ("The friends have won. Across the Basin,", "The friends have held. Across the Basin,"),
    ("So the win is real, and it has no end date.", "So what they have done is real, and it has no end date."),
    ("- **One station, many desks.**",
     "- **No fixed sides.** Nothing here assumes two opponents, a board or a turn. The friends and the station want different endings to the same evening, and the town is not a prize that either of them holds. A game may put its player with the friends, with one townsperson, with the station, or above all of it.\n- **A gap is not a rule.** Something left unsaid here, such as the librarian's name, is unfinished, not forbidden. It can be filled in later, as long as every game already set in the Basin can take the addition as it stands. Filling gaps before anyone needs them is what this book is for: a place that already has people in it is cheaper to change than an empty one.\n- **One station, many desks.**"),
    ("The station has won. The night driver calls the booth.", "The station has the town. The night driver calls the booth."),
    ("At the program's final stage the Host asks for another showing", "As the program winds up the Host asks for another showing"),
    (" The station can even pull an ordinary production forward in the schedule.", ""),
    ("If the friends never give it cause, it runs one anyway a few nights on.", "Sooner or later it runs one of them anyway."),
]

# Tone, for the bible: the parts of the Lore Guide's tone calibration that do not depend on any game.
BIBLE_KEEP = """### What every game keeps

A game set in the Basin can change scale, cast and subject. These it does not contradict.

- **The help is real.** The station does warn drivers, find rides and give the club a room. What it slowly takes is real too.
- **It came back by itself.** Nobody owns it, runs it or is employed by it. There is no lease, no payroll and no manager.
- **The Host and four desks,** and one local desk in each town beyond Bellweather. Each desk has one thing left undone and one thing it wants.
- **No hands.** In the first arc a desk can only put out what a station puts out: a picture, a ring on a phone, a piece of paperwork.
- **It needs a yes.** Anything bigger than the call needs a person to agree and do it, one thing at a time.
- **Everyone has a good reason.** There are no villains and no monsters. The people who run its errands are neighbors.
- **It accepts the word no.** It never shouts, threatens or punishes. What changes as it climbs is what it does next.
- **It is not Jo.** Jo is alive, lives elsewhere and has never seen the letter. Mara does not know it went unread.
- **Mara has said no to the reunion.**
- **A person's answer belongs to that person,** however the evening comes out.
- **The harm is small, ordinary and lasting,** and it is rare. Poverty is not the menace.
- **There is no cure.** Nothing switches the station off or drives it out. If the friends hold, it is still there and the work is still owed.
- **Only the friends say it out loud.** The rest of the Basin treats Channel 47 as a strange neighbor it has stopped asking about.
- **The far end is not happiness.** The station counts by the town, never by the person.
- **The open questions stay open.** See "Deliberately left open".
- **The time and place.** A declined farming and mining basin in the mid-2000s: landlines, answering machines, patchy cell signal, no social media.

"""

BIBLE_TONE = """### Tone

**Not every outcome should be dark.** Many should be benign or arguably good for someone, so the dark ones land. The top of the scale is one ordinary harm that lasts, and it is rare.

**Spread the weight.** Vee is the clearest example, so writers reach for her first. If she carries every dark beat, the story reads as a town picking on one teenager. The station's real subject is the whole town's habits, so its consequences should land on all of it.

| Who it lands on | The shape it takes |
| --- | --- |
| A young person | Something they enjoy becomes something owed |
| Working adults | Their own knowledge is overruled by the station's copy of it |
| Elders | A voice the town trusted is replaced by its recording, and the recording wins |
| People with something to say | Public voice gently crowded out, or put in someone's mouth |
| Families and congregations | A private moment made public, then argued over for a generation |
| Institutions | A station habit quietly becomes the way things are done |
| The friends themselves | The station learns them, and keeps them |

**By stage:**

| Stage | What the station is | How consequences feel |
| --- | --- | --- |
| A novelty | Welcome | Awkward, funny or warm. People are glad it's back |
| A habit | Part of the week | They sting. People check the station first; someone gets spoken for or seen when they didn't want to be |
| The first call | Who anyone calls first | Lasting and personal. The station speaks for people, and the uncanny starts to show |
| Indispensable | Unremarked | Nobody waits to be asked. “Where do you need me first?” |
| The second arc | Something that no longer has to ask | Lucky coincidences no one arranged, ending in a town arranged around the common good, whatever it costs any one person |

"""

CHAPTER_HEAD = """# The One Who Stayed — the card game chapter

**This chapter joins the Bellweather Basin setting to the card game.** The setting bible is true in every game and has no rules in it. Everything here is about how the card game shows it: who the two players are, what a point means, what the cards stand for, and how an evening at the table reads as a story. The Comprehensive Rulebook is the authority on how to play.

## What the setting becomes at the table

**Two players.** One player is the six friends and is called the Crew. The other runs Channel 47 and is called the World. The World player plays the whole station, not any single desk. Most of the people on the World's side of the table, its helpers and specialists, are townspeople who said yes.

**What a point is.** Each World point is the town saying, “Put 47 on. Let's have more of this.” Each Crew point is the town saying, “That's more like how it used to be.” Each World point is also more of the community becoming like the woman at the TV shop, which is why even a kind airing counts.

**The station's stages, counted.** The bible names the stages of the station's climb. The card game counts them with the World's score, and the game covers the first arc only.

| Stage in the bible | World points | When someone tells the Host no |
| --- | --- | --- |
| The return | Before play | |
| A novelty | 0 to 3 | It accepts graciously |
| A habit | 4 to 6 | It asks again, kindly, through someone else |
| The first call | 7 to 9 | It asks who else was there |
| Indispensable | 10 (a World win, the end of the game) | It no longer needs a yes |
| The second arc | 11 to 20 (backdrop, never played) | It doesn't ask |

The game stops at 10 because what comes after would be a different game. The codas read after a World win in the Comprehensive Rulebook are the first night of it. In the bible's local-desk notes, "early on", "in the middle" and "near the top" are low, middle and high World scores.

**How each side wins.** The Crew wins by reaching 10 first. In the bible's words the friends hold: they have done the station's work well enough that it leaves the work with them. The Handover in the Comprehensive Rulebook tells that story at the table. The World wins by reaching 10, and the station has the town.

**Programs.** The station's local jobs are the **program cards**. Up to five are on the board at once, each being prepared over several evenings. Both players can see which programs are coming next. The three bigger productions the station is saving (the reunion, Jo's farewell and payday) are the finales, face up beside the listings from the first evening. The World player can pull an ordinary production forward in the schedule. Each night the Crew player picks one program to visit and which friends go. The station's first small jobs for Mara are the three openers of Before the Schedule. The three finales and the three openers are the ones this game plays. In the setting they are three things that happened among others nobody listed.

**The Familiar mark.** The programs the station has promised to somebody carry the **Familiar** mark. The first time the Crew stops one, the World books a finale.

**The friends' cards.** Each friend's card rates two of the six capabilities.

| Friend | On the card |
| --- | --- |
| Mara | Signal 2, Memory 1 |
| Devon | Memory 2, Hands 1 |
| Nadia | Hands 2, Voice 1 |
| Heather | Wiring 2, Signal 1 |
| Sam | Voice 2, Privacy 1 |
| Travis | Privacy 2, Wiring 1 |

**What a bad night costs, in rules terms.** *Fatigue* is lost sleep. *Overrun* is the evening spilling into the day job. *Withdraw* is a friend who stays home for a week and doesn't say why.

**Which towns have cards.** The cards in this edition stay centered on Bellweather. Each of the other three towns is held for a later set of its own, with its local desk as that set's World fixture and its people as the cast.

"""

CHAPTER_EDITS = [
    ("## 6. How a program plays out\n", "## How a program plays out\n"),
    ('from "The Host and its desks" in section 2.', 'from "The Host and its desks" in the setting bible.'),
    ("Section 7 follows one future in which the station wins, and imagines how far it could go.",
     "The setting bible follows one future in which the station has the town, and imagines how far it could go."),
]


def apply(text, edits, where):
    for old, new in edits:
        if text.count(old) != 1:
            raise SystemExit(f"{where}: expected exactly one match, found {text.count(old)}: {old[:90]!r}")
        text = text.replace(old, new)
    return text


def main():
    parts = re.split(r"(?m)^(?=#{2,3} )", GUIDE.read_text())
    bible, card = [], []
    for part in parts:
        (card if part.split("\n", 1)[0].strip() in CARD_SECTIONS else bible).append(part)
    assert len(card) == len(CARD_SECTIONS), "a card-game section heading in the Lore Guide has changed"
    bible_text = apply("".join(bible), BIBLE_EDITS, "bible")
    marker = "### Deliberately left open\n"
    assert bible_text.count(marker) == 1
    bible_text = bible_text.replace(marker, BIBLE_KEEP + BIBLE_TONE + marker)
    chapter_text = CHAPTER_HEAD + apply("".join(card), CHAPTER_EDITS, "chapter")
    chapter_text = re.sub(r"(?m)^### ", "## ", chapter_text)                      # the chapter is flat: one level of headings
    chapter_text = chapter_text.replace("## Where most games start", "### Where most games start")
    for name in ("Evening one", "Evening two", "Evening three", "Evening four", "Where the seams show"):
        chapter_text = chapter_text.replace(f"## {name}", f"### {name}")
    BIBLE.parent.mkdir(parents=True, exist_ok=True)
    BIBLE.write_text(bible_text)
    CHAPTER.write_text(chapter_text)
    print(f"bible {len(bible_text.split())} words, chapter {len(chapter_text.split())} words")


if __name__ == "__main__":
    main()
