# Lead merge: deduplicated systems-engineering register for Night Over Wernford K3
# Columns: id, type, severity, subsystem, location, evidence, issue/impact, fix/verdict, source
rows = []
def R(*a): rows.append(a)

# ---------------- GAP REGISTER ----------------
R("GAP-01","GAP","Major","Situation lifecycle / scoring","manual.md:204",
  "the first Aftermath at which it is at or past its Hold position",
  "Ch.1 defines a Held Situation without requiring it to remain live, but ch.10 resolves departures (step 3) before Holds (step 4) and step 4 covers only remaining live Situations. A target Secured or Salvaged while standing on its Hold position is therefore never Held. Example 1 secures the Scriptorium at III (its Hold position) and records no Situation income.",
  "1 World point is disputed whenever the Troupe Secures a job at its Hold position (a common pre-final panel). Add 'and remains live after step 3' to ch.1/Glossary Hold, with a cross-reference to ch.10 step 4.",
  "CORE GAP-CORE-02 + PROC EDGE-PROC-01")
R("GAP-02","GAP","Major","Night / window model","manual.md:482",
  "The World may intervene and the Troupe may Reply (below)",
  "Ch.4's generic non-Challenge procedure promises an intervention window and a Reply for every action that is not a Challenge. In fact only Work an anchor has both; Reconnoitre and Regroup are Reply-only and Withdraw has neither (manual.md:478, :485). No step list fixes when a non-Challenge Reply resolves relative to effort payment.",
  "Players can claim a World window on Reconnoitre/Regroup or a Reply to Withdraw; Reply-vs-effort ordering is undefined. Replace with a three-row window table (Challenge/anchor; Reconnoitre/Regroup; Withdraw) and a declare-or-Reply-pay-effort-resolve sequence.",
  "CORE GAP-CORE-01 + REF EDGE-REF-03")
R("GAP-03","GAP","Major","Aftermath","manual.md:817",
  "apply its printed World-conclusion effect, then it departs",
  "Step 3 (and ch.1, the cap rule and Glossary) instruct players to apply a printed World-conclusion effect, but no base Situation card prints such a field. Card data ends with the rank line, panel table and District/reward line; panel effects are current-panel effects only and the final panel is often blank.",
  "Every World conclusion asks for a nonexistent field and invites replaying the final panel (forbidden by 'only the current panel applies'). Delete the clause or define the field; if the intent is the reward, merge it with the next sentence.",
  "PROC GAP-PROC-02")
R("GAP-04","GAP","Major","Intel / hidden information","manual.md:768",
  "including opening placement, deployment, recruitment and Hire",
  "The hidden-entry rule allows any World creature to enter face down and calls 'public creation choices' public, but that category is never enumerated. Hire's identity is fixed by the public holding profile; escalation lines print the creature's name; setup placements are explicitly hideable. The passages contradict each other, and setup's 'publicly places' is ambiguous.",
  "Cannot decide whether a hired or escalation token may be face down; affects Intel targets and whether a known-identity power blocks Work an anchor until revealed. Define 'publicly identified entry' per route and make each entry method point to one rule.",
  "CREAT GAP-CREAT-01 + Lead GAP-L-07")
R("GAP-05","GAP","Major","Reference apparatus / optional module","manual.md:120",
  "additional-material/advanced-situations.md",
  "Two external references are dangling: the optional Advanced Situations module (absent) and the 'illustrated manual' link manual-2.html (the sibling file is manual2.md). The missing module is load-bearing: it supplies Engineering, which gates a base-game specialist's alternate mode, and the glossary's Arcane/Engineering and Magus entries.",
  "The base game remains playable only because Practical Deputy's module branch explicitly falls back; one of sixteen specialist profiles has an unreachable mode and two glossary entries define terms only the module supplies. Ship the module, or mark module clauses module-only and fix the link.",
  "CREAT GAP-CREAT-09 + PROC GAP-PROC-06/-07 + REF GAP-REF-02 + Lead GAP-L-03")
R("GAP-06","GAP","Major","Reference apparatus / glossary","manual.md:2423",
  "World Day action: pay 2 to create a chosen World specialist",
  "The 125-entry glossary has alphabetical holes where core action verbs should be: Reconnoitre, Rest, Distil, Disperse, Deploy, Introduce, Relocate, Demobilise, Recover; also missing are Action, Refill, zone capacity, resolved pile, discard pile and hand. Manual 2 claims the glossary indexes terms.",
  "Table lookup fails for most named actions, including the two the duplication hypothesis centres on. Regenerate the glossary from a canonical action list; add the missing entries or an explicit 'not defined here' index.",
  "PROC GAP-PROC-01 + CORE GAP-CORE-07 + Lead GAP-L-06")
R("GAP-07","GAP","Major","Plan / prepared state","manual.md:1630",
  "bind that same physical card face up at the named destination",
  "Transfer Preparations mandates a prepared Plan that is face up, while the rules state prepared Plans are always face down and a revealed prepared Plan stays face down with known identity. No rule defines a face-up prepared state; two other cards' legality (Intel reveal; a reveal Plan) depends on it.",
  "A third Plan-concealment state exists with undefined rules. Change the card to 'bind it face down; its identity stays known', matching manual.md:791.",
  "REF GAP-REF-03/-06")
R("GAP-08","GAP","Major","Challenge / anchor attempt","manual.md:535",
  "Working an anchor uses the same steps",
  "An anchor attempt inherits the Challenge procedure, but Reply eligibility, contribution matching and clause-answer Plans are written around 'the declared route'. An anchor has printed requirements, not a route, so what a contribution Plan must match and what a clause-answer Plan chooses is left to analogy.",
  "Anchor Replies are a core way to remove specialists and powers; unclear whether a contribution Plan must match an anchor clause. Add 'for Work an anchor, read the anchor requirements as the declared route'.",
  "CORE GAP-CORE-05")
