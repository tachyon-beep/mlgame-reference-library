# Sentence First: design notes

**Status:** working draft, 27 November 2026. Exploratory. Nothing here has been played.

This is a fresh design for the Alice game on the shared engine, written for Wonderland and not translated from another game's cards. It takes what worked from [Before the Verdict](../before-the-verdict.md) and replaces what that draft could not fix without leaving its brief. The engine reference is [ENGINE-TERMS.md](../../../constructed-games/ENGINE-TERMS.md) and the *The One Who Stayed* r13 rulebook. Nothing here asks for an engine change. One piece depends on the `FINALE` term, which is on the unmerged `rc2` branch.

**Source.** Carroll's *Alice's Adventures in Wonderland* (1865) only, with Tenniel. Quotation marks mark Carroll's words. Nothing comes from *Through the Looking-Glass* or from any later adaptation.

---

## Pass 1: the concept

### What the game is about

**Alice keeping her head.** The Queen wants it off. Everybody else in Wonderland wants her to give it up a little at a time: to agree that the rule was always the rule, that the lesson goes the way they recite it, that she is a serpent, or Mary Ann, or late. Carroll's Alice begins the book nodding along and ends it saying "Who cares for you? You're nothing but a pack of cards!" The game is the distance between those two Alices.

That reading gives each seat something to want every turn.

- **Alice** wants to get through each encounter as herself. A clean finish means she understood the place and had the last word. A grudging finish means she got out by letting some nonsense stand.
- **Wonderland** does not want to hurt her. It wants her to stay, and it gets there by procedure, manners and lessons. Each piece of nonsense she lets pass is a point. Each trouble left alone ends with the Queen passing sentence on somebody, which is also a point. "They never executes nobody, you know." The sentences are about who gets to say what is true.

At 10 points for Alice she is full size, says what the court is, and wakes on the bank. At 10 for Wonderland the sentence is read, nobody is executed, and there is a place laid for her at the tea-table. She has always sat there. That ending should leave a small chill and nothing worse.

### Why the engine fits

The engine has a small named side with one outing a night, and a patient side whose problems worsen by themselves. Wonderland is patient by nature and Alice is always one girl in the wrong place. Three engine pieces fit better here than they do in the games they came from:

| Engine piece | Here | Why it fits |
|---|---|---|
| Concede a clause; the job becomes a Salvage | **Let It Pass**; she **Muddled Through** | Early-book Alice. She says "I suppose so" to get on, Wonderland keeps the point, and she earns nothing for the door |
| Seal: close a route for good, a clean win pays 1 more | **Invent a Rule** | "Rule Forty-two." "That's not a regular rule: you invented it just now." Catching the court at it is worth more |
| A power breaks at Strain 3 and its problem goes back a step | **Tantrum** | Everyone in Wonderland has one. Provoking it buys time; finding the soft spot does not |

### Problem one: a single heroine and a six-seat ring

The engine wants six crew in a ring, each strong in one capability and able in the next, and it sends one to three of them out each night. The book has one protagonist and nobody reliably on her side.

**Recommendation: the six crew are six Alices.** Carroll wrote the licence for it in chapter I: "this curious child was very fond of pretending to be two people." Shrunk in the hall she thinks, "it's no use now … to pretend to be two people! Why, there's hardly enough of me left to make one respectable person!" She scolds herself, advises herself and argues with herself throughout. A party of one, two or three is Alice being one, two or three people about it.

| Alice | Strong | Able | From the book |
|---|---|---|---|
| **Alice, Ten Inches High** | Small 2 | Curiosity 1 | The size that fits the little door |
| **Curious Alice** | Curiosity 2 | Lessons 1 | "burning with curiosity" |
| **Alice at Her Lessons** | Lessons 2 | Tall 1 | Reciting, sums, geography. Lessons are what grown-ups have |
| **Alice, Nine Feet High** | Tall 2 | Nerve 1 | The size that fills the Rabbit's house |
| **Alice Out of Patience** | Nerve 2 | Manners 1 | "Stuff and nonsense!" |
| **Polite Alice** | Manners 2 | Small 1 | "If you please, sir". Politeness is making yourself small |

What this buys:

- Every night is about Alice. The older draft's "Alice can stay on the bank" problem is gone.
- Flustered reads properly. One side of her has lost its composure and the others carry on.
- Choosing a party is a character choice: who does she need to be for the Duchess?

What it costs, and how the cost is paid back:

