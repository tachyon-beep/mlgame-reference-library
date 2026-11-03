# Client UX specification — playable web app for RC1.0

**Status:** v0.1 kickoff · **owner:** WS5 / CONSOLE · **companions:** [`../protocol.md`](../protocol.md), [`../domain-model.md`](../domain-model.md), [`../architecture.md`](../architecture.md), [`api-usage.md`](api-usage.md), [`../testing/vectors/client-ux.md`](../testing/vectors/client-ux.md).

This file specifies the **browser application**: screens, layout, flows, states, visibility and interaction rules. It does not restate game rules; where a rule shapes the UI it cites the RC1.0 manual (`manual.md:line`). It assumes the PLAN defaults (§2 of [`../PLAN.md`](../PLAN.md)): TypeScript/React/Vite, server-authoritative engine, invite-link multiplayer + local hot-seat, data-driven card rendering (no art in v1).

**Normative language:** MUST / MUST NOT / SHOULD / MAY (RFC 2119). Every screen, component and behaviour has an ID.

**ID scheme**

| Prefix | Meaning |
|---|---|
| `CLIENT-…` | client-wide requirement (architecture of the app, state handling, quality bar) |
| `UI-…` | a screen, panel, dialog or reusable table region |
| `UX-…` | an interaction/behaviour/acceptance-relevant rule for how the UI behaves |
| `DECISION: CLI-…` | default chosen where the manual/PLAN/protocol are silent |
| `SPEC-GAP-…` | rule or protocol question that must be resolved by the Lead/domain owners |

---

## 0. Sources and how to read this document

### 0.1 Manual anchors used

| Area | Manual |
|---|---|
| Components, resources, hands/limits | `manual.md:102-157` |
| Setup (7 steps) | `manual.md:157-189` |
| Scoring, recorded vs awarded, end check | `manual.md:192-213` |
| Situation track/panels/tight/seals/zones | `manual.md:214-364` |
| Cycle / Dawn / Day / Dusk | `manual.md:364-459` |
| Night actions, one intervention + one Reply | `manual.md:461-541` |
| Challenge steps 1–7, sources, concede/fail, Stun | `manual.md:543-704` |
| Fatigue | `manual.md:706-719` |
| Powers, Drives, breaks, anchors, containment | `manual.md:721-768` |
| Specialists | `manual.md:770-784` |
| Intel/reveals + what each player knows | `manual.md:786-829` |
| Aftermath 1–8, departures/recovery | `manual.md:831-895` |
| Factions/holdings/Hire, escalation, rewards | `manual.md:897-1050` |
| Tags, attachments, anchors on creatures | `manual.md:1052-1105` |
| Table-at-a-glance (canonical physical layout) | `manual.md:288-307` |
| Quick Reference | `manual.md:2547-2586` |
| Teaching table diagram (non-normative) | `manual2.md:89-123` |
| First-cycle walkthrough (a UI scenario) | `manual2.md:214-367` |

### 0.2 Relationship to the protocol/domain model

- The client renders `ClientState` (per-viewer projection, `domain-model.md` §1–9) and consumes `events` / `welcome` / `error` / `rejected` frames (`protocol.md` §1).
- The client sends only the commands in `protocol.md` §2; it never computes rule outcomes. UI enable/disable uses the server's `legalCommands` list (`protocol.md` §4), and every enabled control re-validates server-side.
- **Display-only** legal/cost previews (`challengePreview`, `scorePreview`, `situationView`) come from queries, not from client-side rule replication.
- Command names below are the protocol names (`DAY_ACTION`, `NIGHT_ACTION`, `CHALLENGE_STEP`, …). The control→command→event mapping is in [`api-usage.md`](api-usage.md) §12.

### 0.3 Global UI principles

| ID | Principle |
|---|---|
| `CLIENT-UX-01` | **Server truth.** The UI never asserts an outcome before the authoritative event arrives. Local state is limited to selections, open panels, hover/focus and drafts. |
| `CLIENT-UX-02` | **No hidden information by inference.** The UI MUST NOT derive or guess hidden identities (face-down World creatures, Plan identity, opponent hand) from timing, payload sizes, animation order or card counts. All opaque objects render from opaque ids + public refs. |
| `CLIENT-UX-03` | **Hidden information cannot be leaked to the wrong viewer** — including through DOM, accessibility tree, browser storage, URL, notification text, log entries, error text, or hot-seat screen residue. |
| `CLIENT-UX-04` | **Irreversible actions are confirmed.** Anything that spends a resource, fixes a declaration, reveals information or removes a piece shows a confirm sheet naming cost, target and the lock-in consequence. |
| `CLIENT-UX-05` | **Progressive disclosure.** The table is dense; details open on demand (card zoom, requirement editor, log detail). First-play players get inline help from the Glossary/Quick Reference mapping (§17). |
| `CLIENT-UX-06` | **Every state is encoded redundantly** (colour + icon/shape + text label). Colour alone is never the only channel (§21). |
| `CLIENT-UX-07` | **Keyboard complete, screen-reader sane.** Every flow reachable without a pointer; every dynamic change announced (§20). |
| `CLIENT-UX-08` | **The log is the story.** Every UI change is traceable to an event entry the player can read (§14). |
| `CLIENT-UX-09` | **Two-seat parity.** Troupe and World get symmetric affordances for their own private information; asymmetry is a rule, not a UI accident. |
| `CLIENT-UX-10` | **Mobile is a real mode.** The full game is playable on a tablet in landscape and on a phone in portrait via drawers/bottom sheets; nothing is read-only on small screens. |

### 0.4 Defaults and decisions (summary; full list §23)

| ID | Default |
|---|---|
| `DECISION: CLI-01` | React 18 + Vite + TypeScript; Zustand-style store hydrated from `ClientState`; no client rules engine. |
| `DECISION: CLI-02` | One SPA, hash-free routes (`/`, `/join/:inviteCode`, `/table/:gameId`, `/table/:gameId/replay`); table route requires a live seat token in memory. |
| `DECISION: CLI-03` | No art in v1: cards render from data (name, type, cost, faction, domain/detail, keywords, rules text, capability strips) via a single `Card` component (§3.4). |
| `DECISION: CLI-04` | Board is a **district of zone cards** (not a literal tabletop photo); the canonical order is creation order left-to-right, wraps on small screens. |
| `DECISION: CLI-05` | Local hot-seat mode is a first-class lobby option; it is a privacy *display* mode, not an authority change (§16). |
| `DECISION: CLI-06` | Spectator mode off by default, host enables after both seats consent (`DEC-PROTO-04`); UI-42. |
| `DECISION: CLI-07` | Turn timers optional; when `config.timerSeconds` absent, no countdown is shown (§18.5). |

---

## 1. Seats, viewers and roles

| Role | Entitlements in UI | Private data visible |
|---|---|---|
| **Troupe player** | Troupe hand, own prepared-Plan identities, own deck count, all public state, Troupe-only actions | own hand, own deck order never shown, own prepared Plan identities |
| **World player** | World hand, World creatures' identities (its own), own prepared Plans, all public state, World-only actions | own hand, its own face-down creature identities, own Plan identities, its own hidden entry choices |
| **Host** | Either seat; can create/start tables, enable spectators, concede match | as its seat |
| **Observer/spectator** (optional) | Public board + log only, no commands, no private events | nothing private |
| **Hot-seat device** | Both seats on one browser; shows one seat's private UI at a time, with a handoff screen between turns | current active seat only (§16) |

`CLIENT-01` The client MUST render for exactly one `viewer` role per connection; switching viewer requires a reconnect/profile swap and a full state wipe (hot-seat, §16.4).

`CLIENT-02` Hand sizes, resources, scores, recorded points, prepared-Plan markers/amounts, queue order, Situations, seals, markers and all face-up permanents are **public** and MUST be shown to both seats (`manual.md:823-829`).

---

## 2. Product surfaces and route map

| ID | Surface | Route | Entry conditions | Exit |
|---|---|---|---|---|
| `UI-00` | Home / lobby | `/` | always | create, join, replay URL |
| `UI-01` | Create table dialog | modal on `/` | always | `POST /tables` → invite |
| `UI-02` | Invite / waiting room | `/table/:gameId` pre-start | host or joined guest | start (host), leave |
| `UI-03` | Join by invite | `/join/:inviteCode` | valid invite route | name → join |
| `UI-04` | Setup wizard | `/table/:gameId` (phase `setup`) | both seats filled, `START_GAME` accepted | first Dawn |
| `UI-10` | Table screen | `/table/:gameId` (phase `dawn/day/dusk/night/aftermath`) | game started | result, replay |
| `UI-11` | Table screen — replay | `/table/:gameId/replay` | game exists; participants always, observers if enabled | back |
| `UI-20`–`UI-29` | Phase panels / wizards | inside `UI-10` | phase | next phase |
| `UI-40` | Result screen | `/table/:gameId` (phase `ended`) | game ended | rematch (new table), replay |
| `UI-45` | Settings | modal | always | close |
| `UI-46` | Rules reference drawer | overlay anywhere | always | close |

`CLIENT-03` A deep link to `/table/:gameId` without a valid seat token MUST show the **Join/Seat selection** gate, never a blank table or an error-only page.

`CLIENT-04` All game-screen state MUST be reconstructible from `welcome.snapshot` + subsequent `events`; refresh/back/forward MUST re-enter the same phase and step (§18.3).

---

## 3. App shell and shared components

### 3.1 Shell

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ [≡ drawers]  NIGHT OVER WERNFORD · table 7F3K · WS5-spec  [● live] [timer]   │  UI-05 AppHeader
│ Phase HUD:  CYCLE 3 · DUSK · step 2/4 · World gets 3 responses   [PRIVATE]  │  UI-20 PhaseHUD
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│                             <view switches by phase>                         │
│                                                                              │
├──────────────────────────────────────────────────────────────────────────────┤
│ [log strip: last 3 events]      [why disabled?]      [keyboard help] [?]     │  UI-30 StatusBar
└──────────────────────────────────────────────────────────────────────────────┘
```

| ID | Component | Responsibility |
|---|---|---|
| `UI-05` | `AppHeader` | table name/id, connection badge, viewer name+seat, timer badge, settings, leave |
| `UI-06` | `ConnectionBadge` | states: live / reconnecting / offline / spectator / stale (§18) |
| `UI-07` | `PhaseHUD` | phase, cycle, step/progress, active seat/priority, beat track, resources delta chips |
| `UI-08` | `StatusBar` | last log lines, "why is this disabled?" inspector, help |
| `UI-09` | `ResourceChip` | Supplies/Vis/Intel/effort/actions/responses/score with max + gain/loss flash (§21) |
| `UI-10` | `Card` | data-driven card face: name, family, cost, faction, domain/detail, keywords, rules text, capability strip; face-down variant (§15) |
| `UI-11` | `CardZoom` | full card detail side panel/dialog; also `data-definition` view for tokens |
| `UI-12` | `Token` | creature/holding/attachment token with type icon, marker number, state badges |
| `UI-13` | `ClauseReadout` | one capability clause: `Lore 2`; state: met/unmet/suppressed/modified/clause-answered |
| `UI-14` | `RouteCard` | one route A/B of one stage, with hard-route ◆, open/closed/sealed, clauses |
| `UI-15` | `ConfirmSheet` | irreversible-action confirmation: cost summary, targets, lock-in warning, primary/cancel |
| `UI-16` | `ChoicePrompt` | engine-driven forced public choice (step 2b, Dusk discard-order windows, Aftermath choices) |
| `UI-17` | `Toast` | transient success/info/error, `role=status` / `role=alert` |
| `UI-18` | `SecretPicker` | private picker for hidden choices (opening specialist profile, recovery Plan destination), shown only to owning viewer |
| `UI-19` | `WaitingForOpponent` | dimmed board + what the opponent is choosing (generic, non-leaking: "The World is placing opening specialists", not identities) |

`CLIENT-05` Shared components MUST be the only place that reads/writes hidden fields, so the redaction boundary has one audit point.

`CLIENT-06` All card/token components accept an opaque `id` + `definitionId` + public state; they MUST NOT receive private payload fields at all. Where identity is hidden they receive `{ id, face:'down', type }` only.

### 3.2 App store slices

| Slice | Source | Contents |
|---|---|---|
| `session` | auth/lobby | gameId, viewer seat, seatToken (memory only), displayName, connection state, specVersion |
| `game` | `welcome.snapshot.state`, `events[].state` | last `ClientState` |
| `legal` | `welcome.snapshot.legal`, `events[].legal` | legal action descriptors + disabled reasons |
| `log` | welcome + events | ordered `EventRecord[]` (public + own-private only) |
| `ui` | local | selections, open dialog, hover/focus, draft command inputs, filters, drawer states |
| `prefs` | localStorage | theme, reduced motion override, font scale, log filter, hot-seat handoff style |
| `transport` | WS/REST | sequencing, in-flight command, retry/backoff, timer deadline |

`DECISION: CLI-08` — Server includes the refreshed `legal` array with every `events` frame (same shape as `welcome.snapshot.legal`) — saves a query round-trip and keeps disabled states in lockstep with state. Assumption to confirm with Lead (protocol currently shows `state` only).

`DECISION: CLI-09` — Client keeps only the last `ClientState` plus a bounded event log (last N=500 events per game in memory; full history via replay endpoint). Rollback to an earlier state is never needed because commands are serial and ack-driven.

### 3.3 Requirement clause rendering

`ClauseReadout` displays `Capability Level` and a state mark. For each clause:

| State | Mark | Example |
|---|---|---|
| unmet but open | hollow level pips, neutral text | `Lore 2` |
| met by frozen sources | filled pips + check | `Lore 2 ✓` |
| modified by intervention | filled pips + `+1` chip + delta arrow | `Lore 2 →3` |
| added by intervention | `new` chip + dashed border | `Lore 2 new` |
| suppressed | struck capability + slash icon + "suppressed" | `~~Force 2~~` |
| clause-answer Plan (step 5) | target icon on the clause + "satisfied by Plan" | `Lore 2 ⚑` |
| concession candidate | amber outline + "concede?" | `Lore 2?` |

`UX-CLAUSE-01` The current-panel readout MUST always show the **declared route against the current panel** during a Challenge; if a break/panel change occurs mid-attempt, the UI re-renders from `RequirementRead`/`PowerBroke` events and marks "panel changed" with the new clauses.

### 3.4 Card data contract for rendering

Cards/tokens are rendered **only** from `systems/data/cards.json` + `situations.json` (WS4 deliverables; see `PLAN.md` S11) with the fields listed in `domain-model.md` §5. The client fetches a versioned data bundle at boot; data version must match `specVersion`.

| Card family | Required render fields |
|---|---|
| crew | name, type (power/specialist), capabilities, keyword, printed effort, anchor (none) |
| tool | name, cost, contribution options, Day passive |
| Plan (Troupe/World) | name, cost, window, spell?, effect text, targets/choices metadata |
| World power | name, cost, controller, Relocate price, faction, keyword, intervention window/effect, Drive event, anchor |
| attached permanent | name, cost, Attach host rule, effect, faction/keyword/Unique |
| specialist token | name, cost, controller, Relocate, faction, keyword, anchor, window/effect |
| holding | name, side, faction, Hire price, creates profile (name, capabilities/restriction, keyword), role |
| Situation | tier, final position, Hold position, tight-from, Secured/World awards, hard routes, position table (routes A/B per stage per position), panel effects, district (faction, domain/detail), escalation line, reward |

`UX-CARD-01` When a definition is missing or version-mismatched, the client MUST show a blocking data-error screen ("card data version mismatch") instead of rendering placeholder names — never guess.

---

## 4. Lobby, invite and seat selection

### 4.1 Flow

`UX-LOBBY-01` **First run / create:**

1. `/` shows pitch + two buttons: **Create a table** and **Join with an invite link**.
2. Create dialog (`UI-01`): display name (required, ≤24 chars), seat preference (`Troupe` / `World` / `Either`), options: timer (none default, 90 s option), allow spectators (off), hot-seat mode (off). Only the host sets these.
3. `POST /tables` → server picks the host's seat (its preference or random if Either), returns `{ gameId, inviteCode, seat }`.
4. Host lands in `UI-02` waiting room with copyable invite URL `https://<host>/join/<inviteCode>` and a QR code (optional). The invite code is non-secret for display, but joining requires the code in the URL and a display name.