R("GAP-09","GAP","Minor","Aftermath departure cleanup","manual.md:855",
  "permanent World holdings move to the reserve",
  "Within ch.10, step 3 destroys every World holding in a Secured zone, but the general departure rule (cross-referenced by step 3) sends permanent World holdings to the reserve. Ch.11 and the Quick Reference confirm destruction, so the exception is real but ch.10's own departures text omits it.",
  "Read from ch.10 alone, a permanent World holding returns to reserve instead of being destroyed (a recurring producer). Add the Secured-zone exception to the departure rule.",
  "PROC GAP-PROC-05")
R("GAP-10","GAP","Minor","Vocabulary / orphan term","manual.md:149",
  "recovery or liquidation cannot select an invoked Plan",
  "'Liquidation' occurs exactly once in both manuals and names no procedure. It appears alongside recovery as an operation that can select a Plan.",
  "A player looking for the liquidation system finds none; a deleted subsystem is still referenced. Delete the word or restore the procedure.",
  "PROC GAP-PROC-04")
R("GAP-11","GAP","Minor","Plan vocabulary","manual.md:148",
  "resolving one-shots do not count towards that limit",
  "'One-shot' is undefined and means two different things: a Plan currently resolving (here and at :407) and an instantaneous Supply effect (ch.7/:734, ch.13/:1078, appendix/:2305). In the Plan sense it names no distinguishable class, because every Plan is a one-use card.",
  "Readers cannot tell which Plans the prepared-limit exclusion covers. Replace with 'a Plan that is currently resolving' and 'an instantaneous Supply effect'.",
  "Lead GAP-L-05")
R("GAP-12","GAP","Minor","Creature vocabulary","manual.md:691",
  "A person has at most one Fatigue marker.",
  "'Person' is never defined, although Fatigue, Push, Withdraw, overrun and many cards key off it. The rules appear to mean the six starting Troupe creatures, but grogs are also creatures and the text never says which can be a person.",
  "Ambiguity over whether a grog can take Fatigue or be a Push/Withdraw target. Add a glossary entry: 'Person - a creature with printed effort (the six starting Troupe creatures)'.",
  "CREAT GAP-CREAT-03")
R("GAP-13","GAP","Minor","Power state","manual.md:732",
  "Its ongoing obstruction stops.",
  "'Obstruction' is defined only in the Glossary and used only in break/cancellation clauses. No rule creates an ongoing obstruction: printed interventions last only for the attempt, and every effect must state duration, so the only obstruction is an unresolved attempt's pending effect.",
  "Readers may infer powers have persistent board effects that must be tracked. Reword to 'its pending or applied intervention effects on unresolved attempts' and drop the special noun.",
  "CREAT GAP-CREAT-05")
R("GAP-14","GAP","Minor","Card data / holdings reachability","manual.md:1781",
  "The World's eight faction holdings arrive with Situations as temporary holdings",
  "Reachability closure: no escalation line names The Counting House (Failing Market muster row) or The Commission's Hall (Commission muster row); neither is a Situation reward; Establish a Holding lists only four other World holdings. Eleven of thirteen World holdings are reachable; two of 28 holding reference cards are orphaned.",
  "Two reference cards can never enter play, and the 'eight faction holdings arrive or are won' claim is false for two. Add each to an escalation line, a World-concluded reward, or the Establish a Holding list.",
  "REF GAP-REF-01")
R("GAP-15","GAP","Minor","Card data / keyword schema","manual.md:1804",
  "keywords: Infernal, Potent 2",
  "The Thing Beneath the Weir is the only profile with plural 'keywords' and two tags; every other power/specialist header prints exactly one. Infernal is a domain, and no base rule or card names it. Separately, the Situation reference promises a 'keyword' field that no Situation prints (it prints domain/detail).",
  "Schema inconsistency: unclear whether both tags are keywords; one is inert. Print 'keyword: Potent 2', record Infernal only if a rule names it, and change the Situation reference to 'domain and detail'.",
  "REF GAP-REF-04 + GAP-REF-06")
R("GAP-16","GAP","Minor","Ownership vocabulary","manual.md:1074",
  "regardless of controller, including your own",
  "'Owner' and 'controller' are treated as distinct concepts and cards target 'regardless of its controller', but neither term is defined in rules or Glossary and no effect changes control. Every preparable Plan/bound card is controlled by its owner.",
  "Undefined vocabulary invites inventing a control-transfer rule. Define both terms or remove the distinction and the clauses.",
  "REF GAP-REF-08")
R("GAP-17","GAP","Minor","Deck / copy limits","manual.md:152",
  "identifies the card in deck lists, copy limits, references and errata",
  "No copy-limit or deck-construction rule exists in Part One. Deck composition is fixed by the two tables; the only limits are hand 7 and three prepared Plans. 'Copy limits' has no referent.",
  "Harmless today, but the rules promise a concept they never define and block future deck variants. Delete 'copy limits' or state explicitly that deck lists are fixed.",
  "REF GAP-REF-07")
R("GAP-18","GAP","Minor","Component accounting / data model","manual.md:113",
  "plus token copies of The Watching Bell",
  "The data model contains nine power tokens at any time (four token-only reference cards plus five token copies of card/seed powers), but the 165 count includes only the four reference cards; the five token copies have no counted component. The four token-only power profiles are also filed under Holdings with no subheading.",
  "Component accounting undercounts power tokens and players must proxy five without a listed piece; a reader enumerating holdings finds 32 entries. List the five token copies as reference pieces and add a token-only-powers subheading.",
  "REF GAP-REF-09 + GAP-REF-05")
