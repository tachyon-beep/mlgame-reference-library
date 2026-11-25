#!/usr/bin/env python3
"""Run the Stimhack play, run, and game-end comparison."""

import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
MODULE = "StimhackMC"
WITNESSES = (
    "NoFundPaymentWitness",
    "NoHostedPaymentWitness",
    "NoOrdinaryPaymentWitness",
    "NoJackWitness",
    "NoSubroutineEndWitness",
    "NoEqualDamageLastClickWitness",
    "NoRandomFirstWitness",
    "NoRandomSecondWitness",
    "NoFlatlineWitness",
    "NoStealVictoryWitness",
)
MUTATIONS = (
    (
        "count the bad-publicity fund as part of the Runner pool",
        "Pool == Ordinary \\cup HostedInPool",
        "Pool == Ordinary \\cup HostedInPool \\cup Fund",
        "Invariant Inventory is violated",
    ),
    (
        "keep the hosted event credits spendable after run completion",
        "HostedInPool == IF OwnRun THEN Hosted ELSE {}",
        "HostedInPool == IF s.run.formalBegun /\\ s.run.id=s.designatedRun THEN Hosted ELSE {}",
        "Invariant PaymentIntegrity is violated",
    ),
    (
        "allow Feedback Filter to prevent the end-run damage",
        "sourceSHA |-> CardFacts10[\"stimhack\"].sourceSHA,preventable |-> FALSE",
        "sourceSHA |-> CardFacts10[\"stimhack\"].sourceSHA,preventable |-> TRUE",
        "Invariant Visibility is violated",
    ),
    (
        "pay out the bad-publicity fund at the victory checkpoint",
        '!.stage="Victory", !.outcome=Runner, !.victoryCheck=done',
        '!.stage="Victory", !.outcome=Runner, !.victoryCheck=done, !.objects=DrawRemove(@,Fund)',
        "Invariant ReturnsAndCutoffs is violated",
    ),
    (
        "return hosted credits at run completion",
        '!.runReturn=done, !.runEnd=events]',
        '!.runReturn=done, !.runEnd=events, !.objects=DrawRemove(@,Hosted)]',
        "Invariant PaymentIntegrity is violated",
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
    with tempfile.TemporaryDirectory(prefix="stimhack.") as folder:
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
