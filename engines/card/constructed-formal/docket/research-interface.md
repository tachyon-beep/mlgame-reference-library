# Docket referee and agent interface, working draft

A reference match has three readers. The trusted referee needs the entire state to decide a move. Each seat receives its own observation history and legal choices. A researcher replaying a disputed decision needs the edition, the actual inputs and the public and seat-specific outputs at that decision. The bounded attempt implements the audit example below. The whole-match interface is a design for the next increments.

## State the referee must retain

| Record | Fields and lifetime |
|---|---|
| Match | Engine and game-data versions and hashes, scenario, agreed variants, roles, current cycle or prologue round, phase, active decision, score for each role, terminal reason and winner or draw. |
| Places and objects | Private instance handle, definition, card or token, owner and controller, location and entry source. Keep ordered decks, hands, public discards, separate set-aside, ordered queue, finale row, board in creation order, base, reserve and resolved problems with departure reasons. Destroy departed tokens. |
| Board | For each problem keep position, current panel, seals, hold flag, intel, attached pieces and Plans. Keep the roster, setup choices, prepared Plan marker, amount paid, current binding, Rerun state and source-specific history. Reclaim and re-placement preserve the knowledge required by HI-04. |
| Resources and uses | Supplies, effort available and reserved, responses, preparation actions and passes, ticks, Strain, Fatigue, Stun, broken status, item readiness, operation uses, cycle Drive marks and Steer allowance. Separate reset boundaries prevent an attempt from resetting a cycle mark. |
| Operation and attempt | Target, party and kit, current stage, earlier concessions, stage or anchor, declared route and leader, pending intervention, named targets, Reply and external reservation, frozen costs and sources, events in order, waiting rewinds, and pieces consumed at close. |
| Settlement and refresh | Capture outcomes, awards and rewards at step 2. Retain pending income, flipped holds, departing group, survivors, recovery due, unbound Plans and finale trigger, booking and entry status until their consuming step. |
| Knowledge and pending input | Public marker IDs independent of secret definitions, known identities, private hands, seat-specific disclosures, sealed choices and their release condition. Record the input and visible output for each seat at every decision. |

## Decisions and transitions

Each referee call has one of four types. A **decision** returns its owner, window, observation and legal menu. The owner selects a menu entry and supplies its typed parameters. An **automatic** instruction records its events and compulsory consequences before yielding another choice. A **chance** instruction records its outcome domain, declared distribution and realised outcome. A **terminal** result carries scores, reason and winner or draw. Whole-match concession is a seat decision available throughout play under OB-01. It requires its own terminating transition when the attempt is composed with the match.

The attempt model takes one public declaration as given and offers the following decisions. Invocation records, payment, Drive resolution, checks with no gaps, cleanup and any waiting rewind are automatic. Choosing sources in step 5 is atomic. A user interface may collect fields in several screens, but another role sees the paid package only when it is committed.

| Window | Owner and input | Result |
|---|---|---|
| Declare | Solver selects the fixed stage, route and leader | Spend tick and reserve effort. |
| Intervention | Setter passes or invokes one eligible prepaid Plan | Pay response and reveal on invocation. Resolve the local power's qualifying Drive before yielding. |
| Reply | Solver passes, gives, satisfies, or cancels a pending intervention | Give and satisfy reserve the external slot. Cancel leaves it available. |
| Apply effects | Referee | Prevent releases effort and goes to close. Other surviving effects proceed. |
| Allocation | Solver chooses whether the leader contributes and the allowed external source | Pay effort and mark an allocated item used. Negate closes here. |
| Key and check | Referee records eligible key event, evaluates frozen sources and any satisfaction | Clear automatically if met. On a gap the Solver chooses failure or concession of every missing clause. |
| Close | Referee | Discard invoked Plans, apply waiting rewinds and return the attempt outcome to the operation. |

### Seat projections and simultaneous choices

Publish the board, definitions, deck lists, queue, faces, public markers and their histories, payments, records and scores specified in OB-09. The owner sees its hand and the identity of its own prepared Plans. The opponent sees public hand size, prepared marker, paid price and location, plus any identity previously revealed under HI-04. Neither seat receives the private deck order. Set-aside identities are unavailable to either seat. Keep trusted instance keys out of action handles and seat payloads. For an unknown target, allow selection by the marker a player can distinguish. A publicly distinguishable pair of legal targets must produce two selectable values.

CM-01 and DR-03 create one joint decision. Compute both menus from the position at the start of that decision. Accept each private submission and return its receipt to that seat alone. Atomically publish the completed discards or the mapping from public Plan markers to destinations after collecting all required inputs. Recovery preserves a previously public identity and leaves an unknown identity concealed. The bounded checks vary peer choice, submission order and the identity behind the recovery marker. During collection there is one seat view for histories with the same own submission. The public release may distinguish destinations or discarded cards.

For a software referee, generate ordering and error responses from the seat projection. A stale or invalid selection leaves the position and legal view unchanged. Check paired histories again at the transport boundary, including timing of prompts, menu order and stable IDs. The TLA+ models exercise the abstract payload only.

### Chance, replay and results

Record shuffle outcomes as orders of physical instances and setup deals as their actual ordered draws or selections. A replay verifies domain membership and applies the recorded result directly. A seed and random-generator version can accompany the log. A sampling implementation must declare its distribution, including the basis for probabilities among duplicate definitions. There is no chance instruction inside the current attempt scenario.

The trusted replay header needs engine serial/build/hash, game and setting pairing, data hash, scenario and initial state, agreed variants, and action/observation format versions. Each input records a monotonically ordered decision or chance window, owner, selected operation and arguments. Automatic transitions produce ordered public and private events and state checkpoints. A verifier replays inputs, regenerates legal menus and checks checkpoints, stopping at the first divergence. Generate separate seat histories from authorised disclosures. Do not distribute the complete replay to an agent during play.

For a compact executable instance see [attempt-replay.json](attempt-replay.json). Its version and named scenario fix the available cards, initial board and decision windows. The three start fields vary the watcher. Four action fields specify the choices because the route and leader are fixed, the check clears automatically and no chance occurs. Each checkpoint names the next window and lists fields in the declared column order. The referee checks costs, event timing, score delta and cleanup across the recorded path. This is a trusted attempt trace. A whole-match recording must additionally include setup, draws and terminal scoring.

Record raw points when awarded. Report match termination independently of any shaped training reward. Record an experiment's reward function, observation or action encoding, scenario and seed policy in its own manifest. Mark modifications to timings, legal moves or scores as rules changes. A presentation-only substitution must preserve the mechanical trace up to a bijection of IDs. Skirmish can share the edition, observation, replay and result conventions while defining its own state and moves.
