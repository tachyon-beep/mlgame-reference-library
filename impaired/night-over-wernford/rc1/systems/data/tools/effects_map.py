#!/usr/bin/env python3
"""Curated RC1.0 engine-effect mapping for Part Three card definitions.

Keyed by the stable definition id produced by extract.py. `extract.py` merges each entry
into cards.json (under `behaviour`) and renders systems/rules/card-catalogue.md.

Field contract (consumed by the catalogue writer):
    effect      short human effect-class label (must be one of the catalogue families)
    trigger     trigger / window in RC1.0 language
    targets     legal target description
    costs       payment model (printed cost is carried separately in cards.json)
    duration    how long the effect lasts
    stateFlags  RC1.0 keyword/state words the effect sets or reads
    primitives  array of typed engine primitives (type + params); see catalogue header
    custom      true when the engine needs bespoke code beyond the generic primitives
    bespoke     free text describing the bespoke procedure (required when custom)

Primitive type vocabulary (owned by this WS; systems/effect-dsl.md binds them to events):
    creatureProfile, toolProfile, contribute, satisfyClause, cancelIntervention,
    modifyRequirement, suppressContribution, restrictRole, barredTools, stun,
    preventAttempt, negateAttempt, counterMagic, adjustSupplies, drawCards, discardCards,
    gainIntel, reveal, restoreEffort, removeFatigue, containStrain, gainPoint,
    gainHolding, createHolding, enhanceHolding, movePower, movePreparedPlan,
    advanceSituation, forcedChoice, planPriceModifier, dayActionPriceModifier,
    powerIntervention, drive, anchor, specialistIntervention, holdingProfile,
    attachPassive, situationDefinition, escalationArrival, rewardHolding, panelEffect.
"""

from __future__ import annotations


def e(effect, trigger, targets="", costs="", duration="", flags=None, prims=None,
      custom=False, bespoke=""):
    return {
        "effect": effect,
        "trigger": trigger,
        "targets": targets,
        "costs": costs,
        "duration": duration,
        "stateFlags": flags or [],
        "primitives": prims or [],
        "custom": custom,
        "bespoke": bespoke,
    }


def _split_args(args):
    """Accept either (prims) or (flags, prims) after the common fields."""
    flags, prims = [], []
    for a in args:
        if not a:
            continue
        if not prims and all(isinstance(x, str) for x in a):
            flags = list(a)
        else:
            prims = list(a)
    return flags, prims


CATALOGUE: dict[str, dict] = {}

# ---------------------------------------------------------------- starting crew


def _crew(caps, keyword=None, note=""):
    return e(
        "creatureProfile",
        "passive; starting Troupe creature (setup)",
        "self (party/crew, effort source)",
        "cost 0; starts in play; cannot be redeployed",
        "permanent (until game end; no removal rule)",
        [keyword] if keyword else [],
        [{"type": "creatureProfile", "capabilities": caps, "effort": 2,
          **({"keyword": keyword} if keyword else {}), "note": note}],
    )


CATALOGUE["aelia"] = _crew([{"capability": "magic", "level": 2}, {"capability": "lore", "level": 1}],
                           "Magus", "Power type; Magus keyword is inert in the base pool")
CATALOGUE["ysabel"] = _crew([{"capability": "lockwork", "level": 2}, {"capability": "magic", "level": 1}])
CATALOGUE["martin"] = _crew([{"capability": "stealth", "level": 2}, {"capability": "lockwork", "level": 1}])
CATALOGUE["caterina"] = _crew([{"capability": "influence", "level": 2}, {"capability": "stealth", "level": 1}])
CATALOGUE["bran"] = _crew([{"capability": "force", "level": 2}, {"capability": "influence", "level": 1}])
CATALOGUE["tomas"] = _crew([{"capability": "lore", "level": 2}, {"capability": "force", "level": 1}])

# ---------------------------------------------------------------- Troupe tools


def _tool(options, passive=None, note=""):
    prims = [{"type": "toolProfile", "contribution": options, "dayPassive": passive, "note": note}]
    effect = "toolContribution" + (" + dayPassive" if passive else "")
    return e(effect, "passive while deployed; Night external source (carried, unused)",
             "external contribution slot; Day deployment payments" if passive else "external contribution slot",
             passive["costs"] if passive else "printed cost paid on Deploy",
             "until it leaves play (no removal rule)", [],
             prims)


CATALOGUE["mechanists-roll"] = _tool([{"capability": "lockwork", "level": 2}])
CATALOGUE["field-concordance"] = _tool([{"capability": "lore", "level": 2}])
CATALOGUE["quiet-passage-kit"] = _tool([{"capability": "stealth", "level": 2}])
CATALOGUE["shoring-frame-and-tackle"] = _tool([{"capability": "force", "level": 2}])
CATALOGUE["bounded-working-diagram"] = _tool(
    [{"capability": "magic", "level": 2}],
    note="not a spell Plan; committed Magic still records the normal base Cast at step 6")
CATALOGUE["surveyors-thread"] = _tool([{"capability": "lore", "level": 1}, {"capability": "lockwork", "level": 1}],
                                      note="choose one mode at final allocation")
CATALOGUE["letters-of-safe-conduct"] = _tool([{"capability": "influence", "level": 2}])
CATALOGUE["lantern-shutter-and-chalk"] = _tool([{"capability": "stealth", "level": 1}, {"capability": "lore", "level": 1}],
                                               note="choose one mode at final allocation")
CATALOGUE["covenant-workbench"] = _tool(
    [{"capability": "lockwork", "level": 1}],
    passive={"type": "dayActionPriceModifier", "action": "deployTool", "cheap": 1,
             "costs": "passive: Deploy-a-tool Supply payments Cheap 1 (does not require carrying)"})

# ---------------------------------------------------------------- Troupe Plans


def _plan(effect, trigger, targets, costs, duration, *args, custom=False, bespoke=""):
    flags, prims = _split_args(args)
    return e(effect, trigger, targets, costs, duration, flags, prims, custom, bespoke)


