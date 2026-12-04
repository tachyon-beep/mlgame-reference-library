"""Completed-match comparison of chosen visits with the printed fresh-party model."""

from functools import cache

from .catalog import CARDS, DATA
from .study.visit_pressure import ROMAN, alice_stock, minimum_spend
from .study.visit_pressure_diagnostics import conversion_reason, level_one

FIELDS = (
    "chapter",
    "revision",
    "door",
    "chosen_row",
    "party",
    "starting_composure",
    "starting_flustered",
    "kit",
    "begin_in_hand",
    "begin_sleeved_here",
    "alice_comfits",
    "fresh_bare_minimum",
    "fresh_funded_begin_minimum",
    "fresh_assistant_required_stages",
    "fresh_begin_rescue_constraint",
    "stage_tries",
    "stage_tries_with_second_paid",
    "begin_voiced",
    "outcome",
)
GUIDE = (
    "visit-baselines.csv covers each main-game commitment or decline. The chosen row precedes "
    "any entry-triggered retreat. Compare the party's two modeled minima (blank = no clean line) "
    "with the observed kit, starting Composure, Flustered marks, Begin copies, Comfits and result. "
    "Both models fix that printed row and start all visitors fresh with three Composure, without "
    "opposition, seals or kit. The funded model permits one already affordable Begin. "
    "For a bare-feasible visit, fresh_assistant_required_stages lists the stages at which "
    "forbidding a second prevents every clean line, even with advance planning. [] means none. "
    "For a visit made feasible by Begin alone, fresh_begin_rescue_constraint distinguishes missing "
    "capabilities (clause_coverage), insufficient levels even on one fresh stage (single_stage_levels), "
    "and needing an already spent boost on a later stage (shared_boosts). The actual payment counts "
    "include retries and exclude soft spots; an interrupted unpaid Try contributes only to stage_tries. "
    "A decline has no selected row or party. Chapter zero is the prologue and is excluded.\n"
)


@cache
def _stock():
    return alice_stock(DATA)


def is_begin(card):
    return CARDS[card]["name"] == "“Begin at the Beginning”"


def fresh_comparison(stages, party):
    bare, funded = minimum_spend(stages, party)
    necessary, rescue = None, ""
    if bare is not None:
        necessary = [
            i + 1
            for i in range(3)
            if minimum_spend(stages, party, unassisted_stage=i)[0] is None
        ]
    elif funded is not None:
        relaxed, _ = minimum_spend(level_one(stages), party)
        rescue = conversion_reason(stages, party, relaxed)
    return dict(
        fresh_bare_minimum=bare,
        fresh_funded_begin_minimum=funded,
        fresh_assistant_required_stages=necessary,
        fresh_begin_rescue_constraint=rescue,
    )


def rows(positions):
    profiles, doors = _stock()
    visits = []
    active = None
    stage_try = False
    for revision, state, effects in positions:
        for effect in effects:
            if not effect["chapter"]:
                continue
            kind, data = effect["kind"], effect["data"]
            if kind == "decline":
                visits.append(
                    dict(
                        chapter=effect["chapter"], revision=revision, outcome="decline"
                    )
                )
            elif kind == "commit":
                door, party = data["door"], data["visitors"]
                # The state is after all effects of this command, including entry Peeves.
                index = next(
                    (
                        e["data"]["old_row"]
                        for e in effects
                        if e["kind"] == "tantrum" and e["data"]["door"] == door
                    ),
                    state["doors"][door]["row"],
                )
                row = ROMAN[index - 1]
                active = dict(
                    chapter=effect["chapter"],
                    revision=revision,
                    door=door,
                    chosen_row=row,
                    party=party,
                    starting_composure={
                        p: state["aspects"][p]["composure"] for p in party
                    },
                    starting_flustered=[
                        p for p in party if state["aspects"][p]["flustered"]
                    ],
                    kit=data["kit"],
                    begin_in_hand=sum(is_begin(c) for c in state["hands"]["alice"]),
                    begin_sleeved_here=sum(
                        p["kind"] == "sleeve"
                        and p["loc"] == door
                        and is_begin(p["card"])
                        for p in state["pieces"].values()
                    ),
                    alice_comfits=state["comfits"]["alice"],
                    stage_tries=0,
                    stage_tries_with_second_paid=0,
                    begin_voiced=0,
                    outcome="",
                    **fresh_comparison(
                        doors[door, row], tuple(profiles[p] for p in party)
                    ),
                )
                visits.append(active)
                stage_try = False
            elif active is not None:
                if kind == "declared":
                    stage_try = not data["soft"]
                    active["stage_tries"] += int(stage_try)
                elif kind == "payment" and stage_try and data["second"]:
                    active["stage_tries_with_second_paid"] += 1
                elif kind == "notion_voiced" and is_begin(data["card"]):
                    active["begin_voiced"] += 1
                elif kind == "visit_end" or kind == "ending":
                    active["outcome"] = data["reason"]
                    active = None
    return visits
