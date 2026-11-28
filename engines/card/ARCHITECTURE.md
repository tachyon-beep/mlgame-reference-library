# Reference card game architecture and repository proposal

**Status: proposed.** The [project charter](../../CHARTER.md) defines the end state. Start the card game in one repository so a rule, its card data, and its conformance evidence can be reviewed together. Publish the neutral specification as a standalone edition. The referee, benchmark bundle, and themed game can each be downloaded separately and declare the edition they use.

## Proposed layout

The tree describes the intended repository as the project grows. The first implementation milestone needs only the files for its worked interaction.

```text
CHARTER.md
ARCHITECTURE.md
spec/
  edition.yaml          # Edition ID, scope, included files and their authority
  rules/                # Normative rules in original plain English, with stable IDs
  cards/                # Normative neutral card definitions and effect vocabulary
  formats/              # Portable schemas for actions, seat views, fixtures and replays
  coverage/             # Every v26.03 clause, interactions, rulings and open questions
conformance/
  cases/                # Implementation-independent inputs and expected results
  runner/               # Checks a referee against the cases
reference/
  python/               # Headless referee implementing the specification
adapters/
  openspiel/            # Maps the referee's interface to a research framework
scenarios/              # Versioned decks, starting positions and deal procedures
experiments/            # Protocols, baseline agents, budgets and reference results
variants/               # Explicit changes against a named parent edition or experiment
themes/
  eclipse-phase/        # Presentation map, print files, asset provenance and credits
site/                   # Landing page, wiki navigation and teaching material
releases/               # Download manifests, checksums and archive locations
```

The specification directory and portable cases form the downloadable specification. A reader can interpret it without installing Python. Card data defines individual costs and effects using terms defined in the rules. The edition manifest identifies which source governs each fact. The wiki renders these same sources. An introductory walkthrough can link to a ruling without becoming a second place to maintain it.

Keep one editable set of sources on the development branch. Back up work in progress to an independent location between releases and periodically restore a working copy to verify recovery. Give each release an immutable tag and a self-contained archive with its manifest, file-level licensing information, and checksums. Keep an independently hosted copy and verify a baseline replay from the archived bundle. Version scenarios and experiments separately so changing an opponent does not require a new rules edition.

## What the specification must determine

Start an edition with a list of included mechanics, card effects, and setup options. Give each rule a stable identifier and define its inputs, timing, choices, costs, effects, and visibility. Specify what happens when a precondition fails, a target disappears between selection and resolution, several effects become eligible, or a terminal condition occurs inside an action. Define how priority passes, effects suspend and resume, loops resolve, and chance outcomes are distributed. These decisions belong in the edition even if its starter decks rarely exercise them.

For each included mechanic, the coverage register links the governing rules to applicable card interactions and worked cases. Where a design draws on Netrunner, record the source edition and rule number alongside the project’s decision to adopt or adapt the mechanic. Keep those citations as design history. Each published rule must give an implementer the whole procedure locally. Cases should include boundary conditions and combinations that could produce conflicting outcomes. Track unanswered cases and record the reasoning behind each ruling. Passing a finite suite demonstrates agreement on its cases. The completeness review also asks whether every reachable decision has a governing rule.

For example, consider a card revealed to one player and then returned face down. Specify what the opponent observes during the reveal, whether the first player can still track that particular card, and what changes if its pile is shuffled. A persistent instance ID can accidentally answer a question the rules intended to leave open. A conformance case should inspect both players' views and action menus before and after the shuffle as well as the resulting card locations.

## Referee and agent boundary

The trusted referee owns the complete mechanical state. At each step it identifies a player decision, an automatic transition, a chance event, or a terminal outcome. Given the same initial state and sequence of choices and chance outcomes, it must produce the same mechanical history. Card effects use a small specified vocabulary for operations such as moving, paying, revealing, and choosing. If a card introduces an operation, define its semantics in the specification before adding a handler.

An evaluated agent receives its seat's observation and distinguishable legal choices. The observation contract defines public events, private reveals, memory available through the interface, and the lifetime of visible card identifiers. Two histories indistinguishable to that seat must yield equivalent agent inputs, including action identifiers and ordering. Full state, unseen chance outcomes, and complete audit replays belong to the referee. A human client and an OpenSpiel adapter use the same seat boundary when acting for a player.

An audit replay identifies the edition, scenario, and initial conditions, then records choices and actual chance outcomes. This lets an independent engine replay a match even if its shuffle implementation differs. A seat replay contains only information available to that seat. Portable conformance cases supply independently derived expectations for decisions, seat views, chance probabilities where relevant, and transitions. Expected values should be worked from the rules and reviewed independently of the engine under test.