CATALOGUE["the-last-contingency"] = _plan(
    "clauseSatisfaction", "reply: stage Challenge", "one capability clause of the declared stage route",
    "printed 3 Supplies; reserves the external slot; no contribution",
    "this attempt", ["reservesExternalSlot", "nonSpell"],
    [{"type": "satisfyClause", "choice": "capabilityClause", "chosenAt": "finalAllocation",
      "appliedAt": "finalCheck", "externalSlot": "reserved", "retargetable": False}])
CATALOGUE["the-route-we-prepared"] = _plan(
    "contribution", "reply: stage Challenge or Work an anchor", "external contribution slot",
    "printed 2 Supplies; uses the one external slot", "this attempt",
    [{"type": "contribute", "options": [{"capability": "stealth", "level": 2},
                                        {"capability": "lockwork", "level": 2}],
      "chooseAt": "finalAllocation", "externalSlot": "used"}])
CATALOGUE["a-working-held-in-reserve"] = _plan(
    "contribution (spell)", "reply: stage Challenge or Work an anchor", "external contribution slot",
    "printed 2 Supplies; uses the one external slot", "this attempt",
    [{"type": "contribute", "required": [{"capability": "magic", "level": 2}],
      "externalSlot": "used", "castOnInvocation": True}])
CATALOGUE["the-answer-already-sent"] = _plan(
    "cancelIntervention", "reply: to an intervention", "the pending World intervention",
    "printed 2 Supplies; no external contribution", "this attempt",
    [{"type": "cancelIntervention", "paidCostsRemain": True, "castsRemain": True}])
CATALOGUE["hold-the-result-together"] = _plan(
    "contribution (spell)", "reply: stage Challenge or Work an anchor while the endeavour is at Securing",
    "external contribution slot", "printed 2 Supplies; uses the one external slot", "this attempt",
    [{"type": "contribute", "options": [{"capability": "magic", "level": 2},
                                        {"capability": "lore", "level": 2}],
      "chooseAt": "finalAllocation", "externalSlot": "used", "castOnInvocation": True,
      "castEvenWhenSupplyingLore": True}])
CATALOGUE["the-reserve-we-kept"] = _plan(
    "contribution + pending-modifier gate", "reply: Undertaking/Securing Challenge with a surviving pending intervention that will add or raise a requirement",
    "external contribution slot", "printed 1 Supply; uses the one external slot", "this attempt",
    [{"type": "contribute", "options": [{"capability": "lore", "level": 2},
                                        {"capability": "influence", "level": 2}],
      "chooseAt": "finalAllocation", "externalSlot": "used",
      "requires": "pending intervention adds or raises a requirement; one offered capability must match route incl. pending modifier"}])
CATALOGUE["the-weight-we-can-bear"] = _plan(
    "contribution", "reply: stage Challenge or Work an anchor", "external contribution slot",
    "printed 2 Supplies; uses the one external slot", "this attempt",
    [{"type": "contribute", "options": [{"capability": "force", "level": 2},
                                        {"capability": "influence", "level": 2}],
      "chooseAt": "finalAllocation", "externalSlot": "used"}])
CATALOGUE["measure-twice-descend-once"] = _plan(
    "contribution", "reply: Approach stage Challenge or Work an anchor (not Undertaking/Securing Challenges)",
    "external contribution slot", "printed 1 Supply; uses the one external slot", "this attempt",
    [{"type": "contribute", "required": [{"capability": "lore", "level": 2}],
      "externalSlot": "used", "restriction": "Approach stage only"}])
CATALOGUE["what-the-rubble-revealed"] = _plan(
    "contribution + history gate", "reply: stage Challenge or Work an anchor",
    "external contribution slot", "printed 1 Supply; uses the one external slot", "this attempt",
    [{"type": "contribute", "options": [{"capability": "lockwork", "level": 2},
                                        {"capability": "lore", "level": 2}],
      "chooseAt": "finalAllocation", "externalSlot": "used",
      "requires": "an earlier stage Challenge in this endeavour ended without clearing a stage (Prevented/Negated count; failed anchors do not)"}])
CATALOGUE["names-written-before-nightfall"] = _plan(
    "reveal prepared Plan", "reply: a Reconnoitre declared to gain Intel", "one face-down prepared Plan at the active Situation (any controller)",
    "printed 1 Supply; pay the Reconnoitre's effort; no external contribution", "instant (this action)",
    [{"type": "reveal", "target": "preparedPlan", "count": 1, "requiresPlanRemainsFaceDown": True,
      "onActionNotResolved": "nothing revealed", "noCast": True}])
CATALOGUE["take-my-place-at-the-winch"] = _plan(
    "extra effort restoration", "reply: Regroup", "a second committed creature with positive printed effort",
    "printed 1 Supply; no external contribution", "this Regroup", 
    [{"type": "restoreEffort", "amount": 1, "target": "secondCommittedCreature",
      "capWhenUnfatigued": 2, "capWhenFatigued": 1, "neverReduce": True,
      "trigger": "if the Regroup resolves"}])
CATALOGUE["invitations-to-unlikely-suppers"] = _plan(
    "gain holding token (choice)", "Day-only action from hand", "your covenant",
    "printed 3 Supplies; one Day action", "immediate (holding is permanent)", ["dayOnly", "nonSpell"],
    [{"type": "gainHolding", "choice": [
        "The Locksmiths' Common Table", "The Culvert Fellowship", "The Rehearsal Kitchen",
        "The Hedge Tutor's Hearth", "The Salvage Yard", "A Supper Set for Nobody"],
      "countsAgainstFourHoldingLimit": True, "createsGrog": False}])
CATALOGUE["read-the-whole-dispatch"] = _plan(
    "draw + discard", "Day-only action from hand", "self (hand/deck)",
    "printed 1 Supply; one Day action", "instant", ["dayOnly", "nonSpell"],
    [{"type": "drawCards", "count": 3, "upToRemainingDeck": True},
     {"type": "discardCards", "count": 1, "from": "hand", "mandatoryIfAble": True}])
