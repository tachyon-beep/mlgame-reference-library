# Language consolidation audit — Night Over Wernford RC1.0

**Date:** 3 November 2026.
**Status:** proposal only. No manual, data, protocol or UI wording has been changed by this audit.
**Scope:** `manual.md`, `manual2.md`, the `systems/` specification package, situation/card data names, engine command/event names and client labels.
**Method:** full-text extraction, paragraph and 12-gram duplication analysis, glossary diff, and targeted scans for competing variants. Counts below are from **Manual 1** unless stated; Manual 2 repeats essentially the same rules text, so its counts are close (usually +3–10%).

---

## 0. Headline findings

1. **The two manuals are one rules text plus a wrapper.** Components, Setup, Part One (Rules), Part Three (Card Reference), Timing, Glossary, Quick Reference and Credits are **100% paragraph-identical**. Only the front matter, “A first cycle, step by step” and the worked examples differ.
2. **468 paragraphs are exact duplicates** (88.8% of Manual 1’s paragraphs, 77.4% of Manual 2’s); 12-word shingle overlap is **88.1% / 81.4%**. The 207-line glossary is byte-identical (144 entries).
3. **The worked examples have already diverged.** They cover the same beats but Manual 2 has 81 example paragraphs against Manual 1’s 45; 32 are Manual-1-only and 68 are Manual-2-only. There is no single source of truth.
4. **The highest-risk collisions are words already doing two jobs:** `Hold`/`Holding`, `Match`, `Concede`, `Counter`/`Counter-Magic`, `Token`/`Token marker`, `Marker`, `Side`, `Name`, `Target`, `Check`, `Response`/`Reply`/`Intervention`, `Active Situation`/`live Situation`, and `Attempt`/`Endeavour`/`Challenge`.
5. **A separate tier of terms is used constantly but is not defined at all:** `Window` (76 uses), `Step` (~100), `Turn`, `Phase`, `Check`, `Match`, `Piece`, `Item`, `Material`, `Opening`, `Safe`, `Tier`, `Profile`, `Seat`, `Controller`/`Owner`, `Visiting`.
6. **The downstream schema already mirrors the duplication:** situations store both `reward` and `securedReward`/`worldConcludedReward`; `hardRoutes` duplicates each route’s `hard` flag; `tightFrom`/`finalPosition` duplicate per-position booleans; `positions[]` stores panels.

The rest of this document separates the problems into structural duplication, word collisions, synonym clusters, undefined terms, canonical hierarchies, style, downstream naming, and a proposed consolidation order.

---

## 1. Structural duplication (fix this first)

### 1.1 Section overlap

| Section | Manual 1 paragraphs | Identical in Manual 2 | % |
|---|---:|---:|---:|
| Components | 9 | 9 | 100% |
| Setup | 9 | 9 | 100% |
| Part One: The Rules | 208 | 208 | 100% |
| Part Two: Worked Examples | 45 | 13 | 28% |
| Part Three: Card Reference | 197 | 197 | 100% |
| Timing and edge cases | 15 | 15 | 100% |
| Glossary | 1 block | identical | 100% |
| Setup + Quick Reference | 11 | 11 | 100% |
| Credits and licence | 4 | 4 | 100% |

Manual 2’s unique material is the front matter (32 substantial paragraphs), “A first cycle, step by step” (32 paragraphs), and the expanded worked examples. Manual 1’s unique material is “The world of the game” and the shorter examples.

### 1.2 What this means for terminology

Every term change is currently a **two-book edit**, and the books already prove they drift (examples differ). The glossary is duplicated verbatim, so it is a copy rather than a control. The Quick Reference restates rules already stated in Part One, and the card reference restates per-card rules again; that layering is useful for play, but only if the normative source is single.

### 1.3 Recommended structure

**Option A (recommended): one normative reference + one teaching companion.**

- Manual 1 becomes the single normative reference: rules, card reference, glossary, quick reference, timing.
- Manual 2 keeps only what is genuinely different: the setting introduction, the first-cycle walkthrough, the longer examples, and links like “see Manual 1 §4.3” instead of reprinting rules.
- Generate the glossary, quick reference and card reference from one structured source (the data files plus a glossary data file), so a term change is made once.
- Keep a “normative source” banner and version in both books.

**Option B: one combined book with Learn and Reference parts.** Same single-source requirement, one cover and one PDF.

If both full books must be retained for production reasons, add an explicit rule: **Manual 1 is normative; Manual 2 is derivative and may not introduce new rule wording.** A CI-style diff should fail if the shared sections diverge.

---

## 2. Same word, different concept (highest confusion risk)

These are the places where a reader can plausibly misunderstand a rule without any typo being present.