R("GAP-19","GAP","Minor","Holding lifecycle","manual.md:932",
  "Replacing a holding loses its improvements",
  "'Replacing a holding' is described as a known transition, but there is no general replace procedure: for the Troupe it exists only as discard-at-full-covenant when gaining; World holdings may not be replaced at all.",
  "A state transition described in the text cannot be performed for World holdings. Name the only real case or add a defined World replace procedure.",
  "CREAT GAP-CREAT-07")
R("GAP-20","GAP","Minor","Holding / grog source links","manual.md:928",
  "A source in reserve is inactive but keeps its links",
  "Orphan rule: linked grogs can only be World grogs, and a World holding enters the reserve only when its Situation departs, at which moment every Bound grog there stops existing; Troupe holdings never leave play. The reserve-source link rule has no reachable state.",
  "Dead rule in the base game and a maintenance hazard if a future card moves a holding. Delete the clause or add the card that moves a holding without removing its Situation.",
  "CREAT GAP-CREAT-08")
R("GAP-21","GAP","Minor","Power / Drive ordering","manual.md:723",
  "then by power",
  "Drives that fire at the same moment resolve in Situation creation order, then by power. No order among powers is defined, and a zone holds at most one power, so a same-moment tie inside one Situation cannot arise; across Situations each Drive's event is local.",
  "An unexecutable tiebreak that invites inventing a power order. Delete 'then by power' or define a power order.",
  "CREAT GAP-CREAT-04")
R("GAP-22","GAP","Minor","Setup / specialist creation","manual.md:174",
  "Placements you don't use are lost. No later Situation grants new ones.",
  "The sentence reads as if no later specialists exist, contradicting Recruit (any of sixteen profiles) and escalation specialist arrivals.",
  "Setup readers may conclude specialists are a finite opening resource. Reword to 'no later Situation grants opening placements'.",
  "PROC handoff (CREAT/PROC joint)")
R("GAP-23","GAP","Minor","Situation model / reference diagram","manual.md:296",
  "track I-II-III-IV",
  "The ch.2 'table at a glance' diagram caps the track at IV, while ch.2 text allows final positions III-V and The Working at the Unfinished Tower prints final position V. Manual 2's separate diagram omits the range and does not repeat the error.",
  "The stale diagram can make the V-track Situation look illegal. Update the diagram to I-V (or omit the range) and correct the duplicate diagram policy.",
  "Lead GAP-L-01")
R("GAP-24","GAP","Minor","Card naming","manual.md:938",
  "Named create-or-enhance cards have two modes",
  "Four Plan cards share their rules name with holding tokens (Greybank's Gatehouse, The Mercenary Hall, Friends at the Archive, plus the Training card naming holdings' capabilities). The rules rely on 'named' to disambiguate card vs holding, while the rules-name clause also promises copy limits (undefined).",
  "Players can confuse the card with the holding it creates; copy/unique checks have no stated cross-type rule. Add a naming convention: card name + 'card'/'holding' qualification in rules text.",
  "Lead GAP-L-08")

# ---------------- EDGE REGISTER ----------------
R("EDGE-01","EDGE","Major","Night / overrun","manual.md:495",
  "If the beat budget runs out without a Secure, a Salvage or a Withdraw",
  "Beat 6 of 6; the World invokes a Prevent or a surviving Negate and the attempt ends early. There is no Secure, Salvage or Withdraw and the budget is 0. Does overrun fire? The cleanup appendix's 'if it ends or overruns' suggests yes, but no passage says a Prevented/Negated final attempt causes overrun.",
  "Reading A: overrun fires literally (all committed take Fatigue, carried grogs destroyed, +1 World point). Reading B: the attempt ended by card, not exhaustion. State it in ch.4's overrun bullet.",
  "CORE EDGE-CORE-01")
R("EDGE-02","EDGE","Major","Power break / effect cleanup","manual.md:732",
  "Cancel its still-pending intervention effects and remove its remaining obstruction",
  "A power applies a suppression at step 4, then its Drive fires and breaks it at step 5, before the attempt's outcome resolves. Does the already-applied suppression still bite at step 7? The break rule cancels still-pending effects and remaining obstruction, but a suppression applied at step 4 is neither 'still-pending' nor a requirement modifier.",
  "Readings: removed (suppression is an intervention effect on an unresolved attempt) vs persists (applied at step 4, not listed). A broken power's effect can decide the stage. List the effect types cancelled (modifier/suppression/restriction/Stun) vs kept (one-shot Supply).",
  "CREAT EDGE-CREAT-01")
R("EDGE-03","EDGE","Major","Anchor attempt / break","manual.md:738",
  "sets the named power to Strain 3, breaking it",
  "Work an anchor on a power at Strain 2 whose Drive is 'first committed X contribution'; the Troupe commits the matching capability at step 5, the target's own Drive fires, Strain reaches 3, the power breaks and the Situation moves back one position. The clean-anchor no-move promise is then defeated, and the target is broken at step 7 although it was legal when declared.",
  "Readings: the break's move stands (separate recorded event) vs the clean-anchor rule governs the whole attempt. Also undefined whether the step-7 check is valid on a now-broken target. Define that Drives and breaks resolve even during anchors and that a broken target fails cleanly without undoing the move.",
  "CREAT EDGE-CREAT-02")
