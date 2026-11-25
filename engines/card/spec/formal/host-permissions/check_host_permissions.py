#!/usr/bin/env python3
"""Check host admission and orientation with pinned recovered TLA+ modules."""

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SUITES = {
    "HostRouteMC": (
        "NoFirstGlennPlacement",
        "NoFullGlennRejection",
        "NoUncappedSecondPlacement",
        "NoIndependentDestination",
    ),
    "HostedInstallMC": (
        "NoRunnerDefault",
        "NoRunnerOverride",
        "NoCorpDefault",
        "NoCorpOverride",
    ),
    "MandatoryHostMC": ("NoBeginRefusal", "NoDeclarationRefusal", "NoValidDeclaration"),
}
MUTATIONS = (
    ("HostRouteMC", "HostAdmission", "ignore the numeric cap",
     "Cardinality(HostedCards(objects, host)) < cap", "TRUE", "RouteAdmission"),
    ("HostRouteMC", "HostAdmission", "allow unrelated installs on a self-host",
     'ELSE request.kind = "Host" /\\ <<request.source, request.ability>> \\in selfHostingKeys',
     'ELSE IF request.kind = "Install" THEN TRUE\n         ELSE <<request.source, request.ability>> \\in selfHostingKeys',
     "RouteAdmission"),
    ("HostRouteMC", "HostAdmission", "accept a different ability on the same host",
     "<<request.source, request.ability>>", "<<request.source, 1>>", "RouteAdmission"),
    ("HostRouteMC", "HostAdmission", "accept a different ability source",
     'request.kind = "Host" /\\ <<request.source, request.ability>> \\in selfHostingKeys\n         /\\ request.source = host',
     'request.kind = "Host" /\\ <<host, request.ability>> \\in selfHostingKeys', "RouteAdmission"),
    ("HostedInstallMC", "HostAdmission", "always use the usual install orientation",
     'IF instruction # "Default" THEN instruction\n    ELSE IF side = "Runner" THEN "Up" ELSE "Down"',
     'IF side = "Runner" THEN "Up" ELSE "Down"', "Orientation"),
    ("HostedInstallMC", "HostAdmission", "use the non-install faceup default",
     'ELSE IF side = "Runner" THEN "Up" ELSE "Down"', 'ELSE "Up"', "Orientation"),
    ("MandatoryHostMC", "MandatoryHostMC", "skip resolution check before staging",
     "TRUE, FALSE, Resolvable(o)", "TRUE, FALSE, TRUE", "MandatoryAdmission"),
    ("MandatoryHostMC", "MandatoryHostMC", "skip destination requirements",
     "d.host \\in Ice, DestinationMatches(o,d)", "d.host \\in Ice, TRUE", "MandatoryAdmission"),
    ("MandatoryHostMC", "MandatoryHostMC", "reuse the pre-install host snapshot",
     "DestinationMatches(o,d)", "DestinationMatches(Board(state.scenario),d)", "MandatoryAdmission"),
)


def prepare(recovery, jar, scratch):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        source = jar if name == "tla2tools.jar" else recovery / name
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"Input digest mismatch for {source}")
        if name == "Section1.tla":
            # Match the parser grouping used by the recovered descendant projection.
            expression = br"UNION {Children(t, i) : i \in frontier}"
            if data.count(expression) != 1:
                raise SystemExit("Missing Section1 parser compatibility anchor")
            data = data.replace(expression, b"(" + expression + b")")
        (scratch / name).write_bytes(data)
    for path in HERE.iterdir():
        if path.suffix in {".tla", ".cfg"}:
            shutil.copyfile(path, scratch / path.name)


def check(scratch, module, label, invariant=None):
    config = f"{module}.cfg"
    expected, exit_code = "No error has been found", 0
    if invariant is not None:
        expected, exit_code = f"Invariant {invariant} is violated", 12
    command = [
        "java", "-XX:+UseParallelGC", "-Xmx512m", "-cp", "tla2tools.jar",
        "tlc2.TLC", "-noGenerateSpecTE", "-workers", "1", "-seed", "1", "-fp", "0",
        "-config", config, module,
    ]
    result = subprocess.run(command, cwd=scratch, capture_output=True, text=True)
    output = result.stdout + result.stderr
    if result.returncode != exit_code or expected not in output:
        raise SystemExit(f"{label} did not produce {expected}\n{output}")
    print(f"{label}\n  {expected}", flush=True)
    for line in output.splitlines():
        if line[:1].isdigit() and "states generated," in line:
            print(f"  {line}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovered_spec", type=Path)
    parser.add_argument("tlc_jar", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="host-permissions.") as directory:
        scratch = Path(directory)
        prepare(args.recovered_spec, args.tlc_jar, scratch)
        for module, witnesses in SUITES.items():
            check(scratch, module, module)
            config_path = scratch / f"{module}.cfg"
            baseline = config_path.read_text()
            for witness in witnesses:
                config_path.write_text(baseline + f"\nINVARIANT {witness}\n")
                check(scratch, module, witness, witness)
            config_path.write_text(baseline)
        for module, source, name, before, after, invariant in MUTATIONS:
            path = scratch / f"{source}.tla"
            baseline = path.read_text()
            if baseline.count(before) != 1:
                raise SystemExit(f"Mutation anchor for {name} must occur once")
            path.write_text(baseline.replace(before, after))
            check(scratch, module, name, invariant)
            path.write_text(baseline)


if __name__ == "__main__":
    main()
