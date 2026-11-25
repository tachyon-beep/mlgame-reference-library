# Players, deck construction and starting play

The defender is the Corp and the attacker is the Runner. Each brings a deck and a separate identity.

[Preparation and card activity](CORE.md) · [Objects and control](CORE-OBJECTS.md) · [Targets and costs](CORE-PAYMENTS-AND-CHOICES.md) · [Publisher chapter 1](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=4)

## Players and supplies (§1.1)

**1.1.1** Assign one player to each role. An instruction addressed to the defender or attacker addresses that player.

**1.1.2** Check that each player has a legal deck, a separate matching identity, any outside cards their abilities use, and access to tokens.

**1.1.3** Use integers. Accept zero and negative values unless the rule for that quantity restricts them.

## Resolving conflicting or impossible instructions (§1.2)

**1.2.1** Apply the card's text where it directly conflicts with the general rule.

**1.2.2** A prohibition defeats an instruction to do the prohibited thing, even when an ability issues the instruction.

**1.2.3** Check the whole instruction qualified by “if able” before applying it. If any part is impossible, skip that instruction in full.

**1.2.4** Without “if able,” resolve every possible part of the instruction and skip each impossible part.

## Reading printed symbols (§1.3)

Cards and rules use the following official plaintext spellings for the printed symbols (§1.3.1).

| Symbol | Meaning | Rule |
|---|---|---|
| `{c}` | Credits. The numeral supplies the quantity. | 1.3.2 |
| `{click}` | Click. Two repeated symbols and `2{click}` both mean two clicks. | 1.3.3 |
| `{recurring}` | Recurring credits. The numeral gives the recurring amount (§1.10.5). | 1.3.4 |
| `{link}` | Link. Use the indicated quantity (§10.7). | 1.3.5 |
| `{MU}` | Memory. A numeral specifies that many memory units. | 1.3.6 |
| `{sub}` | One subroutine on ice, even if it contains several instructions. | 1.3.7 |
| `{trash}` | Trash the card bearing this symbol as a cost. | 1.3.8 |
| `{interrupt}` | Resolve immediately before what the ability interrupts (§9.9). | 1.3.9 |

## Build a legal deck (§1.4)

[Identity characteristics](CARD-PARTS.md)

**1.4.1 (a)** Use the deck's single identity to determine faction, minimum size, influence ceiling and any printed exceptions. Reject The Catalyst and The Syndicate under full deck construction. Their intended use is with their System Gateway starter decks.

**1.4.2** Accept a deck under this section only after it passes every applicable construction requirement.

**1.4.3 (a–b)** Compare the number of deck cards with the identity's minimum. Equality is sufficient. Exclude identities, player aids and cards supplied outside the deck when counting toward the minimum. Deck size has no general upper bound. Evaluate other size-dependent requirements at the actual size.

**1.4.4** Exclude identities, aids, opposite-side cards and any out-of-faction card lacking an influence cost.

**1.4.5 (a)** Charge neutral cards and cards of other factions against the identity's influence ceiling. Reject a total above it. Charge each copy separately. Two copies of a two-influence out-of-faction card use four influence.

**1.4.6 (a–d)** Count agenda points across the defender's actual deck.

| Cards in deck | Required agenda points |
|---|---|
| 40–44 | 18 or 19 |
| 45–49 | 20 or 21 |
| 50–54 | 22 or 23 |
| 55 or more | Start with 22 or 23, then add 2 for every complete five cards above 50. A 66-card deck requires 28 or 29. |

**1.4.7** Group copies by name. Enforce a maximum of three unless card text sets a different limit.

**1.4.8** For tournament legality, apply the event's identity and deck restrictions in addition to the construction rules.

## Bring cards from outside the deck (§1.5)

[Setup sequence](SETUP.md)

**1.5.1** Admit additional cards from outside the deck when an ability authorizes their use.

**1.5.2 (a–b)** Track which physical copy represents Jinteki Biotech or Méliès U. Copies with the same front can have different reverse abilities. Permit any number of Biotech copies alongside the deck. After setup the player may choose any owned copy for the whole game and place the others outside it. Permit any number of Méliès U copies. Start with one active copy. Each secret setting may keep it or choose an outside copy, obscuring the choice by shuffling if desired. Present the Méliès U: Only the Brightest side faceup and keep the other copies outside.