`UX-LOBBY-02` **Join:** `/join/:inviteCode` → name entry → `POST /tables/:id/join` → seat = the unfilled seat; returns `{ seatToken, seat, snapshot }`; route to `UI-02`.

`UX-LOBBY-03` **Waiting room (`UI-02`):** shows table id, seats with names and ready badges; host gets **Start game** enabled only when both seats are filled. A seat can change display name until `START_GAME`. A guest may leave; the seat frees for a new join.

`UX-LOBBY-04` **Start:** host presses Start (`START_GAME`). Both clients receive `GameStarted`; setup events stream in; both switch to `UI-04` setup wizard.

`UX-LOBBY-05` Failure states are explicit and non-leaking: `INVALID_INVITE` ("That invite link is not valid"), `TABLE_FULL`, `VERSION_MISMATCH`, `GAME_ENDED`, network offline. No failure reveals seat names to an unauthorised visitor.

`UX-LOBBY-06` Seat tokens: kept in `sessionStorage`/memory, never in URLs; refresh on `/table/:gameId` reconnects with the same token; token loss → "rejoin as spectator or request a new link" (host can re-invite via a new code; see DECISION CLI-10).

`DECISION: CLI-10` — v1 has one invite code per table and no account recovery; if the seat token is lost the seat cannot be reclaimed except by a host-issued re-invite. Manual/auth has no rule on this; avoids account systems (PLAN D5).

### 4.2 Wireframe — lobby/waiting room

```
┌──────────────────────────────────────────────────────────────┐
│  NIGHT OVER WERNFORD                        [settings] [help]│
│                                                              │
│   TABLE 7F3K                          invite:  CROWN-7F3K    │
│   ─────────────────────────────       [copy link] [QR]       │
│   TROUPE  ● you — Marin                              ready   │
│   WORLD   ○ waiting for a player…                            │
│                                                              │
│   [ Start game (host only, needs both seats) ]               │
│   Hot-seat: off   Timer: none   Spectators: off              │
└──────────────────────────────────────────────────────────────┘
```

### 4.3 Seat/priority rules affecting the UI

`UX-LOBBY-07` Seat assignment is engine-authoritative (`domain-model.md` §3): the UI reads `activeSeat` and `priority` and never assumes "host = Troupe". The World acts first on odd cycles, Troupe on even (`manual.md:392`) — the HUD states this explicitly (§7).

`UX-LOBBY-08` Hot-seat toggle: when on, the lobby labels the device "shared screen"; both seats join on the same browser; the table runs a handoff gate before any private view (§16).

---

## 5. Setup wizard (`UI-04`)

The server runs the setup pipeline (`protocol.md`: `START_GAME` → `GameStarted` + setup events). The wizard is a **guided presentation** of that pipeline with the one interactive setup decision: the World's opening specialist placements (`manual.md:170-173`). Steps follow `manual.md:157-183`.

| Wizard step | Server step | Public UI | Interactive control | Events rendered |
|---|---|---|---|---|
| `SETUP-1` | Choose seats | Done in lobby | — | `SeatsFilled` |
| `SETUP-2` | Deal district | Five Situations face up with starting positions I/II/III/I/II in deal order; queue of 13 face-up; "12 set aside unseen" counter | — | `SituationsDealt`, `QueueCreated`, `AsideSet` |
| `SETUP-3` | Seed power | *Custodian Under Water* shown face up, Strain 0, unused, in the power slot of the **first II** | — | `SeedPowerPlaced` |
| `SETUP-4a` | Opening arrivals | Arrival tokens appear in zones in deal order, with the escalation line cited (e.g. "from I: muster point") | — | `OpeningArrivalsResolved` |
| `SETUP-4b` | Covenant start | *Greybank's Gatehouse* at covenant | — | `SetupCompleted`-part |
| `SETUP-4c` | **Opening specialists** | World private panel: up to 3 placements, each `{ situation, profile (private), face: up/down }`; placements public as **token + type + zone + face**; Troupe sees waiting state + placement count | World: **Place specialist** (setup command, see §23 `SPEC-GAP-UI-01`) | `SpecialistsPlaced` per placement |
| `SETUP-5` | Starting resources | Both players 5 Supplies, 0 score/recorded/Intel, 0 effort; Troupe 2 Vis; no holds/seals | — | `StartingResourcesSet` (private/public split) |
| `SETUP-6` | Shuffle and draw | Hand panels: own hand 5 cards; opponent hand count 5 | — | `HandsDrawn` (private card identities) |
| `SETUP-7` | Begin | First Dawn summary ("no drift/refill/recovery"); **both start Day with 8 Supplies, normally 6 cards**; World acts first | — | `PhaseChanged{dawn}`, `SuppliesGained`, `CardsDrawn`, `EffortRaised`, `DayActionsGranted` |

`UX-SETUP-01` Setup is **not randomisable in the client**. The only setup command the client may send is the World's opening specialist placements (and they are optional: "Placements you don't use are lost"). No seed input is offered in v1 (`config.seedMode` is a table config, engine-side).

`UX-SETUP-02` **Hidden placement privacy:** for a face-down placement, the World's profile picker is a `SecretPicker` on the World's screen; the public table shows only a face-down token, support-place position, marker number and "World specialist — support place 2". The Troupe MUST NOT receive the profile id (protocol §5; domain-model §9). For a face-up placement, the public event names the profile (`SpecialistsPlaced` public payload includes the profile for face-up).

`UX-SETUP-03` Capacity: the placement composer disables a Situation at 4 support places and shows "zone full"; at most 3 placements total; profile choices are the 16 World specialist definitions; each gets a new marker.

`UX-SETUP-04` Deal order is public and drives display order: the five Situations and their starting positions MUST be shown "1 · *Levy…* — I", "2 · *Scriptorium…* — II", … because creation order settles simultaneous Drives (`manual.md:743`, `manual.md:1015`).

