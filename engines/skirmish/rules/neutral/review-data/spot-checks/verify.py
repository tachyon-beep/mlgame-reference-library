"""Validate reproducible PDF draws and the recorded results of all three spot reviewers."""
from pathlib import Path
import json

from draw import ROOT, SOURCE_SHA256, draw


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_report(report, ids):
    reviewer = report["reviewer"]
    initial = draw(report["seed"], {})
    pages = initial["full_pages"]
    counts = {r["page"]: r["unit_count"] for r in report["draw"]["paragraphs"]}
    require(set(counts) == {r["page"] for r in initial["paragraphs"]}, f"{reviewer}: incomplete paragraph draw")
    plan = draw(report["seed"], counts)
    require(plan == report["draw"], f"{reviewer}: the recorded draw differs from its seed")
    required = {p: ("full_page", None) for p in pages}
    required.update({r["page"]: ("paragraph", r["selected_unit"]) if r["unit_count"] else ("full_page", None)
                     for r in plan["paragraphs"]})
    evidence = set()
    for row in report["findings"]:
        page, kind = row["page"], row["sample_kind"]
        location = f"{reviewer} page {page} {row['locator']}"
        require(page in required and (kind, row.get("selected_unit")) == required[page], f"Incorrect sample at {location}")
        require(row["printed_page"] == page or row.get("folio_note"), f"Explain the different or absent folio at {location}")
        require(row["locator"] and row["summary"], f"Missing locator at {location}")
        targets = set(row.get("ids", ()))
        if targets:
            require(targets <= ids and not row.get("exclusion"), f"Invalid mapping at {location}")
            require(row["mechanical"] in {"pass", "source_ambiguity"} and row["terminology"] == "pass",
                    f"Unresolved review at {location}")
            if any(k.startswith("m.") for k in targets):
                probe = row.get("probe")
                if probe is None:
                    require(row.get("why_no_probe"), f"Missing mechanical evidence at {location}")
                else:
                    require(isinstance(probe, dict) and {"expected", "observed"} <= probe.keys(),
                            f"Record the expected and observed result at {location}")
        else:
            require(row.get("exclusion") and row["mechanical"] == row["terminology"] == "not_applicable",
                    f"Missing exclusion at {location}")
        if row.get("initial_failure"):
            require(all(row.get(k) for k in ("initial_failure", "correction", "new_chapter_signoff", "retest")),
                    f"Missing repair or retest at {location}")
        evidence.add(page)
    require(evidence == set(required), f"{reviewer}: pages without evidence {sorted(set(required)-evidence)}")


def main():
    import hashlib
    require(hashlib.sha256((ROOT.parent / "necromunda_Official-Rules.pdf").read_bytes()).hexdigest() == SOURCE_SHA256,
            "Source PDF changed")
    import sys
    sys.path.insert(0, str(ROOT))
    from validate import check_chapter_reviews, check_collections
    terms, relations, mechanics = check_collections()
    ids = set(terms) | set(relations) | set(mechanics)
    signed, total, pending = check_chapter_reviews(ids)
    require(signed == total and not pending, f"Chapter gate is still open ({signed}/{total} signed)")
    directory = Path(__file__).resolve().parent
    reports = [json.loads(p.read_text()) for p in sorted(directory.glob("review-*.json"))]
    require(len(reports) == 3 and len({r["reviewer"] for r in reports}) == 3, "Three distinct final reviewers required")
    require(len({r["seed"] for r in reports}) == 3, "Each reviewer must record their own seed")
    for r in reports:
        verify_report(r, ids)
    print("Verified three independently seeded source samples, their ID references, dispositions and recorded retests.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError) as exc:
        raise SystemExit(str(exc))
