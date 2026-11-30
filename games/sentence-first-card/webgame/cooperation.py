"""Observed cooperation on main-game stage Tries, derived from the recorded effects."""

from .catalog import VISIT_UNIT

FIELDS = (
    "chapter", "door", "stage", "route", "minute", "declaration_revision",
    "visitors", "lead", "second", "retry_of_minute", "retried_in_minute",
    "declared_row", "declared_requirements", "payment_row", "payment_requirements", "check_row",
    "final_requirements", "objection", "retort", "pocket", "satisfied",
    "lead_paid", "second_paid", "both_paid", "foot_down", "allocated_sources",
    "ignored_sources", "lead_credited", "second_credited", "both_contributed",
    "both_indispensable_fixed_allocation", "supplied", "gaps", "outcome", "visit_outcome",
)

GUIDE = (
    "cooperation.csv contains one row per main-game stage Try, including unfinished Tries. "
    "Stages are numbered 1–3. Prologue Tries, Peeks and soft spots are excluded. "
    "The two retry columns link actual repeat declarations at the same stage in this visit "
    f"by {VISIT_UNIT}. "
    "lead_paid and second_paid count the one Composure each paid. A lead may pay without assigning a capability. "
    "allocated_sources records the locked values before a reread or ignored contribution. "
    "lead_credited and second_credited are values the final check counted toward a requirement, including surplus. "
    "both_contributed is 1 when both of those values are positive, even on a failed check. "
    "On successful checks only, both_indispensable_fixed_allocation is 1 if separately removing either "
    "Alice’s credited value causes a shortfall while all other recorded terms stay fixed. "
    "Blank credit means no check. Blank indispensability means no successful check. "
    "Whether two Alices were required across alternative legal sources, allocations or routes is unassessed.\n"
)


def _check(row, data):
    requirements = data["requirements"]
    supplied = data["supplied"]
    ignored = data["ignored"]
    satisfied = data.get("satisfied")
    row.update(
        check_row=data["row"], final_requirements=requirements, supplied=supplied,
        ignored_sources=ignored, gaps=data["gaps"], satisfied=satisfied or "",
        outcome="shortfall" if data["gaps"] else "met",
    )
    indispensable = []
    for role in ("lead", "second"):
        part = next(
            (p for p in row["allocated_sources"]
             if p["kind"] == "aspect" and p["source"] == row[role]),
            None,
        )
        credited = 0
        removal_fails = False
        if part and part["source"] not in ignored and part["cap"] in requirements:
            cap = part["cap"]
            credited = part["value"]
            removal_fails = cap != satisfied and supplied[cap] - credited < requirements[cap]
        row[f"{role}_credited"] = credited
        indispensable.append(removal_fails)
    row["both_contributed"] = int(row["lead_credited"] > 0 and row["second_credited"] > 0)
    if not data["gaps"]:
        row["both_indispensable_fixed_allocation"] = int(all(indispensable))


def rows(events):
    """Summarize ordered analysis-scope events. A blank cell is unobserved or inapplicable."""
    result = []
    visit = []
    visitors = []
    earlier = {}
    current = None
    for event in events:
        if event["chapter"] == 0:
            continue
        kind, data = event["kind"], event["data"]
        if kind == "commit":
            visitors, visit, earlier, current = data["visitors"], [], {}, None
        elif kind == "declared":
            current = None
            if data["soft"]:
                continue
            stage, minute = data["stage"] + 1, data["minute"]
            current = dict.fromkeys(FIELDS, "")
            current.update(
                chapter=event["chapter"], door=data["door"], stage=stage,
                route=data["route"], minute=minute, declaration_revision=event["revision"],
                visitors=visitors, lead=data["lead"], declared_row=data["row"],
                declared_requirements=data["requirements"], allocated_sources=[],
                lead_paid=0, second_paid=0, both_paid=0, outcome="declared",
            )
            if stage in earlier:
                previous = earlier[stage]
                previous["retried_in_minute"] = minute
                current["retry_of_minute"] = previous["minute"]
            earlier[stage] = current
            visit.append(current)
            result.append(current)
        elif kind == "visit_end":
            for attempt in visit:
                attempt["visit_outcome"] = data["reason"]
            visitors, visit, earlier, current = [], [], {}, None
        elif kind == "ending" and data.get("reason") == "wake_up":
            for attempt in visit:
                attempt["visit_outcome"] = "wake_up"
            if current and current["outcome"] == "declared":
                current["outcome"] = "wake_up_before_check"
        elif current is not None:
            if kind in ("objection", "retort"):
                current[kind] = data["name"]
            elif kind == "requirements":
                current["payment_requirements"] = data["requirements"]
            elif kind == "payment":
                second_paid = int(bool(data["second"]))
                current.update(
                    second=data["second"], pocket=data["pocket"], foot_down=data["foot_down"],
                    satisfied=data.get("satisfied") or "", allocated_sources=data["paid"],
                    payment_row=data["row"], lead_paid=1, second_paid=second_paid,
                    both_paid=second_paid,
                )
            elif kind == "checked":
                _check(current, data)
            elif kind in ("turned_away", "overruled", "let_it_pass", "retry"):
                current["outcome"] = "stage_kept_open" if kind == "retry" else kind
    return result
