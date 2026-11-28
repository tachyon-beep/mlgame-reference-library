"""Select one of the eighteen campaign encounters indexed on page 372."""
import json
from pathlib import Path

from .cachebattle import _flag
from .rounds import d6
from .scenarios import _d3


def select(method, tens=None, units=None, either_may_choose_any=False, selected=None):
    mechanics = json.loads((Path(__file__).resolve().parents[1] / "mechanics.json").read_text())["mechanics"]
    rows = next(r["parameters"]["rows"] for r in mechanics if r["id"] == "m.campaign_encounter_select")
    if method == "random":
        code = 10 * _d3(tens) + d6(units)
        row = next(r for r in rows if r["code"] == code)
        return {**row, "encounter_id": "scenario." + row["encounter"]}
    if method != "choice":
        raise ValueError("Use random or choice")
    if not _flag(either_may_choose_any):
        return {"permitted": False}
    for row in rows:
        encounter_id = "scenario." + row["encounter"]
        if selected in (row["encounter"], encounter_id):
            return {**row, "encounter_id": encounter_id}
    raise ValueError("Select an encounter from this series")


def adjust(enabled, stronger, position="ordinary", vary_selection=False):
    if not _flag(enabled):
        return {"position": "ordinary", "crew_method": "ordinary"}
    if position not in ("ordinary", "farther_from_objective", "exposed"):
        raise ValueError("Choose an ordinary or adjusted starting position")
    method = ("random" if _flag(stronger) else "chosen") if _flag(vary_selection) else "ordinary"
    return {"position": position if stronger else "ordinary", "crew_method": method}


RULES = {"m.campaign_encounter_select": select, "m.multiparticipant_setup_option": adjust}