R("EDGE-04","EDGE","Major","Event sequencing inside steps","manual.md:772",
  "Reveal it before it activates, when a Drive fires or it breaks",
  "Reveals, Drives and breaks can fire outside the listed resolution points: a step-1b Intel reveal fires a reveal-Drive that can break the power and move the Situation before the intervention window; a Day Reconnoitre can fire a Drive although 'nothing interrupts a Day action'; one card instructs resolving 'immediate reveal consequences', a term defined nowhere.",
  "No general sequencing rule exists for compulsory events triggered mid-action, and different tables will resolve them at different moments, changing the panel and the attempt. Add one rule: a Drive/break resolves immediately when its event occurs, including mid-step, before continuing.",
  "CORE EDGE-CORE-02/-05/-06 + REF EDGE-REF-02/-04")
R("EDGE-05","EDGE","Minor","Challenge step model / card windows","manual.md:1586",
  "then the Troupe immediately chooses to accept or refuse, before its Reply",
  "Three World cards insert a forced public Troupe choice between the intervention (step 2) and the Reply (step 3), but ch.5's summary and step list have no choice step. The three cards word the timing differently; only two define what happens if invocation Drives/breaks move the Situation before the choice.",
  "Ordering hole that can make the choice apply to a changed panel. Add a normalised step 2b (resolve forced public choices) and use one wording on all three cards.",
  "REF EDGE-REF-02")
R("EDGE-06","EDGE","Minor","Decline / Aftermath","manual.md:454",
  "The World receives three responses, even if the Troupe declined",
  "Troupe declines at Dusk; Aftermath still resolves. The World holds three usable responses, and Aftermath step 1 lets it spend each unused response plus 1 Supply to reduce Strain. Nothing in ch.3 or the Response glossary entry connects decline to containment.",
  "A declined cycle can still heal three Strain for three Supplies. Text favours this but no sentence says so; state 'decline skips only the Night; the World still receives responses and may spend them at Aftermath step 1'.",
  "CORE EDGE-CORE-03 + PROC EDGE-PROC-03")
R("EDGE-07","EDGE","Minor","Action legality","manual.md:421",
  "either gain 1 Intel there (maximum 2), or reveal one face-down item there",
  "A Situation already has 2 Intel and no face-down items. The Troupe declares Reconnoitre there. Is the action illegal (no mode available) or legal with no effect? Rest, by contrast, is explicitly legal on a creature that does not need it.",
  "No general no-op/legality policy exists; two actions imply opposite policies. State one policy: an action is legal if its printed conditions are met; Reconnoitre additionally requires at least one available mode.",
  "CORE EDGE-CORE-04")
R("EDGE-08","EDGE","Minor","Stun / challenge roles","manual.md:681",
  "nobody substitutes for them",
  "The World Stuns Bran at step 2/4; Bran was going to be the assistant. At step 5 the Troupe may still choose at most one assistant from the party. Does 'nobody substitutes for them' lock the role, or may another party member take the unassigned assistant slot?",
  "Reading A: Stun only removes that person's contribution, another may assist. Reading B: the role is locked and the assistant slot is lost. Reword to clarify that another party member may take an unassigned role.",
  "CORE EDGE-CORE-06")
R("EDGE-09","EDGE","Minor","Aftermath / Hold accounting","manual.md:823",
  "record 1 point as Situation income and mark the Hold used",
  "Step 4 records every qualifying Hold and marks it used; step 5 may then decide a Hold is unpaid under the cap, and step 5's note requires its marker to be left unused. The procedure is described mark-then-unmark.",
  "A literal reader marks the Hold used and later reduces the conclusion award by 1; the intended reading is provisional marking. Reword step 4 to 'record provisionally' or mark in step 5.",
  "PROC EDGE-PROC-02")
R("EDGE-10","EDGE","Minor","Aftermath / Hold timing","manual.md:830",
  "A Hold that isn't paid leaves its marker unused.",
  "Cap leaves a Hold unpaid while the Situation stays at or past its Hold position. Ch.1 says the Situation 'is Held' at the first Aftermath at which it is at/past Hold (one-shot); step 4's unused-marker condition and the note that an unpaid Hold does not reduce the later award suggest it may pay at a later Aftermath.",
  "Readings differ on timing and whether the marker is ever used; net points are the same. Clarify: an unpaid Hold may be paid in any later Aftermath while the Situation remains at/past Hold, or declare it lost.",
  "PROC EDGE-PROC-09")
R("EDGE-11","EDGE","Minor","Recovery","manual.md:860",
  "secretly chooses a destination Situation for each of their unbound Plans",
  "Recovery lets a player choose a destination Situation for each unbound Plan but never states that the destination must be live, whether capacity/Prepared-Plan limits apply, or what happens if no live Situation exists (possible when the queue is exhausted).",
  "Resolution is by inference only; a player could rebind to a departed Situation or exceed the three-prepared limit. State legality and the no-live-Situation fallback.",
  "PROC EDGE-PROC-04")
R("EDGE-12","EDGE","Minor","Recovery / Plan state","manual.md:863",
  "A rebound Plan has not been prepared at its new Situation",
  "A Plan rebound through recovery is 'not prepared at its new Situation' for card rewards, yet Reply eligibility requires a Plan 'prepared at the active Situation or from hand'. If read strictly, a rebound Plan can never be invoked at its new Situation, making recovery pointless.",
  "The scoped qualifier implies rebound Plans are prepared for invocation but not for prep-reward cards. Reword explicitly and define 'rebound' in the glossary.",
  "PROC EDGE-PROC-05")