CATALOGUE["word-from-both-banks"] = _plan(
    "reveal two items", "Day-only action from hand", "two different live Situations with a face-down item each",
    "printed 2 Supplies; one Day action", "instant", ["dayOnly", "nonSpell"],
    [{"type": "reveal", "count": 2, "target": "faceDownCreatureOrPreparedPlan",
      "situations": 2, "ordered": True,
      "resolveConsequencesBetween": True, "ifSecondLeftPlay": "do not replace"}])
CATALOGUE["a-rest-before-dawn"] = _plan(
    "remove Fatigue before Regroup restore", "reply: Regroup", "the person named for the Regroup",
    "printed 1 Supply; no external contribution", "this Regroup", [],
    [{"type": "removeFatigue", "target": "regroupTarget", "requiresFatigued": True},
     {"type": "restoreEffort", "amount": 1, "capWhenUnfatigued": 2, "neverReduce": True,
      "trigger": "if the Regroup resolves"}])
CATALOGUE["somebody-knows-the-way"] = _plan(
    "contribution", "reply: stage Challenge or Work an anchor", "external contribution slot",
    "printed 1 Supply; uses the one external slot", "this attempt",
    [{"type": "contribute", "options": [{"capability": "stealth", "level": 1},
                                        {"capability": "influence", "level": 1}],
      "chooseAt": "finalAllocation", "externalSlot": "used"}])
CATALOGUE["greybanks-gatehouse-plan"] = _plan(
    "create-or-enhance holding", "Day-only action from hand", "named holding (Greybank's Gatehouse)",
    "printed 2 Supplies; one Day action; choose mode before payment", "permanent", ["dayOnly", "nonSpell"],
    [{"type": "createHolding", "mode": "create", "holdingName": "Greybank's Gatehouse",
      "destination": "covenant", "createsGrog": False, "countsAgainstFourHoldingLimit": True},
     {"type": "enhanceHolding", "mode": "enhance", "holdingName": "Greybank's Gatehouse",
      "options": [{"op": "raise", "capability": "force", "from": [1, 2], "by": 1, "max": 3},
                  {"op": "addAlternative", "capability": "stealth", "level": 1,
                   "ifProfileLacks": "stealth"}], "scope": "one holding instance"}])
CATALOGUE["the-mercenary-hall-plan"] = _plan(
    "create-or-enhance holding", "Day-only action from hand", "named holding (The Mercenary Hall)",
    "printed 2 Supplies; one Day action; choose mode before payment", "permanent", ["dayOnly", "nonSpell"],
    [{"type": "createHolding", "mode": "create", "holdingName": "The Mercenary Hall",
      "destination": "covenant", "createsGrog": False, "countsAgainstFourHoldingLimit": True},
     {"type": "enhanceHolding", "mode": "enhance", "holdingName": "The Mercenary Hall",
      "options": [{"op": "raise", "capability": "force", "from": [1, 2], "by": 1, "max": 3},
                  {"op": "addAlternative", "capability": "influence", "level": 1,
                   "ifProfileLacks": "influence"}], "scope": "one holding instance"}])
CATALOGUE["friends-at-the-archive-plan"] = _plan(
    "create-or-enhance holding", "Day-only action from hand", "named holding (Friends at the Archive)",
    "printed 2 Supplies; one Day action; choose mode before payment", "permanent", ["dayOnly", "nonSpell"],
    [{"type": "createHolding", "mode": "create", "holdingName": "Friends at the Archive",
      "destination": "covenant", "createsGrog": False, "countsAgainstFourHoldingLimit": True},
     {"type": "enhanceHolding", "mode": "enhance", "holdingName": "Friends at the Archive",
      "options": [{"op": "raise", "capability": "lore", "from": [1, 2], "by": 1, "max": 3},
                  {"op": "addAlternative", "capability": "magic", "level": 1,
                   "ifProfileLacks": "magic", "note": "adding Magic does not grant Magus"}],
      "scope": "one holding instance"}])
CATALOGUE["training-for-the-work-ahead"] = _plan(
    "enhance holding", "Day-only action from hand", "any holding whose current profile lists fixed Force or Lore at level 1 or 2",
    "printed 1 Supply; one Day action", "permanent", ["dayOnly", "nonSpell"],
    [{"type": "enhanceHolding", "mode": "enhance", "target": "anyHolding",
      "options": [{"op": "raise", "capability": "choiceForceOrLore", "from": [1, 2], "by": 1, "max": 3}],
      "excludes": ["Willing Hand hire-time choice", "World grog intervention restriction"],
      "scope": "one holding instance"}])

# ---------------------------------------------------------------- World powers (deck + seed)


def _power(intervention, drive, anchor, window="stage Challenge or Work an anchor",
           flags=None, prims=None, custom=False, bespoke="", relocate=2):
    prims = ([{"type": "powerIntervention", "window": window, "intervention": intervention}]
             + [{"type": "drive", "event": drive}]
             + [{"type": "anchor", "clauses": anchor}]
             + (prims or []))
    return e("powerIntervention", f"activate local unbroken power once/Night on a {window}",
             "the attempt (requirement/source effect)",
             "1 response + safe 2 Supplies or Overdrive 1 Supply + 1 Strain; used marker",
             "this attempt (Drive: one per cycle)", flags or [], prims, custom, bespoke)


