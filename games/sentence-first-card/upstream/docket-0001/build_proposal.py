"""Print a unified diff against the issued Docket Markdown. Never edit the input."""

import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re
import sys


SOURCE_PATH = "engines/card/rules/card-engine-rules.md"
SOURCE_SHA256 = "184a0bb114a7eb400cbb17483f31733d82cdfc4324679e0574579717645109b9"

PROPOSALS = Path(__file__).resolve().parent


def available_groups() -> list[str]:
    return sorted(path.parent.name for path in PROPOSALS.glob("*/edits.json"))


def propose(source: str, groups: list[str]) -> str:
    for group in groups:
        edits = json.loads((PROPOSALS / group / "edits.json").read_text(encoding="utf-8"))
        for edit in edits:
            rule = edit["rule"]
            old = edit["before"]
            new = edit["after"]
            separator = r"(?:[ \t]+|[ \t]*\r?\n[ \t]*)"
            pattern = separator.join(re.escape(word) for word in old.split())
            matches = list(re.finditer(pattern, source))
            if len(matches) != 1:
                raise ValueError(
                    f"{rule}: expected one matching source passage, found {len(matches)}. "
                    "Inspect the original Markdown and use the rule-level proposal manually."
                )
            match = matches[0]
            source = source[: match.start()] + new + source[match.end() :]
    return source


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="the owner's exact Markdown at 9cefae5")
    parser.add_argument("groups", nargs="+", choices=available_groups(), help="proposal groups to include")
    args = parser.parse_args()
    try:
        raw = args.source.read_bytes()
        if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
            raise ValueError("source SHA-256 differs from the issued Docket source on p. 1")
        original = raw.decode("utf-8")
        changed = propose(original, list(dict.fromkeys(args.groups)))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    patch = difflib.unified_diff(
        original.splitlines(keepends=True),
        changed.splitlines(keepends=True),
        fromfile=f"a/{SOURCE_PATH}",
        tofile=f"b/{SOURCE_PATH}",
    )
    sys.stdout.writelines(patch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