R("EDGE-13","EDGE","Minor","Endings / overrun / withdraw","manual.md:818",
  "stays on the table, with no points, unless it was also World-concluded above",
  "The Troupe overruns or withdraws while the target is at its final position (due). Step 3 says the overrun target stays on the table unless also World-concluded; ch.2 says a due target concludes unless Secured/Salvaged. The same target therefore both overruns (uncapped +1) and concludes (capped award); players read them as alternatives.",
  "Needs one explicit ruling: a due overrun/withdrawn target is World-concluded and pays its conclusion award subject to the cap, while the overrun point remains uncapped.",
  "PROC EDGE-PROC-06 + EDGE-PROC-10")
R("EDGE-14","EDGE","Minor","Aftermath ordering","manual.md:820",
  "After all step-3 departures, the World gains its set-aside reward holdings",
  "A World-concluded Situation's reward holding is placed at step 3 into a surviving zone; step 6 then sacrifices that same Situation as excess. Does the freshly gained permanent holding stay or follow the departure to reserve? 'Sacrifice does not undo captured outcomes, recorded points, ...' does not mention rewards.",
  "Literal rules place the reward, then send the holding to reserve at sacrifice; surprising and unstated. Add a sentence to step 6 or the reward rule.",
  "PROC EDGE-PROC-07")
R("EDGE-15","EDGE","Minor","Introduce / sacrifice","manual.md:431",
  "Introduce a Situation",
  "The World Introduces a Situation during Day (1 Supply + 1 action); its escalation arrival resolves immediately on entry; at Aftermath step 6 it may be sacrificed as excess. Sacrifice sends surviving powers and specialists to reserve. This is a legal arrival pump with no stated guard.",
  "Whether the arrival survives the sacrifice is unstated; if it does, the action buys a free arrival for 1 Supply. Confirm intent or add a guard/one-line ruling.",
  "PROC EDGE-PROC-08")
R("EDGE-16","EDGE","Minor","Unique / token copies","manual.md:982",
  "cannot be deployed, Relocated or sent to a zone by recovery",
  "An escalation token copy of a deck power arrives while the matching card is in the World's hand. The Unique rule forbids deploying the card while a power with that name is in play; no rule discards, substitutes or states that the hand card is unplayable. The only release is Demobilise on the World's own token.",
  "A card in hand can be dead indefinitely; players may disagree whether a token copy 'is' the power. State that card and token copy are interchangeable, or that playing the card replaces the copy.",
  "REF EDGE-REF-01")
R("EDGE-17","EDGE","Minor","Unique / reserve","manual.md:983",
  "When an arrival names a power that is already in play, it summons that power",
  "A summons-named power (the seed Custodian) is in the reserve after its host Situation departed. The summon rule says 'already in play'; Unique says 'counting the reserve'. Is the reserve power summoned, or is a token copy created (illegal duplicate state)?",
  "Readings disagree on whether reserve powers can be summoned. Define 'in play' to include the reserve for Unique/summon checks.",
  "CREAT EDGE-CREAT-03")
R("EDGE-18","EDGE","Minor","Ethereal / cost reduction","manual.md:1019",
  "The first paid intervention or committed contribution consumes it",
  "An Ethereal World grog's Supply payment is reduced to 0 by Standing Arrangements. The World pays 1 response and 0 Supplies. Is that a 'paid intervention' that consumes the Ethereal source?",
  "Readings: any activation cost paid counts vs Supplies > 0 required. State that a paid intervention reduced to 0 Supplies still counts.",
  "CREAT EDGE-CREAT-04")
R("EDGE-19","EDGE","Minor","Arrivals / summoning order","manual.md:972",
  "resolve all newly reached arrivals in creation order",
  "At one Dawn two Situations both reach a position naming the same Unique power; in creation order the first summons it to zone A, then the second summons it from A to zone B. The first arrival's result is undone.",
  "RAW sequential summons makes the last zone win; a shared-arrival reading might forbid re-claiming. State whether a power may be summoned more than once in one arrival step.",
  "CREAT EDGE-CREAT-05")
R("EDGE-20","EDGE","Info","Card text / supply gate","manual.md:1636",
  "while World will have fewer than 12 Supplies after paying for this invocation",
  "Supplies cap at 12 and the card costs 1, so after paying the World always has at most 11 (<12); the gate is effectively always true and can fail only if a Cheap 1 discount makes the payment 0 with exactly 12 Supplies. The condition looks like a real restriction but is nearly vacuous.",
  "Looks like an intended pre-payment check; players may argue the reading. Reword to the intended supply condition.",
  "REF EDGE-REF-05")

# ---------------- DUP REGISTER ----------------
R("DUP-01","DUP","Minor","Night / Day actions","manual.md:421",
  "either gain 1 Intel there (maximum 2), or reveal one face-down item there",
  "Reconnoitre exists twice: as a Day action (M1:421, any live Situation, 1 action + 1 effort) and as a Night beat (M1:473, active Situation, 1 beat + 1 effort). Same effect and cost; only the currency and target scope differ, and the wording drifts ('any of your creatures' vs 'committed or home person'; 'a creature or a prepared Plan' vs 'one face-down item').",
  "Merge into one procedure with two access points; keep one wording. Highest-value single confirmation of the user's word-drift hypothesis.",
  "CORE DUP-CORE-01 + Lead DUP-L-03")