POWERS = {
    "the-watching-bell": ("add Magic 1", "the first Troupe Cast at this Situation this cycle",
                          [{"capability": "lockwork", "level": 2}, {"capability": "lore", "level": 1}], "the New Mills"),
    "custodian-under-water": ("add Stealth 1", "the first committed Force contribution at this Situation this cycle",
                              [{"capability": "magic", "level": 2}, {"capability": "lore", "level": 1}], "the River"),
    "the-crooked-man": ("raise one existing Influence clause by 1 (max 3; cannot add Influence)",
                        "the first Reconnoitre at this Situation each cycle",
                        [{"capability": "influence", "level": 2}, {"capability": "stealth", "level": 1}], "the Failing Market"),
    "the-exacting-bailiff": ("suppress one committed person's Stealth (route must require Stealth)",
                             "the first World Plan invoked at this Situation this cycle",
                             [{"capability": "influence", "level": 2}, {"capability": "lockwork", "level": 1}], "the Lord's Writ"),
    "the-council-of-neighbours": ("add Influence 1", "the first committed Lore contribution at this Situation this cycle",
                                  [{"capability": "force", "level": 2}, {"capability": "influence", "level": 1}], "Common Opinion"),
    "the-choir-of-unsettled-dead": ("suppress one committed person's Force (route must require Force)",
                                    "the first committed Lore contribution at this Situation this cycle",
                                    [{"capability": "magic", "level": 2}, {"capability": "influence", "level": 1}], "the Unquiet Dead"),
    "the-river-keeps-its-price": ("forced Troupe choice: lose 1 Supply or raise a named Force clause by 1",
                                  "the first Troupe Cast at this Situation this cycle",
                                  [{"capability": "lore", "level": 2}, {"capability": "influence", "level": 1}], "the River"),
    "the-workshop-that-never-closes": ("suppress one carried unused tool/grog source's contributions",
                                       "the first carried tool/grog contribution committed at this Situation this cycle",
                                       [{"capability": "force", "level": 2}, {"capability": "lore", "level": 1}], "the New Mills"),
    "the-gossip-with-two-voices": ("add Influence 1 and reduce Force by 1 together (min Force 1)",
                                   "the first committed Influence contribution at this Situation this cycle",
                                   [{"capability": "lore", "level": 2}, {"capability": "stealth", "level": 1}], "Common Opinion"),
}
for _id, (_interv, _drive, _anchor, _faction) in POWERS.items():
    flags = ["Unique", "Strain", "Drive", "Anchor"]
    prims = []
    if _id == "the-river-keeps-its-price":
        prims.append({"type": "forcedChoice", "chooser": "troupe", "timing": "afterInvocationDrivesBeforeReply",
                      "options": [{"op": "adjustSupplies", "side": "troupe", "amount": -1},
                                  {"op": "modifyRequirement", "clause": "force", "raise": 1, "max": 3}],
                      "potentAffects": "requirementIncreaseOnly"})
        flags.append("PotentAware")
    if _id == "the-gossip-with-two-voices":
        prims.append({"type": "modifyRequirement", "operation": "addAndReduce",
                      "add": {"capability": "influence", "level": 1},
                      "reduce": {"capability": "force", "amount": 1, "min": 1},
                      "potentAffects": "influenceAdditionOnly"})
        flags.append("PotentAware")
    if _id == "the-workshop-that-never-closes":
        prims.append({"type": "suppressContribution", "target": "source", "scope": "toolOrGrog",
                      "fixedOnActivation": True})
    if _id in ("the-exacting-bailiff", "the-choir-of-unsettled-dead"):
        prims.append({"type": "suppressContribution", "target": "person",
                      "capability": "stealth" if _id == "the-exacting-bailiff" else "force",
                      "requiresRouteCapability": True})
    CATALOGUE[_id] = _power(*[_interv, _drive, _anchor], flags=flags, prims=prims)

# seed power: same profile, but starts in play
CATALOGUE["custodian-under-water"].update(
    trigger="seed power: starts in play at Strain 0 and unused; activate as a local unbroken power once/Night",
    stateFlags=["Unique", "Strain", "Drive", "Anchor", "SeedPower"])

# token-only power profiles (reference cards, arrive by escalation)
TOKEN_POWERS = {
    "the-reed-crowned-guest": ("add Magic 1", "the first Reconnoitre at this Situation each cycle (firing this Drive does not consume the token)",
                               [{"capability": "influence", "level": 2}, {"capability": "lore", "level": 1}], "the Fae Queen's Hunt",
                               "The Queen Rides Through Wernford"),
    "the-ledger-nobody-can-read": ("add Lore 1", "the first committed Lore contribution at this Situation this cycle",
                                   [{"capability": "lore", "level": 2}, {"capability": "lockwork", "level": 1}], "the Failing Market",
                                   "The Debts Come Due"),
    "the-commissioner-no-one-has-met": ("add Influence 1", "the first Troupe reveal at this Situation each cycle, by any means",
                                        [{"capability": "stealth", "level": 2}, {"capability": "influence", "level": 1}], "the Commission",
                                        "The Saint's Bones Go Missing"),
    "the-thing-beneath-the-weir": ("add Force 1 (effectively 2 through Potent 2)", "the first committed Influence contribution at this Situation this cycle",
                                   [{"capability": "influence", "level": 3}, {"capability": "magic", "level": 3}], "the New Mills",
                                   "The Bargain at Weir Mill (at its final position)"),
}
for _id, (_interv, _drive, _anchor, _faction, _source) in TOKEN_POWERS.items():
    flags = ["Unique", "Strain", "Drive", "Anchor", "TokenOnly"]
    prims = []
    if _id == "the-thing-beneath-the-weir":
        flags.append("Potent 2")
        prims.append({"type": "modifyRequirement", "operation": "add", "capability": "force",
                      "printedLevel": 1, "effectiveLevel": 2, "potent": 2})
    CATALOGUE[_id] = _power(
        _interv, _drive, _anchor,
        window="local intervention on a stage Challenge or Work an anchor; once per Night",
        flags=flags, prims=prims,
        bespoke=f"arrives only through the escalation line of {_source}")

# ---------------------------------------------------------------- World Plans


def _wp(effect, trigger, targets, costs, duration, *args, custom=False, bespoke=""):
    flags, prims = _split_args(args)
    return e(effect, trigger, targets, costs, duration, flags, prims, custom, bespoke)



CATALOGUE["the-sanctuary-has-conditions"] = _wp(
    "modifyRequirement: add Influence 1", "intervention: stage Challenge", "declared route",
    "printed 2 Supplies + 1 response", "this attempt",
    [{"type": "modifyRequirement", "operation": "add", "capability": "influence", "level": 1,
      "withinClauseAndLevelLimits": True}])
