"""Docket AU-02 event terms, using Appendix A codes and the plain terms in Alice's conformance record."""

# The kind still tells a reader whether a term was declared, paid, passed or resolved.
EVENT_TERMS = {
    "prologue": "PROLOGUE",
    "opener_round": "PROLOGUE",
    "opener_placement": "PROLOGUE",
    "opener_ending": "PROLOGUE",
    "residue": "PROLOGUE",
    "morning": "PHASE_REFRESH",
    "pass": "PHASE_PREPARATION",
    "commit": "PHASE_COMMITMENT",
    "decline": "PHASE_COMMITMENT",
    "entry": "PHASE_OPERATION",
    "advance": "ADVANCE",
    "advanced": "ADVANCE",
    "hall_choice": "QUEUE",
    "door_entered": "PROBLEM",
    "trial_booked": "FINALE",
    "trial_ending": "FINALE",
    "hint_gained": "INTEL",
    "hint_spent": "INTEL",
    "peek_paid": "SCOUT",
    "peek_declared": "SCOUT",
    "notion_voiced": "Plan",
    "notion_discarded": "Plan",
    "notion_recovery": "Plan",
    "plan_rerun": "RERUN",
    "keyed_suppression": "SUPPRESS",
    "objection": "intervention",
    "objection_pass": "intervention",
    "objection_lapsed": "intervention",
    "objections_expired": "response",
    "retort": "Reply",
    "retort_pass": "Reply",
    "slip": "Withdraw",
    "turned_away": "PREVENT",
    "overruled": "NEGATE",
    "shushed": "STUN",
    "peeve": "Drive",
    "speaking_up": "KEYED",
    "soothed": "Strain",
    "soft_spot": "anchor",
    "clean_award": "Secure",
    "sentence_place_reward": "CONCLUDE",
    "place_reward": "holding",
    "settlement_panel": "PHASE_AFTERMATH",
}

PREPARATION_TERMS = {
    "gain": "ACTION_GAIN",
    "draw": "ACTION_GAIN",
    "sleeve": "Prepare",
    "reclaim": "Reclaim",
    "call": "HIRE",
    "item": "Deploy",
    "trimming": "Deploy",
    "personage": "Deploy",
    "replace": "Deploy",
    "gain_place": "PLAN_IMMEDIATE",
    "court_place": "PLAN_IMMEDIATE",
    "two_hints": "PLAN_IMMEDIATE",
    "prizes": "PLAN_IMMEDIATE",
    "mary": "PLAN_IMMEDIATE",
    "peek": "SCOUT",
    "shoo": "DISPERSE",
    "rest": "Rest",
    "open": "Introduce",
    "rewind": "Steer",
    "hire": "RECRUIT",
    "seal": "Seal",
    "move": "RELOCATE",
    "soothe": "Contain",
    "excuse": "DEMOBILIZE",
}

OUTCOMES = {
    "clean": "Secure",
    "muddled": "Salvage",
    "slip": "Withdraw",
    "late": "overrun",
    "decline": "PHASE_COMMITMENT",
    "sentence": "CONCLUDE",
    "shut": "BUMP",
}


def docket_refs(kind, data):
    """Describe the event using only fields already visible to its recipients."""
    refs = []
    if kind in EVENT_TERMS:
        refs.append(EVENT_TERMS[kind])
    if kind == "wandering":
        refs.append("PHASE_PREPARATION")
        action = data["action"]
        if action in PREPARATION_TERMS:
            refs.append(PREPARATION_TERMS[action])
        if action == "rewind":
            refs.append("REWIND")
    elif kind in ("departure", "visit_end"):
        refs.append("PROBLEM" if kind == "departure" else "PHASE_OPERATION")
        if data["reason"] in OUTCOMES:
            refs.append(OUTCOMES[data["reason"]])
    elif kind == "declared":
        refs.extend(("TICK", "anchor" if data.get("soft") else "CHALLENGE"))
    elif kind == "tantrum":
        refs.append("POWER")
        if data["row"] < data["old_row"]:
            refs.append("REWIND")
    elif kind == "prize_income":
        refs.append("PHASE_AFTERMATH")
        types = {entry["type"] for entry in data["ledger"]}
        if "sentence" in types:
            refs.append("CONCLUDE")
        if "notice" in types:
            refs.append("HOLD")
    elif kind == "retort" and data.get("effect") == "satisfy":
        refs.append("REPLY_SATISFACTION")
    elif kind in ("payment", "checked"):
        if data.get("satisfied"):
            refs.append("REPLY_SATISFACTION")
        if kind == "checked" and data.get("ignored"):
            refs.append("SUPPRESS")
    return refs
