#!/usr/bin/env python3
"""Replay the nested Snare!, Decoy, and Geist branches."""

import argparse
import hashlib
from pathlib import Path
import tempfile

import check_access_reveal as base


MODULE = "AccessRevealGeistMC"
WITNESSES = ("NoSurvival", "NoFlatline", "NoDrawInspection", "NoCorpDecline")
MUTATIONS = (
    (
        "prevent the tag before the Geist child begins",
        '!.stage="GeistPending", !.windows=paid, !.objects=objects,',
        '!.stage="GeistPending", !.windows=paid, !.objects=objects, !.remainingTags[1].value=0,',
        "Chronology",
    ),
    (
        "hide Snare! while the Geist child is resolving",
        "current |-> Base!CurrentFront(viewer),interrupt",
        'current |-> IF s.stage="GeistDraw" THEN "None" ELSE Base!CurrentFront(viewer),interrupt',
        "Observations",
    ),
    (
        "expose the staged Runner card to the Corp",
        "THEN DrawView(viewer) ELSE Empty",
        "THEN DrawView(Runner) ELSE Empty",
        "Observations",
    ),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovered_spec_directory", type=Path)
    parser.add_argument("tlc_jar", type=Path)
    args = parser.parse_args()
    recovered = args.recovered_spec_directory
    with tempfile.TemporaryDirectory(prefix="access-reveal-geist.") as folder:
        scratch = Path(folder)
        base.copy_inputs(recovered, args.tlc_jar, scratch)
        base.check_static_projection(scratch)
        for line in (base.HERE / "geist-inputs.sha256").read_text().splitlines():
            expected, relative = line.split("  ")
            category, name = relative.split("/", 1)
            parent = recovered if category == "recovery" else base.HERE
            data = (parent / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise SystemExit(f"Input digest mismatch for {relative}")
            (scratch / name).write_bytes(data)
        base.MODULE = MODULE
        config = f"{MODULE}.cfg"
        base.check(scratch, config, MODULE, "No error has been found")
        baseline_config = (scratch / config).read_text()
        for witness in WITNESSES:
            (scratch / "witness.cfg").write_text(baseline_config + f"\nINVARIANT {witness}\n")
            base.check(scratch, "witness.cfg", witness, f"Invariant {witness} is violated")
        model = scratch / f"{MODULE}.tla"
        baseline_model = model.read_text()
        for label, before, after, invariant in MUTATIONS:
            if baseline_model.count(before) != 1:
                raise SystemExit(f"Mutation anchor for {label} must occur once")
            model.write_text(baseline_model.replace(before, after))
            base.check(scratch, config, label, f"Invariant {invariant} is violated")


if __name__ == "__main__":
    main()