CATALOGUE["a-summons-you-cannot-ignore"] = _wp(
    "stun", "intervention: stage Challenge", "one legal Stun target (committed non-leader with available effort, or unused carried tool) named on invocation",
    "printed 2 Supplies + 1 response", "until next Dawn", ["Stun"],
    [{"type": "stun", "timing": "step4IfSurvives", "cancellationPrevents": True}])
CATALOGUE["a-working-unmade"] = _wp(
    "counter-magic", "intervention: stage Challenge or anchor attempt whose requirements contain Magic",
    "all Magic contributions in the attempt", "printed 2 Supplies + 1 response", "step 6 of this attempt",
    ["Spell"], [{"type": "counterMagic", "timing": "step6", "castOnInvocationEvenIfCancelled": True}])
CATALOGUE["the-invitation-is-revoked"] = _wp(
    "prevent attempt", "intervention: Approach stage route containing Influence", "this attempt",
    "printed 2 Supplies + 1 response", "ends attempt at step 4", ["Prevent"],
    [{"type": "preventAttempt", "releaseLeaderEffort": True, "noAllocationNoCastNoConcession": True}])
CATALOGUE["the-apparatus-is-seized"] = _wp(
    "negate attempt", "intervention: stage route or anchor containing Lockwork", "this attempt",
    "printed 2 Supplies + 1 response", "ends attempt after allocation, before base Cast", ["Negate"],
    [{"type": "negateAttempt", "after": "allocationAndCommitmentDrives", "before": "baseCast",
      "committedCostsRemain": True}])
CATALOGUE["preparations-at-the-ford"] = _wp(
    "modifyRequirement: add Force 1 (Force 2 if prepared here)", "intervention: stage Challenge", "declared route",
    "printed 2 Supplies + 1 response", "this attempt",
    [{"type": "modifyRequirement", "operation": "add", "capability": "force", "level": 1,
      "upgradeIf": {"preparedSameSituationContinuously": True, "level": 2},
      "withinClauseAndLevelLimits": True, "mustChangeRequirement": True,
      "recoveryOrUnbindClearsBonus": True}])
CATALOGUE["the-bailiffs-new-posting"] = _wp(
    "move assigned power", "Day-only action from hand", "one power assigned to a live Situation → different live Situation with empty power slot",
    "printed 1 Supply; one Day action", "permanent move", ["dayOnly", "nonSpell", "notAnInvocation"],
    [{"type": "movePower", "keep": ["owner", "controller", "strain", "brokenState", "usedMarkers", "driveMarkers", "attachments"],
      "noDriveReplay": True, "occupiedDestinationIllegal": True, "cannotTakeFromReserve": True,
      "grantExtraActionOrResponse": False}])
CATALOGUE["shelter-on-their-terms"] = _wp(
    "forced choice + modifyRequirement + advance Situation", "intervention: stage Challenge with current Influence clause 1-2 and another live Situation below final",
    "named other live Situation + this attempt's Influence requirement",
    "printed 2 Supplies + 1 response", "pending to step 4; Situation advance permanent",
    ["forcedChoice"],
    [{"type": "forcedChoice", "chooser": "troupe", "timing": "afterInvocationDrivesBeforeReply",
      "options": [
          {"name": "accept", "effects": [
              {"type": "modifyRequirement", "operation": "reduce", "capability": "influence",
               "amount": 1, "min": 1},
              {"type": "advanceSituation", "max": "finalPosition", "resolveArrivals": True}]},
          {"name": "refuse", "effects": [
              {"type": "modifyRequirement", "operation": "raise", "capability": "influence",
               "amount": 1, "max": 3}]}],
      "appliedAtStep4IfSurvives": True}], custom=False,
    bespoke="advanced Situation arrivals resolve at step 4; if the named Situation left play or is at final before step 4 the intervention has no effect")
CATALOGUE["the-account-comes-due"] = _wp(
    "supply loss", "intervention: stage Challenge while Troupe has ≥1 Supply", "Troupe Supplies",
    "printed 1 Supply + 1 response", "step 4 of this attempt",
    [{"type": "adjustSupplies", "side": "troupe", "amount": -2, "loseAllIfFewer": True,
      "isLossNotCost": True, "noDebt": True, "cancellationPrevents": True}])
CATALOGUE["someone-knows-the-old-name"] = _wp(
    "modifyRequirement: add Lore 1", "intervention: stage Challenge", "declared route",
    "printed 2 Supplies + 1 response", "this attempt",
    [{"type": "modifyRequirement", "operation": "add", "capability": "lore", "level": 1,
      "withinClauseAndLevelLimits": True, "mustChangeRequirement": True}])
CATALOGUE["an-unstable-working"] = _wp(
    "modifyRequirement: raise Magic 1", "intervention: stage Challenge or anchor attempt with current Magic clause below 3",
    "existing Magic clause", "printed 1 Supply + 1 response", "this attempt", ["Spell"],
    [{"type": "modifyRequirement", "operation": "raise", "capability": "magic", "amount": 1,
      "max": 3, "notCounterMagic": True, "castOnInvocation": True}])
CATALOGUE["the-crowded-threshold"] = _wp(
    "restrict assistant role", "intervention: Approach stage Challenge",
    "one committed person other than the fixed leader",
    "printed 1 Supply + 1 response", "this attempt",
    [{"type": "restrictRole", "role": "assistant", "target": "namedPerson",
      "targetMustHaveMatchingCapability": True}])
CATALOGUE["borrowed-authority"] = _wp(
    "suppress person contribution", "intervention: stage Challenge currently requiring Influence",
    "one committed person with positive Influence", "printed 2 Supplies + 1 response",
    "until attempt ends unless cancelled",
    [{"type": "suppressContribution", "target": "person", "capability": "influence",
      "needNotBeLeaderOrAllocated": True, "breakingSeparatePowerDoesNotCancel": True}])
CATALOGUE["our-people-need-time"] = _wp(
    "contain at distance", "intervention: stage Challenge; a power at a different live Situation has ≥1 Strain",
    "one power at a different live Situation", "printed 1 Supply + 1 response", "immediate at step 4",
    [{"type": "containStrain", "amount": 2, "min": 0, "atStep4IfSurvives": True,
      "notFromReserve": True, "cancellationPrevents": True,
      "keepsUsedAndDriveMarkers": True, "exceptionRemoteNightContainment": True}])