- **Companions lose their seats.** The Dodo, the Gryphon, the Mouse, the Cat and the Hatter are no longer crew with stakes of their own. They come back through the engine's holdings. Getting cleanly through a door can win a **Place** (a place at the tea-table, the Gryphon's rock), and a Place lets Alice Call On that friend as a helper for a night. Friends are then earned in play, which is closer to the book than starting with a loyal party of five. The doors themselves still carry the stakes: the Hatter's watch still needs mending.
- **Two sizes go through one door together.** It is a dream, and the text has her being two people. If it reads oddly at the table, the two size Alices can be renamed for moods without touching a number.

The alternative is the companion cast from *Before the Verdict*. It keeps five well-loved faces on the crew sheet. It leaves Alice optional and puts the Hatter, who is rude to her for a whole chapter, on her side from the start.

### Problem two: size

**Recommendation: Tall and Small are two of the six capabilities, opposite each other on the ring.** The six are Small, Curiosity, Lessons, Tall, Nerve and Manners. A door's requirement reads as the book does: you must be Small 2 to get through, Tall 2 to reach.

No size state is tracked. The puzzle falls out of the ring. Neighbours can double up on one requirement, but Tall and Small sit three seats apart, so no one Alice has both and no pair of neighbours covers both well. A door that asks for both (reach the key on the glass table and fit through the door) needs a wide party or something in her pocket. That is chapter I, produced by card data.

Pocket things do the rest. A cake marked "EAT ME" is Tall 2 and a bottle marked "DRINK ME" is Small 2, each Once Only because she eats it. A piece of the mushroom is Tall 1 or Small 1 and is kept, because she learns to nibble carefully. The Rabbit's fan is Small 2.

### Problem three: the Queen should be on the table

In the older draft the Queen was a token that turned up at one case and left after one objection.

**Recommendation: the Queen of Hearts is the piece that starts in play**, in the seat the engine already has for a seed fixture. She is a Personage with a Temper track, so:

- She is at one door at a time and the table always knows which. When her door leaves she goes off-stage, and at the next recovery Wonderland sends her procession to another.
- Her objection is the loudest on the board ("Off with her head!", Shouting).
- Her Pet Peeve is Alice turning up at her door at all. Three visits and she has a tantrum, which sets that door back a step. The King's soothing ("Consider, my dear: she is only a child!") is the World's Soothe action.
- Doors that are the Queen's own business carry a **♥** in the header. This is the engine's signature tag. The mark has no rule; a few cards say "at a ♥ door". Nothing counts hearts.

The cap on sentences per Prize-Giving stays as the Queen's patience.

### Problem four: the Trial has to happen

The book ends in a courtroom. In a shuffled pool the courtroom cards can be among the ones put away unseen. The older draft's answer was to call whatever the last scoring was "the Trial", which means nobody plays it.

**Recommendation: use the finale rule as it stands on `rc2`, with the Trial as the finale.** Three Trial doors sit face up beside the hall from setup: *Who Stole the Tarts?*, *Alice's Evidence* and *Sentence First*. The first time Alice finishes a ♥ door, cleanly or not, the White Rabbit blows three blasts and Wonderland picks which Trial is called; the other two leave the game. It comes in at the first empty place from the third morning. If no Trial has been called by the fifth morning, it begins anyway.

The backstop is the book's version. Alice is on the shore listening to the Mock Turtle when a cry of "The trial's beginning!" comes from the distance and the Gryphon runs her off to it. The early trigger is ours: cross the Queen at her own business and she brings it forward.

The Trial's last stage should want her tall. In the book she starts growing in the courtroom and is full size when she says the line.

This is a better fit than the same rule in the station game, where it had to be justified. It does make this game depend on a term that is not on `main` yet.

### Vocabulary: doors, not cases

*Before the Verdict* called every problem card a case on the Queen's docket. That gave good names to the odd corners of the rules but made the Pool of Tears a legal matter, and with a real Trial card it would make the whole game a courtroom before the courtroom arrives.

This draft uses the hall of doors. A problem card is a **Door**. The row of them waiting is **the Hall**. Each evening Alice chooses a door and goes through. Behind each door is a place where something is going wrong, and if nobody sorts it out it ends the way everything in Wonderland ends: the Queen arrives and passes **Sentence**. Court language is kept for the Queen's side and for the Trial.

Names are free under the engine's rules, so this can be swapped back at no cost if the court vocabulary is preferred.

### What makes it fun (the claim to test)

1. **Who do I need to be tonight?** Party choice is a question about Alice.
2. **The size bind.** Tall and Small pull the party apart. The pocket is how you cheat it.
3. **Nod along or say so.** Letting it pass is fast and feeds Wonderland. Saying so is slow and may not finish.
4. **Provoke or charm.** Every Personage can be pushed into a tantrum or won over.
5. **The Trial is coming and you can call it early.** Finishing a ♥ door is good now and starts the clock on the ending.
