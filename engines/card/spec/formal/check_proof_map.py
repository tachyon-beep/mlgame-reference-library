"""Check the structural integrity of the v26.03 proof map and its dashboard."""

import argparse
import csv
import hashlib
import re
from collections import Counter
from functools import cache
from pathlib import Path

FORMAL = Path(__file__).resolve().parent
SPEC = FORMAL.parent
LABELS = {
    "static-mapping": "Reviewed static mapping",
    "family-only": "Family only",
    "bounded-example": "Bounded example",
    "new-bounded": "New bounded case",
    "contract-linked": "Contract linked",
    "design-linked": "Design linked",
    "step-linked": "Step linked",
    "known-limit": "Known limit",
}


@cache
def lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def locate(root, location):
    name, number = location.rsplit(":", 1)
    target = (root / name).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Locator escapes {root}: {location}")
    index = int(number)
    content = lines(target)
    if not 1 <= index <= len(content) or not content[index - 1].strip():
        raise ValueError(f"Missing passage at {location}")
    return content[index - 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recovery", type=Path, help="also verify numbered TLA+ references against the pinned recovery")
    args = parser.parse_args()
    modules = {}
    for module in SPEC.rglob("*.tla"):
        modules.setdefault(module.stem, []).append(module)
    digests = dict(line.split()[::-1] for line in (FORMAL / "recovery-audit/source.sha256").read_text().splitlines())
    checked_modules = set()
    witnesses = set()
    recovery_refs = 0
    with (FORMAL / "clause-proof-map.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    with (SPEC / "coverage/v26.03.csv").open(encoding="utf-8") as stream:
        expected = [row["clause"] for row in csv.DictReader(stream)]
    if len(expected) != 1420 or len(set(expected)) != 1420 or expected != [row["clause"] for row in rows]:
        raise ValueError("Expected the 1,420 distinct pinned clauses in source order")
    feedback = (SPEC / "coverage/UPSTREAM-FEEDBACK.md").read_text(encoding="utf-8")
    findings = set(re.findall(r"^## (F-\d+)\b", feedback, re.MULTILINE))
    for row in rows:
        clause = row["clause"]
        if row["ruling_dependency"]:
            for finding in row["ruling_dependency"].split(";"):
                if finding not in findings:
                    raise ValueError(f"{clause}: unknown ruling dependency {finding}")
        if row["evidence_scope"] == "static-mapping" and not row["local_argument"]:
            raise ValueError(f"{clause}: missing reviewed static mapping")
        passage = locate(SPEC / "coverage", row["text_review"])
        if not re.search(r"(?<![.\w])" + re.escape(clause) + r"(?![.\w])", passage):
            raise ValueError(f"{clause} absent at {row['text_review']}")
        locate(SPEC / "rules", row["clean_procedure"])
        for witness in row["operator_or_witness"].split(";"):
            if "!" not in witness or witness in witnesses:
                continue
            name, operator = witness.split("!")
            matches = modules.get(Path(name).stem, [])
            if "/" in name:
                matches = [m for m in matches if m == FORMAL / name]
            definition = re.compile(r"^" + re.escape(operator) + r"\s*(?:\([^\n]*\))?\s*==")
            if len(matches) != 1 or not any(definition.match(line) for line in lines(matches[0])):
                raise ValueError(f"{clause}: unresolved executable witness {witness}")
            witnesses.add(witness)
        if args.recovery:
            for field in ("operator_or_witness", "fixture_step_references", "named_fixture_leads"):
                for ref in row[field].split(";"):
                    match = re.fullmatch(r"(?:[^@]+@)?([\w-]+\.tla):(\d+)", ref)
                    if not match:
                        continue
                    module, number = match.groups()
                    if module not in checked_modules:
                        digest = hashlib.sha256((args.recovery / module).read_bytes()).hexdigest()
                        if digest != digests.get(module):
                            raise ValueError(f"{clause}: unexpected source digest for {module}")
                        checked_modules.add(module)
                    locate(args.recovery.resolve(), f"{module}:{number}")
                    recovery_refs += 1
        if row["local_argument"]:
            locate(FORMAL, row["local_argument"] + ":1")
        if row["machine_proof"]:
            name, theorem = row["machine_proof"].split("!")
            module = (FORMAL / name).resolve()
            if not module.is_relative_to(FORMAL) or not any(
                line.startswith("THEOREM " + theorem + " ==") for line in lines(module)
            ):
                raise ValueError(f"{clause}: no such named theorem in {name}")
    counts = Counter(row["evidence_scope"] for row in rows)
    if counts.keys() - LABELS.keys():
        raise ValueError(f"Unknown evidence levels: {counts.keys() - LABELS.keys()}")
    dashboard = "\n".join(lines(FORMAL / "README.md"))
    for key, label in LABELS.items():
        if f"| {label} | {counts[key]} |" not in dashboard:
            raise ValueError(f"Dashboard differs from map for {label}: {counts[key]}")
    print(f"{len(rows)} clauses in source order, two locators per clause, evidence totals match.")
    print(f"{len(witnesses)} distinct module-qualified executable witness names resolved.")
    if args.recovery:
        print(f"{recovery_refs} numbered source references checked in {len(checked_modules)} pinned modules.")


if __name__ == "__main__":
    main()