CATALOGUE["windfall"] = _wp(
    "supply gain", "Day-only action from hand", "the World's Supplies",
    "printed 0 Supplies; one Day action", "instant", ["dayOnly", "nonSpell"],
    [{"type": "adjustSupplies", "side": "world", "amount": 3, "cap": 12,
      "notCastOrInvocation": True}])
CATALOGUE["establish-a-holding"] = _wp(
    "create World holding", "Day-only action from hand", "a live zone with an empty holding slot",
    "printed 1 Supply; one Day action", "permanent", ["dayOnly", "nonSpell"],
    [{"type": "createHolding", "mode": "create", "choice": [
        "The Bailiff's Flying Office", "The Public Rehearsal", "The Black Ledger", "The Unfinished Assembly"],
      "destination": "liveZoneEmptyHoldingSlot", "permanent": True, "createsGrogOrSpecialist": False,
      "cannotReplaceHolding": True, "cannotEnterReserveDirectly": True}])
CATALOGUE["transfer-preparations"] = _wp(
    "move prepared Plan", "Day-only action from hand", "one prepared Plan at a live Situation → different live Situation",
    "printed 1 Supply; one Day action", "permanent move; keeps prepaid status", ["dayOnly", "nonSpell"],
    [{"type": "movePreparedPlan", "faceDown": True, "identityStaysKnown": True,
      "keepsPrepaidStatus": True, "countsPreparedLimit": True,
      "clearsSameSituationPreparationBenefit": True, "noRefundNoCastNoInvocation": True}])
CATALOGUE["guard-the-weak-point"] = _wp(
    "modifyRequirement: raise clause 1", "intervention: Work an anchor with at least one current requirement below 3",
    "one existing clause below 3", "printed 1 Supply + 1 response", "this anchor attempt",
    [{"type": "modifyRequirement", "operation": "raise", "amount": 1, "max": 3,
      "cannotAddCapability": True, "doesNotChangePrintedAnchor": True}])
CATALOGUE["everyone-has-a-better-offer"] = _wp(
    "forced choice: Supply gain or clause raise", "intervention: Securing stage Challenge with existing Influence clause below 3 while World has <12 Supplies before paying",
    "named Influence clause; World Supplies", "printed 1 Supply + 1 response", "pending to step 4",
    ["forcedChoice"],
    [{"type": "forcedChoice", "chooser": "troupe", "timing": "afterInvocationDrivesBeforeReply",
      "options": [{"op": "adjustSupplies", "side": "world", "amount": 1, "cap": 12},
                  {"op": "modifyRequirement", "operation": "raise", "capability": "influence",
                   "amount": 1, "max": 3}],
      "appliedAtStep4IfSurvives": True}])

# ---------------------------------------------------------------- attached permanents


def _attach(effect, host, prims, flags=None, custom=False, bespoke=""):
    return e(effect, "passive while attached; deployed via the shared Day Deploy action",
             host, "printed cost paid once on Deploy", "while attached (follows host)", flags, prims,
             custom, bespoke)


CATALOGUE["trick-cane"] = _attach(
    "grant Potent 2 to host", "a face-up creature in play",
    [{"type": "attachPassive", "grantKeyword": "Potent 2", "to": "host",
      "effect": "host's printed +1 interventions become +2 (highest Potent; no new ability)"}],
    ["Attach"])
CATALOGUE["standing-arrangements"] = _attach(
    "grog intervention Cheap 1 in zone", "a live Situation of the Failing Market, or any live Situation if none is live",
    [{"type": "attachPassive", "effect": "grog intervention Supply payments in this zone Cheap 1",
      "appliesTo": "grogInterventionsInZone", "responseAndOncePerNightStillRequired": True}],
    ["Attach", "Unique"])
CATALOGUE["paid-in-advance"] = _attach(
    "host intervention Cheap 1", "a face-up creature in play",
    [{"type": "attachPassive", "effect": "host's intervention Supply payments Cheap 1; applies to chosen safe/Overdrive price",
      "excludes": ["deployment", "Relocate", "containment", "Plans", "Complicate"]}],
    ["Attach"])
CATALOGUE["writ-of-personal-attendance"] = _attach(
    "bar tools at Approach", "a live Situation",
    [{"type": "barredTools", "stage": "approach", "scope": "attached Situation",
      "carriedGrogsCountAsTools": True, "notSuppressionNotIntervention": True,
      "replyPlansRemainLegal": True}],
    ["Attach", "Barred"])

# ---------------------------------------------------------------- specialists


def _spec(effect, window, anchor, payment, prims, flags=None, custom=False,
          bespoke="", used_until_dawn=False):
    flags = list(flags or [])
    if used_until_dawn:
        flags.append("usedUntilDawn")
    flags.append("oncePerNight")
    return e(effect, (window if window.startswith("local") else f"local specialist intervention: {window}"), "the attempt (requirement/source effect)",
             f"1 response + {payment} Supplies", "this attempt", flags,
             [{"type": "specialistIntervention", "window": window, "effect": effect}] + prims,
             custom, bespoke)


