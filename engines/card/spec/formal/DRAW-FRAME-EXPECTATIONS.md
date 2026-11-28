# When two draws are unfinished

**Two draws by the same player can overlap.** Political Dealings can install a drawn agenda while its batch is set aside. Installing it in a new remote can trigger Near-Earth Hub to draw again. Both draws use the shared set-aside zone. Each finishes with the cards remaining in its own group (§§4.8.1, 4.8.7, 8.4.2–5). [v26.03 comprehensive rules](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Pinned English card corpus](https://github.com/Null-Signal-Games/netrunner-cards-json/tree/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards)

## A playable 3+1 draw

Near-Earth Hub has Political Dealings rezzed in an existing remote from a previous turn. The defender has completed the mandatory draw, has created no remote this turn and plays Anonymous Tip. Give R&D four cards, from top down: Project Beale, Hedge Fund, Beanstalk Royalties, and a second Hedge Fund. No other draw modifiers or relevant triggers apply.

| Timing | Expected state and observable choice |
|---|---|
| Anonymous Tip, §8.4.5a | Stage the top three facedown as one unordered group. The defender can inspect them. The fourth remains in R&D. |
| Outer checkpoint, §§8.4.2a, 8.4.5b | Political Dealings can see Project Beale and permits revealing and installing it. Choose a new remote. Beale leaves the group, and the two operations stay aside (§8.4.3a). Reveal establishes the attacker’s knowledge of this particular install. |
| §8.5.16d–f and ensuing reaction | Installation’s cost-paid checkpoint precedes creation. Create the remote at step e and complete installation. Its creation meets Near-Earth Hub’s first-remote condition. Resolve that mandatory draw while the original checkpoint still has control. |
| Child draw, §8.4.5a–c | The final Hedge Fund forms a separate one-card group. At the child checkpoint R&D is empty, three operations are staged, and none of those three has entered HQ. The child finishes by moving its one operation to HQ. Two remain aside. Equal titles do not make the two Hedge Funds interchangeable. |
| Outer return, §8.4.5c | Add the other two operations to HQ. Beale stays installed. The complete trace gains three cards in HQ and one installed agenda. Emptying R&D with the authorized fourth draw is legal. |

Declining Political Dealings instead adds all three original cards to HQ, leaves one in R&D and creates no server. Installing Beale in an eligible existing remote also produces no identity draw. With only the original three cards in R&D, choosing the new remote instead requires drawing from an empty R&D and immediately loses the game under §1.7. Finalizing the suspended outer batch after that loss is an observable error.

## Changing the contents of one unfinished draw

Section 8.4.3 gives a separate printed example. Daily Business Show increases the mandatory draw to two. Raman Rai swaps the drawn Enigma with Tollbooth in Archives, revealing both and paying its click loss. Tollbooth joins the same draw group and becomes eligible for Daily Business Show’s bottom-of-R&D choice. Choose it. The defender receives Wraparound alone. Enigma stays in Archives. Section 8.8.4d assigns the incoming card to the specific affected group. It does not add it to every open draw by its new controller. This example exercises changed membership without a child draw. [v26.03 §§8.4.3, 8.8.4d](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Visibility and proof boundaries

The drawing controller may inspect the staged cards (§8.4.5a). Draw-triggered abilities see them under §8.4.2a. Other abilities observe movement under §§4.8.3 and 8.4.2b. An opponent may know a previously revealed identity. The controller may rearrange each facedown group freely, so the referee cannot expose a hidden correspondence by preserving deck indices in the opponent’s observation (§4.8.7). Check the public observations of two traces that exchange the hidden child and outer operations while keeping the public reveals, group sizes, hand sizes and actions identical.

For a stateful test, assert the exact owning group before and after the child completes. Checking only the final HQ multiset misses an implementation that clears all three operations into HQ at the child return. An owner-indexed buffer also fails because both groups belong to the defender. Check the first remote marker before allowing another identity reaction. A simultaneous two-player draw under §8.4.4 stages both players’ draws and collects their triggers in one reaction window. The nested 3+1 trace establishes neither that simultaneous procedure nor an arbitrary bound on nesting depth. No implementation or model-check result is claimed here.
