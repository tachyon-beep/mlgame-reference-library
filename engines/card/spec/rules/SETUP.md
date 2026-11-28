# Setting up a reference game

*ML Game Reference Library · NSG reference v26.03 · SETUP*

Two people play, one as the **defender** and one as the **attacker**. Each brings an identity for their side, its legal deck and any extra cards their abilities use. Both need access to a shared supply of counters. The defender takes the first turn. This chapter uses the v26.03 reference rules. Game quantities are whole numbers and may be positive, zero or negative unless a particular rule limits them.

## Before sitting down

**SETUP-01 · Equipment and deck legality** (§§1.1 and 1.4).

Choose one deckbuilding identity per player. Its front gives the deck's faction, minimum size and influence limit. Apply its printed deckbuilding exceptions. Starter-only identities can be used with their designated introductory decks and are ineligible under full deck construction. For a tournament, apply the event's additional restrictions on decks and identities.

1. Count the cards going into the shuffled deck. Set identities, player aids and separately supplied extra cards aside. The deck must reach its identity's minimum size and may exceed it by any amount.
2. Use only deck cards for the player's side. Count copies by card name, across printings. The normal limit is three of a name. Apply a card's own limit where specified.
3. Count every neutral card and every card of another faction as out of faction. Each such card must have an influence cost. Add that cost once per copy and keep the total at or below the identity's influence limit. Two copies costing two influence each use four influence. A printed cost of zero contributes zero. An absent cost makes an out-of-faction card ineligible unless a printed exception admits it. For a defender alliance card, check its printed condition against the completed deck. Count zero influence if the condition holds, otherwise count its printed cost (§2.14.3).
4. In the defender's deck, add the printed point values of all objective cards. Use the **actual** deck size in the table. Both numbers in each range are legal.

| Defender's deck size | Required objective points |
|---|---|
| 40–44 | 18–19 |
| 45–49 | 20–21 |
| 50–54 | 22–23 |
| 55 and up | Start with 22–23 and add two to both ends for each full five cards above 50. |

For example, increasing a 49-card deck to 50 raises its minimum from 20 points to 22. At 66 cards, three complete groups above 50 raise the range to 28–29. The general reference table starts at 40 cards.