SPECS = {
    "sadistic-fey": ("add Influence 1",
                     "local intervention on an Approach or Securing stage Challenge; once per Night",
                     [{"capability": "influence", "level": 1}, {"capability": "magic", "level": 1}], 1,
                     [{"type": "modifyRequirement", "operation": "add", "capability": "influence", "level": 1,
                       "withinClauseAndLevelLimits": True, "mustChangeRequirement": True}]),
    "ward-custodian": ("raise existing Lore 1",
                       "local intervention on any stage Challenge with an existing Lore clause below 3",
                       [{"capability": "lore", "level": 2}], 1,
                       [{"type": "modifyRequirement", "operation": "raise", "capability": "lore", "amount": 1,
                         "max": 3, "cannotAdd": True, "cannotAffectAnchors": True}]),
    "practical-deputy": ("add Force 1 (module: +Force 1 and +Stealth 1 if Engineering)",
                         "local intervention on a stage Challenge; once per Night",
                         [{"capability": "influence", "level": 2}], 1,
                         [{"type": "modifyRequirement", "operation": "add", "capability": "force", "level": 1,
                           "withinClauseAndLevelLimits": True,
                           "moduleAlternate": {"module": "advanced-situations", "absentFromRelease": True,
                                               "requiresKeyword": "Engineering",
                                               "add": [{"capability": "force", "level": 1},
                                                       {"capability": "stealth", "level": 1}]}}]),
    "bound-savant": ("add Lore 1 (if Arcane: +Lore 1 and +Magic 1 as one intervention)",
                     "local intervention on a stage Challenge; once per Night",
                     [{"capability": "magic", "level": 2}], 1,
                     [{"type": "modifyRequirement", "operation": "add", "capability": "lore", "level": 1,
                       "withinClauseAndLevelLimits": True,
                       "keywordAlternate": {"requiresKeyword": "Arcane",
                                            "add": [{"capability": "lore", "level": 1},
                                                    {"capability": "magic", "level": 1}]}}]),
    "the-mourner-who-remains": ("raise existing Lore or Influence 1",
                                "local intervention on a stage Challenge with an existing Lore or Influence clause below 3; once per Night",
                                [{"capability": "lore", "level": 1}, {"capability": "influence", "level": 1}], 1,
                                [{"type": "modifyRequirement", "operation": "raise", "capability": "choiceLoreOrInfluence",
                                  "amount": 1, "max": 3, "cannotAdd": True, "cannotAffectAnchors": True}]),
    "the-loud-alderman": ("add Influence 1",
                          "local intervention on a stage Challenge; once per Night",
                          [{"capability": "influence", "level": 2}], 1,
                          [{"type": "modifyRequirement", "operation": "add", "capability": "influence", "level": 1,
                            "withinClauseAndLevelLimits": True, "mustChangeRequirement": True},
                           {"type": "recruitPriceModifier", "cheap": 1, "condition": "recruit at a Common Opinion Situation"}]),
    "the-millwrights-foreman": ("add Lockwork 1", "local intervention on a stage Challenge; once per Night",
                                [{"capability": "lockwork", "level": 2}], 1,
                                [{"type": "modifyRequirement", "operation": "add", "capability": "lockwork", "level": 1,
                                  "withinClauseAndLevelLimits": True, "mustChangeRequirement": True}]),
    "the-moneylender": ("Troupe loses 1 available Supply instead of a requirement change",
                        "local intervention on a stage Challenge while the Troupe has ≥1 Supply; once per Night",
                        [{"capability": "influence", "level": 1}, {"capability": "lore", "level": 1}], 1,
                        [{"type": "adjustSupplies", "side": "troupe", "amount": -1, "isLossNotCost": True,
                          "atStep4IfSurvives": True, "cancellationPrevents": True,
                          "exceptionNoRequirementChange": True}]),
    "the-keeper-of-unmarked-paths": ("add Stealth 1", "local Approach stage Challenge; once per Night",
                                     [{"capability": "lockwork", "level": 1}, {"capability": "lore", "level": 1}], 1,
                                     [{"type": "modifyRequirement", "operation": "add", "capability": "stealth", "level": 1,
                                       "withinClauseAndLevelLimits": True, "mustChangeRequirement": True}]),
    "the-lantern-bearer-at-noon": ("add Magic 1", "local Securing stage Challenge; once per Night",
                                   [{"capability": "influence", "level": 1}, {"capability": "lore", "level": 1}], 1,
                                   [{"type": "modifyRequirement", "operation": "add", "capability": "magic", "level": 1,
                                     "withinClauseAndLevelLimits": True, "mustChangeRequirement": True}]),
    "the-examiner-of-hands": ("suppress one carried tool/grog contribution",
                              "local Approach stage Challenge while the Troupe carries an unused tool/grog matching the route; once per Night",
                              [{"capability": "influence", "level": 1}, {"capability": "lockwork", "level": 1}], 2,
                              [{"type": "suppressContribution", "target": "source", "scope": "carriedToolOrGrog",
                                "fixedOnInvocation": True, "toolMustBeUnused": True,
                                "cannotTargetPlanOrUncarriedTool": True}]),
    "the-official-spectator": ("restrict assistant capability",
                               "local Undertaking stage Challenge with ≥2 clauses while an eligible committed nonleader could contribute; once per Night",
                               [{"capability": "influence", "level": 2}], 1,
                               [{"type": "restrictRole", "role": "assistant", "capability": "chosenRequirementCapability",
                                 "leaderAndExternalUnaffected": True, "exceptionRequirementModifier": True}]),
    "the-door-knocker": ("raise existing Force clause by +1, replaced by +2 through Potent 2 (max 3)",
                         "local stage Challenge with an existing Force clause below 3; once per Night",
                         [{"capability": "stealth", "level": 1}, {"capability": "lore", "level": 1}], 1,
                         [{"type": "modifyRequirement", "operation": "raise", "capability": "force",
                           "printedAmount": 1, "effectiveAmount": 2, "potent": 2, "max": 3,
                           "cannotAdd": True}]),
    "the-merchant-of-unlikely-certainties": ("replace a level-1 clause with an absent capability at level 2",
                                             "local stage Challenge with a level-1 clause and an absent capability; once per Night",
                                             [{"capability": "lore", "level": 1}, {"capability": "magic", "level": 1}], 2,
                                             [{"type": "modifyRequirement", "operation": "replace",
                                               "replaceLevel1Clause": True, "withAbsentCapability": True,
                                               "newLevel": 2, "potentDoesNotAffect": True,
                                               "rereadPerAppendix": True}]),
    "the-ferry-pact-notary": ("raise existing Stealth or Magic clause 1",
                              "local stage Challenge with an existing Stealth or Magic clause below 3; once per Night",
                              [{"capability": "force", "level": 2}], 1,
                              [{"type": "modifyRequirement", "operation": "raise", "capability": "choiceStealthOrMagic",
                                "amount": 1, "max": 3, "cannotAdd": True},
                               {"type": "priceModifier", "payment": "ownIntervention", "cheap": 1}]),
    "the-visitor-who-knows-a-better-way": ("exchange two clause levels",
                                           "local stage Challenge with two clauses of different levels; once per Night",
                                           [{"capability": "influence", "level": 1}, {"capability": "lore", "level": 1}], 1,
                                           [{"type": "modifyRequirement", "operation": "exchangeLevels",
                                             "twoNamedCapabilities": True, "noCapabilityAddRemove": True,
                                             "potentDoesNotAffect": True, "rereadPerAppendix": True}]),
}
for _id, (_eff, _win, _anchor, _pay, _prims) in SPECS.items():
    flags = [x for x in (["Potent 2"] if _id == "the-door-knocker" else [])
             + (["Cheap 1"] if _id == "the-ferry-pact-notary" else [])]
    CATALOGUE[_id] = _spec(_eff, _win, _anchor, _pay, _prims, flags=flags,
                           used_until_dawn=_id == "ward-custodian")