**1.5.3 (a–d)** Start Adam with three differently named directives installed. Treat those three as supplied separately from the deck. Require Adam to supply at least three different directive names outside the deck and permit additional directives. After identity reveal, Adam selects exactly three distinct directives to start installed. Leave the unused extra directives outside the game. Allow directives in Adam's deck as well. Exclude the starting extras when checking influence and the deck's per-name copy limits. Once play begins, apply ordinary installed-card movement to Adam's starting directives, including an effect that shuffles one into the stack.

**1.5.4 (a–d)** Rebirth and DJ Fenris can use identity cards other than the attacker's deckbuilding identity. Let the attacker supply any number of additional attacker identities in an outside pile they may inspect at any time. Resolve a reference to another attacker identity from the supplied pile. Return an identity leaving the play area to the outside pile. Check each extra identity against the tournament's rules for choosing an actual identity. On a switch to a double-sided identity, present its front faceup. When replacing a double-sided identity, present the replacement faceup whatever face the outgoing card showed.

## Set up the game (§1.6)

[Setup procedure](SETUP.md) · [First mandatory draw](OPENING-DRAW.md)

**1.6.1 (a–b)** Agree on sides. Each player shows their matching identity faceup in play, places the corresponding deck facedown and supplies the appropriate extras. Apply an identity's setup instruction at the step its text specifies, before normal card activation. Present the front face of a double-sided starting identity.

**1.6.2** Resolve identity setup or start-of-game decisions without their own specified setup step here, after presenting decks and identities. Resolve the defender's first if both qualify.

**1.6.3** Assemble the shared bank with all token types described in §1.9.

**1.6.4** Move five credits from the bank into each player's own pool.

**1.6.5** Have each player shuffle their deck before dealing the opening hands.

**1.6.6 (a)** Give each player the top five cards of their own deck as their starting hand. Offer the defender a mulligan first, then the attacker. A player taking it shuffles their entire first hand into their deck, draws a replacement starting hand and must keep it.

**1.6.7 (a)** Begin play with the defender's first turn. Resolve any defender identity instruction for before its first turn immediately before that turn, while the game has yet to start.

## Determine the winner (§1.7)

[Victory timing](VICTORY.md)

**1.7.1 (a)** End play when a player's win condition is met. If the two players would meet win conditions simultaneously, record a draw.

**1.7.2 (a–c)** Check each player's score route and their distinct role-specific win route. Award a win to either player at the checkpoint victory test (§10.3.1c) with seven or more agenda points in their score area. Count points regardless of how they entered the area. Award the defender a flatline immediately when suffered damage exceeds grip size, or when the attacker begins their discard step with a negative maximum hand size. Damage equal to grip size alone leaves the attacker alive. Award the attacker a win when a required defender draw finds R&D empty. Drawing the last available card successfully does not itself end play.

## Determine whether a card is active (§1.8)

[Card types](CARD-TYPES.md) · [Ability activity](ABILITIES.md)

**1.8.1** Recognize defender identities, agendas, assets, ice, operations and upgrades. Shuffle the deck cards into the defender's starting deck and keep the identity separate.

**1.8.2** Recognize attacker identities, events, hardware, programs and resources. Shuffle the deck cards into the stack and keep the identity separate.

**1.8.3 (a–d)** Allow an active card to affect play through its abilities. Treat faceup installed attacker cards, rezzed installed defender cards, events and operations in play, defender-scored agendas and the identities as active during play. By default, activating an attacker card is part of playing or installing it. By default, defender installations start unrezzed and inactive. Activate assets, ice and upgrades on rez, agendas on scoring, and operations during play. Activate identities when the game begins. Prior setup instructions use their specific exception.

**1.8.4 (a–b)** Suppress an inactive card's ordinary abilities and effects. Check for an explicit inactive-card exception before using an ability. Treat cards in either hand, deck or discard, in the attacker's score area, set aside, removed from the game or facedown in play as inactive. Inactivity normally preserves printed characteristics. Apply §8.1.4's special treatment to facedown installed attacker cards.

**1.8.5** To draw, transfer the indicated number from the top of the player's deck to their hand under §8.4.

**1.8.6** Ordinarily an ability follows its source card's active status. Check the exceptions in §9.1.8 when its source is inactive.

**1.8.7** When an ability changes a card's type or makes it a counter, adjudicate the converted object under §§10.1.3–10.1.4.
