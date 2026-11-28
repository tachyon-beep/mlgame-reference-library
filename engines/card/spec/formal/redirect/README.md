# Proprionegation redirects an active protected run

The model executes the existing Eli 1.0 fixture from admission and ordinary turn handoff through installation, run initiation, approach, rez and encounter. It forks in the first unbroken Eli encounter window or in the movement window after the Runner legally breaks both subroutines and passes Eli. At the fork it supplies a previously scored Proprionegation with one hosted agenda counter. The destination is either Archives with a rezzed Ice Wall or empty Archives. The empty destination is exercised from the encounter fork. [Protected model](../protected/EliRunMC.tla) · [Independent expectations](../protected/REDIRECTION-EXPECTATIONS.md) · [Proprionegation](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/proprionegation.json) · [Eli 1.0](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/eli_1_0.json) · [Ice Wall](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ice_wall.json)

The Corp can pass or spend the hosted counter on Proprionegation. Spending it returns the token to the bank. After the cost checkpoint, the printed directive changes the attacked server and position immediately. The old step and phase ID remain active while the option returns and its paid window closes. The old phase ends once, then the post-phase checkpoint runs before the destination phase begins. The ability is absent from later menus after its counter was spent. The fresh phase keeps the original run ID and action caller. [Comprehensive Rules v26.03, §§4.7, 6.1.3d, 6.2.8b, 9.2 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Fork | Redirect | Corp passes |
| --- | --- | --- |
| Encounter, Runner has 3 clicks | No Eli subroutine resolves. No Eli pass is recorded. Archives begins Approach if occupied and Movement with no position if empty. | The first unbroken Eli subroutine ends the run. The hosted counter is still present. |
| Movement, Runner has 1 click | Preserve the earlier Eli pass and the associated pass-all event. Archives begins Approach after the old window and its checkpoint. | The Runner reaches the usual old Movement jack-out decision. The hosted counter is still present. |

The early-commit control enters the destination phase while the source ability is returning into its still-open paid window. The checker rejects the new phase before any old phase-end event or checkpoint.

## Bounds and reproduction

The connected prefix is one ordinary funded, zero-delay Eli run. The redirect forks attach the scored agenda, its counter, and the optional Archives ice to the live state. The fixture supplies those objects' scoring, installation and rez histories. It models empty cost reactions and advances the normal phase-end checkpoint cursor through all twelve stages without discovering checkpoint reactions. After the redirect, the paid window exercises priority reception and passes, and the destination exercises only its beginning. Later ice resolution, access, retargeting and forced encounters are outside the check.

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| ProprionegationMC | 0 | 375 | 350 | 0 | 166 |
| EarlyCommit | 12 | 195 | 187 | 9 | 132 |

Copy the modules named in the [receipt](receipt.json), plus either configuration, into a clean directory. Run the receipt command with the selected configuration. The receipt includes six reachability witnesses, the control trace boundary, raw log hashes and pinned source hashes.