## Reusing recovered work

Cherry-pick completed work wherever it fits the current deliverable. A recovered fixture, model fragment, invariant or tool can save rebuilding effort even when the rest of its original subsystem has changed. Record the source revision or snapshot and path, the edition it applies to, and what was checked. Re-run recovered checks under their stated assumptions before citing their results.

A recovered result can also test a fresh interpretation. For example, the current draw-shortage case predicts that play ends before the draw checkpoint opens. If the backup contains a model of that procedure, preserve the current prediction, run the older model on the same position, and compare the first differing transition as well as the winner. Record shared source wording, assumptions and any common implementation or fixture ancestry. An inherited expectation remains valuable regression evidence. An independently derived expectation can corroborate the interpretation. Agreement on an ambiguous clause still leaves an upstream ruling open. Resolve disagreements against the governing edition and retain the trace.

## Implementation choices

| Choice | Reason and condition for revisiting |
|---|---|
| Plain English, decision tables, and structured card data for the specification | Contributors can review an exact interaction and implement it in a language of their choice. Use pseudocode when sequence matters and define its terms locally. Defer any corpus-wide rules language until multiple games demonstrate the same need. |
| Python for the reference referee | Lowers the cost for an amateur to inspect a ruling and modify an experiment. Measure decisions per second and complete games per minute on the published laptop workload. Consider a native implementation if a defined workload exceeds its budget, and qualify it against the same cases. |
| OpenSpiel as an optional adapter | Gives researchers an existing game interface while preserving a small offline installation. Test the adapter against the referee for observations, actions, and results. [OpenSpiel developer guide](https://openspiel.readthedocs.io/en/latest/developer_guide.html) |
| TLA+ modelling | Identify the game and scope of each model. Report checked properties, assumptions, bounds and open obligations. When proposing reuse of an older model, identify its revision and validate its assumptions against the intended edition and pinned NSG clauses. [TLA+ tools](https://lamport.azurewebsites.net/tla/tla.html) |
| Static site and optional theme packages | Build the release wiki from the edition sources and link to offline downloads. A theme maps neutral IDs to presentation and declares its licence per asset. Mechanical changes go through the variant or edition process. Test equivalent themed and neutral matches against the same trace. |

## Experiments and edition changes

Start with fixed starter decks, a random-legal opponent, and a simple heuristic opponent. Each protocol pins the edition, scenarios, observation and action encoding, opponent versions, training and evaluation deal policy, compute budget, scoring, and treatment of interrupted or truncated matches. Report results by seat with uncertainty and measured cost. Reserve held-out deals for evaluation. Publish one small comparison runnable offline after download.

A memory experiment, for instance, could compare an agent receiving the current board with one also receiving its own prior reveals. Both play the same deal under the same visibility rules. This changes the experimental observation format. Changing whether a player may reveal the card in the first place changes the game and calls for a rules variant. In each case, record the parent, the precise change, and the comparison protocol.

A mechanics wiki entry names the parent edition and, for a tested change, links the variant, the conformance cases that exercise difficult interactions and the experiment protocol and results. Record what players observed at the table, including bookkeeping and teaching costs. Identify which conclusions come from playtests, agent comparisons or rules analysis so a designer can judge whether they apply to another game.

When a discrepancy appears, publish the smallest reproducing position, the affected versions, and the ruling. If the text already determines the outcome, fix the implementation or fixture and identify affected results. A ruling that changes permitted behaviour gets a new edition identifier. Official changes to the inspiration game enter through the same deliberate review as other proposals.

## First milestone and release gate

For the original edition, exercise one contested location with a face-down commitment, a costly inspection decision, and a possible bluff. Write the neutral rules, both seat views, and the expected traces first. Have a second reader resolve the case from that packet alone. Compare the attacker’s view and action menu across paired bluff and objective positions before the reveal. Then implement it, run the conformance cases, and let two people play it with paper cards. Record every point at which either reader needed an unwritten ruling. This slice tests the architecture and remains visibly a partial draft.

Before labelling an edition complete, maintainers reconcile the declared scope against the coverage register, resolve reachable ambiguities, and test disputed interactions independently of the referee. Verify archived replay, absence of hidden-information leaks on paired cases, theme equivalence, and the published offline laptop experiment. For original editions, review the declared mechanics, cards and setup against worked cases and playtest the starter decks. For an interim NSG release, map each v26.03 clause to its evidence or an explicit gap and identify external card-text dependencies. Call the rules specification complete only when every reachable case in scope has a governing answer. Report text coverage, executable conformance and bounded formal checks separately. Publish formal verification evidence with its assumptions and bounds.