R("DUP-02","DUP","Minor","Effort recovery","manual.md:423",
  "Remove any Fatigue and restore 1 effort, up to 2",
  "Rest (Day, 1 Supply, removes Fatigue + restores 1 effort) and Regroup (Night beat, restores 1 effort, cap 1 while fatigued) are two implementations of effort recovery; a third is Dawn auto-raise. Card modifiers of Regroup repeat the same template.",
  "Keep the deliberate Day/Night asymmetry but publish one 'Effort recovery' box stating the three procedures and the cap difference (Rest can reach 2 on a fatigued creature; Regroup caps at 1).",
  "CORE DUP-CORE-02 + REF DUP-REF-02 + Lead DUP-L-02")
R("DUP-03","DUP","Minor","Power repair","manual.md:433",
  "Reduce the Strain of a power in play that has Strain by 2",
  "Contain (Day action, 1 Supply, -2 Strain) and Aftermath containment (unused response + 1 Supply, -1 Strain) are the same repair function with different rates and currencies; ch.7 repeats the Aftermath form and the Glossary collapses both into one entry without the rate difference.",
  "Rename the Aftermath form (e.g. 'discharge responses') and state both rates wherever 'containment' appears.",
  "CORE DUP-CORE-03 + PROC DUP-PROC-05 + CREAT DUP-CREAT-08")
R("DUP-04","DUP","Minor","World intervention economy","manual.md:713",
  "Safe: pay 2 Supplies. No Strain.",
  "One paid local intervention is implemented per source type: power (safe 2 Supplies / Overdrive 1 Supply + Strain), specialist (1 response + printed Supply), World grog (1 response + 1 Supply), Complicate (2 Supplies), Plans (response + prepaid/printed cost). The rules present one intervention window but no single price table or shared procedure text.",
  "Merge the procedure text into one parameterised 'World intervention' rule and keep the price formulas as per-source parameters in a table.",
  "CORE DUP-CORE-05 + CREAT DUP-CREAT-03 + REF DUP-REF-06 + PROC DUP-PROC-10")
R("DUP-05","DUP","Minor","Tag / keyword / trait","manual.md:1013",
  "A tag is a word printed on a card or a reference card",
  "One labelling mechanism carries four names: tag (rules chapter), keyword (every card profile field, and a glossary entry), trait (prose and situation panels), and 'printed word' (tag-table header). The definitions of Tag and Keyword are near-identical; the Situation reference promises a 'keyword' field where the data prints domain/detail.",
  "Rename to one canonical term (keyword/tag), reserve 'trait' for panel-granted labels or delete it, fix the data-schema fields, and keep one definition with the tag table as its typed enumeration.",
  "CREAT DUP-CREAT-01 + REF GAP-REF-06 + Lead DUP-L-05")
R("DUP-06","DUP","Minor","Prepared state / lifecycle","manual.md:407",
  "bind it face down to a live Situation",
  "Bound is two unrelated mechanisms: a Plan preparation state (prepared/bound/unbound; M1:148, :407, :856) and a lifetime tag for grogs, temporary holdings and attachments (M1:1020, :953). The Glossary's single 'Bound' entry covers only the lifetime sense; ch.10 uses 'unbound' for departing Plans while ch.12 uses 'Bound' for departing grogs.",
  "Rename the Plan state (e.g. 'placed at a Situation' vs 'displaced/unplaced') or rename the tag (e.g. 'Tied'); add a homonym note.",
  "CORE DUP-CORE-07 + Lead DUP-L-07")
R("DUP-07","DUP","Minor","Source vocabulary","manual.md:2439",
  "Anything that contributes to a clause: the leader, an assistant or the external source",
  "Three unrelated referents share the noun 'source': contribution source (leader/assistant/external), source holding (the holding instance that created a grog), and Ethereal source (a tagged piece consumed by first use). All three live in the same creature/economy subsystem cluster.",
  "Rename two: 'origin holding' for the grog link and 'Ethereal piece' for the tag; keep 'source' only for clause contributors. Add homonym indexing.",
  "Lead DUP-L-06 + CREAT term ledger")
R("DUP-08","DUP","Minor","Plan / recovery","manual.md:408",
  "Return one of your prepared Plans, bound or unbound, to your hand",
  "The verb 'recover' carries two unrelated systems: the Day action Recover a Plan (return to hand) and Dawn Recovery (send reserved material and unbound Plans to live Situations). Ch.10 then uses 'recovery' for a five-step procedure while the Day action is also called recovery.",
  "Rename the Day action (e.g. 'Reclaim a Plan'); keep Recovery for the Dawn procedure; define 'rebound' in the glossary.",
  "PROC DUP-PROC-04 + Lead DUP-L-09")
R("DUP-09","DUP","Minor","Scoring ledger","manual.md:198",
  "recorded the moment they arise, but they are awarded together",
  "One ledger is presented in at least three vocabularies: recorded/awarded (ch.1, ch.10 step 7), pending (setup:178; ch.10:840), and gain/pay/collect (ch.1 table; ch.10 steps 3-5). 'Pending' is never defined; ch.1's 'When' column mixes record-time with award-time, and one row (overrun) says Aftermath although the point is recorded during Night.",
  "Define three canonical states (Recorded -> Pending? -> Awarded) and use them everywhere; every point source should state both moment-recorded and step-awarded. Delete 'pending' if Recorded covers it.",
  "CORE DUP-CORE-06 + PROC DUP-PROC-06 + GAP-PROC-09 + Lead GAP-L-04")
R("DUP-10","DUP","Minor","Holdings model","manual.md:979",
  "that faction's World holding, as a temporary holding",
  "One holding object is described by five role nouns (temporary/permanent lifecycle, source instance, reward provenance, muster point function) and created by five pipelines (Hire is not creation; escalation, reward, card effect, named create/enhance Plan). Nothing states the axes; 'muster point' has no distinguishing rule because every World holding permits Hire.",
  "Add one holding table with orthogonal attributes (temporary|permanent; linked|unlinked; acquired by reward|card|arrival) and use role adjectives rather than redefining the noun.",
  "CREAT DUP-CREAT-07 + REF DUP-REF-05 + Lead CD-14")