# ---------------------------------------------------------------- holdings (grog profiles)


def _holding(grog_name, options=None, restriction=None, keyword=None, choice_at=None,
             extra=None, flags=None, custom=False, bespoke=""):
    profile = {"name": grog_name}
    if options:
        profile["options"] = options
    if restriction:
        profile["interventionRestriction"] = restriction
    if choice_at:
        profile["capabilityChoice"] = {"level": 1, "at": "hire"}
    if keyword:
        profile["keywords"] = [keyword]
    prims = [{"type": "holdingProfile", "grogProfile": profile,
              "hire": "Day action + holding Hire price"}]
    if extra:
        prims.extend(extra)
    return e("grogProfile / Hire", "Day Hire action (either player) or escalation arrival grog; profile applies while holding active",
             "holding's zone / Troupe covenant", "holding's printed Hire price", "permanent token",
             flags or [], prims, custom, bespoke)


HOLDINGS = {
    "the-bailiffs-muster-hall": ("Bailiff's Man", None, None, None),
    "the-riverside-shrine": ("River Spirit", None, None, None),
    "the-common-hall": ("Crowd", None, None, None),
    "the-charnel-house": ("Restless Dead", None, None, None),
    "the-workmens-lodge": ("Labourer", None, None, None),
    "the-fairy-ring": ("Hob", None, None, "Ethereal"),
    "the-counting-house": ("Debt Collector", None, None, "Crime"),
    "the-commissions-hall": ("Clerk of the Commission", None, None, None),
    "the-moneylenders-row": ("Debt Collector", None, None, "Crime"),
    "the-bailiffs-flying-office": ("Procession of Bailiffs", None, None, "Ethereal"),
    "the-public-rehearsal": ("Rehearsed Crowd", None, None, "Cheap 1"),
    "the-black-ledger": ("Account-Caller", None, "Influence/Lore only", "Potent 2"),
    "the-unfinished-assembly": ("Unfinished Worker", None, None, "Potent 2"),
    "greybanks-gatehouse-holding": ("Guard", [{"capability": "force", "level": 1}], None, None),
    "the-mercenary-hall-holding": ("Mercenary", [{"capability": "force", "level": 2}], None, None),
    "friends-at-the-archive-holding": ("Scribe", [{"capability": "lore", "level": 1}], None, None),
    "the-ferrymen": ("Guide", [{"capability": "stealth", "level": 1}], None, None),
    "well-regarded": ("Willing Hand", None, None, None),
    "the-pilgrims-hostel": ("Pilgrim", [{"capability": "influence", "level": 1}], None, None),
    "luck-borrowed-at-the-fair": ("Lucky Stranger", [{"capability": "stealth", "level": 2}], None, "Ethereal"),
    "the-bishops-favour": ("The Bishop's Envoy", [{"capability": "influence", "level": 2}], None, None),
    "the-magus-who-owes-us": ("The Obliged Magus", [{"capability": "magic", "level": 2}], None, "Magus"),
    "the-locksmiths-common-table": ("Patient Locksmith", [{"capability": "lockwork", "level": 2}], None, None),
    "the-culvert-fellowship": ("Culvert Runner", [{"capability": "stealth", "level": 1},
                                                  {"capability": "lockwork", "level": 1}], None, None),
    "the-rehearsal-kitchen": ("Practised Liar", [{"capability": "influence", "level": 1},
                                                {"capability": "stealth", "level": 1}], None, None),
    "the-hedge-tutors-hearth": ("Hedge Tutor", [{"capability": "lore", "level": 1},
                                                {"capability": "magic", "level": 1}], None, None),
    "the-salvage-yard": ("Improvised Crew", [{"capability": "force", "level": 1},
                                             {"capability": "lockwork", "level": 1},
                                             {"capability": "lore", "level": 1}], None, None),
    "a-supper-set-for-nobody": ("Uninvited Guest", [{"capability": "magic", "level": 3}], None, "Ethereal"),
}
for _id, (_grog, _opts, _restr, _kw) in HOLDINGS.items():
    flags = ["Ethereal"] if _kw == "Ethereal" else []
    custom = False
    extra = None
    bespoke = ""
    if _id == "well-regarded":
        extra = [{"type": "capabilityChoice", "level": 1, "at": "hire",
                  "note": "Willing Hand records its chosen capability on the token"}]
    if _id == "luck-borrowed-at-the-fair":
        extra = [{"type": "gainPoint", "side": "world", "amount": 1, "oncePerGame": True,
                  "trigger": "first time any Lucky Stranger is counted in an allocation",
                  "outsideSituationIncomeCap": True}]
    if _id == "the-moneylenders-row":
        flags.append("RewardOnly")
        bespoke = "reward only; never a temporary holding"
    CATALOGUE[_id] = _holding(_grog, _opts, _restr, _kw,
                              choice_at="hire" if _id == "well-regarded" else None,
                              extra=extra, flags=flags, custom=custom, bespoke=bespoke)
