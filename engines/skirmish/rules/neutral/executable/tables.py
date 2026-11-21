"""First matching row wins. All predicates are literal equality joined by AND."""
from copy import deepcopy
import json
from pathlib import Path


TABLES = json.loads(Path(__file__).with_name("decision_tables.json").read_text())["rules"]


def compile_table(table):
    fields = table["inputs"]
    rows = table["rows"]
    if set(fields.values()) != {"boolean"} or rows[-1]["when"]:
        raise ValueError("Version 1 requires boolean inputs and a final default row")
    for row in rows:
        if not row["when"].keys() <= fields.keys() or any(type(v) is not bool for v in row["when"].values()):
            raise ValueError("Invalid predicate")

    def evaluate(**inputs):
        if inputs.keys() != fields.keys() or any(type(v) is not bool for v in inputs.values()):
            raise ValueError(f"Expected boolean inputs {list(fields)}")
        for row in rows:
            if all(inputs[key] == value for key, value in row["when"].items()):
                return deepcopy(row["emit"])
        raise ValueError("Missing default row")
    return evaluate


RULES = {key: compile_table(table) for key, table in TABLES.items()}
