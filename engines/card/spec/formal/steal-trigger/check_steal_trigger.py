#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Replay the bounded steal-trigger check and its deliberate faults."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
MODEL = "StealTriggerMC"
DEPENDENCIES = (
    "Section1Static", "Section1Setup", "Section2", "Section3", "Section4",
    "Section5", "Section6", "Section7", "Section8", "Section9", "Section10",
    "Section10LinkFacts", "Section10DividendFacts", "Section9MC", "Section9Cards",
)
CHECKS = (
    ("PrematureStealOccurrence", MODEL,
     'IF state.event.id = 0 THEN EmptyMap',
     """IF state.event.id = 0 THEN
        [id \\in {StealEventId} |->
            TypedOccurrence([id |-> id, tag |-> "AgendaStolen", object |-> OldAgenda,
                             actor |-> "Runner"],state.objects,3,1,state.used)]""",
     "TransferBeforePending"),
    ("DropStealOccurrence", MODEL,
     'TypedOccurrence(state.event,state.objects,4,2,state.used)',
     'TypedOccurrence([state.event EXCEPT !.tag = "AgendaScored"],state.objects,4,2,state.used)',
     "TransferBeforePending"),
    ("IgnoreStolenPointsAtVictory", MODEL,
     'points == EffectivePoints(state.objects)',
     'points == IF NewAgenda \\in DOMAIN state.objects '
     'THEN [EffectivePoints(state.objects) EXCEPT ![NewAgenda] = 0] '
     'ELSE EffectivePoints(state.objects)',
     "VictoryBeforeWindow"),
)


def run_tlc(directory, jar):
    return subprocess.run(
        ["java", "-Xss16m", "-Xmx1g", "-XX:+UseParallelGC", "-cp", str(jar),
         "tlc2.TLC", "-workers", "1", "-config", f"{MODEL}.cfg", MODEL],
        cwd=directory, capture_output=True, text=True, check=False,
    )


def replay(source, jar):
    with TemporaryDirectory(prefix="steal-trigger-") as temp:
        directory = Path(temp)
        for module in DEPENDENCIES:
            shutil.copyfile(source / f"{module}.tla", directory / f"{module}.tla")
        for extension in ("tla", "cfg"):
            filename = f"{MODEL}.{extension}"
            shutil.copyfile(HERE / filename, directory / filename)

        baseline = run_tlc(directory, jar)
        if baseline.returncode or "No error has been found." not in baseline.stdout:
            raise SystemExit(baseline.stdout + baseline.stderr)
        for line in baseline.stdout.splitlines():
            if re.match(r"\d+ states generated|The depth of the complete state", line):
                print(line)

        for name, module, old, new, violation in CHECKS:
            path = directory / f"{module}.tla"
            original = path.read_text()
            if original.count(old) != 1:
                raise SystemExit(f"{name} mutation site must occur once")
            path.write_text(original.replace(old, new))
            result = run_tlc(directory, jar)
            path.write_text(original)
            expected = f"Invariant {violation} is violated."
            if not result.returncode or expected not in result.stdout:
                raise SystemExit(result.stdout + result.stderr)
            print(f"{name} → {violation}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovered_spec", type=Path)
    parser.add_argument("tlc_jar", type=Path)
    args = parser.parse_args()
    replay(args.recovered_spec.resolve(), args.tlc_jar.resolve())


if __name__ == "__main__":
    main()