| Term | The competing senses (evidence) | Risk | Proposed consolidation |
|---|---|---|---|
| **Hold** | (a) score position / income / marker / “Hold: none” (`manual.md:203`, `233`, `852–860`, `2468`); (b) ordinary verb (“hold”); (c) part of **Holding**, the property token (`manual.md:2469`). The glossary itself has to warn that they are unrelated. | Very high: `Hold` and `Holding` appear hundreds of times together. | Rename the score term, e.g. **Yield** (Yield position, Yield income, Yield marker, Yield paid, Yield: none). Keep **Holding** untouched. Alternative: rename Holding to **Establishment** and keep Hold — much larger data/card change. Decide once; do not keep the warning as the solution. |
| **Match** | (a) the whole game (“concede the whole match”, `manual.md:212`); (b) the result of comparing clauses (“clean match”, “failed match”, “Securing match”, `manual.md:478`, `613`, `758`, `760`, `1101`, `1219`). | High: “match” in an attempt is read as the game. | Retire **match** from rules. Whole game = **game**. Clause comparison = **Check** (step 7) or **attempt result**. Rewrite “clean match” as “clean attempt”; “Securing match” as “Securing route/Check”. |
| **Concede** | (a) defined action: pay World points per unmet clause (`manual.md:2427`); (b) resign the whole game (`manual.md:212`). | High: the same word changes what is being lost. | **Concede** only for clause checks; **Forfeit** (or Resign) for the whole game. Mention both explicitly in the glossary. |
| **Counter** | (a) a physical resource/state counter (`manual.md:2430`; Components `117`); (b) `Counter-Magic` (`manual.md:2431`); (c) generic “counter” in “creates a rule, counter, action or trigger” (`manual.md:1123`). | Medium–high: physical vs magical vs verb. | Keep **Counter** only as the physical counter noun. Always write **Counter-Magic** in full. Ban generic “counter” as a verb in rules; use “answer”, “Prevent”, “Negate” or name the effect. |
| **Token** | (a) a game permanent created from a definition (glossary `Token`); (b) “token markers”, the numbered physical markers (`manual.md:114`); (c) “token definitions” / reference cards (`manual.md:111–113`); (d) “token-only power”. | High: the game object and its physical ID marker share the word. | Keep **Token** for the game object. Rename (b) to **token ID marker** (or “numbered tag”). Use **reference card / definition** for (c). Never say “token” for a bare marker. |
| **Marker** | (a) token ID marker; (b) state markers: Hold/Drive/funding/Stun/seal/position/used (`manual.md:117`); (c) Plan marker (`manual.md:116`); (d) “marker side”. | High: many different physical objects are all “markers”. | Define **Marker** as a physical state/identity marker, then always qualify: **token ID marker**, **state marker**, **Plan marker**, **position marker**, **seal marker**. Rename new/old “side” to new/old **face**. |
| **Side** | (a) new/old side of a Fatigue marker (`manual.md:390`, `710`); (b) a holding’s side, i.e. Troupe/World (`manual.md:1795`); (c) “either seat” (`manual.md:79`). | Medium: side of a card vs side of a player vs holding ownership. | Use **face** for the physical new/old orientation; **controller** for who owns/controls a holding; **seat** for player position. Avoid “side” except in card names/flavour. |
| **Name** | (a) choose/designate (“Name a face-up creature”, `manual.md:478`; “Name one committed person”, `1661`); (b) printed title (“rules name”, `151`); (c) identity (“named public entry”, `790`; “named card/holding”, `980`). | High: “name” reads as both “choose” and “identify”. | Use **Choose** for selection. Use **printed name / title** for card identity. Reserve **named** for a public-identity entry (“named public entry”). Never use “name” as the verb of a choice in a procedure. |
| **Target** | (a) noun: the Situation/route/creature chosen (`manual.md:247`, `452`); (b) verb: choose a target (`manual.md:1117`, `retarget`); (c) adjective: “targeting effects” (`manual.md:2488`); (d) the glossary does **not** define Target, although “Active Situation” does (`manual.md:2401`). | High: target of an attempt vs target of a card vs the target Situation. | Define **Target Situation** (the Dusk target) and **target** (any chosen object for an effect). Use **Choose** for the verb. Keep “targeting” only in card text with a clear object. |
| **Check** | (a) Challenge step 7 comparison (“final check”, `manual.md:760`; “stage check”); (b) game-end check (`manual.md:210`, `376`); (c) verify preconditions (“check payment”, `410`); (d) hand limit “checked at Dusk” (`145`). | High: a named procedure step vs generic verification. | Define **Check** = the step-7 comparison for a stage; define **Game-end check**. Use **Verify** for precondition checks. Remove “checked at Dusk” — the hand limit is simply enforced at Dusk. |
| **Response** | (a) the World’s three-response resource (`manual.md:2507`, `136`); (b) defined in the Intervention entry as “the World’s one paid response” (`manual.md:2472`), which makes intervention and response synonyms; (c) “one answer” in teaching prose (`manual.md:19`). | Medium–high: the resource and the action. | **Response** = the World resource only. **Intervention** = the World action that spends it. **Reply** = the Troupe action. Remove “answer” from rules; “one answer” is teaching flavour only. |
| **Phase** | Used for the cycle structure (“Phase” table header, `manual.md:370`) and “scoring phase” (`manual.md:2402`); not in the glossary. | Medium: competes with Stage/Step. | Define **Phase** = Dawn/Day/Dusk/Night/Aftermath, and use it consistently. If Phase is not adopted, call them “steps of the cycle” and never “phase”. |
| **Window** | 76 uses (`manual.md:148`, `396`, `400`), no glossary entry; means a timing opportunity for a type of response. | Medium–high: readers infer rules from an undefined label. | Define **Window** = a period in which a specific action/response is legal (Intel window, intervention window, Reply window), and list the canonical windows. Otherwise replace with “step” or “opportunity”. |
| **Turn** | “your turn” on Day (`manual.md:396`), “Day turn” (`400`), “turn the marker” / rotate a card (`123`, `390`); no glossary entry. | Medium: player turn vs physical rotate. | Define **Turn** = one player’s Day opportunity. Use **rotate/flip** for physical orientation; never “turn” a card/marker in rules. |
| **Transaction** | Only appears in the glossary definition of Attempt (`manual.md:2409`: “Challenge or Work an anchor transaction”). | Low–medium: an extra synonym for Attempt. | Delete **transaction**; say “Attempt (a Challenge or Work an Anchor)”. |
| **Safe** | Used as the paired cost with Overdrive (“safe or Overdrive cost”, `manual.md:517`), later “Safe: pay 2 Supplies” (`732`); Overdrive is defined (`2483`), Safe is not. | Medium: one of the two prices is undefined. | Add **Safe activation** to the glossary as the paired term to **Overdrive activation**, or rename to **Standard activation** and **Overdrive activation**. |
| **Repair** | One use: “a power … may be repaired” (`manual.md:81`); no rule, action or glossary entry. | Medium: implies a procedure that does not exist. | Remove the word, or define exactly what repairs Strain/broken state (Contain? recovery?). Do not leave a fictional procedure in a summary. |
| **Piece** | Undefined umbrella for removable/Ethereal objects (`manual.md:441`, `596`, `1080`, `2371`); sometimes seems to mean permanent, sometimes card-or-token. | Medium: used where precision matters (cleanup/removal). | Either define **Piece** = any permanent or Plan represented by a card/token, or replace each use with **permanent**, **creature**, **holding**, **attachment**, **Plan**. Prefer replacing. |
| **Item** | “carried item” (`manual.md:123`, `271`), “face-down item” (`422`, `810`); not defined. In practice: a tool/grog in the party, or any face-down object at a Situation. | Medium: two different scopes. | Replace with specific terms: **carried piece** (tool/grog), **face-down object** (creature/Plan), **external source** where the slot matters. |
| **Material** | Narrative umbrella for non-point rewards and defending pieces (`manual.md:16`, `60`, `81`, `220`); undefined. | Low–medium: summary prose, not procedure. | Keep in introduction only. In rules use the actual object (holding, power, specialist, Supplies, Vis). |
| **Opening** | Setup-specific adjective: opening hand (`manual.md:145`), opening arrivals (`170`), opening placement (`790`), opening five (`168`); no glossary entry. | Medium: competes with Setup. | Define **Opening** compounds in the glossary, or replace with **setup** consistently (“setup hand”, “setup arrivals”, “setup placement”). Pick one and apply to code/UI too. |
| **Tier** | Used once for minor/major eligibility and tight threshold (`manual.md:236`); no glossary entry. | Medium: schedule-defining term undefined. | Add **Tier** (Minor/Major) to the glossary and to data documentation. |
| **Profile** | Only **Grog profile** is defined; the body also says specialist profiles (`manual.md:111`), holding profiles (`115`, `117`), current profile (`124`), token definition (`279–281`). | Medium: printed definition vs current derived profile. | Define **Profile** = a creature/holding’s current printed stat block; **Definition** = the printed reference for a card/token; use **current profile** for the post-Enhancement state. |
| **Controller / Owner** | Both used in rules (`manual.md:966`, `980`, `1090`, `1117`); defined only inline at `1117`; absent from the glossary and used as data fields. | Medium: “controller” and “owner” are not interchangeable. | Add both to the glossary with the existing inline definitions: **Owner** = whose deck/setup/effect supplied the permanent; **Controller** = who controls it now. |
| **Visiting** | “Visiting Troupe creatures” / “visiting party” (`manual.md:271`, `845`, `1096`, `2385`), not defined; appears to mean the committed party at the target zone. | Medium: a fifth label for the party. | Retire **visiting**; use **Party** (committed) and **at the target Situation** / **in the target zone** where location matters. |
| **Home** | Rules state for uncommitted persons (`manual.md:456`, `491`, `2470`), but also ordinary “stay home” prose and “home” as the covenant. | Medium: state vs place. | Define **Home** as a person state (not in the party); say “at the covenant” for the place. Avoid “home” as a zone name. |
| **Secure / Secured** | The glossary defines **Secured** (`manual.md:2517`), but the body uses “a Secure” as a noun and “Secure’s destruction” (`manual.md:185`, `501`, `653`, `662`, `2390`). | Medium: the result and its cleanup are named differently. | **Secured** is the result (and adjective). **Secure** is a verb only (“Secure a Situation”); never “a Secure”. Rewrite “a Secure or a Salvage” as “a Secured or Salvaged result”. |
| **Withdraw / Withdrawal** | The cycle outcome table lists “Withdraw” (`manual.md:375`), the ending hierarchy lists it as an outcome (`501`), and the prose says “withdrawal ends the endeavour” (`662`). | Medium: action vs result names differ. | **Withdraw** = the action; **Withdrawn** = the result/outcome. Add both forms to the glossary. |
| **Tag** | Explicit alias: “Tag: Alias for keyword” (`manual.md:2533`); Keyword says “also called a tag” (`2475`, `1056`). | Low now, higher later: “tag” is a natural name for token ID labels. | Remove the alias. Use **Keyword** only; keep “tag” free for physical token labels if needed. |