R("DUP-11","DUP","Info","Removal of pieces","manual.md:424",
  "Remove one named specialist, grog or attached permanent from play",
  "Removal is four procedures with disjoint targets: Disperse (Troupe Day; World specialists/grogs/attachments), Demobilise (World Day; its own power at Strain 0), Work an anchor (Night beat; power break or creature removal), Contain/Sacrifice (repair/excess Situations). Disperse and Demobilise look like mirror twins but are not: their targets do not overlap.",
  "Ensure the asymmetry is documented: a single removal matrix (author, phase, cost, legal targets, destination) would prevent misreading Demobilise as Disperse's twin.",
  "REF DUP-REF-01 + CREAT DUP-CREAT-04/-05 (refutes Lead seed)")
R("DUP-12","DUP","Info","Concealment / reveal","manual.md:784",
  "1 Intel at a Situation reveals one face-down item there",
  "One concealment model has five reveal channels: Intel spend, Day Reconnoitre, Night Reconnoitre, and card effects that reveal two items or a named Plan without Intel. Two information states share 'face down' (creature identity vs Plan identity), and the Intel windows are restated in ch.3, ch.5 and ch.9.",
  "Publish one reveal-channel list stating which channels cost Intel; define 'face down' (physical orientation) vs 'unknown identity' (information state); make ch.9 the single window list.",
  "CREAT DUP-CREAT-09 + CREAT DUP-CREAT-06 + REF DUP-REF-04 + Lead DUP-L-03")
R("DUP-13","DUP","Info","Effect vocabulary","manual.md:659",
  "A named contribution counts as 0 for this attempt",
  "Four words disable a source: suppression (contribution 0), restriction (cannot fill a role), Barred (cannot contribute/use abilities), Stun (cannot act/contribute/spend). Cards use 'suppress' for both contribution-level and source-level effects; rules distinguish them but the words invite conflation.",
  "Keep the taxonomy but normalise card wording to the exact tag and cross-reference the 'ways the World says no' table.",
  "REF DUP-REF-07")
R("DUP-14","DUP","Info","Endings / denial","manual.md:660",
  "The attempt ends before allocation",
  "One 'stop the attempt' concept is implemented at four steps: cancel (step 3), Prevent (step 4), Negate (step 5), Counter-Magic (step 6); plus stage fail, withdrawal, overrun and departures. The timing table makes it deliberate, but the words 'end', 'fail' and 'cancel' span all levels and the glossary lacks Attempt/Fail/Clear entries.",
  "Keep the timing taxonomy; add one ending-hierarchy table (attempt outcome -> endeavour outcome -> departure reason) and the missing glossary entries.",
  "CORE DUP-CORE-09 + REF DUP-REF-08")
R("DUP-15","DUP","Info","Repeated invariants","manual.md:712",
  "Every World power is Unique.",
  "The Unique invariant is stated four times (ch.7, ch.11, ch.12, Glossary) and its summon exception twice (ch.11, ch.12); 'the World never moves a Situation forward' is restated twice in ch.2; the Hold:none rule is restated in ch.2 and ch.10 with pay/record drift.",
  "Keep one normative statement and back-reference it; treat the other appearances as index entries. This is rule-layer duplication, not a mechanics duplicate.",
  "Lead DUP-L-11 + Lead DUP-L-12 + CORE (seed 5)")
R("DUP-16","DUP","Info","Overrun / grog lifecycle","manual.md:497",
  "every carried grog is destroyed",
  "Overrun destroys every carried grog unconditionally, while the Fragile tag makes every Troupe grog leave play on overrun. Since all carried grogs are Troupe grogs, the tag adds no case the overrun rule does not already cover; 'destroyed' and 'leaves play' also differ in vocabulary for the same token result.",
  "Merge into one sentence and keep Fragile as flavour or a reminder; otherwise a player may reason that a grog without Fragile survives an overrun (none exists in the base game).",
  "CORE DUP-CORE-04")
R("DUP-17","DUP","Major","Reference apparatus / Quick Reference","manual.md:2481",
  "Relocate (power 2/specialist printed); Contain (1); Demobilise (1)",
  "The Quick Reference is a third copy of the action procedures that drops legality and parameters: Seal is listed 'free' without 'other route open/one per stage'; Demobilise without 'power at Strain 0'; Contain without '-2 Strain'; and its Night line omits the Reply-only/neither distinction. It also compresses Setup from seven steps to four and drops the Gatehouse placement.",
  "Summary layers must be generated from canonical chapters or carry explicit pointers; never let the Quick Reference be the only place a legality condition appears. Regenerate the Quick Reference from ch.3/ch.4.",
  "PROC DUP-PROC-02/-03 + CORE handoff (GAP-CORE-01) + Lead CD-20")
R("DUP-18","DUP","Info","Card-text templates","manual.md:1578",
  "Add Force 1 to this attempt's chosen route",
  "Card data repeats templates that diverge in wording: seven Troupe contribution Plans share a Reply/capability-pair/external-slot template; three World Plans are the same 'add a capability' card with one word changed; three named create-or-enhance cards repeat ch.11's two-mode text; eleven Day-only Plans repeat the same 'Day action from hand only; cannot be prepared' line; three specialists cite the same exception rule under three different descriptions; two Troupe spell Plans overlap on Magic 2.",
  "Normalise the templates and reference shared rules from card text; publish the capability matrix so players can see the overlaps. Reduces the maintenance surface substantially.",
  "REF DUP-REF-09/-10/-11/-12/-13")
