"""Recheck an external, built TOWS web-table against each candidate text in isolation."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
RULES = Path("engines/card/rules/card-engine-rules.md")
BASELINE = BUNDLE.parent.parent / "baseline/docket/source" / RULES
GROUPS = ["setup", "hold", "attempt", "visibility", "rerun"]


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout


def compare(table):
    def observe():
        return {
            script: json.loads(run("node", HERE / (script + ".mjs"), table))
            for script in ("tows-match", "tows-boundaries")
        }

    result = observe()
    assert observe() == result, "independent baseline runs differ"
    checks = []
    original = BASELINE.read_bytes()
    for groups in [[group] for group in GROUPS] + [GROUPS]:
        with tempfile.TemporaryDirectory() as work:
            working = Path(work) / RULES
            working.parent.mkdir(parents=True)
            working.write_bytes(original)
            patch = Path(work) / "selected.diff"
            patch.write_text(run(sys.executable, BUNDLE / "build_proposal.py", working, *groups))
            run("git", "apply", "--check", "--whitespace=error", patch, cwd=work)
            run("git", "apply", patch, cwd=work)
            fingerprint = hashlib.sha256(working.read_bytes()).hexdigest()
            assert observe() == result, groups
            run("git", "apply", "--reverse", patch, cwd=work)
            assert working.read_bytes() == original, groups
            checks.append({"groups": groups, "source_sha256": fingerprint})
    return {"checks": checks, **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    print(json.dumps(compare(parser.parse_args().table.resolve()), indent=2))