A neutral identity can have a printed infinity symbol for its influence limit. This permits any total influence. For example, one neutral defender identity limits its deck to one copy of each name and expressly permits up to two different objectives from each defender faction. Those restrictions and the normal total objective points still apply. [Ampère card record](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ampere_cybernetics_for_anyone.json) · [Printed symbol and source discrepancy, F-015](../coverage/UPSTREAM-FEEDBACK.md#f-015--neutral-identities-and-an-unbounded-influence-limit)

## At the table

**SETUP-02 · Opening sequence** (§1.6). Each decision belongs to the seat named in its step.

1. **Show identities.** Agree on sides. Each player places their identity faceup in the play area, presents their matching deck facedown and supplies the appropriate extras. Show the front of a double-sided identity. Each deck remains in its owner's play space as a separate pile.
2. **Make setup choices.** Follow each identity's setup instruction at the step it specifies, even though ordinary card abilities become active only when the game begins. Make any setup or start-of-game choices without a specified step here. If both players have such instructions, the defender completes theirs first. For the directive attacker, install the three chosen directives now. See SETUP-03.
3. **Prepare the bank.** Gather markers for credits, actions, tags, bad publicity, core damage, advancement, virus, power, objective and condition counters. Both seats may use the bank when instructed. Substitute markers if a type runs short. Each player now moves five credits from the bank to their own visible pool.
4. **Deal.** Each player shuffles their own deck, then draws the top five cards into their own hand. Each player may inspect their hand. Both can count either hand or deck. Keep the hand faces private and the remaining deck order concealed.
5. **Offer one redraw per player.** The defender decides first whether to keep or replace their hand. To replace it, shuffle the entire hand back into the remaining deck and draw a fresh starting hand. The replacement is final. Once the defender finishes, the attacker makes the same independent decision. Each player sees whether the other kept or redrew.
6. **Hand off to the first turn.** Resolve any defender instruction due immediately before their first turn, after the redraws and before the game starts. The fixed-reverse defender may choose their copy now (SETUP-04). Then start the game and give the defender the opening draw phase. The first regular turn draw belongs to that phase. The defender first gains their action allotment (normally three), opens the initial paid-ability window, refills recurring credits and reaches the formal turn beginning. After resolving turn-begin effects, perform the mandatory draw.

## When an identity uses extra cards

An ability can give a player access to specific cards brought separately. Keep track of which physical copy is in play, including which reverse belongs to a double-sided copy.

**SETUP-03 · Three starting directives** (§1.5.3). The attacker brings at least three differently named cards with the directive subtype and may bring more. After both identities are shown, choose exactly three different names from those extras and place the chosen cards faceup, installed in the attacker's play area. Leave every unused extra outside the game. These cards use none of the deck's size, influence or copy allowance. The deck can independently contain legal copies of the same directives. Once the game begins the three are ordinary installed cards. For instance, an effect that shuffles one into its owner's deck moves that physical card into the deck.

**SETUP-04 · Defender with a fixed choice of reverse** (§§1.5.2a and 1.6.7a). Bring any number of copies of this identity, whose fronts agree and whose reverses can differ. Immediately before the first turn, the defender may choose any owned copy they brought, including the one already shown. Use that copy for the duration of play and leave every other copy outside the game. Begin with the common front faceup.

**SETUP-05 · Defender with a repeatable secret choice of reverse** (§1.5.2b). Bring any number of copies of this identity. At the start of the game one copy shows the common front in play and every other copy is outside the game. The first ability on that front triggers when the **defender's discard phase ends**. Ordinarily its first opportunity is at the end of the defender's first turn. Whenever that ability resolves, the defender secretly chooses the current copy or any supplied outside copy of the same identity. They may mix the current copy with the others to conceal whether they kept it. Place the chosen copy common front up, with all others outside the game. The attacker sees the front and learns neither the chosen reverse nor whether a switch occurred from the secret choice. A later effect that flips the identity shows its actual reverse to both players.

**SETUP-06 · Attacker using other identities during play** (§1.5.4). For an ability that refers to an attacker identity other than the current one, the attacker may supply any number of extra attacker identities in an outside pile they may inspect at any time. Choose from that pile subject to the resolving card's restrictions. Return an identity leaving the play area to the outside pile. On switching to a double-sided identity, show its front. On switching away from one, show the incoming identity faceup regardless of which face was showing previously. In a tournament, each supplied identity must be legal to select as the player's actual identity.

## Three table examples

| Starting position | Choices and visible result |
|---|---|
| **Ordinary redraw.** Ordinary identities, legal 45-card decks, no setup modifiers | Both draw five. The defender keeps. The attacker shuffles all five back and draws five. Each knows their own cards. Both see five credits and five cards per seat, 40 cards in each deck, and the attacker's redraw. The defender opens the first turn. With no intervening effects, its mandatory draw gives the defender six cards and leaves 39 in their deck. |
| **Three directives.** Directive attacker supplies five extras (A, A, B, C, D) and has three more copies of A in the deck | On seeing both identities, the attacker installs A, C and D. The defender can read those three before either opening hand is dealt. The second extra A and B stay outside. The three deck copies of A are shuffled normally. Both draw five. The defender keeps, then the attacker keeps. Each has 40 cards left in their 45-card deck at handoff. If the supplied names had instead been A, A and B, the attacker would need to supply a third distinct name before starting. |
| **Hidden reverse.** Secret-choice defender supplies common-front copies with hand, deck and discard reverses | Begin with one common front showing and two copies outside. Deal, resolve redraws and begin the defender's turn with that same front showing. At the defender's discard-phase end, secretly keep the hand reverse or switch to the deck reverse, assuming the hand reverse was initially in play. The discard reverse is also legal. In all three outcomes the attacker sees the same front. With just one supplied copy, the ability still resolves and that copy stays in play. |

## Source key

The defender and attacker correspond to the source's Corp and Runner. Objectives are agendas, action counters are clicks, and the three reverses in the final example correspond to HQ, R&D and Archives. The two starter-only identities are The Syndicate and The Catalyst. The two extra-identity effects on the attacker side are Rebirth and DJ Fenris. [Comprehensive Rules v26.03, §§1.1, 1.4–1.6, 1.9, 3.1, 4.2–4.3 and 5.6](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Clause crosswalk](../coverage/GAME-CONCEPTS.md)

In the directive example, A is Always Be Running, B is Neutralize All Threats, C is Safety First and D is Find the Truth. The three identity procedures come from Adam, Jinteki Biotech and Méliès U respectively. The last two have different choice times even when their fronts and reverses are represented by the same kind of physical component. [Starting directives](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/adam_compulsive_hacker.json) · [Fixed reverse](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/jinteki_biotech_life_imagined.json) · [Repeatable secret choice](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/melies_u_only_the_brightest.json)

Continue from the handoff with [Playing the defender’s opening draw phase](OPENING-DRAW.md).

**Starting cards during play (§1.5.3d).** Suppose three resources came from outside the deck and began the game installed. Later, an agenda asks the attacker to shuffle two installed cards into their deck to steal it. Any two of those three may pay that cost. The chosen physical copies enter the deck. Unused extra copies outside the game cannot pay, even when they share a name with an installed resource.
