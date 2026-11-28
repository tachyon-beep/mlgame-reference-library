# Draw frames

`DrawFrameStore` tracks deck, hand and set-aside incarnations in one physical inventory. Each draw records its participants, effective counts, initial drawing events, parent and caller. The stack determines which frame can return. Each card leaving set-aside renews its object identity and enters its physical owner's hand. Finishing a child releases only its own group's current members. The parent group may have changed since its original draw. [Comprehensive Rules v26.03, §§4.8 and 8.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Independent expectations](../DRAW-FRAME-EXPECTATIONS.md)

## Checked behaviors

| Model | Entry and coverage | Distinct states | Depth |
|---|---|---:|---:|
| `DrawFramesMC` | Admit the ordinary physical decks, deal the opening hands, complete the Corp mandatory draw, and pay and resolve a Corp basic credit action. A supplied completion reaction then exercises all nine simultaneous count pairs in `0..2 × 0..2`, an ordinary same-owner 2+1 nesting, and a nested Corp draw with a partial shortage. | 194 | 48 |
| `PrintedDrawMC` | A supplied Corp action position has an active Near-Earth Hub, a rezzed Political Dealings, one other remote protected by ice, and Anonymous Tip in HQ. Spend the basic play click, process the paid zero-credit play and stage three distinct cards. Explore decline, installation into the existing target, and installation into a new remote. | 168 | 21 |
| `DrawExampleMC` | The supplied §8.4.3b board includes rezzed Daily Business Show and Raman Rai. Increase the mandatory draw to two, exercise Raman Rai's click loss and reveal/swap or decline it, then bottom either current group member. | 23 | 10 |

The printed new-remote branch with four cards left in R&D checks the two outer operations stay aside through Near-Earth Hub's child checkpoint and hand transfer. In the reference order, the exact fourth card is a second physical Hedge Fund. The legal draw empties R&D and returns the child operation before the other two operations reach HQ. The installed agenda remains facedown and known to the Runner through Political Dealings' reveal. Anonymous Tip ends in Archives only after the outer draw returns to its original play and action. The paired exact order exchanges the hidden Beanstalk Royalties and second Hedge Fund between the outer and child groups. Both orders execute independently, and the observer invariant compares snapshots under that same exchange. The Corp's staged-card observations differ while the Runner's group counts, hand and deck counts, reveal, and remote/action observations agree. [Near-Earth Hub and Anonymous Tip](https://www.fantasyflightgames.com/en/ffg_blog/23646/original_content) · [Political Dealings official text](https://nullsignal.games/wp-content/uploads/2021/08/NISEI-Card-Updates-v1.0.pdf) · [Pinned card corpus](https://github.com/Null-Signal-Games/netrunner-cards-json/tree/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards)

With only three cards left, the first new remote and installed agenda persist through the loss. The pending Near-Earth Hub draw has no available card. The outer pair stays aside, neither draw returns, and neither the play nor action completes. The printed decline and existing-target branches never demand the fourth card. The separate prior-first-remote control allows the later new install while suppressing another Near-Earth Hub draw.

The swap example checks that exposing Enigma and Tollbooth authorizes the faceup Archives arrival, gives Tollbooth the affected draw's transit, and makes Tollbooth a legal bottom choice for Daily Business Show. The reference branch leaves Wraparound alone in HQ. The alternate records Tollbooth in HQ when Wraparound goes to the bottom. The Runner sees the public reveal without access to the subsequent facedown set-aside group. [Comprehensive Rules v26.03, §§8.4.3 and 8.8.4d](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Raman Rai official text](https://nullsignal.games/wp-content/uploads/2021/09/NISEI-Card-Updates-v1.1.pdf)

## Scope and recovery boundaries

The printed fixtures begin at supplied table positions. They check the named card effects from that position and leave earlier play, admission, and asset rezzes outside their horizon. The Political Dealings menu exercises the existing remote that can receive Beale without removing a card. Replacement of an existing root asset is outside this bound. The supplied simultaneous reaction specifies its own count menus and caller, and the two printed fixtures use fixed, otherwise quiet checkpoint inputs. These executables bound nesting to one child and use a local first-remote trigger based on the installed server's actual creation event and turn marker. One draw transfer uses a deterministic order of fresh incarnation IDs to store the contents of a hand for TLC. No opponent projection uses that ordering.

Section8's ordinary begin relation rejects the Corp shortage, and the store records available-card partial performance and terminal priority with no draw occurrence. This follows the earlier independent shortage oracle. The hand return and explicit bottom transfer adapt Section8's legacy hidden orientation `Down`; the live hand and deck store use `None`. [Opening draw comparison](../opening/README.md) · [Shared contracts](../SHARED-CONTRACTS.md)

## Replay

Run from the repository root with Python 3, Java and the pinned TLC jar.

```sh
python spec/formal/draw-frames/check_draw_frames.py /path/to/recovered/spec /path/to/tla2tools.jar
```

`inputs.sha256` binds the three models, common store, configurations, checked prerequisite modules, and the TLC jar with SHA-256. The replay checks every digest and copies all inputs into an isolated temporary directory. It uses TLC build `bc1b506`, two workers, seed 1, fingerprint index 0, a 1 GiB heap and a 16 MiB JVM stack. All three baselines check safety and return-or-terminal liveness. Thirteen intentional invariant failures witness the occupied outcomes, including the simultaneous zero/zero case.

| Scratch mutation | Expected observation |
|---|---|
| Return drawn cards under their retired incarnation IDs | Recovered freshness guard blocks the transition and TLC finds a deadlock. |
| Route returned Corp cards to the Runner hand | `DrawInventory` detects the foreign recipient. |
| Remove the available terminal prefix after the shortage move | `DrawInventory` detects missing physical cards. |
| Clear the outer set-aside transit while transferring the printed child | `PrintedInventory` detects orphan staged objects. |
| Qualify Near-Earth Hub on a later remote of the same turn | `PrintedResults` rejects the extra child. |
