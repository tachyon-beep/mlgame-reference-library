# SPDX-License-Identifier: MIT
"""Check the source inventory, admission cases and bounded formal models."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
RULES = HERE.parents[1] / "rules/card-engine-rules.md"
PIN = "0185aef852780212f7d770fa57f9f0847eba35d1"
DIGEST = "6de7bbaedfb9345d2fdad3a3498b64ea35846c562fb0effec2141d75b61f766f"


def inventory():
    source = RULES.read_bytes()
    if hashlib.sha256(source).hexdigest() != DIGEST:
        source = subprocess.check_output(["git", "show", f"{PIN}:engines/card/rules/card-engine-rules.md"], cwd=HERE)
    if hashlib.sha256(source).hexdigest() != DIGEST:
        raise ValueError("Unexpected pinned Docket text")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["id", "source_line", "heading_or_code", "obligations"])
    links = {}
    with (HERE / "obligations.tsv").open() as handle:
        seen = set()
        for row in csv.DictReader(handle, delimiter="\t"):
            key = row["obligation"]
            if key in seen or None in row or not all(row.values()):
                raise ValueError(f"Duplicate or incomplete obligation {key}")
            seen.add(key)
            for rule in row["sources"].split():
                links.setdefault(rule, []).append(row["obligation"])
    ids = set()
    for line, value in enumerate(source.decode().splitlines(), 1):
        match = re.match(r"\*\*([A-Z]{2}-\d\d) (.*?)\.?\*\*", value) or re.match(r"\| (B-\d+) \| (.*?) \|", value)
        if match:
            rule, title = match.groups()
            if rule in ids:
                raise ValueError(f"Duplicate {rule}")
            ids.add(rule)
            writer.writerow([rule, line, title, " ".join(links.get(rule, [])) or "pending"])
    if len(ids) != 262 or sum(rule.startswith("B-") for rule in ids) != 95 or links.keys() - ids:
        raise ValueError("Source coverage or cross-reference mismatch")
    return output.getvalue()


def route_shape(kind, widths, hard, final, narrow):
    """Validate one panel's stage route counts and the problem's narrowing metadata."""
    if len(widths) != 3 or type(final) is not int or final < 1:
        return False
    if kind == "ordinary":
        return (widths == [2, 2, 2] and type(narrow) is int and 1 <= narrow <= final
                and isinstance(hard, list) and len(hard) == 3 and all(x in ("A", "B") for x in hard))
    if narrow is not None:
        return False
    if kind == "opener":
        return widths == [2, 2, 2] and hard is None
    return kind == "finale" and widths == [1, 1, 1] and hard is None


def tlc(jar, module, config, directory, *, witness=False):
    result = subprocess.run(["java", "-XX:+UseParallelGC", "-Xmx512m", "-cp", str(jar),
                             "tlc2.TLC", "-workers", "1", "-seed", "1", "-fp", "0",
                             "-metadir", str(directory / "states"), "-config", str(config), module],
                            cwd=directory, capture_output=True, text=True)
    log = result.stdout + result.stderr
    if witness:
        if result.returncode != 12 or "Invariant Unreachable is violated" not in log:
            raise RuntimeError(log)
    elif result.returncode or "Model checking completed. No error" not in log:
        raise RuntimeError(log)
    else:
        print(module, config.name, re.search(r"[\d,]+ states generated, [\d,]+ distinct states found", log)[0])


def literal(value):
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, list):
        return "<<" + ", ".join(map(literal, value)) + ">>"
    return json.dumps(value)


def check_replay(jar, tmp):
    replay = json.loads((HERE / "attempt-replay.json").read_text())
    if (replay["format"], replay["engine_sha256"], replay["scenario"], replay["chance_outcomes"]) != (
            "docket-attempt/1", DIGEST, "one-keyed-clause-v1", []):
        raise ValueError("Replay header does not select the bounded scenario")
    columns = ("ticks effort reserved responses strain drive_used identity_known rewind_due position "
               "item_ready base_key_event attempt_result setter_points_added cleaned").split()
    if replay["columns"] != columns:
        raise ValueError("Unexpected checkpoint columns")
    start, actions = replay["start"], replay["actions"]
    constants = {"StartStrain": start["strain"], "LocalPower": start["power_local"],
                 "AlreadyUsed": start["drive_used"], "Intervention": actions["intervention"],
                 "ReplyChoice": actions["reply"], "Source": actions["slot"],
                 "LeaderContributes": actions["leader_contributes"], "GapChoice": actions.get("gap", "none")}
    checkpoints = ",\n".join(literal([pc, fields]) for pc, fields in replay["checkpoints"].items())
    (tmp / "ReplayCase.tla").write_text("---- MODULE ReplayCase ----\nEXTENDS Replay\n"
                                       + "FixedExpected == {" + checkpoints + "}\n====\n")
    cfg = tmp / "ReplayCase.cfg"
    cfg.write_text("SPECIFICATION ReplaySpec\nINVARIANT Matches Cleanup\nPROPERTY Progress VisitsAll\n"
                   + "CONSTANTS Expected <- FixedExpected\n"
                   + "".join(f"{key} = {literal(value)}\n" for key, value in constants.items()))
    tlc(jar, "ReplayCase", cfg, tmp)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-inventory", action="store_true")
    parser.add_argument("--tlc", type=Path, help="path to the TLA+ tools jar")
    args = parser.parse_args()
    computed = inventory()
    index = HERE / "inventory.csv"
    if args.write_inventory:
        index.write_text(computed)
    if index.read_text() != computed:
        raise ValueError("Inventory differs from the pinned source and obligations")
    for case in json.loads((HERE / "route-cases.json").read_text()):
        if route_shape(case["kind"], case["widths"], case["hard"], case["final"], case["narrow"]) != case["admit"]:
            raise ValueError(case)
    print("Pinned inventory and route-shape cases passed.")
    if args.tlc:
        jar = args.tlc.resolve(strict=True)
        with TemporaryDirectory() as folder:
            tmp = Path(folder)
            for file in HERE.glob("*.tla"):
                (tmp / file.name).write_bytes(file.read_bytes())
            for module, cfg in [("Attempt","Attempt.cfg"), ("PrivateChoices","discard.cfg"), ("PrivateChoices","recovery.cfg")]:
                tlc(jar, module, HERE / cfg, tmp)
            check_replay(jar, tmp)
            for case in json.loads((HERE / "witnesses.json").read_text()):
                # Reject the negation of the independently expected reachable position.
                (tmp / "Witness.tla").write_text("---- MODULE Witness ----\nEXTENDS Attempt\nUnreachable == ~(" +
                                                 case["predicate"] + ")\n====\n")
                cfg = tmp / "Witness.cfg"
                cfg.write_text("SPECIFICATION Spec\nINVARIANT Unreachable\n")
                tlc(jar, "Witness", cfg, tmp, witness=True)
                print("Reached:", case["id"])


if __name__ == "__main__":
    main()