R("DUP-19","DUP","Info","Table diagrams","manual.md:289",
  "The table at a glance",
  "Two different table-layout diagrams describe the same game: Manual 1's ch.2 diagram and Manual 2's front-matter diagram (manual2.md:91-119). They differ in content and framing, and the Manual 1 copy carries the stale I-IV track range.",
  "Keep one canonical diagram, generated from the zone model; Manual 2's teaching diagram should either match or explicitly be a simplified variant.",
  "Lead DUP-L-10 + PROC")
R("DUP-20","DUP","Minor","Manual pair / teaching layer","manual.md:154",
  "add the district around it",
  "Manual 2 is a second full specification layer: it restates ch.3 in 'How a cycle feels', the glossary in 'Read the table', and the core loop in a first-cycle walkthrough, and it contradicts Manual 1's onboarding advice ('skim ch.11-13' vs 'read ch.11-13 before playing'). No substantive rule contradiction was found in the examples, but every rules change must now be mirrored in four places.",
  "Reconcile the reading path; mark Manual 2's term table and cycle summary as teaching derivatives of canonical chapters; add a maintenance note in both files.",
  "PROC DUP-PROC-12 + CORE DUP-CORE-11 + Lead CD-20")
R("DUP-21","DUP","Info","Boilerplate repeats","manual.md:442",
  "A tool's printed Day passive works while it is deployed, without being carried",
  "Several rules are stated verbatim/near-verbatim in two chapters with wording drift: the tool Day-passive rule (ch.3:442 vs ch.5:627), the crew definition (Components:143 vs ch.11:873), and the 'current/live grog profile' terminology (ch.11:924 vs 928; Quick Reference:2502).",
  "Pick one normative location per rule and have the other cite it; normalise 'current grog profile' in rules and card text.",
  "Lead DUP-L-13/-15 + CREAT DUP-CREAT-02")
R("DUP-22","DUP","Info","Creature-type parallelism","manual.md:706",
  "A power is a creature type available to either player.",
  "Powers and specialists are defined with identical sentence skeletons and parallel Troupe/World variants, and grogs form a third variant: six state machines under three type names. The duplication of the World intervention/anchor machinery is the main cost; the type distinction itself is deliberate.",
  "Keep the type names, merge the shared machinery (DUP-04), and publish one creature-type matrix (has effort/capabilities/Strain/Drive/intervention/anchor/slot vs support place).",
  "CORE/CREAT DUP-CREAT-10 + Lead CD-17")
R("DUP-23","DUP","Info","Hold vs holding","manual.md:2395",
  "Hold, Hold position",
  "Three near-identical nouns pair with three different systems: Hold position/Hold income (a Situation clock), holding (a token producer), Hold marker (a state marker). The glossary separates Hold and Holding, but prose uses 'Hold markers' beside 'holding slots' and card names such as Hold the Result Together.",
  "Add a term-index note and always qualify: 'Hold position', 'Hold income', 'holding (establishment)'. Consider renaming the income clock to 'Due' family wording.",
  "Lead/CREAT term ledger")
R("DUP-24","DUP","Info","Glossary / Manual 2 term table","manual2.md:68",
  "Term | What it means at the table",
  "Manual 2's 'Read the table' term table duplicates fifteen glossary definitions (Situation, queue, zone, arrivals, permanent, attach, token, crew/creature, power, specialist, Steered marker, holding/Hire, Enhance, covenant, Plan, reserve/resolved pile) with teaching wording; spot checks found no substantive contradictions, but it is a fourth copy after chapters, glossary and Quick Reference.",
  "Mark it as a teaching summary and cross-reference the glossary; keep it out of errata scope by declaring the glossary normative.",
  "PROC DUP-PROC-12")

# ---------------- output ----------------
import csv, json, re
fields = ["id","type","severity","subsystem","location","evidence","issue","fix","source"]
with open('.team/register.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
    for r in rows:
        d=dict(zip(fields,r)); w.writerow(d)

def table(prefix, header, keys):
    out=[]
    out.append('| '+' | '.join(header)+' |')
    out.append('|'+'|'.join(['---']*len(header))+'|')
    for r in rows:
        if r[0].startswith(prefix):
            d=dict(zip(fields,r))
            vals=[d[k].replace('|','\\|') for k in keys]
            out.append('| '+' | '.join(vals)+' |')
    return '\n'.join(out)

with open('.team/registers-gap.md','w') as f:
    f.write(table('GAP',['ID','Sev','Subsystem','Location','Evidence (quote)','Issue','Fix / recommendation','Source'],
                  ['id','severity','subsystem','location','evidence','issue','fix','source']))
with open('.team/registers-edge.md','w') as f:
    f.write(table('EDGE',['ID','Sev','Subsystem','Location','Evidence (quote)','Scenario / ambiguity','Readings / recommended ruling','Source'],
                  ['id','severity','subsystem','location','evidence','issue','fix','source']))
with open('.team/registers-dup.md','w') as f:
    f.write(table('DUP',['ID','Sev','Subsystem','Location','Implementation A (quote)','Duplication and verdict','Recommended action','Source'],
                  ['id','severity','subsystem','location','evidence','issue','fix','source']))

counts={}
for r in rows:
    counts.setdefault((r[1],r[2]),0); counts[(r[1],r[2])]+=1
print('rows:',len(rows))
for k in sorted(counts): print(k,counts[k])
