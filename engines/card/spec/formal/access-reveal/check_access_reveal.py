#!/usr/bin/env python3
"""Run the Snare! access disclosure and same-menu comparison."""

import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
MODULE = "AccessRevealMC"
WITNESSES = (
    "NoSnarePaidWitness",
    "NoUnaffordableWitness",
    "NoLateOrdinaryWitness",
    "NoKeptOrdinaryWitness",
    "NoLegacyWitness",
    "NoTransitionalWitness",
    "NoOtherCopyWitness",
    "NoPaidDeclineWitness",
)
MUTATIONS = (
    (
        "put the deck top's title into the pre-access choice",
        'THEN {"NextDeckCard"} ELSE {} ELSE {}',
        'THEN {Name(st.objects[Head(st.deck)])} ELSE {} ELSE {}',
        "Invariant Disclosure is violated",
    ),
    (
        "end disclosure after the first access reaction step",
        "RevealForAccess == ProjectReveal(s.reveal,s.access,s.objects)",
        'RevealForAccess == IF s.stage="RunnerReactions" THEN ProjectReveal(s.reveal,s.access,s.objects) ELSE {}',
        "Invariant Disclosure is violated",
    ),
    (
        "leave the old reveal grant live after access",
        "RevealForAccess == ProjectReveal(s.reveal,s.access,s.objects)",
        "RevealForAccess == IF s.reveal= <<>> THEN {} ELSE {s.reveal.object}",
        "Invariant Disclosure is violated",
    ),
    (
        "bind the disclosure to another physical Snare with the same title",
        "object |-> a.object,card |-> o.card,zone |-> o.zone,loc |-> o.loc",
        "object |-> IF a.object=SnareA THEN SnareB ELSE SnareA,card |-> o.card,zone |-> o.zone,loc |-> o.loc",
        "Invariant Disclosure is violated",
    ),
    (
        "allow the Corp to inspect the ordinary deck card",
        "s.access.object \\in RevealForAccess)",
        "TRUE)",
        "Invariant Disclosure is violated",
    ),
    (
        "omit the legacy lexical branch",
        "text \\in {Transitional,Legacy} -> TRUE",
        "text=Transitional -> TRUE",
        "Invariant Disclosure is violated",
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


STATIC_PREDICATE = (
    "AccessRevealRequired(zone, revealInRDAbility, accessInProgress) ==\n"
    '    zone = "CorpDeck" /\\ revealInRDAbility /\\ accessInProgress'
)

def check_static_projection(scratch):
    for module in ("Section1.tla", "AccessRevealMC.tla"):
        if (scratch / module).read_text().count(STATIC_PREDICATE) != 1:
            raise SystemExit(f"Access reveal projection mismatch in {module}")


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
    with tempfile.TemporaryDirectory(prefix="access-reveal.") as folder:
        scratch = Path(folder)
        copy_inputs(args.recovered_spec_directory, args.tlc_jar, scratch)
        check_static_projection(scratch)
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
