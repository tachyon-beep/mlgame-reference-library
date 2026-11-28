"""Reproduce the two nested-reaction checks from hash-identified inputs."""

import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
EXPECTED = {
    '"REACTIONS <<11, 22>>"',
    '"REACTIONS <<11, 22, 12>>"',
    '"REACTIONS <<11, 21, 22>>"',
    '"REACTIONS <<11, 21, 22, 12>>"',
}


def stage(recovery, jar, scratch):
    roots = {"recovery": recovery, "formal": HERE.parent}
    for row in (HERE / "inputs.sha256").read_text().splitlines():
        digest, reference = row.split()
        origin, path = reference.split("/", 1)
        source = jar if reference == "tool/tla2tools.jar" else roots[origin] / path
        target = scratch / Path(path).name
        shutil.copyfile(source, target)
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Source differs from checked revision: {reference}")


def check(module, scratch):
    args = [
        "java", "-XX:+UseParallelGC", "-Xmx1g", "-Xss16m", "-cp", "tla2tools.jar",
        "tlc2.TLC", "-noGenerateSpecTE", "-workers", "2", "-seed", "1", "-fp", "0",
        "-config", module + ".cfg", module,
    ]
    result = subprocess.run(args, cwd=scratch, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    if result.returncode or "Model checking completed. No error has been found." not in result.stdout:
        raise RuntimeError(result.stdout)
    if module == "ReactionCoverageMC":
        orders = {line for line in result.stdout.splitlines() if line.startswith('"REACTIONS ')}
        if orders != EXPECTED:
            raise ValueError(f"Unexpected completed orders: {orders}")
    for line in result.stdout.splitlines():
        if line[:1].isdigit() and "distinct states found" in line or line.startswith("The depth"):
            print(module, line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovery", type=Path)
    parser.add_argument("jar", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        stage(args.recovery, args.jar, scratch)
        for module in ("ConnectedReactionsMC", "ReactionCoverageMC"):
            check(module, scratch)
    print("All four expected completed reaction orders matched.")


if __name__ == "__main__":
    main()
