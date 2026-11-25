"""Replay the isolated Section 1 control cases using a recovered source directory."""

import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
MODULES = ("Section1.tla", "Section1Setup.tla", "Section1Static.tla", "Section1RuntimeMC.tla")
FIXTURE = ("ZoneControlMC.tla", "ZoneControlMC.cfg")
COMMAND = (
    "java", "-XX:+UseParallelGC", "-Xmx512m", "-Xss16m", "-cp", "tla2tools.jar",
    "tlc2.TLC", "-noGenerateSpecTE", "-workers", "1", "-seed", "1", "-fp", "0",
    "-config", "ZoneControlMC.cfg", "ZoneControlMC",
)
PARSER_FIX = (
    r"UNION {Children(t, i) : i \in frontier} \ visited",
    r"(UNION {Children(t, i) : i \in frontier}) \ visited",
)
CASES = (
    ("baseline", None, None, None),
    ("stale-placer", "Section1Setup.tla", ("[] OTHER -> SetupOwner(o, cardData)", "[] OTHER -> o.placedBy"), "OutOfPlayControl"),
    ("corp-pool-placer", "Section1.tla", ('ELSE IF o.zone = "CorpCredits" THEN "Corp"', 'ELSE IF o.zone = "CorpCredits" THEN o.placedBy'), "CreditPoolControl"),
    ("runner-pool-placer", "Section1.tla", ('ELSE IF o.zone = "RunnerCredits" THEN "Runner"', 'ELSE IF o.zone = "RunnerCredits" THEN o.placedBy'), "CreditPoolControl"),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def apply_replacement(path, substitution):
    before, after = substitution
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Expected exactly one occurrence of {before!r} in {path.name}")
    path.write_text(text.replace(before, after))


def run_case(recovered, jar, evidence, name, module, mutation, invariant):
    with TemporaryDirectory(prefix=f"zone-control-{name}.") as work:
        scratch = Path(work)
        for source, files in ((recovered, MODULES), (HERE, FIXTURE)):
            for filename in files:
                copyfile(source / filename, scratch / filename)
        copyfile(jar, scratch / "tla2tools.jar")
        apply_replacement(scratch / "Section1.tla", PARSER_FIX)
        if module is not None:
            apply_replacement(scratch / module, mutation)
        result = subprocess.run(COMMAND, cwd=scratch, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = result.stdout
        log_text = log.decode()
        expected_exit = 12 if invariant else 0
        expected_message = f"Error: Invariant {invariant} is violated." if invariant else "Model checking completed. No error has been found."
        if result.returncode != expected_exit or expected_message not in log_text:
            raise RuntimeError(f"{name}: {result.returncode}\n{log_text}")
        summary = re.search(
            r"(\d+) states generated, (\d+) distinct states found, (\d+) states left on queue\.\n"
            r"The depth of the complete state graph search is (\d+)\.", log_text,
        )
        generated, distinct, queued, depth = map(int, summary.groups())
        states = re.findall(r"^State (\d+):", log_text, flags=re.M)
        compressed = gzip.compress(log, mtime=0)
        log_name = f"{name}.log.gz"
        (evidence / log_name).write_bytes(compressed)
        return {
            "name": name,
            "exit": result.returncode,
            "generated_distinct_queued": [generated, distinct, queued],
            "depth": depth,
            "violated_invariant": invariant,
            "counterexample_state": int(states[-1]) if states else None,
            "mutation": {"module": module, "replace": mutation} if module else None,
            "executed_module_sha256": {filename: digest((scratch / filename).read_bytes()) for filename in MODULES},
            "log": log_name,
            "log_sha256": digest(log),
            "compressed_log_sha256": digest(compressed),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovered", type=Path)
    parser.add_argument("jar", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    args.evidence.mkdir(parents=True, exist_ok=True)
    expected = json.loads((HERE / "receipt.json").read_text()) if (HERE / "receipt.json").is_file() else None
    receipt = {
        "command": COMMAND,
        "tlc_jar_sha256": digest(args.jar.read_bytes()),
        "input_sha256": {
            filename: digest((source / filename).read_bytes())
            for source, files in ((args.recovered, MODULES), (HERE, FIXTURE))
            for filename in files
        },
        "parser_compatibility": {"module": "Section1.tla", "replace": PARSER_FIX},
    }
    if expected is not None:
        for key in ("tlc_jar_sha256", "input_sha256"):
            if expected[key] != receipt[key]:
                raise ValueError(f"Receipt input mismatch for {key}")
    receipt["runs"] = [run_case(args.recovered, args.jar, args.evidence, *case) for case in CASES]
    if expected is not None:
        for previous, current in zip(expected["runs"], receipt["runs"], strict=True):
            for key in ("name", "exit", "generated_distinct_queued", "depth",
                        "violated_invariant", "counterexample_state", "executed_module_sha256"):
                if previous[key] != current[key]:
                    raise ValueError(f"Run mismatch for {current['name']} at {key}")
    (args.evidence / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