`UX-SETUP-05` Queue: first two cards are marked **"next 1" / "next 2"** (they are the World's refill/introduce choice set, `manual.md:383`, `manual.md:432`); the remaining 11 are shown in order and may be inspected.

`UX-SETUP-06` Setup-progress safety: both players see the same step counter; if a client reconnects mid-setup it re-renders from the latest snapshot (the wizard is derived state, not local step number).

`UX-SETUP-07` Setup can be abandoned only before `START_GAME` (close table). After `START_GAME`, leaving doesn't stop the game; reconnect resumes.

`UX-SETUP-08` The Troupe MUST see its own hand at setup step 6 but the opening hand has **no mulligan** (`manual.md:145`, `manual.md:181`) — the UI states this once ("No mulligan — this is your opening hand") and offers no redraw control.

---

## 6. Table screen (`UI-10`)

### 6.1 Regions and ownership

| Region | ID | Contents | Owner/visibility |
|---|---|---|---|
| World strip | `UI-21` | World deck count, hand count (+cards for World viewer), discard pile, Supplies, responses, score, prepared-Plan count | public + own private |
| Queue | `UI-22` | 13 face-up Situations, next-two marks, "set aside 12" counter (unseen) | public |
| District | `UI-23` | 3–7 zone cards in creation order + resolved pile | public |
| Zone | `UI-24` | one live Situation + power slot + 4 support places + holding + attachments + prepared Plans + Intel + seals + Hold + position | public (identities redacted) |
| Reserve | `UI-25` | World reserved powers/specialists/permanent holdings, always face up | public |
| Troupe strip | `UI-26` | six crew, equipment, covenant (holdings ≤4, waiting grogs ≤3), hand, deck/discard counts, Supplies/Vis/score | public + own private |
| Log rail | `UI-27` | timeline, filters, event detail | public + own private |
| Action area | `UI-28` | phase-specific controls (Day menu, Dusk panel, Night menu, Challenge wizard, Aftermath stepper) | role-gated |
| Prompt area | `UI-29` | current prompt ("Your turn: choose one action") + waiting state | role-gated |
| Card zoom | `UI-11` | detail overlay | always |

### 6.2 Wireframe — desktop (≥1280 px)

```
┌───────────────────────────────────────────────────────────────────────────────────────────┐
│ UI-05 header   CYCLE 3 · DUSK · step 2/4 · Troupe declines?          [● live] [timer 00:54]│
├───────────────────────────────────────────────┬───────────────────────────────────────────┤
│ UI-21 WORLD                                   │ UI-27 LOG / TIMELINE                      │
│ deck 31 · hand 5 · discard 4 · Sup 7 · Resp 3 │ ● Dusk: Intel spent at Below the Draught  │
│ score 3 · prepared 2/3        RESERVE [▣][▣] │ ● Dusk: discard to 7 — 2 cards            │
│                                               │ ○ Night: … (upcoming)                     │
│ UI-22 QUEUE  [next1 *The Hunt…*][next2 …][…]  │                                           │
│                                               │ UI-29 PROMPT                              │
│ UI-23 DISTRICT (creation order)               │ ┌───────────────────────────────────────┐ │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ …     │ │ It is your Dusk choice.               │ │
│ │UI-24 ZONE│ │          │ │          │       │ │ Choose a target, party and carried    │ │
│ │ *Levy*   │ │ *Scrip.* │ │ *Tables* │       │ │ items — or decline.                   │ │
│ │ I  II III│ │ III      │ │ IV tight │       │ │ [Commit night]  [Decline]             │ │
│ │ power ▣  │ │ power ▣  │ │ none     │       │ └───────────────────────────────────────┘ │
│ │ ▣▣▢▢     │ │ ▣        │ │          │       │                                           │
│ │ holding  │ │ seal A1  │ │ Intel oo │       │                                           │
│ │ Plans P1 │ │          │ │ Hold ●   │       │                                           │
│ └──────────┘ └──────────┘ └──────────┘       │                                           │
│ RESOLVED PILE: [*Charter* — Secured]          │                                           │
│                                               │                                           │
│ UI-26 TROUPE                                  │                                           │
│ Aelia 2/2 · Ysabel 2/2 · Martin 1/2 · …       │                                           │
│ EQUIPMENT [Mechanist's Roll][Field Concord.]  │                                           │
│ COVENANT [Gatehouse][Mercenary Hall] grogs 2  │                                           │
│ HAND 6  ┌A┐┌B┐┌C┐┌D┐┌E┐┌F┐   deck 29 disc 5│                                           │
│ Supp 8 · Vis 2 · score 2 · recorded +0       │                                           │
└───────────────────────────────────────────────┴───────────────────────────────────────────┘
```

`UX-TABLE-01` The district MUST order zones by **creation order**, left→right, with a numbered "created #3" marker (simultaneous Drives tie-break publicly, `manual.md:743`, `manual.md:1015`). A zone entering mid-cycle appends right; a departed Situation leaves a ghost slot in the resolved pile only.

`UX-TABLE-02` The board MUST remain usable with 6+ live Situations (Introduce, `manual.md:432`): district scrolls horizontally on desktop (with scroll buttons) and becomes a swipeable pager on mobile; a "5 live (normal)" counter shows when the table is over capacity.

`UX-TABLE-03` Every quantity a rule reads MUST be visible without opening a drawer: Supplies, Vis, Intel at each Situation, effort per creature, Strain per power, responses, Day actions left, beats left, scores, recorded points, hand sizes, prepared-Plan counts, Hold markers, seals, position, tight marker, due marker, created order, used/Drive markers.

### 6.3 Zone card (`UI-24`) — detail

```
┌───────────────────────────────────────────────┐
│ #2  *Below the Drowned Scriptorium*   MAJOR   │
│ track  I ─ II ─ III ─● IV(final) ─ V          │
│ panel III · TIGHT from II · Hold at III ●unused│
│ ┌─ POWER SLOT [1] ──────────────────────────┐ │
│ │ ▣ Custodian Under Water  Strain ●●○  used   │ │
│ │   anchor: Magic 2 ∧ Lore 1                  │ │
│ └────────────────────────────────────────────┘ │
│ SUPPORT [▣◐][▣] 2/4       HOLDING [The Shrine] │
│ ATTACHED [Trick Cane] on power                 │
│ PREPARED PLANS [P1 known: The Apparatus…]      │
│ INTEL (o)(o) 2    SEALS  A1  B–              │
│ CREATED #2                                     │
└───────────────────────────────────────────────┘
```

| Zone sub-element | Display | Visibility | Controls (when legal) |
|---|---|---|---|
| Situation name/id | name, tier badge, definition link | public | inspect (UI-11) |
| Position track | I…final with current filled; past positions dim; "final" tag | public | — |
| Panel summary | current position's three stages with A/B routes and clause chips | public | during Challenge: route picker puts the zone in "declared" state |
| Tight marker | `TIGHT` chip + ◆ hard-route marks at/after threshold | public | — |
| Hold | `Hold ● unused` / `Hold ● paid` / `Hold: none`; at/past Hold position chip "Hold eligible" | public | Aftermath step 4 shows provisional income |
| Power slot | up to 1: face-up card/token or face-down token with type+marker; Strain pips 0–3 + `BROKEN` state; `used`/`drive fired` badges; anchor snippet | public (identity redacted if face down) | World: Relocate target, Contain, Demobilise, Activate (as intervention source) |
| Support places | 4 slots: specialist/grog tokens (public or face-down), used markers, anchored targets | public | World: Recruit/Hire destinations, Relocate target; Troupe: Dispersal target, Work-anchor target when face up |
| Holding | 0–1 holding token + role (temporary/permanent/reward/muster) + current grog profile chip | public | World: Hire, Recruit (needs holding), Reward placement target |
| Attached permanents | chips attached to host, with host link line | public | Deploy target; Disperse target |
| Prepared Plans | face-down card(s) with marker T1/W1, owner tag, amount paid; `known` eye badge + name when identity known | public marker/amount; identity private unless known | Troupe: Reclaim (its own); invoke at Night; Intel reveal target; World: Transfer Preparations source |
| Intel | 0–2 counters | public | Troupe: spend in windows |
| Seals | per-stage grid A/B with shield icon; sealed route closed everywhere | public | World: Seal action target |
| Due / overrun state | `DUE` (at final position during Night), `overrun target` | public | — |
| Creation order | `#n` | public | — |

`UX-ZONE-01` A zone MUST render empty slots explicitly ("power slot — empty", "support 2/4 free") because capacity is a legal constraint (Recruit/arrivals/Hire: `manual.md:936-946`, `manual.md:1019-1028`).

`UX-ZONE-02` Closed vs sealed routes are distinct: closed-by-tight = strikethrough + lock icon; sealed = shield icon + diagonal hatch + "SEALED"; both never colour-only. A seal overrides tightness for its stage (`manual.md:247-253`), so a sealed-stage route badge must say "only open route".

`UX-ZONE-03` Hovering/focusing a token raises its `CardZoom` (UI-11) with state; for hidden tokens the zoom shows only public fields + "identity hidden". The zoom never renders a hidden name, art placeholder or alt text that implies identity.

`UX-ZONE-04` Face-down tokens MUST display a stable marker number and either "face down" (unknown) or "known: <name>" when revealed (`manual.md:796-798`); a revealed prepared Plan stays face down at its Situation but its identity is known (`manual.md:821`).

`UX-ZONE-05` Zone hit targets are the whole card except nested interactive controls; nested controls stop propagation (mobile: tap = inspect, long-press = secondary menu).

### 6.4 Queue (`UI-22`), reserve (`UI-25`), resolved pile

`UX-QUEUE-01` Queue shows all cards in public order with `next 1`/`next 2` marks; order never changes except when the World refills/introduces (choosing one of the next two; the other stays at the head). The World's Dawn refill and Introduce dialogs present exactly those two cards.

`UX-QUEUE-02` Empty queue: display "queue empty — no refills/introductions possible" (`manual.md:146`: drawing from empty deck does nothing; queue-empty refills stop). Disable Introduce when empty.

`UX-RESOLVE-01` Reserved permanents render face up always (`manual.md:273`), with a "reserve — no abilities" watermark; attachments shown on their hosts; hidden identity impossible in reserve (revealed on entry to reserve, `manual.md:798`).

`UX-RESOLVE-02` Resolved pile is a collapsible public list of departed Situations with **reason**: Secured / Salvaged / World-concluded / Sacrificed (`manual.md:884`), plus a running count and filters. It is a review surface, never a game control.

### 6.5 Troupe side (`UI-26`)

| Sub-region | Display | Visibility | Controls |
|---|---|---|---|
| Crew | six starting creatures in a row: capabilities, effort pips x/2, Fatigue `new`/`old`, Stun, "home/committed" at Night | public | Day: Rest/Reconnoitre/Distil/Disperse targets; Dusk: party select; Night: leader/assistant/Regroup/Withdraw targets; Challenge: leader pick |
| Equipment | deployed tools; carried markers at Night; used markers | public | Day: Deploy; Dusk: carry select; Challenge: external source; Stun target |
| Covenant | holdings ≤4 with current grog profile chips; waiting grogs ≤3 | public | Day: Hire, holding-gain modals; Dusk: carry grog |
| Hand | own cards; opponent sees count only | private | Day: Prepare/Play; Dusk: discard; Night: Reply; Challenge step 3 |
| Deck/discard | counts; own discard identity list; opponent discard identity list (public discards) | public discard identities | inspect |
| Resources | Supplies, Vis, score, recorded total | public | — |

`UX-TROUPE-01` The six crew are always rendered in a fixed canonical order (Aelia, Ysabel, Martin, Caterina, Bran, Tomas — `manual.md:1416-1423`) with a capability "ring" hint on hover (Aelia→Tomas→Bran→Caterina→Martin→Ysabel→Aelia, `manual.md:682`).

`UX-TROUPE-02` Effort is shown as pips `● ●` and text `2/2`; Fatigue as a marker with **new/old side** badge; a fatigued creature's max effort hint (1 at Dawn) is explanatory only, never a rule computed client-side for legality.

### 6.6 World side (`UI-21`) and World hand

`UX-WORLD-01` The World's hand is private; the Troupe sees only its size (`manual.md:827`). The World viewer sees its own hand, with Plan windows rendered as readable tags.

`UX-WORLD-02` The World's face-down creatures (its own) show their real identity to the World viewer (its own hidden identity), with a "hidden from Troupe" lock badge, e.g. `The Watching Bell (hidden)`. This is its own private data (`manual.md:795-798`).

`UX-WORLD-03` World responses (`0–3`) and the "three responses each Dusk" refresh are prominent in the Night HUD because they are the intervention budget (`manual.md:524`, `manual.md:528`).

### 6.7 Responsive variants (summary; full §19)

| Viewport | Layout |
|---|---|
| ≥1280 px desktop | 3 columns: left board / centre district / right log+prompt; bottom strips for both players |
| 768–1279 px tablet landscape | 2 columns: board+district / log drawer; player strips as horizontal tabs; action area in a bottom sheet |
| 768–1279 px tablet portrait + phones | single column "focus mode": Phase HUD pin; tab bar `District · Crew · Hand · Log`; action engine in bottom sheet; hand as swipeable card row |

`UX-TABLE-04` In focus mode the current actionable panel MUST be one tap away from any tab and MUST auto-open when it is the viewer's decision.

### 6.8 Empty/edge board states

| State | UI |
|---|---|
| No live Situations (rare: all departed mid-Aftermath) | District empty-state "No live Situations"; Dusk commit disabled except decline (`manual.md:456`) |
| Queue empty | "Queue empty" on queue panel; refill/Introduce disabled |
| Deck empty | deck count 0; Draw action disabled with reason "deck empty — draw does nothing" (rule: drawing from empty deck does nothing, `manual.md:145`; still allow the action? — see SPEC-GAP-03) |
| No prepared Plans | "No prepared Plans" placeholder with count `0/3` |
| Table ended | Result screen replaces action area; board read-only; replay link |

---

## 7. Phase HUD, turn/priority indicator, timers

### 7.1 Phase HUD (`UI-07`)

```
CYCLE 3  ·  NIGHT  ·  beat 4/6  ·  Stage: Undertaking  ·  Active: Below the Drowned Scriptorium
[Approach ✓ cleared] [Undertaking ●] [Securing ○]     Troupe to act (6 beats, 3 left after this)
```

| ID | HUD element | Content | Notes |
|---|---|---|---|
| `UX-HUD-01` | Cycle | `CYCLE n` | 1-based; game ends after 10th-cycle Aftermath at latest (`manual.md:210`) |
| `UX-HUD-02` | Phase | `SETUP / DAWN / DAY / DUSK / NIGHT / AFTERMATH / ENDED` | Phase colour+icon+label (never colour alone) |
| `UX-HUD-03` | Phase progress | Dawn step (drift→refill→arrivals→recovery→reset→income→Day); Day actions left per seat; Dusk 1–4; Night beats left + stage; Aftermath step 1–8 | Derived from `phase` object in `ClientState` |
| `UX-HUD-04` | Active seat / priority | "World to act (odd cycle)" / "Troupe to act" / "Waiting for engine" / "Awaiting reply" | From `activeSeat`/`priority`; null renders "resolving…" |
| `UX-HUD-05` | Resources delta | `+3 Supplies · +1 card · 4 actions` on Dawn; `+3 responses` on Dusk | Public; flash + log entry |
| `UX-HUD-06` | Seal/score/recorded | score track per seat; recorded-but-unawarded chips | Recorded points are public (`manual.md:825`) |
| `UX-HUD-07` | Timer | countdown only if `config.timerSeconds` | Server-authoritative deadline (§18.5) |
| `UX-HUD-08` | Connection / viewer badges | live/reconnecting; "Troupe" or "World" pill; "spectator" pill | — |

### 7.2 Turn/priority indicator rules

`UX-TURN-01` The UI MUST show **whose input the engine is waiting for** at all times. If it is not the viewer's seat, the action area shows a waiting state naming what the other seat is deciding in **public terms only** ("The World is placing opening specialists", "The Troupe is choosing its Dusk commitment", "The World is choosing which awards to pay").

`UX-TURN-02` Where a decision belongs to the non-active seat (e.g. Troupe's Reply after a World intervention; World's forced choice? — no, forced choices are Troupe's), the HUD's "priority" reason names it: "World may intervene (1 response)" → "Troupe may Reply". The engine's step pointer drives this, not local guesses.

`UX-TURN-03` The viewer's own turn is signalled redundantly: HUD text + border highlight + `aria-live` announcement + optional sound/haptic (settings). Never a colour-only pulse.

`UX-TURN-04` During `Dawn` auto-resolution and `Aftermath` auto-steps, the HUD shows the engine step with a short "resolving" state; no command buttons until it is a player's choice.

### 7.3 Timer (`UI-50`)

`UX-TIMER-01` If timers are enabled (table config), the server supplies a deadline with each prompt/phase (`DECISION: CLI-12`; protocol only says optional server timer). The client renders `mm:ss` from the server deadline, re-syncs on each frame, and NEVER auto-submits.

`UX-TIMER-02` At expiry the server applies a **default legal command** (`PASS`, `DECLINE_NIGHT`, `AFTERMATH_CHOICE` default — `protocol.md` §6); the UI announces "Time — the engine passed/declined for you" and applies the resulting events. The client cannot prevent or pre-empt this.

`UX-TIMER-03` The countdown is paused visually while the client is disconnected but the deadline stands; on reconnect, the HUD shows the authoritative remaining time.

---

## 8. Dawn flow (`UI-20` Dawn panel)

Dawn is mostly engine-resolved; the UI turns it into a **report** plus the World's refill/recovery choices.

| Dawn step | Player interaction | UI |
|---|---|---|
| Drift | World? No — automatic; each surviving Situation +1 (stops at final) | Zone position animations + log lines; `SituationDrifted`/`DawnDriftResolved` |
| Refill to five (or queue end) | **World chooses one of the next two queue cards per refill**, leaving the other at the head; may keep passing the same card; new Situations start at I, do not drift this Dawn | Refill dialog (`UI-16` choice prompt): shows the two cards, choice forces a pick; repeat until five live or queue empty; creation order shown |
| Arrivals | Automatic, after all refills; in creation order; escalation for every position advanced/entered this Dawn; before recovery | Arrival list: "Observatory: +1 grog of the New Mills (support 3/4)"; capacity-blocked arrival shown as "no free place — no arrival" |
| Recovery (only if due) | **World places reserved permanents (public, all at once)**; then **each player secretly chooses destinations for their unbound Plans**; then simultaneous reveal | World placement composer (`RECOVERY_PLACEMENT`); secret destination pickers (`RECOVERY_PLAN_DESTINATIONS`) with privacy screen in hot-seat; reveal summary `PlanDestinationsRevealed` |
| Reset | automatic | "Uses reset · Drives reset · Stun cleared · Steer allowance restored" |
| Fatigue/effort | automatic | Fatigue `new→old` flips; effort raise chips |
| Income | automatic | +3 Supplies, +1 card, 4 Day actions; hand privacy (own draw identity only) |
| Enter Day | automatic | first Day: "World acts first" (odd cycle) or "Troupe acts first" (even cycle) |

`UX-DAWN-01` The Dawn report MUST list every drift, refill, arrival and recovery with the **creation order** it resolved in, because that ordering is rules-significant (`manual.md:383-385`, `manual.md:1015`).

`UX-DAWN-02` **Refill selector** must present exactly the next two queue cards and a "keep passing / choose this one" flow; the unselected card stays at the head (show it marked `next 1`). The selector cannot pick card 3+ (`manual.md:383`).

`UX-DAWN-03` **Recovery is two-stage**: World reserved placement is public first; Plan destinations are secret until simultaneous reveal. The UI MUST hide both players' chosen destinations until the reveal event; in hot-seat it uses the handoff gate before each secret picker (§16).

`UX-DAWN-04` First Dawn (cycle 1) shows "no drift, no refill, no recovery" explicitly and renders the startup resource step (`manual.md:183`).

`UX-DAWN-05` If no recovery is due, the recovery panel is hidden entirely ("Recovery: not due").

`UX-DAWN-06` Dawn choices are mandatory when offered; the only "skip" affordances are the defined ones (World may leave reserved permanents in reserve; Plans may stay unbound).

---

## 9. Day flow (`UI-20` Day panel + `UI-28` action area)

### 9.1 Day HUD

```
DAY · cycle 1 (odd) · World acts first
WORLD ▸ actions 2/4   [Gain Supplies] [Draw] [Prepare] [Reclaim] [Play Plan] [Deploy] [Hire]
                       [Steer] [Seal] [Introduce] [Relocate] [Contain] [Demobilise] [Recruit]
TROUPE  actions 4/4   [Gain Supplies] [Draw] [Prepare] [Reclaim] [Play Plan] [Deploy] [Hire]
                       [Reconnoitre] [Distil] [Rest] [Disperse]
[Pass]   passes in a row: 0/2
```

`UX-DAY-01` Only the **active seat's** action menu is enabled; the other seat sees a read-only menu with disabled reasons and the "waiting" prompt. Actions decrement `phase.actionsLeft[seat]` exactly once (server).

`UX-DAY-02` The Intel reveal window opens **at the start of each Troupe Day turn, before choosing an action** (`manual.md:400`, `manual.md:804-807`); a pass (voluntary or forced) still counts as a turn, so the window opens before it. UI: a small "Spend Intel (optional)" strip appears on the Troupe's Day turns before the action menu; it stays available until the action is submitted.

`UX-DAY-03` **Pass:** `PASS`; two consecutive passes end Day. The UI shows the pass counter and a warning when the opponent just passed ("If you pass, Day ends"). A player with no actions left can only Pass; the UI auto-highlights Pass and disables everything else ("No Day actions remaining").

`UX-DAY-04` Actions and their composers are one generic `DayActionDialog` with per-kind schemas; each records a draft, validates via `legal`, shows cost, then `DAY_ACTION`. No optimistic resource change.

`UX-DAY-05` Day-only Plans cannot be prepared (`manual.md:410`, card entries `manual.md:1503-1546`): the Prepare picker filters them out with reason "Day-only Plan"; Prepare only lists Plans whose window is an intervention/Reply (`manual.md:408`).

`UX-DAY-06` Prepare is face down with a numbered Plan marker; the target Situation and the **paid amount** are public (`manual.md:825`, `manual.md:683`), the identity is private. Preparing is not a Cast (`manual.md:408`, `manual.md:745`) — the UI shows "Prepared (not a Cast)".

`UX-DAY-07` Reclaiming a Plan returns it to hand and ends prepayment; a known identity stays known **and stays face up beside the hand** (`manual.md:409`). UI renders such a card with an "identity known" badge and the normal hand-slot treatment.

`UX-DAY-08` Compulsory Drives/breaks may fire **during** a Day action; the action dialog shows an interstitial "Compulsory event — resolving" (read-only) before continuing the action's next instruction (`manual.md:396`, `manual.md:741`). No extra intervention windows appear.

`UX-DAY-09` Any seat may concede the **whole match** at any time (`manual.md:212`); control lives in the app menu with a two-step confirm; command `CONCEDE_MATCH`; opponent wins immediately.

`UX-DAY-10` When the second consecutive pass ends Day, the UI announces "Day ends — both players passed in a row" and auto-advances to Dusk (`PhaseChanged{dusk}`).

### 9.2 Action composers — fields and previews

Each row: **control** → composer fields shown → cost/preview panel → confirm text. (Command payloads are in `api-usage.md` §12; here the **UX** contract.)

| UI action | Composer UI | Must show before confirm | Notes/rules |
|---|---|---|---|
| Gain Supplies | none | +2 Supplies, cap 12, current→new | `manual.md:406` |
| Draw | none | +1 card, deck count | Empty deck: "draw does nothing" (`manual.md:145`) |
| Prepare | Plan picker from hand (eligible windows only), target Situation picker, marker | printed cost, public paid amount, marker, "not a Cast", prepared count 3 max | `manual.md:408` |
| Reclaim a Plan | own prepared Plans (placed or unbound) | no refund; prepayment ends; known identity retained | `manual.md:409` |
| Play a Day-only Plan | hand picker (Day-only only), card targets/modes per definition | printed cost, all chosen targets, "outside hand/prepared while resolving" | `manual.md:410`; discard publicly after |
| Deploy | tool / deployable power / Attach permanent from hand; target picker (equipment / empty power slot / legal host) | printed cost, destination, host legality, Unique replacement note | `manual.md:411`, `manual.md:1090` |
| Hire | holding picker (own, active) → created grog preview | hire price, destination (World zone or covenant), capacity check | `manual.md:941-946` |
| Reconnoitre (Troupe) | creature with effort picker; Situation picker; mode = gain Intel / reveal item | 1 effort; Intel cap 2; reveal target picker (face-down items there) | `manual.md:422`, `manual.md:815`; Drives resolve after effort, before Intel/reveal (`manual.md:2343`) |
| Distil | creature with Magic picker | 1 effort + 2 Supplies → +1 Vis (cap 3) | `manual.md:423` |
| Rest | creature with printed effort picker | 1 Supply; removes Fatigue; +1 effort up to 2 | `manual.md:424` |
| Disperse | target picker: world specialist/grog/attached permanent (anywhere, incl. reserve for specialists) | 3 Supplies + 1 effort from a creature with printed effort; "removed permanently" | `manual.md:425` |
| Steer | Situation picker (position > I) + price preview | base 1 Supply + Cheap/Costly from state **before** movement; "once per Day"; no arrival | `manual.md:431`, `manual.md:322` |
| Seal | Situation + stage + route picker (only legal: other route open at current position) | no Supply; award bump +1 per seal on Secure; closure permanent | `manual.md:244-254` |
| Introduce | Situation picker from next two queue cards | 1 Supply; enters I in new zone; drifts next Dawn | `manual.md:432` |
| Relocate | power/specialist picker + destination live zone with room | printed Relocate price; keeps Strain/broken/markers/attachments/face | `manual.md:433` |
| Contain | power picker (in play or reserve) | 1 Supply; −2 Strain (min 0); below 3 unbroken | `manual.md:434` |
| Demobilise | power picker at Strain 0 (in play or reserve) | 1 Supply; removed (face-down revealed as discarded) | `manual.md:435` |
| Recruit | Situation with World holding + free support place; profile picker; face up/down | 2 Supplies; unused; new marker; hidden entry announcement fields | `manual.md:436`, `manual.md:790-796` |
| Pass | confirm if it would end Day (opponent already passed) | "Passing costs nothing; two in a row end Day" | `manual.md:398-399` |

`UX-DAY-11` **Payment previews** use the engine's cheapest/costly resolution (`manual.md:1082`): start at declared/printed price, apply largest Cheap and largest Costly once, floor 0, pay once. The composer shows a line item: `printed 2 · Hand-play Costly 1 (World Night only) · panel Cheap 1 = 2`. The client never recomputes the final number for authority; it displays the engine's preview from `legal`/queries, and the server-rejected command surfaces the true reason.

`UX-DAY-12` Hidden-entry announcements (`manual.md:792`): for a face-down Deploy/Recruit/placement, the composer asks for and announces the public parts (action, public entry source, destination, creature type, payment, printed choices other than identity); the hidden profile picker is a `SecretPicker`, results are never echoed to the log.

`UX-DAY-13` Each composer has a "why is this disabled?" affordance listing the failing precondition (phase/turn, action budget, resources, target legality, capacity, unique conflict). Reasons come from server `legal` descriptors where supplied; otherwise client-side presentation reasons must be phrased from the manual rule and never used as authority.

---

## 10. Dusk flow (`UI-20` Dusk panel)

Dusk has four steps (`manual.md:447-459`). The panel is a vertical stepper; each step locks when complete.

| Step | Owner | UI controls | Lock-in |
|---|---|---|---|
| 1. Discard to 7 | Both, simultaneously | If hand >7: multi-select excess; "reveal together" disclaimers; if ≤7: "No discard needed" | `DUSK_DISCARD {cardIds}`; cards discarded are public (`DEC-PROTO-02`) |
| 2. Intel | Troupe | Optional: spend Intel at any Situation with a face-down item; reveal picker per Intel | `INTEL_REVEAL {situationId,targetId}`; each reveal emits `IntelSpent` + `ItemRevealed` |
| 3. Commit or decline | Troupe | **Commit** opens commit composer; **Decline** confirm | `COMMIT_NIGHT {situationId,party,carried}` or `DECLINE_NIGHT` |
| 4. Responses granted | Engine | Display "World receives 3 responses" (even on decline) | `ResponsesGranted` |

`UX-DUSK-01` Discard is **simultaneous**: the UI must not reveal the opponent's discarded cards until the server emits `CardsDiscarded` for both (compare `manual.md:449` "choose any excess cards face down, then reveal them together"). In client terms: each seat sees only its own selection until the reveal event; then both piles are public.

`UX-DUSK-02` Hand limit is 7 **checked at Dusk** (`manual.md:145`): if the hand exceeds 7, the commit/decline controls are disabled until discard is resolved.

`UX-DUSK-03` Discard selection UI MUST NOT let the player discard below 7 (`DUSK_DISCARD` payload is exactly the excess; server validates). Allow "discard all excess at once" and clear per-card reasons.

`UX-DUSK-04` **Intel at Dusk** is optional and occurs before declaring; spending Intel reveals face-down items **at that Situation** of the Troupe's choice (`manual.md:810`). Reveal buttons appear only where Intel > 0 and a face-down item exists.

`UX-DUSK-05` **Commit composer**:
- Target: single live Situation picker (zone cards become selectable; each shows due/tight state).
- Party: 1–3 checkboxes from Troupe creatures with printed effort and **positive available effort** (`manual.md:453`); creatures without effort cannot join; disabled reasons inline.
- Carried: 0–2 from carried-eligible deployed tools or waiting covenant grogs (grog counts as a tool, `manual.md:454`, `manual.md:1000`); tools already used-marked cannot be carried (`manual.md:626`, `manual.md:640`).
- Preview: "party fixed for the whole endeavour", target/party/carried become immutable (`manual.md:456`).
- If no legal party or no live Situation, the UI MUST force Decline ("you must decline") with the reason (`manual.md:456`).

`UX-DUSK-06` **Decline** confirm states the consequence: Night skipped; no cost/Fatigue/overrun point; Aftermath still runs; World still gets 3 responses (`manual.md:457-459`). Decline does not skip the Aftermath stepper.

`UX-DUSK-07` After commit, the board enters "locked party" display: committed party highlighted, home crew dimmed with "home" badge, carried items marked; the target zone gets an `ACTIVE` banner.

`UX-DUSK-08` The World's Dusk UI shows only the response grant and waits; its intervention choices happen in the Challenge/Night flow, not at Dusk.

---

## 11. Night flow (`UI-20` Night panel + `UI-28`)

### 11.1 Night HUD

```
NIGHT · cycle 3 · beat 4/6 · Stage UNDERTAKING · Active: Below the Drowned Scriptorium
TROUPE ACTIONS: [Challenge] [Reconnoitre] [Regroup] [Work an anchor] [Withdraw]
WORLD: 2 responses · power uses at this Situation: Custodian used
[Approach ✓] [Undertaking ●] [Securing ○]
```

`UX-NIGHT-01` Beat budget 6 (`manual.md:459`); the HUD shows beats spent/left and the current stage. There is **no general pass** at Night (`manual.md:471`); Withdraw is always available when the Troupe chooses an action (`manual.md:481`).

`UX-NIGHT-02` Night action menu shows all five actions; each is disabled with reasons where illegal (no effort, no leader available, no face-up anchor, etc.).

`UX-NIGHT-03` When the Troupe picks **Challenge** or **Work an anchor**, the Challenge wizard (`UI-25`) opens. **Withdraw** uses `WITHDRAW` (confirm: chosen person takes new Fatigue; no points/overrun; concessions remain). **Reconnoitre/Regroup** use small composers (target/person); their Reply window still applies (`manual.md:483-489`).

`UX-NIGHT-04` **Intervention/Reply windows are never hidden**: after the Troupe's declared action, the UI explicitly shows "World may intervene (N responses)" and then "Troupe may Reply (or pass)" — even when the World declines, the Reply window opens (`manual.md:485`, `manual.md:530`). The action is not submitted as a single blob: each window is a separate `CHALLENGE_STEP` / `NIGHT_ACTION` follow-up (§12).

`UX-NIGHT-05` A `BeatSpent` indicator updates immediately after the action declaration, not after resolution; the UI labels "beat spent, resolving".

`UX-NIGHT-06` Compulsory Drives/breaks interstitials appear inside any Night action and inside Intel reveals; they are read-only and auto-continue when resolved, before the next choice (`manual.md:741`, `manual.md:2341-2348`).

`UX-NIGHT-07` When the night ends (Secured/Salvaged/Withdraw/overrun), the UI shows an endeavour summary card: outcome, stages cleared, concessions, points recorded, Fatigue applied, grogs destroyed on overrun, then transitions to Aftermath (`manual.md:493-511`, `manual.md:2581`).

### 11.2 Night outgoing-ending taxonomy in UI

The UI MUST distinguish the three levels (`manual.md:511`):

| Level | Values shown |
|---|---|
| Attempt end | clear / fail / Prevented / Negated |
| Stage/endeavour | Secured / Salvaged / Withdrawn / overrun |
| Situation after Aftermath | Secured / Salvaged / World-concluded / Sacrificed |

`UX-NIGHT-08` Withdraw confirm shows "no new points and no overrun point; concessions already recorded remain" (`manual.md:479`).

---

## 12. Challenge wizard (`UI-25`)

Opened by `NIGHT_ACTION{action:CHALLENGE}` or `WORK_ANCHOR`; every step advances with `CHALLENGE_STEP` (or `WORK_ANCHOR_STEP`). The wizard is a **stepper with per-step ownership badges**: who must act, what is public, what is frozen.

### 12.1 Wizard shell

```
┌ CHALLENGE — *Below the Drowned Scriptorium* · UNDERTAKING · Step 3 of 7 ──────────────┐
│ [1 Declare ✓] [1b Intel ✓] [2 World ✓] [2b forced ✓] [3 Reply ●] [4 Pending] [5 Allocate] [6 Cast] [7 Check] │
│  Declared: Route A · Leader Tomas · reserved 1 effort      Frozen so far: route, leader │
│  Requires (current panel): Lore 3 · after intervention: Lore 3  (+0)                   │
│  ┌─────────── main step panel ───────────────────────────────────────────────────────┐  │
│  │  Troupe: invoke one eligible Plan, or pass.                                       │  │
│  │  Hand: [The Answer Already Sent] [Hold the Result Together] …                     │  │
│  │  Prepared at this Situation: [P1 known: The Last Contingency]                      │  │
│  │  [Pass Reply]   [Invoke Plan…]                                                     │  │
│  └───────────────────────────────────────────────────────────────────────────────────┘  │
│  [Cancel? no — steps 1+ are spent]        Cost so far: beat 1 · Tomas effort reserved  │
└─────────────────────────────────────────────────────────────────────────────────────────┘
```

`UX-CHAL-01` The wizard MUST display, persistently: declared route (or anchor requirements), leader and reserved effort; current-stage requirements recomputed at each panel read; frozen elements after step 5; costs already paid; who owns the current step.

`UX-CHAL-02` The wizard MUST NOT offer "back" for steps that have spent costs or recorded Casts/declarations. Steps 1, 2, 3 are irreversible once submitted (each emits events); a "cancel attempt" control does not exist in the rules (`manual.md:547` — exactly one allocation; costs stay paid).

`UX-CHAL-03` Each step has an explicit "engine is resolving compulsory events" state; the wizard waits for the events frame before rendering the next step.

`UX-CHAL-04` The Troupe may **fail or concede only at step 7** (except Prevent/Negate early endings). The client never offers concede earlier.

### 12.2 Step definitions

| Step | Owner | UI controls | Server gate / events | Rule anchor |
|---|---|---|---|---|
| **1 Declare** | Troupe | Stage route picker (A/B with open/closed/sealed marks) **or** anchor target picker (face-up creature with anchor; power must be unbroken; grog pair = two different capabilities at 1, fixed); leader picker (committed, effort ≥1), reserve 1 effort notice | `AttemptStarted`, `RouteDeclared`/`AnchorDeclared`, `BeatSpent` | `manual.md:565-568` |
| **1b Intel** | Troupe | Optional: spend Intel at the active Situation; reveal picker; "skip" | `IntelSpent`, `ItemRevealed`, optional `DriveFired`/`PowerBroke` between spends | `manual.md:570`, `manual.md:804-810` |
| **2 Intervention** | World | If responses >0: intervention source list (local power safe/Overdrive; prepared Plan at this Situation (free); hand Plan (printed+Costly 1, once/Night); specialist; local World grog; Complicate); each with price, response cost, eligibility reason, and required targets/modes; **Decline** | `InterventionInvoked`, `PlanIdentityRevealed` (if a Plan is invoked), `ResourcesPaid`, `DriveFired`, `PowerBroke`; effect pending | `manual.md:515-524`, `manual.md:572-576` |
| **2b Forced choice** | Troupe (when printed) | Generic choice prompt from the intervention Plan (e.g. *The River Keeps Its Price*: lose 1 Supply **or** raise clause; *Shelter on Their Terms*: accept/refuse; *Everyone Has a Better Offer*: World gains 1 Supply **or** raise clause) | `ForcedChoiceMade`; then Reply | `manual.md:577`, `manual.md:1587`, `manual.md:1635`, `manual.md:1685` |
| **3 Reply** | Troupe | Optional: invoke one eligible Plan (prepared at this Situation or from hand at printed cost, no surcharge); eligibility checked (e.g. contribution plans need matching capability pending modifier; cancellation needs an intervention; clause-answer reserves external slot); **Pass** | `ReplyInvoked`, `InterventionCancelled` (if cancellation), `PlanIdentityRevealed`, `CastRecorded` (spell), Drives/breaks | `manual.md:530-539`, `manual.md:580-583` |
| **4 Pending effects** | Engine | Read-only: applies surviving intervention effects (modifiers, Stun, suppression); Prevent → attempt ends (leader effort released; no allocation/base Cast/concession) | `InterventionApplied`, `EffectApplied`, `StunApplied`, `AttemptPrevented` | `manual.md:584-587` |
| **5 Allocate & pay** | Troupe | Allocation table: leader contribution (or none), ≤1 assistant (matching positive capability), ≤1 external source (carried unused tool/grog, or contribution Plan in Reply), ≤1 boost (Push on a contributing unfatigued person / Vis on Magic); clause-answer capability choice if reply effect; live cost total; **Freeze package** | `AllocationFrozen`, `EffortSpent`, `FatigueGained`, `ToolUsed`, `VisSpent`, `CastRecorded` (base Magic), commitment `DriveFired`/`PowerBroke`; Negate ends attempt | `manual.md:589-599`, `manual.md:616-634` |
| **6 Base Cast / Counter-Magic** | Engine | Read-only: base Cast record if any Magic contribution; Counter-Magic suppression | `CastRecorded`, `CounterMagicApplied` | `manual.md:601-604` |
| **7 Check** | Troupe (outcome choice) | Read-only requirements vs frozen sources; if all met → "Clear stage" button; else **Concede** (shows +1 World point per unmet clause, becomes Salvaging) or **Fail** | `RequirementRead`, `StageCleared` / `StageFailed` / `ClauseConceded`, `SalvageStarted`, `EndeavourSecured`/`Salvaged`/`Overrun` | `manual.md:606-614`, `manual.md:644-658` |

`UX-CHAL-05` **Step 1 route picker** renders each stage as two route cards with clauses; closed routes show strikethrough+lock; sealed stage routes show shield+"only open route"; selecting a route highlights its clauses and pre-fills the requirement readout. For Work an anchor, the picker is the anchor target list and the requirement readout uses the printed anchor (`manual.md:547`).

`UX-CHAL-06` **Leader picker** shows committed creatures with available effort; it MUST reserve 1 effort and display the post-reservation state ("Ysabel 2 → 1 reserved"); a creature without effort is not selectable. For a grog anchor, two capability dropdowns (different capabilities) are part of step 1 and freeze thereafter (`manual.md:567`, `manual.md:1103`).

`UX-CHAL-07` **Step 2 World intervention list** groups sources:

| Group | Items | UI price line | Hidden-info handling |
|---|---|---|---|
| Local power | the active Situation's unbroken power, if not used this Night | safe 2 Supplies / Overdrive 1 Supply + 1 Strain (only at Strain 0–1) | if face down, the UI shows "face-down power — activating reveals it"; choosing it reveals via events before payment (`manual.md:517`) |
| Prepared Plan here | free (response only) | "prepared — 0 Supplies" | identity hidden unless known; invoking reveals it |
| Hand Plan | printed + Costly 1; once per Night | "printed 2 + hand-play 1 = 3" | World sees identity; Troupe sees reveal event |
| Specialist here | unused specialist | printed Supply price | face-down specialist reveals on activation |
| Local World grog | unused grog in zone | 1 response + 1 Supply | public |
| Complicate | raise one existing requirement +1 (max 3), cannot add capability | 2 Supplies | — |
| **Decline** | — | — | — |

`UX-CHAL-08` **Eligibility-first** for interventions: illegal choices show disabled reasons ("wrong window", "must change a requirement", "power used this Night", "needs an existing clause below 3", "anchor attempts cannot be affected by this grog"). The World's step also shows the current route/clauses and pending modifiers it would change.

`UX-CHAL-09` **Step 3 Reply** shows eligibility filters: cancellation plans only if an intervention exists; contribution plans need an offered capability matching the declared route including pending World modifier; prepared vs hand costs; no World surcharge for Troupe; a Plan that reserves the external slot for clause satisfaction is labelled "reserves external slot — no tool or other source". Troupe may always Pass Reply (`manual.md:531`).

`UX-CHAL-10` **Step 5 allocation table**:

| Role | Slots | UI constraints |
|---|---|---|
| Leader | 1, compulsory | must be declared; contribution optional; effort already reserved |
| Assistant | 0–1 | committed, pays 1 effort, must contribute a positive matching capability; cannot be leader; Stun/restrictions honoured |
| External | 0–1 | one carried unused tool **or** carried grog **or** the one Reply contribution Plan; blocked if Reply reserved the slot for clause satisfaction; tools marked used when allocated |
| Boost | 0–1 | Push (contributing unfatigued person → Fatigue +1) **or** Vis (person's Magic +1); neither creates a capability |

The table computes preview contributions **from the engine's frozen values preview**; client shows per-clause totals and overage (surplus never moves; `manual.md:628`). "Pay & freeze" is a single confirm.

`UX-CHAL-11` After freeze, the UI switches to a **read-only "locked package"** view; no reallocation controls remain (`manual.md:596`, `manual.md:609`). Attempt-close cleanup (discard invoked Plans, remove consumed Ethereal) renders as the wizard closing events (`manual.md:614`, `manual.md:2369-2379`).

`UX-CHAL-12` Step 7 shows the **frozen allocation vs current requirements** side by side with clause-by-clause status; the concession dialog lists exactly the unmet clauses and the World points each adds. On last-beat Securing, a concede completes as a **Salvage**; a last-beat non-final clear-with-concession **overruns immediately** — the UI explains which case applies before confirming (`manual.md:650-656`, `manual.md:2579`).

`UX-CHAL-13` **Stun** UI: targets are named at step 2 (not the leader; needs available effort / unused carried tool; positive matching capability); step 4 applies; Stunned crew/tools show badge and remain in the party. The leader is never shown as a valid Stun target (`manual.md:692-702`).

`UX-CHAL-14` **Prevent/Negate** endings: the wizard shows early-end panels with what was paid and what did not happen (no allocation for Prevent; no base Cast/concession for Negate) (`manual.md:586`, `manual.md:598`).

`UX-CHAL-15` **Anchors:** Work an anchor uses the same wizard with kind=anchor; step 7 offers no concession, only "Anchor succeeds/fails"; a clean match on a power breaks it (no retreat if the clean anchor causes the break), on a specialist/grog removes it; the target must be face-up at declaration and an unbroken power (`manual.md:478`, `manual.md:758-760`, `manual.md:1100-1105`).

`UX-CHAL-16` **Shelter on Their Terms** is the only intervention that moves a Situation during Night: the wizard announces the choice at step 2b and, at step 4, visibly advances the named Situation with its arrivals and re-reads requirements (`manual.md:1635-1641`); the active Situation stays the original target.

---

## 13. Aftermath stepper (`UI-20`) and scoring panel (`UI-35`)

### 13.1 Stepper

The Aftermath always runs, even after a decline (`manual.md:835`). The stepper is a full-screen sequence with a progress rail; steps auto-advance except World choices.

| Step | Owner | UI | Server |
|---|---|---|---|
| 1 Containment | World | Discharge composer: for each unused response, choose a power with Strain and pay 1 Supply → −1 Strain; repeat while affordable; "finish" ends step; remaining responses lost | `ContainmentDischarged` |
| 2 Capture | Engine | Read-only capture list: Secured/Salvaged/overrun target; World-concluded final-position Situations; exact awards/rewards captured before removal | `CaptureRecorded` |
| 3 Departures & awards | Engine + World reward placement | Read-only departures feed with reasons; World chooses order and destination for World-concluded reward holdings after departures (surviving zone with empty holding slot, else reserve) | `DeparturesResolved`, `RewardHoldingGained` |
| 4 Hold | Engine | Read-only provisional Hold income list: live after step 3, at/past Hold position, unpaid marker, Hold: none ineligible; step-4 panel effects (e.g. Funding) applied | `HoldRecorded`, panel effects |
| 5 Cap | World | **Choose which whole Situation-income awards pay** (must be as close to 4 as whole awards allow, never more); UI shows all conclusion/Hold awards, remaining cap, selected sum, "unpaid still departs/gives reward" note | `SituationIncomeCapped` |
| 6 Capacity | World (if >5 live) | Choose exactly the excess Situations to sacrifice | `SituationsSacrificed` |
| 7 Award & end check | Engine | Award sequence: Troupe awards, Situation income, concessions, overruns, card points; score count-up; end check (score ≥10 or cycle 10) | `PointsAwarded`, `GameEnded` |
| 8 Close cycle | Engine | Fatigue aging (old removed, new kept), records cleared, next cycle Dawn | `FatigueAged`, `CycleEnded`, `PhaseChanged{dawn}` |

`UX-AFTER-01` The stepper never offers choices that belong to the other seat; non-owner sees "The World is choosing which awards to pay (cap 4)".

`UX-AFTER-02` Step 5 MUST make the whole-award constraint explicit: selection toggles whole awards only (no splitting), shows running total and "must be ≤4 and as close to 4 as whole awards allow" (`manual.md:857-860`). Selecting an illegal combination is prevented in UI and re-validated server-side.

`UX-AFTER-03` Unpaid items remain visibly marked: unpaid conclusion lost (grey, "unpaid — departs"), unpaid Hold keeps its marker unused and shows "marker stays unused; full award later" (`manual.md:860`, `manual.md:1264`).

`UX-AFTER-04` Step 6 sacrifice count shows "live after step 3: n / must sacrifice exactly m"; selecting fewer/more is blocked; sacrifice gives no points and makes recovery due (`manual.md:862-866`).

`UX-AFTER-05` Step 7 end check messages: "Either score ≥10 — game ends" or "Cycle 10 reached — game ends"; higher score wins; equal = draw (`manual.md:210`). If not ended: "Game continues to cycle n+1".

### 13.2 Scoring panel (`UI-35`)

Visible always (collapsible), detailing the ledger:

```
SCORE   Troupe 2   World 3     recorded (not yet awarded): Troupe 0 · World 2
SITUATION INCOME this Aftermath:  conclusion awards 2+1 · Holds 1  = 4  (cap 4, paid 4)
CONCESSIONS this cycle: 1 · OVERRUNS: 0 · CARD POINTS: 0
WHY:  Choir Holds: paid 1  ·  Observatory conclusion 2−1(hold) = 1  ·  …
```

| ID | Score panel element | Source |
|---|---|---|
| `UX-SCORE-01` | Scores + recorded-only totals | `PlayerState.score`, `recordedPoints` |
| `UX-SCORE-02` | Situation-income composition + cap bar | `scorePreview` (§protocol §4) |
| `UX-SCORE-03` | Concession/overrun/card points this cycle | ledger |
| `UX-SCORE-04` | Hold markers paid/unpaid per Situation | zone state |
| `UX-SCORE-05` | End-check condition preview | `manual.md:210` |

`UX-SCORE-06` Points display is never colour-only ("+2" chip with icon and label). Score change flashes and logs the award.

---

## 14. Log/timeline (`UI-27`), event detail, replay

### 14.1 Log

`UX-LOG-01` The log lists every applied event visible to the viewer, newest last (scroll pinned to bottom until user scrolls up), grouped by cycle/phase/beat. Each entry: timestamp (server), phase tag, actor, human text, event type (technical view toggle), visibility badge (`public`/`private to you`).

`UX-LOG-02` Human-readable templates come from a localisation file keyed by event type; unknown event types render their type + pretty JSON in "technical" mode only (never a blank line).

`UX-LOG-03` **Hidden information in log:** events never carry hidden payloads. A hidden identity appears as "a face-down creature" until `ItemRevealed`/`PowerRevealed`, then entries can note "identity revealed". The log MUST NOT reconstruct hidden info by correlating events.

`UX-LOG-04` Filters: cycle, phase, actor, event family, "only my private events", "only rules events", text search. Default: all events, newest at bottom.

`UX-LOG-05` The log is the acceptance-test oracle for replay parity: replaying the log must reproduce the same visible state (`CLIENT-REPLAY-01`).

### 14.2 Event detail (`UI-38`)

Click/tap an entry → detail popover with: event type, payload (redacted-safe JSON), spec rule references when supplied, resulting state deltas ("Supplies 7 → 5"), and a "why is this legal?" link that opens the relevant rule section in the rules drawer (`UI-46`).

### 14.3 Replay viewer (`UI-11`)

`UX-REPLAY-01` `/table/:gameId/replay` renders a read-only board from the event log with a timeline scrubber, play/pause, step-forward/back, phase jumps, and a "jump to event" search. Participants may access it; observers only if enabled (`protocol.md` §2.1).

`UX-REPLAY-02` Replay NEVER reveals information that was not public to the viewer at that point in the game. For a participant replay, own-private data may be shown only for events whose sequence point has passed AND whose visibility included that seat — i.e. replay renders through the same redaction pipeline as live play (`CLIENT-REPLAY-02`).

`UX-REPLAY-03` Replay is a review mode: no commands, no timers, no "undo". The live table is unaffected.

`UX-REPLAY-04` A participant may download the event log as JSON from replay (support/diagnostics); hidden fields are projected per viewer before download (`DECISION: CLI-13`; confirm with Lead — protocol exposes `GET /replay` for participants).

---

## 15. Hidden-information UX

### 15.1 What the client receives

The client receives **only** its own private projection (`protocol.md` §5, `domain-model.md` §9). The following table is the complete display contract; a component that needs more is a bug.

| Object | Public fields rendered | Private fields (own viewer only) | Never in the client |
|---|---|---|---|
| World face-down power/specialist/grog | opaque id, marker no., creature type, zone/assignment, face-down, attached permanents, public state markers (e.g. a power's Strain is public even face down, `manual.md:825`), current status | if viewer=World: the profile/card identity and its private choices | other viewers: profile id/name |
| Prepared Plan | owner, Situation (or unbound), marker number, amount paid, prepaid, face-down, knownIdentity flag (+ name when true) | owner viewer: the card identity if not yet revealed | opponent: identity until reveal |
| Hand | card count | owner viewer: card identities + definition data | opponent/observer: identities |
| Deck | count | — | order, contents |
| Opening/Recruit/Deploy hidden choice | the fact of the action, destination, type, payment, printed non-identity choices (`manual.md:792`) | World viewer: chosen profile | Troupe/observer: profile |
| Recovery plan destinations | after reveal: destination + plan marker/known identity | before reveal: nothing; own viewer sees own pending choice | opponent: destination before reveal |
| Set-aside Situations | count (12) | — | contents |
| Intel | counts | — | (no hidden data) |
| Discard piles | card identities (public) | — | — |
| Face-down broken/revealed histories | reveal events once public | — | earlier hidden state |

`UX-HIDDEN-01` **Face-down rendering (`UI-10` face-down variant):** mask pattern + `FACE DOWN` label + creature-type icon + marker number. No art, no initials, no colour hint, no tooltip with a name, no `title` attribute. Screen-reader label: "Face-down World specialist, marker 4, at Below the Drowned Scriptorium, support place 2."

`UX-HIDDEN-02` **Its own hidden identity:** the World viewer sees the real name plus a "hidden from Troupe" pill (lock icon). The label must not imply the Troupe can see it.

`UX-HIDDEN-03` **Known prepared Plans:** a revealed Plan stays face down physically but shows `known` (eye icon) + rules name + "identity known" to both seats (`manual.md:821`); its marker, owner, placement and paid amount remain visible (`manual.md:825`).

`UX-HIDDEN-04` **Hand privacy in shared environments:** cards render fully only when the hand panel is the active private surface. On lobby/spectator/result/handoff screens the hand is never partially rendered; transitions do not animate card faces. No card faces in page title, notifications, toasts or URL.

`UX-HIDDEN-05` **No client-side secret inference:** components MUST NOT batch private data into separate requests, compare payload sizes, or perform timing correlation. All private data arrives through the single projected snapshot/event stream.

`UX-HIDDEN-06` **Reveals are atomic:** on `ItemRevealed`/`PowerRevealed`/`PlanIdentityRevealed`, the UI converts the existing opaque object in place (same visual slot, now face up/known) and logs the reveal; it never reorders the board to signal a reveal.

`UX-HIDDEN-07` **Intel reveal flow:** only available in the three windows (`manual.md:804-807`): start of Troupe Day turn, Dusk before declaring, Challenge step 1b at the active Situation. The picker lists face-down items **at that Situation** only; spending Intel on a Situation with no face-down item is disabled ("nothing here to reveal" — `manual.md:811`). Each reveal logs `IntelSpent` + `ItemRevealed`; after each reveal, compulsory Drives/breaks appear before further spending (`manual.md:570`).

`UX-HIDDEN-08` **Reconnoitre:** Day = any live Situation (`manual.md:815`); Night = active Situation only; mode chosen at composer (gain Intel, cap 2, vs reveal one item). If both modes are unavailable (Intel 2 and no face-down item), the action is disabled with that reason (`manual.md:2367`).

`UX-HIDDEN-09` **Observer mode:** observer projection omits both hands and all unknown identities; observers see face-down tokens as face-down. The spectator log carries public events only (`protocol.md` §5.2).

`UX-HIDDEN-10` **Privacy leaks to audit in tests:** DOM text, `aria-label`s, `data-*` attributes, component props snapshots, console logs, error toasts, offline cache, browser history/state, and CSS-only hidden elements. Hidden strings MUST NOT exist in the DOM at all, not merely be visually obscured (`client-ux.md` hidden-info vectors).

### 15.2 Hidden-information acceptance matrix

| Scenario | Expected client behaviour |
|---|---|
| Troupe inspects a face-down World creature | public fields only; zoom says "identity hidden" |
| World inspects its own face-down creature | full identity + "hidden from Troupe" pill |
| Troupe spends 1 Intel at a Situation | picker lists face-down items only there; reveal updates both viewers; log entry |
| Troupe attempts Intel with 0 Intel / nothing face down | disabled with reason; no command emitted; if forced via raw socket the server rejects |
| World plays a hidden Plan from hand at Night | invocation reveals Plan identity at step 2 (`manual.md:537`); UI updates after event |
| Opponent hand size changes | only the count changes; no card names appear anywhere |
| Spectator views the table | hand counts only; face-down tokens stay face-down; no private log lines |
| Hot-seat seat switch | previous seat's private surfaces unmounted and wiped before the next viewer renders (§16) |

---

## 16. Local hot-seat privacy mode

`UI-43` `HotSeatGate` implements shared-device play (`DECISION: CLI-05`).

### 16.1 Model

- Both seats belong to the same table and the same device. The server still has two seat identities; commands are sent with the acting seat's token.
- **At any time the device displays exactly one seat's private projection.** The opponent's hand/identities are absent from the DOM and memory.
- Public board + log are always visible (they are public anyway).

`DECISION: CLI-11` — Hot-seat client architecture: the app holds two seat sessions but renders **one** viewer profile at a time; switching viewer clears the private store slice, unmounts private components, refetches/serves the other viewer's public state + private slice, and only then shows the handoff "revealed" screen. No combined "both hands" view exists in v1. (Needs Lead confirmation; §23 SPEC-GAP-08.)

### 16.2 Flow

```
┌──────────────────────────────────────────────────────────────────────┐
│  Hand the device to the WORLD player.                                │
│  [ the Troupe screen is hidden — tap to hand over ]                  │
│         Tap only when the device is with the right player.           │
└──────────────────────────────────────────────────────────────────────┘
        ↓ tap
┌──────────────────────────────────────────────────────────────────────┐
│  Now playing: WORLD                          [Hide & pass ▸]         │
│  Private surfaces visible on this screen.                            │
└──────────────────────────────────────────────────────────────────────┘
```

`UX-HOTSEAT-01` A `HotSeatGate` appears **before any private view**:

| Trigger | Gate appears |
|---|---|
| Start of a seat's own decision that involves private choices (hand, hidden identities, secret picks) | yes |
| Public-only decisions (e.g. World chooses to Seal, Troupe declares a route with no Intel) | optional — setting: always gate per decision (safest default) / gate only when private data shown |
| Between two consecutive steps owned by the same seat | no re-gate unless the screen shows a new class of private data and the setting is "always" |
| Opponent's step after your command | gate to the opponent before rendering "waiting" (so you don't see their private step screen) |
| Game end / replay | gate before showing any per-seat private replay data |

`UX-HOTSEAT-02` `HandoffGate` MUST be a full-screen opaque surface that replaces the whole app viewport (no translucent overlay over a partially visible hand). Background content is unmounted, not blurred (`CLIENT-UX-03`).

`UX-HOTSEAT-03` Each private screen has a persistent **Hide & pass** control in the header and a configurable **auto-hide** (default 60 s idle) that returns to the gate. Auto-hide never submits commands.

`UX-HOTSEAT-04` The "always gate" setting is default ON for the first game on a shared device and is remembered per table.

`UX-HOTSEAT-05` While gated, no live region announces the hidden screen's content; only "Handoff required — tap to continue as <seat>".

`UX-HOTSEAT-06` The log rail in hot-seat displays public events for both seats, but **own-private events only for the currently revealed seat**; when gated, the private event rows are absent (not hidden). This means hot-seat replay/log review requires gating per seat.

`UX-HOTSEAT-07` Spectator and hot-seat modes are mutually exclusive in v1.

---

## 17. Observer/spectator mode (optional)

`UI-42` `SpectatorBanner`.

`UX-SPECT-01` Spectators join via an opt-in link only after both players consent in the lobby/settings; host can disable at any time before the game ends (`protocol.md` §6; `DECISION: CLI-06`).

`UX-SPECT-02` Spectator UI = public projection + public log + phase HUD; no command panels, no hand, no hidden identities. The action area shows "Spectating — you cannot act."

`UX-SPECT-03` Spectators cannot request snapshots as a seat, cannot switch to a seat, and cannot download replays unless enabled.

`UX-SPECT-04` If a spectator's connection reconnects, it re-syncs from `welcome` with the observer projection; no seat tokens involved.

---

## 18. System states, errors, reconnect and replay

### 18.1 Connection state machine (`UI-06`)

| State | Trigger | UI |
|---|---|---|
| `connecting` | app boot / route enter | skeleton table; "Connecting to table…" |
| `authenticating` | token exchange | full-screen spinner |
| `syncing` | `welcome` received, projecting | progress "Catching up…" |
| `live` | seq current | normal table; live dot |
| `reconnecting` | socket close/error | non-blocking banner "Connection lost — reconnecting (attempt 2)"; controls disabled |
| `offline` | browser offline | banner + "You can read the board; commands are disabled" |
| `stale` | seq mismatch | auto-resync banner; one retry (§18.2) |
| `ended` | game ended | result screen; no commands |
| `fatal` | version mismatch / invariant abort | blocking screen with reload/support actions |

`CLIENT-07` Reconnect MUST resume at the current phase/step; it MUST NOT replay commands or duplicate in-flight commands. Draft composer inputs may persist locally but MUST NOT auto-send.

`CLIENT-08` The UI is usable read-only while reconnecting from the last known state, clearly marked as possibly stale ("last updated 00:41 ago").

### 18.2 Error taxonomy and UI

| Code (`protocol.md` §7) | UI treatment | Command state |
|---|---|---|
| `ILLEGAL_COMMAND` | toast + inline composer error + rule link; refresh legal; highlight the offending field | discarded (not retried) |
| `WRONG_PHASE` / `NOT_YOUR_TURN` | toast "Not your move — the game state advanced"; force snapshot resync | discarded |
| `INSUFFICIENT_RESOURCE` | inline composer cost error with current→required; legal refresh | discarded |
| `ILLEGAL_TARGET` | inline target error + zone highlight reset | discarded |
| `STEP_MISMATCH` | wizard resyncs to the current step pointer from snapshot | discarded |
| `STALE_STATE` | silent auto-resync + retry the command **once** with the new `expectedSeq`; if it fails again show "State changed — review and try again" | retried once |
| `DUPLICATE_COMMAND` | treat as success (idempotent `commandId`); reconcile state from events | reconciled |
| `VERSION_MISMATCH` | blocking "Reload required" screen | n/a |
| `TABLE_FULL` / `INVALID_INVITE` | lobby error copy | n/a |
| `GAME_ENDED` | result screen | n/a |
| `INTERNAL_INVARIANT` | blocking "Game paused for diagnosis — your log has been preserved" + replay link | n/a |

`UX-ERR-01` Error copy is written for players: what happened, what did not happen ("no resources were spent"), and what to do next. Error payloads never include hidden identifiers (`protocol.md` §5.3); the UI MUST NOT try to explain more than the message says.

`UX-ERR-02` **No optimistic mutation:** a command displays as "pending" (spinner on the confirm button) only; costs, hands, board and score do not change until events arrive. If the server rejects, nothing visually rolls back (nothing changed).

`UX-ERR-03` A failed command MUST leave the composer open with the same draft where safe to retry (illegal target: keep draft, clear invalid target; stale: reconcile then prompt).

`UX-ERR-04` When the server emits an error for the *other* seat's action (should not happen), the UI only shows the public events.

### 18.3 Reconnect and resync

`CLIENT-09` Reconnect procedure: (1) reopen WS with seat token; (2) `welcome` → replace `game`/`legal`/`log` from snapshot; (3) `ACK_STATE{seq}`; (4) resume. If `welcome` fails because the game is over, go to result/replay.

`CLIENT-10` Resync on gap: if an `events` frame has `seq > lastSeq + 1`, request a snapshot (`GET /tables/:id` or a protocol resync request — `DECISION: CLI-14`: add `RESYNC` WS message or REST snapshot; assumption §23) and replace state; never apply a gap silently.

`CLIENT-11` Reconnect during a wizard restores the wizard from `attempt.step` in the snapshot (step pointer, frozen fields, legal inputs); the user sees "Resumed at step 3 (Reply)".

`CLIENT-12` Reconnect mid-secret-choice (Dusk discard, recovery destinations, hot-seat gate) restores the private pending decision only for the owning viewer; the other viewer sees a generic waiting state.

`CLIENT-13` Presence: a disconnected opponent shows "opponent disconnected — game paused? no — waiting" (engine does not pause; `architecture.md` §5); timer (if any) continues; no auto-forfeit in v1 (`DECISION: CLI-15`).

`CLIENT-14` Reconnect telemetry: attempt count, duration, snapshot size, gap events — logged without hidden data.

### 18.4 Screen state matrix

| State | UI-10 table | Action area | Log | Lobby | Replay |
|---|---|---|---|---|---|
| `connecting/syncing` | skeleton | disabled | hidden | normal | skeleton |
| `live`, viewer's decision | normal | enabled for legal choices | live | n/a | n/a |
| `live`, opponent decision | normal | read-only waiting | live | n/a | n/a |
| `reconnecting` | last-known + stale chip | disabled | frozen | normal | frozen |
| `offline` | last-known + offline chip | disabled | frozen | error | frozen |
| `stale` | last-known | disabled until resync | frozen | n/a | n/a |
| `ended` | read-only board + result | replaced by result | complete | n/a | available |
| `fatal` | error screen | hidden | hidden | n/a | link |

### 18.5 Timers (client side)

`UX-TIMER-04` Countdown display only; server owns expiry. On expiry events arrive as normal (`PASS`, `DECLINED`, `AFTERMATH_CHOICE` default) and the log marks "automatic (timeout)".

`UX-TIMER-05` A timeout MUST never submit a hidden choice on a player's behalf: server defaults are public/simple options only (`protocol.md` §6; `DECISION: CLI-12`). The UI shows which default was applied and that resources were not spent.

---

## 19. Responsive layout (tablet/mobile)

### 19.1 Breakpoints

| ID | Breakpoint | Target | Layout mode |
|---|---|---|---|
| `UX-RESP-01` | ≥1280 px | desktop/laptop | `desktop`: 3-column board, persistent log |
| `UX-RESP-02` | 768–1279 px landscape | tablet | `tablet`: 2-column; player strips as tabs; log drawer; wizard as right-side panel |
| `UX-RESP-03` | 768–1279 px portrait | tablet portrait | `focus`: single column; bottom tab bar; wizard fills viewport |
| `UX-RESP-04` | <768 px | phone | `focus-compact`: bottom sheets; sticky phase + prompt; card rows |
| `UX-RESP-05` | pointer coarse / touch | any | tap targets ≥44×44 px; no hover-only actions; long-press = secondary; pinch-zoom allowed on card zoom |

`UX-RESP-06` The **current decision panel always wins layout priority**: when it is the viewer's turn, the action area auto-expands (bottom sheet/full panel) and is dismissible to consult the board without losing the draft.

`UX-RESP-07` Wizard layout: stepper becomes a segmented progress bar; the step panel is scrollable; confirm buttons pinned at the bottom above the safe-area inset.

`UX-RESP-08` Hand on phone: horizontal swipeable cards with snap; selected card lifts; "selected count" chip; discard multi-select uses checkmarks and a sticky action bar.

### 19.2 Wireframes

`tablet (landscape)`:

```
┌───────────────────────────────────────────────────────────────────────────┐
│ header · phase HUD · connection                                            │
├──────────────────────────────────┬────────────────────────────────────────┤
│ WORLD strip (collapsible)        │ LOG DRAWER (tab)                        │
│ QUEUE  [next1][next2][…]         │                                         │
│ DISTRICT  [zone][zone][zone]…    │ ┌ PROMPT / ACTION (right panel) ──────┐ │
│                                  │ │ Dusk: choose target, party, carried │ │
│ RESOLVED [ … ]                   │ │ [Commit] [Decline]                  │ │
│ TROUPE strip (tabs: crew/hand)   │ └─────────────────────────────────────┘ │
└──────────────────────────────────┴────────────────────────────────────────┘
```

`phone (portrait)`:

```
┌─────────────────────────────┐
│ header · CYCLE 3 · NIGHT    │  sticky
│ beat 4/6 · Undertaking      │
├─────────────────────────────┤
│                             │
│  DISTRICT  (swipe zones)    │
│  [← zone 2 of 5 →]          │
│  *Below the Drowned…*       │
│  power ▣  support ▣▣        │
│  Plans P1   Intel oo        │
│                             │
├─────────────────────────────┤
│ [DISTRICT] [CREW] [HAND] …  │  tab bar
├─────────────────────────────┤
│ ⟡ ACTION NEEDED — Reply     │  bottom sheet handle
│ [open]                      │
└─────────────────────────────┘
```

`UX-RESP-09` Cards/zone content collapse in this priority when narrow: name + position → power/support counts → seals/Intel/Hold → prepared Plans/attachments. All counts remain reachable in the zone inspector (tap zone → detail sheet) — no information removed on mobile.

---

## 20. Accessibility

`CLIENT-A11Y-01` Conformance target: **WCAG 2.1 AA** (contrast ≥4.5:1 body text, ≥3:1 large text/UI boundaries), keyboard-complete flows, screen-reader labels for every state badge, `prefers-reduced-motion` honoured, 200% text zoom without loss (layout reflows).

| ID | Requirement |
|---|---|
| `UX-A11Y-01` | Every interactive element is a real button/link/checkbox/radiogroup; no click-only divs. |
| `UX-A11Y-02` | Focus order follows reading order: header → board → prompt/action → hand → log. Skip link "Skip to action". |
| `UX-A11Y-03` | Focus is moved deliberately: wizard step change focuses the step heading; dialog focus trap; on close, focus returns to the invoking control. |
| `UX-A11Y-04` | Live regions: `role=status` polite for phase changes and opponent moves; `role=alert` assertive for errors and "your turn". Timer announcements at 60/30/10 s only if timer enabled. |
| `UX-A11Y-05` | Cards/tokens are described as lists in the accessibility tree with a full accessible name including state: "Below the Drowned Scriptorium, major Situation, position III, tight, Hold unused, power slot: Custodian Under Water, Strain 2, used; support 2 of 4 occupied…". |
| `UX-A11Y-06` | Clause/route readouts use text equivalents (`Lore 2, met; Stealth 1, unmet`) not glyph-only. |
| `UX-A11Y-07` | Tables (allocation, scoring) are semantic tables with headers; on mobile they become labelled definition lists but keep the same relationships. |
| `UX-A11Y-08` | Motion: drift/flip/award animations reduced/removed under `prefers-reduced-motion`; no infinite pulse as the only "your turn" signal. |
| `UX-A11Y-09` | Colour-blind safety: every state carries icon/shape/label (§21); themes tested for deuteranopia/protanopia/tritanopia. |
| `UX-A11Y-10` | Screen-reader privacy: hidden-information content is never rendered; hot-seat gate replaces the tree; announcements never read hidden card names. |
| `UX-A11Y-11` | Keyboard map (see below) documented in-app via `?` help; single-key shortcuts are disabled while a text field has focus. |
| `UX-A11Y-12` | Timed prompts: warn before timeout; timer display is not the only indicator (progress bar + text). |
| `UX-A11Y-13` | Zoom/readability modes: "large card text" and "high contrast" settings; no horizontal scroll at 200% zoom on phone. |
| `UX-A11Y-14` | Error messages associated with their field via `aria-describedby`; focus moves to the error summary. |

### 20.1 Keyboard map (defaults)

| Keys | Action |
|---|---|
| `Tab` / `Shift+Tab` | move focus |
| `Enter` / `Space` | activate focused control |
| `←/→` | move within board zones / hand cards / tabs |
| `↑/↓` | move within lists, log, menu items |
| `Esc` | close dialog/drawer (not an irreversible action) |
| `?` | keyboard help + rules drawer |
| `Alt+1..5` | jump to District / Crew / Hand / Log / Action |
| `Alt+L` | focus log search |
| `Alt+A` | open the action panel if it is the viewer's decision |
| `Alt+P` | "pass" when legal (requires confirm if it ends Day) |
| `Alt+H` | hot-seat hide & pass (hot-seat mode only) |

---

## 21. Colour and state encoding (never colour alone)

### 21.1 Encoding rule

Every state has **at least two** of: colour token, icon/shape, text label, pattern/hatch/border style. Colour is the fastest cue, never the only one (`CLIENT-UX-06`).

### 21.2 State encoding table

| State | Colour token | Icon/shape | Text/label | Pattern |
|---|---|---|---|---|
| Open route | `--state-available` (green-teal) | `▸` route arrow | `Open` | solid border |
| Closed by tight threshold | `--state-muted` (grey) | lock icon | `Closed (tight)` | strikethrough |
| Sealed route | `--state-sealed` (violet) | shield icon | `Sealed` | diagonal hatch + permanent badge |
| Hard route ◆ | `--text-primary` | ◆ diamond | `Hard route` | ◆ marker before route letter |
| Requirement met | `--state-positive` (blue) | check circle | `Met` | filled pips |
| Requirement unmet | `--state-negative` (red) | hollow circle | `Unmet` | hollow pips |
| Modified clause | `--state-info` (cyan) | up arrow `+N` chip | `Modified +1` | dashed underline |
| Suppressed contribution | `--state-muted` | circle-slash | `Suppressed` | strike + grey |
| Face down (unknown) | `--state-private` (indigo) | mask icon | `Face down` | hatched card back |
| Known identity | `--state-info` | eye icon | `Known` | eye badge |
| Your turn / priority | `--state-active` (amber) | play triangle | `Your turn` | thick border + no pulse-only cue |
| Waiting / opponent | `--state-neutral` | hourglass | `Waiting for World` | dotted border |
| Due Situation | `--state-warning` (orange) | alarm bell | `Due` | corner ribbon + label |
| Tight Situation | `--state-warning` | lock/◆ combo | `Tight` | corner ribbon |
| Hold unused / paid | `--state-gold` | coin outline / coin filled + check | `Hold unused` / `Hold paid` | filled/hollow marker |
| Intel available | `--state-info` | dot counters | `Intel 2` | 0–2 dots |
| Prepared Plan | `--state-private` | plan marker `P1` | `Prepared` | numbered tab |
| Used this Night | `--state-muted` | rotate arrow | `Used` | corner fold |
| Drive fired | `--state-warning` | flame | `Drive fired` | flame badge |
| Broken power | `--state-negative` | crack | `Broken (Strain 3)` | cracked border |
| Stunned | `--state-negative` | starburst | `Stunned until Dawn` | badge |
| Fatigued new | `--state-warning` | solid dot | `Fatigued (new)` | filled dot |
| Fatigued old | `--state-muted` | hollow dot | `Fatigued (old)` | hollow dot |
| Ethereal consumed | `--state-muted` | fading ring | `Consumed` | dashed outline |
| Disabled control | `--state-disabled` | lock/slash | reason in tooltip + inline text | reduced opacity + not focusable (still in DOM for SR reason) |
| Error | `--state-negative` | alert triangle | error text | toast + inline |
| Success | `--state-positive` | check | confirmation text | flash + log |
| Spectator | `--state-neutral` | eye | `Spectating` | badge |
| Reconnecting | `--state-warning` | plug icon | `Reconnecting…` | banner |
| Private to you | `--state-private` | key icon | `Only you can see this` | lock pill |

`UX-COLOR-01` Contrast: all text/icon combos meet AA on both light/dark themes; semantic tokens are defined in one theme file (`tokens.css`) and never hard-coded per component.

`UX-COLOR-02` Patterns/hatching/shape marks remain visible in high-contrast mode and when colour is disabled.

`UX-COLOR-03` Red/green are never the only distinction for legal/illegal, paid/unpaid, open/closed (icons + text always accompany).

`UX-COLOR-04` Owner/seat identity uses a **glyph + name + border pattern** (Troupe = circle motif, World = ring motif) rather than seat colours alone, so colour-blind and monochrome users can attribute every token.

---

## 22. Quality bar, performance and instrumentation

| ID | Requirement |
|---|---|
| `CLIENT-PERF-01` | Command acknowledgement visible <100 ms locally; event render <100 ms; first meaningful table paint <2 s on mid-range tablet; replay scrub 60 fps for a 10-cycle game. |
| `CLIENT-PERF-02` | Event batching: multiple events per frame coalesced into one render; log list virtualised ≥500 entries; board diff by zone id. |
| `CLIENT-PERF-03` | Skeleton/suspense states for boot, snapshot, replay; no layout shift when the hand/deck counts change. |
| `CLIENT-QUAL-01` | Error boundary around the table route: on crash, offer reload + replay link, never a blank screen. |
| `CLIENT-QUAL-02` | Deterministic UI tests: `data-testid` conventions `screen-*`, `zone-<id>`, `btn-<action>`, `card-<id>`, `wizard-step-<n>`, `log-entry-<seq>`, `toast-<code>`; no test ids on hidden identities. |
| `CLIENT-QUAL-03` | Telemetry events (no hidden data): command submitted/rejected (code), phase durations, reconnect counts, wizard step durations, timer expiries. |
| `CLIENT-QUAL-04` | Feature flags local: `spectator`, `hotseat`, `timers`, `replayDownload`; defaults per PLAN. |
| `CLIENT-QUAL-05` | i18n-ready strings from a message catalogue; canonical game terms from RC1.0 preserved (PLAN D9): keyword, placed/unbound, reserve, recorded points, etc. The UI MUST NOT rename rules terms ("prepared" not "banked", "placed at a Situation" not "bound"). |
| `CLIENT-QUAL-06` | No client-side rules engine, no duplicated legality logic beyond presentation filters (server `legal` is authoritative; presentation filters must mirror but never override). |

---

## 23. Decisions and open questions

### 23.1 Client decisions (defaults chosen)

| ID | Decision | Rationale |
|---|---|---|
| `DECISION: CLI-01` | React 18 + Vite + TypeScript; Zustand-style store from `ClientState`. | PLAN D1/D6; single language; snapshot/event store fits. |
| `DECISION: CLI-02` | SPA routes `/`, `/join/:inviteCode`, `/table/:gameId`, `/table/:gameId/replay`; seat token in memory/sessionStorage only. | Deep-link onboarding + privacy. |
| `DECISION: CLI-03` | No art; data-driven `Card` from the data package; data version pinned to `specVersion`. | PLAN D6, S11; version safety. |
| `DECISION: CLI-04` | Board = ordered zone cards (creation order), not a fixed tabletop photo. | Rules order matters (`manual.md:1015`); responsive. |
| `DECISION: CLI-05` | Hot-seat mode is a first-class lobby option, display-privacy only. | PLAN D2; same authority model. |
| `DECISION: CLI-06` | Spectators off by default; host-consented; public projection only. | ARCH §3, `DEC-PROTO-04`. |
| `DECISION: CLI-07` | Timers optional; no countdown when unset. | `DEC-PROTO-03`. |
| `DECISION: CLI-08` | Every `events` frame includes refreshed `legal` array. | Keeps UI legality lockstep; avoids race. |
| `DECISION: CLI-09` | Client keeps last state + bounded 500-event log; full history via replay. | Memory; replay exists. |
| `DECISION: CLI-10` | Lost seat token cannot be recovered in v1; host can issue a fresh invite. | No accounts (PLAN D5). |
| `DECISION: CLI-11` | Hot-seat renders one viewer at a time and wipes the other's private slice on switch. | Privacy on shared device. |
| `DECISION: CLI-12` | Timer deadlines are server-supplied; client display only; timeout default actions are public/simple. | Server authority; avoid hidden choices. |
| `DECISION: CLI-13` | Participants may download their own projected event log from replay. | Diagnostics/support; no hidden data. |
| `DECISION: CLI-14` | Add an explicit resync path (`RESYNC` WS message or `GET /tables/:id` snapshot) for sequence gaps. | Robust reconnect; protocol lacks a named resync. |
| `DECISION: CLI-15` | No auto-forfeit on disconnect in v1; engine waits (unless timer is configured). | `architecture.md` §5. |
| `DECISION: CLI-16` | Notifications/sound/haptics off by default, opt-in; never include hidden data in notification text. | Privacy + accessibility. |
| `DECISION: CLI-17` | "Always gate per decision" is the hot-seat default. | Simplest privacy guarantee. |
| `DECISION: CLI-18` | Public human-readable event titles come from a catalogued template per event type; technical detail is opt-in. | Readability; log is the story. |
| `DECISION: CLI-19` | The rules reference drawer renders Quick Reference + Glossary excerpts from a shipped local file generated from RC1.0; it is an aid, not normative. | Onboarding; matches `reference-apparatus` contract. |
| `DECISION: CLI-20` | The client never animates hidden information (no card-flip previews, no identity silhouettes). | Prevent inference leaks. |

### 23.2 SPEC-GAPs handed to Lead

| ID | Gap | Proposed resolution / owner |
|---|---|---|
| `SPEC-GAP-UI-01` | **Protocol has no setup-phase command** for the World's opening specialist placements (`manual.md:170-173`), yet `START_GAME` is host-only and runs the whole setup pipeline. | Add `SETUP_SPECIALIST_PLACE {situationId, profileId, face}` + `SETUP_COMPLETE` (or make `START_GAME` stop at setup step 4 and emit `SetupAwaitingPlacements`). Owner: Lead/protocol. |
| `SPEC-GAP-UI-02` | `INTEL_REVEAL` is listed only under Dusk, but Intel windows include the start of a Troupe Day turn and Challenge step 1b (`manual.md:804-807`). | Allow `INTEL_REVEAL` during Day-Troupe-window and define the Challenge 1b variant (currently under `CHALLENGE_STEP`). Owner: Lead/protocol. |
| `SPEC-GAP-UI-03` | `CommandDescriptor` shape is undefined; the UI needs per-input schemas, enabled/disabled reasons, cost previews to build composers. | Define `CommandDescriptor { type, step?, inputs, enabled, reasons[], preview }`. Owner: Lead/protocol. |
| `SPEC-GAP-UI-04` | Aftermath interactive steps: step 1 discharge (World picks power per response+Supply) and step 3 reward-holding placement (order+destinations) are choices, but the protocol says `AFTERMATH_CHOICE` covers "cap selection, sacrifice selection, and any printed optional choices". | Add `AFTERMATH_CHOICE` variants for step 1 and step 3 (step 4 panel effects too if optional). Owner: Lead. |
| `SPEC-GAP-UI-05` | Challenge step 7 needs an explicit **outcome** input (concede/fail) and steps 4/6 auto-resolution vs `CHALLENGE_STEP` step-pointer advancement is unspecified. | Define `CHALLENGE_STEP{step:7,input:{outcome:'clear'|'concede'|'fail'}}` and clarify who advances auto steps (engine auto-emits with `AttemptAdvanced`). Owner: Lead. |
| `SPEC-GAP-UI-06` | No spectator join/auth endpoint or observer token flow (`protocol.md` mentions viewer='observer' but only REST routes for seats). | Add `POST /tables/:id/observe` + observer token/read-only WS. Owner: Lead. |
| `SPEC-GAP-UI-07` | Hot-seat mode has no protocol/auth representation (two seats, one device, one active viewer). | Decide: two seat tokens held client-side with viewer switch + server-side `SET_VIEWER`/reconnect, or a `hotseat` config with per-seat session tokens. Owner: Lead. |
| `SPEC-GAP-UI-08` | Simultaneous private choices (Dusk discard reveal, recovery Plan destinations) need a pending-decision model so one seat can commit before the other without leaking; protocol has single commands but no partial-state projection rules. | Define pending-decision semantics + when `CardsDiscarded`/`PlanDestinationsRevealed` fire (only after both) and what each viewer sees meanwhile. Owner: Lead. |
| `SPEC-GAP-UI-09` | Hidden-entry "public announcement fields" (`manual.md:790-796`) must be machine-readable per card so composers know which choices are public vs secret. | Card data needs `announcement` metadata (public fields vs private identity); effect-dsl/card-catalogue dependency. Owner: Lead/WS4/W2. |
| `SPEC-GAP-UI-10` | `welcome`/`events` frames do not include `legal` (CLI-08 assumption); `GET /tables/:id` public-info shape undefined (needed for waiting room). | Confirm framing + define public table info. Owner: Lead. |
| `SPEC-GAP-UI-11` | Replay endpoint shape/pagination/redaction-by-viewer for participant replay is undefined. | Define `GET /tables/:id/replay?viewer=` response (events projected for that viewer, paginated) and whether observers may request it. Owner: Lead. |
| `SPEC-GAP-UI-12` | Duration/deadline fields for optional timers are absent from phase frames (`config.timerSeconds` exists in domain-model only). | Add `deadlineAt` to prompt/phase payloads when timers enabled. Owner: Lead. |
| `SPEC-GAP-UI-13` | Draw from empty deck: rule says "drawing from an empty deck does nothing" (`manual.md:145`) — is the Day Draw action still legal (a no-op action cost)? UI needs to know whether to disable or allow-with-warning. | Confirmed by engine legality (prefer allow if action is legal but no-op; UI shows "deck empty — draw will do nothing"). Owner: WS1/Lead. |

### 23.3 Manual references that shaped UI (traceability)

Setup `manual.md:157-189`; table at a glance `manual.md:288-307`; phases `manual.md:364-459`; Night `manual.md:461-541`; Challenge `manual.md:543-704`; powers/Drives/breaks `manual.md:721-768`; Intel/hidden `manual.md:786-829`; Aftermath/departures/recovery `manual.md:831-895`; holdings/grogs/attachments `manual.md:897-1105`; Quick Reference `manual.md:2547-2586`; teaching diagrams `manual2.md:89-123`; walkthrough `manual2.md:214-367`.

---

## 24. Coverage

| Area | Delivered |
|---|---|
| Screens/surfaces | 20 route-level screens/panels (`UI-00`–`UI-50`), including lobby, setup wizard, table, zone inspector, phase panels, Night wizard, Aftermath stepper, scoring, log, replay, result, spectator, hot-seat gate, settings, error/offline states |
| Table regions | World strip, queue, 5–7 zones, zone sub-elements, reserve, resolved pile, covenant, equipment, hand/deck/discard, resources, beat track, score/recorded ledger, seals, Intel, Hold, attachments, prepared Plans |
| Phase flows | Setup (7 steps), Dawn (7 sub-steps + recovery), Day (16 actions + pass + Intel window), Dusk (4 steps), Night (5 actions + intervention/Reply windows), Challenge (steps 1, 1b, 2, 2b, 3, 4, 5, 6, 7), Aftermath (8 steps), scoring/end, replay/reconnect |
| Hidden information | 7-object visibility contract, face-down/known rendering, hand/Plan/deck privacy, hidden-entry announcements, observer filtering, hot-seat privacy gate, DOM-level leak auditing |
| Quality | Error taxonomy (13 codes), resync/reconnect states, timers, responsive breakpoints (4), accessibility (WCAG AA + 14 rules + keyboard map), state encoding (28 states × 4 channels), performance/test hooks |
| Hand-off | 20 decisions, 13 SPEC-GAPs with proposed resolutions, protocol/command alignment in `api-usage.md`, vectors in `../testing/vectors/client-ux.md` |

**Next:** [`api-usage.md`](api-usage.md) — connection lifecycle, command/event usage, redaction and control→command mapping.

