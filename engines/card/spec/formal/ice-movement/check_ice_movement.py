#!/usr/bin/env python3
"""Run the Surfer/Sipa encounter and movement comparison."""

import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
MODULE = "IceMovementMC"
WITNESSES = (
    "NoSurferPersistenceWitness",
    "NoSipaReapproachWitness",
    "NoSipaJackWitness",
    "NoOrdinaryOrderWitness",
    "NoSecondEncounterSurferWitness",
)
MUTATIONS = (
    (
        "leave the Runner at the old position during the encounter swap",
        "plan == SwapIceRunPlan8(r,objects,original)",
        "plan == [SwapIceRunPlan8(r,objects,original) EXCEPT !.run.position=r.position]",
        "Invariant SwapIntegrity is violated",
    ),
    (
        "move the Runner with the passed ice during movement",
        "plan == SwapIceRunPlan8(r,objects,original)",
        "plan == [SwapIceRunPlan8(r,objects,original) EXCEPT !.run.position=targetPosition]",
        "Invariant SwapIntegrity is violated",
    ),
    (
        "clear broken subroutines after the Surfer swap",
        "!.run=plan.run, !.window=afterWindow,",
        "!.run=plan.run, !.window=afterWindow, !.encounter=IF producer=Surfer THEN [e EXCEPT !.broken={}] ELSE @,",
        "Invariant SwapIntegrity is violated",
    ),
)

def copy_inputs(recovered, jar, scratch):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        expected, relative = line.split("  ")
        category, path = relative.split("/", 1)
        parents = {"recovery": recovered, "formal": HERE.parent}
        source = jar if category == "tool" else parents[category] / path
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit(f"Input digest mismatch for {relative}")
        (scratch / Path(path).name).write_bytes(data)


def check(scratch, config, label, expected):
    command = [
        "java", "-XX:+UseParallelGC", "-Xmx1g", "-Xss16m", "-cp", "tla2tools.jar",
        "tlc2.TLC", "-noGenerateSpecTE", "-workers", "2", "-seed", "1", "-fp", "0",
        "-config", config, MODULE,
    ]
    result = subprocess.run(command, cwd=scratch, capture_output=True, text=True)
    output = result.stdout + result.stderr
    expected_exit = 0 if expected == "No error has been found" else 12
    if expected not in output or result.returncode != expected_exit:
        raise SystemExit(f"{label} did not produce {expected}\n{output}")
    print(label, flush=True)
    for line in output.splitlines():
        if expected in line or line.startswith(("The depth", "Finished in")) or (line[:1].isdigit() and "states generated," in line):
            print(f"  {line}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovered_spec_directory", type=Path)
    parser.add_argument("tlc_jar", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="ice-movement.") as folder:
        scratch = Path(folder)
        copy_inputs(args.recovered_spec_directory, args.tlc_jar, scratch)
        config = f"{MODULE}.cfg"
        check(scratch, config, MODULE, "No error has been found")
        baseline_config = (scratch / config).read_text()
        for witness in WITNESSES:
            (scratch / "witness.cfg").write_text(baseline_config + f"\nINVARIANT {witness}\n")
            check(scratch, "witness.cfg", witness, f"Invariant {witness} is violated")
        model = scratch / f"{MODULE}.tla"
        baseline_model = model.read_text()
        for label, before, after, expected in MUTATIONS:
            if baseline_model.count(before) != 1:
                raise SystemExit(f"Mutation anchor for {label} must occur once")
            model.write_text(baseline_model.replace(before, after))
            check(scratch, config, label, expected)


if __name__ == "__main__":
    main()
