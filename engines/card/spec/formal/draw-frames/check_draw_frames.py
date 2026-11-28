#!/usr/bin/env python3
"""Verify the bounded draw cases, reachability witnesses, and scratch mutations."""

import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
MAIN = "DrawFramesMC"
EXAMPLE = "DrawExampleMC"
PRINTED = "PrintedDrawMC"
STORE = "DrawFrameStore.tla"

WITNESSES = {
    MAIN: (
        "NoNestedReceiptWitness",
        "NoSimultaneousWitness",
        "NoAllDeclineWitness",
        "NoShortageWitness",
    ),
    EXAMPLE: (
        "NoCRExampleWitness",
        "NoSwappedCardInHQWitness",
        "NoDeclinedSwapWitness",
    ),
    PRINTED: (
        "NoPrintedNewWitness",
        "NoPrintedPairedWitness",
        "NoPrintedExistingWitness",
        "NoPrintedDeclineWitness",
        "NoPrintedPriorWitness",
        "NoPrintedShortWitness",
    ),
}

# Change only the live caller at the point under test. Keep the procedure and
# inventory predicates that independently reject the resulting behavior.
MUTATIONS = (
    (
        "reuse a retired incarnation",
        MAIN,
        STORE,
        "fresh == FreshDrawMap(s.used,group)",
        "fresh == [id \\in group |-> id]",
        "Deadlock reached",
    ),
    (
        "route Corp return to Runner's hand",
        MAIN,
        STORE,
        "s.hands[p] \\o received[p]",
        's.hands[p] \\o received[IF p="Corp" THEN "Runner" ELSE "Corp"]',
        "Invariant DrawInventory is violated",
    ),
    (
        "erase the available shortage prefix",
        MAIN,
        STORE,
        "!.objects=objects, !.decks=decks, !.transits=transits,",
        '''!.objects=IF winner="None" THEN objects ELSE DrawRemove(objects,ImagesDrawMap(next)),
                    !.decks=decks, !.transits=IF winner="None" THEN transits ELSE DrawRemove(transits,ImagesDrawMap(next)),''',
        "Invariant DrawInventory is violated",
    ),
    (
        "consume the outer transit during the child return",
        PRINTED,
        STORE,
        "!.transits=transits, !.hands=",
        "!.transits=IF b.id=2 THEN EmptyDrawMap ELSE transits, !.hands=",
        "Invariant PrintedInventory is violated",
    ),
    (
        "reuse the first-remote trigger",
        PRINTED,
        f"{PRINTED}.tla",
        r'''e.tag="RemoteCreated" /\ e.first /\ e.turn=tail.turn.id
          /\ e.server=tail.install.destination.server /\ e.install=tail.install.id
          /\ e.server=tail.firstThisTurn /\ e.server \in DOMAIN tail.servers''',
        r'''e.tag="RemoteCreated" /\ e.turn=tail.turn.id
          /\ e.server=tail.install.destination.server /\ e.install=tail.install.id
          /\ e.server \in DOMAIN tail.servers''',
        "Invariant PrintedResults is violated",
    ),
)


def checked_inputs(recovery, jar, scratch):
    parents = {"recovery": recovery, "formal": HERE.parent, "tool": jar.parent}
    for row in (HERE / "inputs.sha256").read_text().splitlines():
        expected, relative = row.split("  ")
        category, path = relative.split("/", 1)
        source = jar if category == "tool" else parents[category] / path
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit(f"Input digest mismatch for {relative}")
        (scratch / Path(path).name).write_bytes(data)


def with_witness(config, witness, output):
    # Reachability failures are intentional. Leave every safety invariant
    # enabled so an unrelated model failure cannot satisfy the probe.
    output.write_text(config.read_text() + f"\nINVARIANT {witness}\n")


def run_check(directory, module, label, marker, config=None):
    command = [
        "java", "-XX:+UseParallelGC", "-Xmx1g", "-Xss16m", "-cp", "tla2tools.jar",
        "tlc2.TLC", "-noGenerateSpecTE", "-workers", "2", "-seed", "1", "-fp", "0",
        "-config", config or f"{module}.cfg", module,
    ]
    result = subprocess.run(command, cwd=directory, text=True, capture_output=True)
    output = result.stdout + result.stderr
    expected_success = marker == "No error has been found"
    if marker not in output or (result.returncode == 0) != expected_success:
        raise SystemExit(f"{label} did not produce {marker}\n{output}")
    print(label, flush=True)
    for line in output.splitlines():
        if marker in line or line.startswith(("The depth", "Finished in")) or "states generated," in line and line[0].isdigit():
            print(f"  {line}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovered_spec_directory", type=Path)
    parser.add_argument("tlc_jar", type=Path)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(prefix="draw-frames.") as directory:
        scratch = Path(directory)
        checked_inputs(args.recovered_spec_directory, args.tlc_jar, scratch)
        for module, witnesses in WITNESSES.items():
            run_check(scratch, module, module, "No error has been found")
            for witness in witnesses:
                with_witness(scratch / f"{module}.cfg", witness, scratch / "witness.cfg")
                run_check(scratch, module, witness, f"Invariant {witness} is violated", "witness.cfg")

        for name, module, filename, old, new, failure in MUTATIONS:
            source = scratch / filename
            baseline = source.read_text()
            if baseline.count(old) != 1:
                raise SystemExit(f"Mutation anchor for {name} must occur once")
            source.write_text(baseline.replace(old, new))
            try:
                run_check(scratch, module, name, failure)
            finally:
                source.write_text(baseline)


if __name__ == "__main__":
    main()
