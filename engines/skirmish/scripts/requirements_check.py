"""Look up engineering requirements, check their evidence links and run their Python tests."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def read_register():
    with (ROOT / "requirements.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def source_pages(citation):
    """Expand the register's physical PDF page numbers, preserving disjoint citations."""
    match = re.search(r"\bpp?\. (\d+(?:(?:\s*(?:[–-]|,|and)\s*)\d+)*)", citation)
    if not match:
        return []
    pages = []
    for part in re.split(r"\s*(?:,|and)\s*", match[1]):
        bounds = [int(n) for n in re.split(r"[–-]", part)]
        pages.extend(range(bounds[0], bounds[-1]+1))
    return pages


def mechanic_ids():
    corpus = ROOT / "rules" / "neutral" / "mechanics.json"
    return {record["id"] for record in json.loads(corpus.read_text(encoding="utf-8"))["mechanics"]}


def evidence(rows, mechanics=None):
    tests, files = {}, set()
    if mechanics is None:
        mechanics = mechanic_ids()
    loader = unittest.TestLoader()
    for row in rows:
        links = row["Neutral mechanics"].split()
        if row["ID"].startswith("R") and not links:
            raise ValueError(f'{row["ID"]} needs a source mechanic')
        for key in links:
            if key not in mechanics:
                raise ValueError(f'{row["ID"]} refers to an unknown neutral mechanic: {key}')
        for entry in row["Verification"].split(" | "):
            if "/" in entry:
                if not (ROOT / entry).is_file():
                    raise ValueError(f'{row["ID"]} refers to a missing file: {entry}')
                files.add(entry)
            elif entry not in tests:
                case = loader.loadTestsFromName(entry)
                if loader.errors or not case.countTestCases():
                    raise ValueError(f'{row["ID"]} refers to a missing test: {entry}')
                tests[entry] = case
    return tests, sorted(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", metavar="ID", help="e.g. R25 or D15; omit to check all evidence")
    lookup = parser.add_mutually_exclusive_group()
    lookup.add_argument("--page", type=int, help="look up requirements and demo adaptations citing this PDF page")
    lookup.add_argument("--mechanic", metavar="ID", help="look up requirements that explicitly reference a neutral mechanic")
    parser.add_argument("--run", action="store_true", help="execute the matching Python acceptance tests")
    args = parser.parse_args()
    rows = read_register()
    by_id = {r["ID"]: r for r in rows}
    if len(by_id) != len(rows):
        parser.error("Duplicate ID in the requirements register")
    if args.page is not None:
        if args.ids or args.page < 1:
            parser.error("Use --page with a positive page number and no requirement IDs")
        rows = [row for row in rows if args.page in source_pages(row["Source"])]
        if not rows:
            print(f"No engineering requirement or demo adaptation cites PDF page {args.page} in this register.")
            return 0
    mechanics = mechanic_ids()
    if args.mechanic is not None:
        if args.ids:
            parser.error("Use --mechanic with a single neutral rule ID and no requirement IDs")
        if args.mechanic not in mechanics:
            parser.error(f"Unknown neutral mechanic: {args.mechanic}")
        rows = [row for row in rows if args.mechanic in row["Neutral mechanics"].split()]
        if not rows:
            print(f"No engineering requirement in this register explicitly references {args.mechanic}.")
            print(f'{(ROOT / "rules/neutral/review.html").as_uri()}#{args.mechanic}')
            return 0
    detailed = bool(args.ids) or args.page is not None or args.mechanic is not None
    try:
        if args.ids:
            rows = [by_id[key] for key in dict.fromkeys(i.upper() for i in args.ids)]
        tests, files = evidence(rows, mechanics)
    except (KeyError, ValueError) as error:
        parser.error(str(error))
    if detailed:
        for row in rows:
            print(f'{row["ID"]}   {row["Source"]}\n{row["Requirement"]}\n'
                  f'Acceptance example\n{row["Acceptance example"]}\n')
            for page in source_pages(row["Source"]):
                pdf = ROOT / "rules/necromunda_Official-Rules.pdf"
                print(f'PDF page {page}  {pdf.as_uri()}#page={page}')
            for key in row["Neutral mechanics"].split():
                print(f'{(ROOT / "rules/neutral/review.html").as_uri()}#{key}')
    print(f"Verified references for {len(rows)} requirements, {len(tests)} Python tests and {len(files)} evidence files.")
    if detailed:
        for entry in [*tests, *files]:
            print(entry)
    if args.run and tests:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(tests.values()))
        return 0 if result.wasSuccessful() else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