---

## 3. Same concept, different words (synonym clusters)

Counts are Manual 1 occurrences (case-insensitive approximate). These are not all errors; some are deliberate flavour. The rule should be: **one rules term per concept; flavour words are allowed only in narrative/teaching copy, never in a procedure, card text or glossary definition.**

| Concept | Variants found | Recommendation |
|---|---|---|
| The whole game | game (34), match (11), session (0) | **Game** everywhere. Retire Match. |
| The repeating round | cycle (44 lowercase + headings), round (1, only in the glossary definition of Cycle) | **Cycle**. Delete “round”. |
| The job / problem | Situation (350), job (22), problem (8), trouble (6), target (42) | **Situation** in rules and cards. Keep job/problem/trouble in the introduction only. “Target” is a role, not a synonym. |
| The Situation being attempted | active Situation (19), live Situation (27), target (42); no “target Situation” | **Live Situation** = any on table; **Target Situation** = chosen at Dusk. Retire Active Situation. “Current position/stage” is fine relative to the target. |
| The player groups | Troupe (136), World (139), player (54), seat (4), side (5); “Troupe player”/“World player” = 0 | **Seat** = Troupe or World; **player** = the person; avoid “side”. Use “Troupe creature”/“World creature” for pieces. |
| The team and subsets | crew (32), party (21), person (31), people (21), “crew member” (8), “Troupe creature” (several), visiting (5), home (several) | **Crew** = everything a player has (including grogs); **Party** = 1–3 persons committed; **Person** = effort-bearing starting creature; **Troupe creature** = printed category; **Home** = uncommitted person state. Retire “crew member” for persons unless it includes grogs, and retire “visiting”. |
| One Night’s job | endeavour (41), attempt (110), challenge (84), “Night attempt” (1), “anchor attempt” (13), transaction (1) | **Endeavour** = the whole Night declaration; **Attempt** = one Challenge or Work an Anchor; **Challenge**/**Anchor attempt** = attempt types; **Night action** = any of the five beat-spending actions. Retire “Night attempt” and “transaction”. |
| The beat/action unit | beat (43), Day action (72), Night action (7), action (150) | **Beat** = budget unit; **Night action** costs one beat; **Day action** is the Day resource. Never use “action” unqualified in a procedure. |
| The structure above/inside a stage | stage (91), step (89), phase (2), window (76) | Adopt the four-level ladder in §5.1: **Phase** (cycle) → **Stage** (Approach/Undertaking/Securing) → **Step** (numbered procedure) → **Window** (response opportunity). They are not interchangeable. |
| Position on a track | position (130), “step along tracks” (1), place (25 as verb/noun), track (9) | **Position** only. “Move one step along its track” should be “advance one position”. **Track** = the sequence of positions; **Panel** = what a position offers. |
| Plan states | Plan (255), prepared Plan (17), unbound (13), “placed Plan” (0), hand Plan/prepared/resolving | Use the defined lifecycle in §5.5: **Hand Plan** → **Prepared Plan** {**Placed**, **Unbound**} → **Resolving** → **discarded**. “Prepared” includes unbound; say “prepared and placed” when location matters. |
| The response economy | response (47), Reply (65), intervention (122), answer (18) | **Response** = World resource; **Intervention** = World action; **Reply** = Troupe action. Retire “answer” from rules. Do not define Intervention as “a response”. |
| Attempt/endeavour outcomes | clear (20), clean (19), secured (68), salvage/salvaging (20/7), concede (11), fail (15), overrun (21), withdraw (15), decline (6), pass (4) | Use the outcome ladder in §5.4. **Pass** = end your Day turn; **Decline** = skip Night; **Withdraw** = leave an endeavour; **Concede** = pay points for unmet clauses; **Fail** = attempt did not meet clauses; **Prevent/Negate** = attempt stopped; **Secured/Salvaged** = endeavour result; **Overrun** = beat budget exhausted. |
| Visibility | hidden (15), face-down (42), unknown (4), conceal (5), reveal (64), known (11), public (41) | Use §5.6: **Face down / face up** (physical), **Hidden** (keyword), **Revealed**, **Known identity**, **Public/Private**. Retire “concealed/unknown” as rules terms. |
| Objects and components | creature (119), person (31), power (235), specialist (125), grog (245), token (108), piece (18), permanent (87), card (82), item (12), component | Use the object ladder in §5.7. **Card** and **Token** are origins; **Permanent** is in-play; **Marker**/**Counter** are physical; **Reference card/Definition** is printed. Retire Piece/Item from procedures where a specific noun exists. |
| Capacity | slot (47), place (25), space (2), capacity (11), limit (14), maximum (23), cap (18) | **Slot** for power/holding/support positions; **Capacity** for the total; **Maximum** for resource ceilings; **Cap** only for Situation income. Decide whether “support places” become “support slots” (§8 decision). |
| Movement of Situations | drift (15), advance (8), move (82), steer (20), retreat (5), progress (1), relocate (46) | **Drift** = automatic Dawn advance; **Advance** = any forward move; **Steer** = World Day move back; **Retreat** = break/overrun move back; **Relocate** = move a piece, never a Situation; **Move** = only as a generic verb. Retire “progress”. |
| Situations entering play | arrival (75), escalation (64), entry (several), introduce (5), refill (14), summon (3) | **Escalation line** = printed list; **Entry** = one printed item; **Arrival** = resolved event; **Introduce/Refill** = Situation enters play; **Summon** = arrival naming an existing power. Never call a Situation entering play an “arrival”. |
| Putting pieces into play | deploy (7), attach (12), prepare (10), play (80), invoke (13), activate (3), hire (34), recruit (14), summon (3), introduce (5), muster (25) | **Deploy** = tool/permanent from hand; **Attach** = attached permanent; **Prepare** = paid face-down Plan; **Play** = Plan from hand/Day-only; **Invoke** = Plan’s Night effect; **Activate** = power/specialist; **Hire/Recruit** = grog/specialist; **Introduce** = Situation; **Summon** = power arrival. “Muster” is flavour except in **Muster point**. |
| Points and rewards | points (185), score (28), award (51), income (33), reward (many), recorded points | Use §5.8: **Point** (unit), **Score** (total), **Award** (printed Situation outcome), **Holding reward** (holding gained), **Reward holding** (object), **Situation income** (capped conclusion+Hold sum), **Recorded points** (pending), **Dawn income** (resources). Avoid bare “income” and bare “reward”. |
| Payment | cost (157), price (50), payment (47), surcharge (4), spend/pay | **Cost** = printed card/ability cost; **Price** only in proper names (Hire price → **Hire cost** unless decided otherwise); **Payment** = the transaction; **Spend** = resource; **Pay** = cost/points; **Surcharge** = hand-play +1. Cheap/Costly/Potent are modifiers, not payments. |
| District taxonomy | faction (78), district (50), domain (37), detail (34), tier (1), minor (28) | **Faction** = force; **Domain** = kind of trouble; **Detail** = specific subtype; **District** = setting; **Tier** = Minor/Major. Do not use “faction” for a player side. |
| Physical markers | marker (34), counter (11), token (74) | **Counter** = resource counter; **Marker** = state/ID marker; **Token** = game permanent. Always qualify. |
| Removing things | destroy (13), discard (65), cease (1), depart (57), remove (many), return (1), “leaves play” (18), “stops existing” (15) | Use §5.10 lifecycle verbs: **Destroy** holdings (Secure); **Discard** cards; **Cease** tokens; **Reserve** powers/specialists/permanent holdings; **Depart** Situations; **Remove from play** as the umbrella; **Return** to hand/reserve. |
| Spells and casting | spell (several), Cast (glossary), magic (many), Magus (keyword), Arcane (keyword) | **Cast** = recorded magic use; **spell Plan** = a Plan that Casts; **Magic** = capability/domain; **Magus**/**Arcane** = keywords. Do not use “spell” as a synonym for any Plan. |
| Choosing | choose (87), select (3), pick (1), name (143), declare (48), target (64) | **Choose** is the general verb; **Declare** is for Night action declarations; **Select** is UI-only; **Pick** is flavour-only; **Name** and **Target** retired as choice verbs. |

---

## 4. Undefined or under-defined vocabulary

These are used as if defined but have no glossary entry (or only a local definition). The count is indicative, not exhaustive.

| Term | Uses (Manual 1) | Problem | Recommendation |
|---|---:|---|---|
| Window | 76 | Central timing label, no definition | Define, with a list of canonical windows |
| Step | ~100 | Core structural term, no glossary entry | Define: numbered sub-procedure; reserve “stage” for the three Situation stages |
| Match | 11 | Two meanings | Retire; use game/Check |
| Check | many | Procedure vs verify vs game-end | Define Check and Game-end check; use Verify for preconditions |
| Phase | 2 | Only used twice, undefined | Define or remove |
| Turn | 10 | Player turn vs rotate | Define Day Turn; use rotate for physical |
| Piece | 9–18 | Undefined umbrella | Define or replace with specifics |
| Item | 12 | Two scopes | Replace with carried piece / face-down object |
| Material | 5+ | Undefined summary noun | Introduction only; specifics in rules |
| Opening | many compounds | Setup adjective without definition | Define compounds or replace with Setup |
| Safe | 1–2 | Paired with Overdrive but undefined | Add Safe activation |
| Repair | 1 | Implies a nonexistent procedure | Remove or define |
| Tier | 1 | Determines deal eligibility and tight threshold | Define Minor/Major Tier |
| Profile | 46 | Only Grog profile defined | Define Profile/Definition |
| Seat | 4 | Player position, undefined | Define Seat |
| Player | 54 | No glossary entry; used alongside seat | Define Player or use only seats in rules |
| Side | 5 | Marker face vs holding controller vs player side | Remove or split into face/controller/seat |
| Controller / Owner | rule-critical | Defined only inline (`manual.md:1117`) | Add both to glossary |
| Visiting | 5 | Appears to be the party | Retire; use Party |
| Home | several | State vs place | Define Home state; use covenant for place |
| Pool | several | Situation pool vs card pool vs base pool | Qualify each use |
| Global effect | several | Not defined; used alongside panel effect | Define effect scope: Panel / Global / Holding / Attachment |
| District effect | 1 | Narrative phrase, no rule | Remove from rules or define |
| Game / Match | see above | Both used for whole game | Game only |
| Transaction | 1 | Extra synonym for Attempt | Delete |
| Tag | 1 alias | Explicit duplicate of Keyword | Remove alias |

**Terms that are defined only in passing but should be glossary entries:** Owner, Controller, Check, Turn, Window, Phase, Opening, Tier, Profile, Safe, Game-end check, Piece (if retained), Global effect, Home, Visiting (if retained), Assigned, Local (already in glossary), Muster (verb vs Muster point).

---

## 5. Canonical ladders and definitions

This is the proposed control vocabulary. If a term is not in this section or the glossary, it is not a rules term. The parenthetical “retire” lists variants to remove from normative text.

### 5.1 Time, structure and procedure

```
Cycle
  └─ Phase: Dawn → Day → Dusk → Night → Aftermath
       ├─ Day: Turn (one player’s opportunity) → Day action
       └─ Night: Beat (budget unit) → Night action
                                   └─ Attempt (Challenge / Work an Anchor)
                                        └─ Step (1b…7)
                                             └─ Check (step 7)
       Stage = Approach / Undertaking / Securing (Situation content, not a time phase)
       Window = a legal opportunity for a specified response (Intel, intervention, Reply, reveal)
```

Rules of use:

- **Cycle** is the whole Dawn-to-Aftermath round. Retire **round**.
- **Phase** is one of Dawn/Day/Dusk/Night/Aftermath. If the project does not adopt Phase, do not use “phase” at all.
- **Turn** is a player’s Day opportunity, not a Night action and not a card rotation.
- **Beat** is the six-unit Night budget; a Night action spends one beat.
- **Action** must be qualified as **Day action** or **Night action** in a procedure.
- **Stage** is only Approach/Undertaking/Securing; never use it for a time phase or a numbered step.
- **Step** is a numbered sub-procedure (Challenge steps, Aftermath steps, Dawn steps). Never say “move one step along the track”; say **advance one position**.
- **Check** is step 7 of a Challenge/anchor attempt. **Game-end check** is the Aftermath end test. “Verify” is the pre-payment validation verb.

### 5.2 Situation anatomy

```
Situation
  └─ Position (I, II, III, IV/final)
       └─ Panel (routes + effect at that position)
            └─ Stage (Approach / Undertaking / Securing)
                 └─ Route (A or B)
                      └─ Clause (capability + level; e.g. Lore 2)
```

- **Situation**: a possible job on the table.
- **Live**: on the table; **Target Situation**: chosen at Dusk (retire “Active Situation”). **Due**: at its final position during Night.
- **Position**: a step on the Situation track. **Panel**: what that position offers. **Track**: the sequence of positions.
- **Tight threshold**: the position from which only the hard route is open.
- **Hard route (◆)**: the route that remains open at/past the tight threshold.
- **Open**: legal to declare now. **Unavailable/closed**: not legal now, for any reason. **Sealed**: permanently closed by a Seal. Do not use “closed” to mean both sealed and tightness-unavailable.
- **Clause**: one capability requirement in a route. Prefer **Clause** for one requirement; reserve **Requirement** for the combined route test, or define both explicitly.
- **Tier**: Minor or Major; determines opening deal eligibility and tight threshold.
- **Hold/Yield** (decision pending): the position before final; **Hold income** becomes **Yield income** if renamed. **Hold: none** becomes **Yield: none**. Keep **Holding** untouched either way.
- **Panel effect**: a printed effect on a panel. **Global effect**: a panel effect applying to both players/whole board (e.g. Provisioning). Define both scopes; do not call everything “effect”.
- **Situation pool** = all thirty; **queue** = thirteen public future Situations; **set-aside** = unseen twelve; **live** = on table. Use only these four labels.

### 5.3 Attempt anatomy

```
Endeavour (the whole Night job: target, party, carried, six beats)
  └─ Night action (Challenge / Work an Anchor / Reconnoitre / Regroup / Withdraw)
       └─ Attempt (Challenge or Work an Anchor only)
            ├─ Challenge: clear the current stage
            └─ Anchor attempt: break a power / remove a specialist or grog
```

- **Endeavour**: the Troupe’s whole Night attempt on one Situation. Do not say “Night attempt” for this.
- **Night action**: any of the five actions that spend a beat. Reconnoitre, Regroup and Withdraw are **not** attempts.
- **Attempt**: only a Challenge or Work an Anchor.
- **Challenge**: one attempt to clear the current stage.
- **Anchor attempt**: one attempt to break/remove the anchored creature.
- **Declare**: the act of declaring the Night action, route, leader/target, etc. **Invoke**: using a Plan effect.
- **Step**: Challenge procedure 1b–7. **Check**: step 7.
- **Situation** and **Stage** are not parts of the attempt count; they are what the attempt operates on.

### 5.4 Outcome ladder

| Level | Canonical result names | Retire / avoid |
|---|---|---|
| Attempt | **Cleared / Failed / Prevented / Negated** | “clear, fail, Prevent, Negate” as a mixed list; “clean match”; “failed match” |
| Endeavour | **Secured / Salvaged / Withdrawn / Overrun** | “Withdraw” as a result; “a Secure”; “a Salvage” as the name of a result (Salvage is acceptable as the noun, but prefer Secured/Salvaged result) |
| Situation departure | **Secured / Salvaged / World-concluded / Sacrificed** | “concluded” alone when World-concluded is meant; “destroyed” for a Situation |
| Attempt/endeavour in progress | **Securing / Salvaging** (as state) | “Securing match”; “Salvage state” |
| Concession | **Concession** (the paid clause), **Conceded** (adjective) | “concede the match” (use Forfeit) |
| Game end | **Game end**, **Game-end check** | “end check” as an undefined label; “match end” |

Other decisions encoded here:

- `Secured` is the result; `Secure` is a verb only. Never “a Secure”.
- `Withdraw` is the action; `Withdrawn` is the result.
- `Prevent` = ends before allocation; `Negate` = ends after allocation/payment; `Cancel` = cancels a pending intervention or effect, not a whole attempt; `Counter-Magic` = suppresses Magic at step 6. Use the disable table below.
- `Concede` = pay points for unmet clauses; `Forfeit` = resign the whole game.

### 5.5 Plan lifecycle

```
Hand Plan (unpaid)
  → Prepared Plan (paid; face down at a Situation OR unbound)
       → Placed Prepared Plan
       → Unbound Prepared Plan
  → Resolving (beside the action; not hand/prepared)
  → Discarded
```

- **Prepared** is the umbrella state; a prepared Plan is either **placed** or **unbound**. Do not use “prepared” to mean only placed.
- **Known identity** is a separate flag: a revealed Plan may remain face down while its identity is known. Do not fold “known” into “revealed” or “face up”.
- **Reclaim** returns a prepared Plan to hand; prepayment ends; known identity stays known.
- **Play** a Plan from hand; **Invoke** a prepared Plan; **Resolve** its effect. Do not use “use a Plan” or “activate a Plan”.
- A Plan that is currently resolving is outside hand/prepared status (the manual already says this; keep the term **Resolving**).

### 5.6 Visibility and information

| Term | Meaning |
|---|---|
| **Face down / face up** | The physical orientation of a card or token. |
| **Hidden** | The keyword that lets a World creature enter face down; not a synonym for face down. |
| **Unknown identity** | The name/definition of a face-down piece is not public. |
| **Revealed** | Identity has been made public. |
| **Known identity** | The identity is public, but a revealed Plan may remain face down. |
| **Public / Private** | Information categories in the visibility rules. |

Retire “concealed” and “unknown” as rules terms; use **unknown identity** or **face down** as appropriate. Use “hidden” only for the keyword (or in flavour).

### 5.7 Object, component and marker vocabulary

| Term | Definition | Do not use for |
|---|---|---|
| **Card** | A printed physical component, or a permanent that came from a deck/setup | Tokens, markers |
| **Token** | A permanent created from a definition; not in deck/hand/discard; ceases when it leaves play | Its numbered ID marker |
| **Permanent** | An in-play Situation, creature, deployed tool, holding or attachment | Plans, counters, seals, effects |
| **Reference card / Definition** | The printed definition for a token or permanent | The in-play token itself |
| **Profile** | A creature/holding’s current printed stat block; **current profile** after Enhancements | The card title/definition |
| **Marker** | A physical marker for state or identity: state marker, Plan marker, token ID marker | A resource counter |
| **Counter** | A physical resource counter: Supplies, Vis, Intel, effort, Strain, Fatigue | A state marker or a Token |
| **Piece** (if retained) | Umbrella for a permanent/Plan represented by a card/token; use only for removal/cleanup | A specific object when a specific noun exists |

**Proposed retirement:** Piece, Item, Material, Component as rules nouns. Keep Component only in the “what you need to play” section. Use Card/Token/Permanent/Marker/Counter.

### 5.8 Creature and group vocabulary

| Term | Definition |
|---|---|
| **Creature** | Any power, specialist or grog, of either player. |
| **Person** | A creature with printed effort (the six starting Troupe creatures). Only persons take Fatigue, push, or are “person-targeted”. |
| **Crew** | All creatures a player has, including grogs (glossary `Crew`). |
| **Party** | The 1–3 persons committed at Dusk. |
| **Home** | A person state: not in the committed party. |
| **Troupe creature** | The printed category; the six starting cards are the starting Troupe creatures. |
| **Power / Specialist / Grog** | The three creature types. |
| **Visiting** (retire) | Appears to mean the party at the target; use **Party** and “at the target Situation”. |
| **Assigned** | A World creature/holding in a Situation’s zone; define or replace with “in the zone”. |
| **Local** | At the target Situation; already in the glossary. |

The important collision is **crew member**: the glossary says crew includes grogs, but the body uses “crew member” for the six effort-bearing persons. Use **Person** for the six, and **crew** only for the whole team.

### 5.9 Scoring, income, payment

| Term | Definition |
|---|---|
| **Point** | The unit of score. |
| **Score** | A player’s total points. |
| **Award** | The printed points a Situation outcome offers (Secured award, World award). |
| **Situation income** | Conclusions + Holds, capped at 4 per Aftermath. |
| **Dawn income** | Supplies/Vis/effort/actions gained at Dawn (qualify it if used). |
| **Holding reward** | The holding a Situation prints as a reward, gained on the stated outcome. |
| **Reward holding** | The physical holding object gained as a reward (not the printed income). |
| **Recorded points** | Points recorded but not yet awarded; all awarded together at step 7. |
| **Forfeit** | Resigning the whole game; distinct from Concede. |

Rules of use:

- Do not use bare **income**; write **Situation income** or **Dawn income**.
- Do not reverse **holding reward** (the income) and **reward holding** (the object); add both to the glossary and cross-reference.
- Do not use **award** for holding rewards; **award** is points. If a card grants a holding, say “gain the holding” / “gain the printed holding reward”.
- Do not use **reward** for points; use **award** or **points**.

Payment vocabulary:

- **Cost**: printed cost of a card/ability (Deploy cost, Plan cost, Relocate cost).
- **Price**: retire as a generic rules term; if retained, restrict to “Hire price” and define it in the glossary, or rename to **Hire cost**.
- **Payment**: the Supplies transaction, including Safe/Overdrive, Cheap/Costly, surcharge.
- **Spend**: a resource (effort, Supply, action/beat, Intel).
- **Pay**: a cost or points (pay 2 Supplies; pay 1 World point).
- **Surcharge**: the World’s +1 hand-play Costly modifier.
- **Cap**: only Situation income; use **maximum** for resource ceilings and **at most** for rules limits.

### 5.10 Zone, capacity, placement

- **Zone**: the space around one live Situation. **Power slot** (1), **support place/slot** (4), **holding slot** (1).
- **Covenant**: the Troupe’s area: up to four holdings and three waiting grogs.
- **Capacity**: the total number of pieces a zone can hold; use **Zone capacity** in rules.
- **Maximum**: resource ceiling (Supplies 12, Vis 3, Intel 2 per Situation); **hand limit** = 7.
- Decision: standardize “support places” to **support slots**, or keep **place** as the noun for support and **slot** for power/holding. Current mix is “power slot”, “holding slot”, “support places”; pick one taxonomy. Recommended: **slot** for all three, **Support slot (4)**.

### 5.11 Movement, arrival, departure

| Term | Meaning |
|---|---|
| **Drift** | Every surviving Situation advances one position at Dawn (automatic). |
| **Advance** | Any move forward one position; write “advance one position”. |
| **Steer** | World Day action: move one Situation back one position. |
| **Retreat** | Move back one position from a break/overrun rule. |
| **Relocate** | Move a power/specialist to another live zone (not a Situation move). |
| **Arrival** | The resolved event that creates a creature/holding from an escalation line. |
| **Entry** | One printed item on an escalation line. |
| **Escalation line** | The printed list of entries. |
| **Introduce/Refill** | A Situation enters play at position I. |
| **Summon** | An arrival that moves an existing named power into the zone instead of creating a copy. |
| **Depart** | A Situation leaves play permanently; reason is Secured/Salvaged/World-concluded/Sacrificed. |
| **Destroy** | Secure destroys World holdings. |
| **Discard** | Cards go to a player’s discard pile. |
| **Cease** | Tokens stop existing when they leave play. |
| **Reserve** | Powers, specialists and permanent World holdings not at a Situation. |
| **Return** | A card goes to hand/reserve as stated. |

Never use **relocate** for a Situation; never call a Situation entering play an **arrival**; never say “move one step” for a position.

### 5.12 Disable and prevention vocabulary

The manual already has a good four-word paragraph (`manual.md:688`); extend it into a glossary table and enforce it.

| Term | Scope | Timing |
|---|---|---|
| **Suppress** | A paid contribution is set to 0 for the attempt | At step 4/6 as the effect says |
| **Restrict** | A named person cannot fill a role (e.g. assist) | Step 5 |
| **Bar (X)** | X cannot contribute or use abilities at that Situation | While the restriction applies |
| **Stun** | A crew member/tool is shut down until Dawn (no contribute/lead/spend effort/use abilities) | Step 4 |
| **Contain** | Reduce Strain (not remove) | Day/Aftermath step 1 |
| **Break** | Reach Strain 3; ends obstruction and retreats one position | Immediately on Strain 3 |
| **Prevent** | Ends an attempt before allocation; last beat → overrun | Step 4 |
| **Negate** | Ends an attempt after allocation/payment; last beat → overrun | After step 5 |
| **Cancel** | Cancels a pending intervention/effect (not an attempt) | Reply/effect |
| **Counter-Magic** | Suppresses all Magic contributions at step 6 | Step 6 |

Do not use **cancel** as a synonym for Prevent/Negate; do not use **counter** as a verb; do not call all of these “disable”.

---

## 6. Style and micro-consistency

These are lower-risk than the collisions but should be fixed in the same pass so the rules read as one voice.

### 6.1 Capitalization of defined terms

Current pattern is not random but is undocumented and mixed:

- Always capitalized: **Situation** (284 capital, 0 lowercase), **Plan** (206/0), **Challenge** (84/1), **Hold** (106/5), **Strain** (67/0), **Intel** (54/0), **Drive** (66/0).
- Mostly lowercase: **creature** (2 cap/64 lower), **grog** (9/171), **holding** (7/157), **zone** (4/44), **token** (3/91), **route** (9/71), **stage** (4/101), **attempt** (2/132), **endeavour** (1/41), **intervention** (16/128), **effort** (7/138), **anchor** (34/92), **cycle** (2/44), **marker** (0/44).
- Mixed: **Power** (28 cap/170 lower), **Seal** (14/21), **Window** (59/17), **Hidden** (8/9), **Supplies/Supply** (61/74 capital vs 7/6 lowercase).

**Recommendation:** define one rule and apply mechanically. Two viable rules:

1. **Title Case every defined game term** (Situation, Plan, Phase, Beat, Stage, Route, Clause, Holding, Zone, Token, Marker, Creature, Grog, Power, Specialist, …). Best scanability, largest diff.
2. **Sentence case; define terms in bold on first use, then lowercase** except proper-noun components (Situation, Plan, Power, Challenge, Hold, Troupe, World). Smaller diff, less scanability.

Whichever is chosen, **do not rely on capitalization to distinguish meanings** (Hold vs holding; Secure vs Secured). The glossary and context must do that.

### 6.2 Hyphenation

Most apparent inconsistency is standard English grammar (hyphen before a noun, two words after): “a face-down creature” vs “placed face down”; “once-per-Night ability” vs “once per Night”. Keep that rule and state it in the style guide rather than changing every instance.

Genuine variants to normalize:

- `set aside` (2) vs `set-aside` (1) — use **set aside** as verb, **set-aside pile** only if the pile is named.
- `hand-play` consistently; `Day-only` consistently.
- `World-concluded` consistently as the compound adjective; the verb is “concludes for the World”, not “world concludes”.
- `once per Night` (26) vs `once-per-Night` (5) — the latter is attributive; keep grammatical, but define the phrase in the glossary.

### 6.3 Spelling/variant English

The text is broadly British English (licence noun; cancelled; favour). Cross-manual drift exists:

- **judgment** (Manual 1) vs **judgement** (Manual 2, in Bran’s description).
- **defence** appears in Manual 2 only; Manual 1 uses “defenders”, no direct variant.
- `licence` (noun) vs `licensed` (verb/adjective) is correct English; do not “fix” it, but state the convention.

Recommendation: choose **British English** and add a short style table: judgement, defence, favour, cancelled, licence (noun)/license (verb), centre, organise, travelling (or traveled — pick one). Run a spellcheck with a project dictionary plus a banned-US-spelling list.

### 6.4 Prepositions

The freeze already fixed “at a Situation”, but residue remains:

- **at a Situation** 21; **on a Situation** 2; **in a Situation** 1; **on the Situation** 6.
- `in a zone`, `at a position`, `on a track`.

Recommendation: **at** a Situation/position; **in** a zone; **on** a track/route? (Route is chosen *at* a position: “route A at position III”). Standardize:
- choose/declare an action **at** a Situation;
- a piece is **in** a zone;
- a route is **at** a position;
- a Situation moves **along** its track; you advance **to** the next position.

### 6.5 Frequency phrases

- `once per` 29 vs `once each` 2; `per Night` 28 vs `each Night` 1; `each cycle` 9 vs `per cycle` 2; `every Dawn` 5 vs `each Dawn` 7.
- Recommendation: **once per [cycle/Night/Day/game/Situation]** for frequency limits; **at each Dawn** / **at each Dusk** for recurring steps; avoid “every Dawn” and “once each”.

### 6.6 Limits, modality, voice

- Limits: `at most` 48, `up to` 29, `maximum` 23, `cap` 18, `cannot exceed` 1. Recommendation: **at most** for rules limits, **maximum** for resource ceilings, **Cap** only for Situation income, **up to** only for optional counts (“up to three”).
- Modality: `may` 99, `can` 113, `must` 46, `cannot` 76, `can't` 9. Recommendation: **may** = permission, **can** = capability/possibility, **must** = obligation, **cannot** = prohibition. No contractions in normative rules; keep them in teaching prose only.
- Voice: second person `you/your` ~89 uses, often in rules tables (“On your turn”, “your hand”). Third-person seat names (`the Troupe`, `the World`) are used 136/139 times. Recommendation: define “you = the player taking the current action”; use **Troupe/World** when the rule differs by seat; use seat names in procedures, not “the Troupe player” (currently zero, good).

### 6.7 Numerals, symbols and joins

- Use numerals for values, costs, levels, positions and scores (`2 Supplies`, `Lore 2`, `position III`, `Strain 3`, `10 points`).
- Use words for simple counts in prose only if the project prefers it; currently it mixes “one to three” and “1 to 3”. Pick one for route lengths and party sizes.
- **AND** in requirements is a typographic operator; prose uses “and”. Keep **AND** in printed route text; do not use it in ordinary prose.
- Position labels use Roman numerals I–IV; steps use Arabic (1b–7); chapters use Arabic. Keep this distinction and document it.
- Use `−`/`→` consistently if the PDF style uses typographic symbols; current text has both hyphens and arrows in examples.

---

## 7. Downstream naming: data, spec, protocol, UI

The engine already had to make choices where the manual was ambiguous. These are the places to align when the canonical vocabulary is agreed.

| Artifact | Current name | Issue | Proposed canonical mapping |
|---|---|---|---|
| `systems/data/situations.json` | `positions[]`, each with `position`, `routes`, `panelEffect` | The array holds **panels**, not positions; position is also a field | Rename to `panels[]` (each keyed by `position`), or keep `positions` as the position list and add `panels` keyed by position. The model should expose Position and Panel separately. |
| same | `tightFrom` + `panels[].tight`; `finalPosition` + `panels[].final`; `hardRoutes` + `routes.*.hard` | Duplicate representations can drift | Pick one source: `tightFrom`/`finalPosition`/`hardRoutes` are the source and booleans are derived, or remove the top-level duplicates. |
| same | `holdPosition` + `holdIncome` | Two fields for one concept (`holdIncome = holdPosition != null`) | Derive one from the other; if Hold is renamed Yield, use `yieldPosition` / `yieldIncome`. |
| same | `reward` + `securedReward` + `worldConcludedReward` | Three representations of reward data; 13 entries have both `reward` and a split field | Keep one normalized `reward` object with `outcome`, or keep the split fields and derive the union; do not store both independently. |
| same | `securedAward` / `worldAward` | Abbreviated field names vs prose “printed Secured award”/“World conclusion” | Document field labels in the data README; if code/UI exposes them, use the canonical outcome names. |
| same | `escalation[]` entries, type `musterPoint` | “Muster point” is a holding, not an arrival type; data uses camelCase type while the manual uses spaced terms | Rename type labels to canonical entry types (`musterPoint`, `grog`, `specialist`, `power`) and document them as **entries**; the resolved object is the **arrival**. |
| `systems/` docs | `World-concluded`, `Hold`, `Situation income`, `panel`, `endeavour` | Mostly aligned, but Hold is the collision; panel/position ambiguity appears in schema docs | Apply the canonical sheet and the Hold/Yield decision; regenerate references. |
| protocol command | `DeclineEndeavour` | Declining means there is no endeavour; the command name contradicts the glossary | Rename to `DeclineNight` or `DeclineCommitment` (keep UI text “Decline Night” as the label). |
| protocol command | `ConcedeOrFail` | Merges two distinct outcomes into one command choice | Either split into `Concede` and `Fail`, or keep the command and expose the choice as `concede`/`fail` with the canonical outcome names. |
| protocol command | `RelocatePiece` | Uses undefined “Piece”; Relocate applies to powers/specialists only | Rename to `RelocatePermanent` (or `RelocatePowerOrSpecialist`) and document the target type. |
| protocol command | `FinishOpeningPlacement` | Consistent with “opening”, but “Setup” is the phase | If “Opening” is retired, rename to `FinishSetupPlacement`; otherwise define Opening and keep. |
| protocol events | `NightDeclined` **and** `NightSkipped` | Both emitted for the same command (`packages/engine/src/phases.ts:848–849`), apparently synonyms | Keep one; define whether “declined” is the command result and “skipped” is the phase effect, or emit one event with a reason. |
| protocol events | `AttemptCleared/Failed/Prevented/Negated` vs `EndeavourEnded/Withdrawn` | Clean outcome split, but names should match the canonical ladder | Keep the split; align event names to **Cleared/Failed/Prevented/Negated** and **Secured/Salvaged/Withdrawn/Overrun**. |
| protocol events | `InterventionCancelled` and `InterventionCancelledApplied` | Two similarly named events for cancellation vs application | Rename the latter (`InterventionCancellationApplied`) or drop it if it is an internal implementation detail. |
| UI labels | “Decline Night”, “Commit Night”, “Challenge”, “Finish Intel window”, “Allocate & pay”, “Aftermath” | Mostly close to rulebook, but “window” is undefined and “Commit” competes with “Declare” | Align to canonical terms; add a short UI glossary/tooltips; use “Declare Challenge” if the command is a declaration, not a generic Challenge. |
| Error codes | `WRONG_PHASE`, `ILLEGAL_TARGET`, `ILLEGAL_COMMAND` | “Phase” is not a defined term; “target” is the collision word | Use `WRONG_STEP`/`WRONG_STAGE` if precise, or keep codes as developer-only and map them to player-facing sentences using canonical vocabulary. |

---

## 8. Consolidation plan

### P0 — decide before touching the prose

1. **Choose the single normative source** (§1.3). Without this, every rename is a two-book edit and the examples will keep drifting.
2. **Resolve the six collision decisions:**
   - Hold score term: **Yield** (recommended) or rename Holding to **Establishment**.
   - Match: retire; Game + Check/attempt result.
   - Concede: keep for clauses; **Forfeit** the game.
   - Counter vs Counter-Magic vs generic verb.
   - Active Situation → **Target Situation**; Live remains “live”.
   - Response/Reply/Intervention boundary.
3. **Approve the canonical ladders** in §5 (time, Situation anatomy, attempt, outcomes, Plan states, visibility, objects, scoring, capacity).
4. **Publish a canonical vocabulary sheet** from which the glossary and data documentation are generated.
5. **Resolve the Plan-state wording:** Prepared {Placed, Unbound}, Resolving, Known identity; ban “placed Plan” as an undefined intermediate.

### P1 — mechanical normalisation

6. Apply the six collision renames and the synonym table replacements to the normative source only.
7. Normalize the structural terms: Phase/Stage/Step/Window/Turn/Beat; Target Situation; Position/Panel; Attempt/Endeavour/Challenge; Response/Reply/Intervention.
8. Normalize outcomes to the ladder (Cleared/Failed/Prevented/Negated; Secured/Salvaged/Withdrawn/Overrun; World-concluded).
9. Normalize visibility, objects, scoring and capacity per §5.
10. Add a **terminology lint**:
    - banned list: `Active Situation`, `a Secure`, `clean match`, `failed match`, `Securing match`, `transaction`, `round` (for cycle), `Night attempt`, `placed Plan`, `Token marker` (for token ID), `Tag` (as Keyword), `Phase` (if not defined), `window` (if not defined).
    - required list: `Target Situation`, `prepared and placed`, `Cleared/Failed/Prevented/Negated`, `Secured/Salvaged/Withdrawn/Overrun`, `World-concluded`, `Response/Intervention/Reply`.
    - run it over both manuals, systems docs, card data and UI strings; fail CI on hits.
11. Regenerate the glossary, quick reference and card reference from the data/source, not from copied prose.

### P2 — style and downstream alignment

12. Apply the style decisions: British English, defined-term capitalization rule, frequency phrasing, prepositions, modality, no contractions in normative rules, numerals.
13. Align data keys (`positions`→`panels`, reward single representation, derived booleans) and protocol/UI names per §7.
14. Re-run the worked examples and the first-cycle walkthrough against the canonical text; have one owner for examples.
15. Add a “language version” to the release metadata so terminology changes are traceable.

### Decisions requested

| # | Decision | Recommended default |
|---|---|---|
| 1 | Single source of truth | Manual 1 normative; Manual 2 derivative; generate glossary/card reference/quick reference from data |
| 2 | Hold score rename | **Yield** (Yield position/income/marker); keep Holding |
| 3 | Match | Retire; **Game** + **Check/attempt result** |
| 4 | Concede whole game | **Forfeit**; Concede reserved for clauses |
| 5 | Active Situation | **Target Situation**; keep Live for on-table |
| 6 | Token marker | **Token ID marker**; Token reserved for the game object |
| 7 | Side (marker/ownership) | **Face** for markers; **Controller** for holdings; **Seat** for players |
| 8 | Support places vs slots | **Support slots (4)** for consistency with power/holding slots |
| 9 | Safe/Overdrive | **Safe activation** / **Overdrive activation** |
| 10 | Opening vs Setup | Keep **Setup** for the phase; define Opening compounds (opening hand/arrivals/placement) explicitly |
| 11 | Piece/Item/Material | Retire from rules; specific nouns only |
| 12 | Capitalization | Title Case defined terms (or sentence case + bold first use); pick one and lint |

---

## Appendix A — method and scan notes

- Paragraph duplication: blocks separated by blank lines, whitespace-normalized, length ≥60 characters. Manual 1: 545 paragraphs; Manual 2: 623; exact intersection 468. 12-gram overlap: 88.1% of Manual 1’s shingles, 81.4% of Manual 2’s.
- Section duplication: split on H1 headings, compare paragraph sets; results in §1.1.
- Glossary: extracted `| **Term** |` rows from each glossary; both files contain 207 lines and the same 144 term rows; `diff` reports no differences.
- Counts: case-insensitive regex counts over Manual 1’s full text unless a variant is explicitly case-sensitive; they are indicative rather than perfect (e.g. “holding” includes adjective uses, “Power” includes headings). Use them to prioritise, not as exact audit figures.
- Spot-checks were read in context for every collision row; line references point to the first clear example, not every occurrence.
- No rules claims were changed by this audit; the engine/data findings in §7 are observations about naming, not proposed rules changes.

## Appendix B — glossary entries that already bundle or alias terms

These are the places where the current glossary admits a duplicate; they will need rewriting in the canonical sheet:

- **Tag** — “Alias for keyword” (`manual.md:2533`); remove.
- **Keyword** — “also called a tag” (`manual.md:2475`); remove the alias.
- **Counter** vs **Counter-Magic** — separate entries, but “counter” also appears as a generic noun (`manual.md:1123`).
- **Response** vs **Reply** vs **Intervention** — three entries for the response economy; keep all three, but remove “one paid response” from the Intervention definition.
- **Hold, Hold position** vs **Holding** — the entry itself warns they are unrelated; this is the clearest sign a rename is needed.
- **Reward holding** vs the body’s **holding reward** — the object and the income are reversed; add both entries.
- **Prepare, prepared, unbound** — one entry covering a three-state lifecycle; expand into Hand/Prepared {Placed, Unbound}/Resolving/Discarded.
- **Temporary / permanent holding** — role entry; consider a small holding-role table (temporary, permanent, reward, muster point) rather than prose.
- **Situation income** vs **Recorded points** vs **Score** vs **Award** — four entries in the scoring family; define the ladder explicitly.
- **Salvage, Salvaging** — the glossary has two forms but the body also uses “Salvaged”; add the third or standardize.
- **Active Situation** vs **Live** — two entries; replace Active Situation with Target Situation.
- **Rounds, phases, windows, checks** — absent; either add a small structural glossary block or stop using them.
