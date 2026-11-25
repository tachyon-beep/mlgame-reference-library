# One ice swap in two run phases

The prepared board has rezzed Eli 1.0 outside unrezzed Wraparound at R&D. The Runner has installed Surfer and Sipa, and Eli hosts Parasite with one virus counter. The Runner starts with four clicks and two credits. The Corp has no credits to rez Wraparound. R&D and its root are empty, so a successful run's breach can return without an access. The initial position supplies earlier installation, rez, deck and turn-begin history. It uses the historical card pool without tournament format restrictions. [Surfer](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/surfer.json) · [Sipa](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/sipa.json) · [Eli 1.0](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/eli_1_0.json) · [Wraparound](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/wraparound.json) · [Parasite](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/parasite.json)

The Runner pays for the basic run action, approaches Eli, and enters its encounter. During the paid window the Runner may spend two credits on Surfer and may lose clicks on Eli to break its subroutines. Either payment returns to that paid window after the corresponding option resolves. On the branch that fully breaks and passes Eli in the outer position, Sipa offers the optional swap before the ordinary Movement paid window. All swaps preserve both ice objects, the slots, the rez states, and the hosted Parasite with its virus counter. Its host remains Eli. The Runner's positioned view shows one rezzed Eli and one facedown card. [v26.03 §§6.2.6–7, 6.9.3–4, 8.8.3 and 9.2.7–8](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Branch | Runner position after the swap | Encounter and subsequent movement |
|---|---|---|
| Break one Eli subroutine, then use Surfer | Inner, with Eli | Keep the original encounter ID, original broken subroutine and its source, and current paid window. The remaining subroutine may be broken in that window. After passing inner Eli, continuing reaches the server without another ice approach. |
| Fully break outer Eli, then use Sipa on the pass | Outer, now occupied by Wraparound | The original pass is still a pass of Eli. Continuing approaches Eli in the inner slot, with a new encounter and both subroutines unbroken. The Runner can break at most one with the click left. |
| Decline both swaps | Outer, with Eli | Continuing after fully breaking and passing Eli approaches unrezzed Wraparound, then passes it without an encounter. |
| Use Sipa, then use Surfer in the second encounter | Outer, following Eli again | The second encounter stays open with its own subroutine state. Up to one break click is available, so an Eli subroutine can still end the run. |

Pass and jack-out are distinct from swap resolution. The model includes jack-out after Sipa and before the second approach, as well as encounter branches with a surviving end-the-run subroutine. An ordinary success, jack-out, or subroutine end returns the same run to the same basic action. Supply additional money, clicks, ice targets, or relevant checkpoint abilities to extend this bound. [Independent phase predictions](../protected/REDIRECTION-EXPECTATIONS.md)

## Replay and receipt

```sh
python spec/formal/ice-movement/check_ice_movement.py /path/to/recovered/spec /path/to/tla2tools.jar
```

The replay verifies the SHA-256 manifest and stages the unchanged recovered modules in a scratch directory. TLC build `bc1b506` checks one initial position, 425 states generated, 358 distinct states, depth 37, and an empty queue. The checks cover inventory, swap and encounter continuity, privacy of the facedown ice, caller binding, and eventual action return. Five intentional invariant failures witness the named trajectories. Three scratch mutations check leaving the Runner behind during the encounter swap, incorrectly following the passed ice during Movement, and clearing already broken subroutines during Surfer.

The English card text inputs are from publisher revision `92d6c9a4194844c77efdc3e1080ca7c76c23592b`. The exact blobs are `b9394b6d8a84334d73a60bd6d557f2e3bb218b3a` (Surfer), `e05a81c89b9ab8118af5e425c53fc3a3e6bd588a` (Sipa), `cde30467b7e43c96829ab1d6dfee0cbfbe5ac8ee` (Eli), `5719b9cb8c4cf5410e407411293ad77777d9d4b8` (Wraparound), and `68baef98bffcef5693b1050b29ce9ebccbf5272c` (Parasite).
