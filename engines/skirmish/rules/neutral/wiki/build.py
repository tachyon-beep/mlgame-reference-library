"""Publish the reader from exact, expression-reviewed neutral mechanic records."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

if __package__:
    from .parameters import play_table, table_digest
    from .reader_projection import ReaderProjection
else:
    from parameters import play_table, table_digest
    from reader_projection import ReaderProjection

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parent
FIELDS = ("id", "label", "context", "timing", "actor", "conditions", "choice",
          "check", "effect", "exceptions")


def approved_entry(rule, review):
    encoded = json.dumps(rule, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    if (review is None or review["neutrality"] != "pass"
            or review["mechanical"] not in {"pass", "source_ambiguity"}
            or review["record_sha256"] != hashlib.sha256(encoded.encode()).hexdigest()):
        raise ValueError(f"Missing current approval for {rule['id']}")
    entry = {key: rule[key] for key in FIELDS}
    entry["qualified"] = review["mechanical"] == "source_ambiguity"
    entry["related"] = [ref for ref in rule["refs"] if ref.startswith("m.")]
    if rule.get("parameters"):
        entry["table"] = play_table(rule)
    return entry


def render():
    with (CORPUS / "rule-audit.csv").open(encoding="utf-8", newline="") as stream:
        reviews = {}
        for row in csv.DictReader(stream):
            if row["id"] in reviews:
                raise ValueError("Duplicate review ID")
            reviews[row["id"]] = row
    rules = json.loads((CORPUS / "mechanics.json").read_text(encoding="utf-8"))["mechanics"]
    reader = ReaderProjection()
    entries = [reader.apply(approved_entry(rule, reviews.get(rule["id"]))) for rule in rules]
    reader.validate()
    if table_digest(entries) != (HERE / "approved-tables.sha256").read_text().strip():
        raise ValueError("Play tables changed. Inspect the neutral projection before publishing.")
    ids = {entry["id"] for entry in entries}
    if len(ids) != len(entries) or any(not re.fullmatch(r"m\.[a-z0-9_]+", key) for key in ids):
        raise ValueError("Invalid mechanic IDs")
    if any(ref not in ids for entry in entries for ref in entry["related"]):
        raise ValueError("Unresolved wiki link")
    taxonomy = json.loads((HERE / "taxonomy.json").read_text(encoding="utf-8"))
    topics = [topic for group in taxonomy.values() for topic in group]
    if len(topics) != len(set(topics)) or set(topics) != {e["context"] for e in entries}:
        raise ValueError("Assign each reviewed topic to exactly one subject in taxonomy.json")
    data = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return (HERE / "reader.template").read_text(encoding="utf-8").replace(
        "WIKI_SUBJECTS", json.dumps(taxonomy, ensure_ascii=True)).replace(
        "WIKI_STYLE", (HERE / "reader.css").read_text(encoding="utf-8")).replace("WIKI_ENTRIES", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = render()
    output = HERE / "index.html"
    if args.check:
        if output.read_text(encoding="utf-8") != page:
            raise SystemExit("Wiki needs rebuilding")
    else:
        with NamedTemporaryFile(mode="w", dir=HERE, encoding="utf-8", delete=False) as temp:
            temp.write(page)
        Path(temp.name).chmod(0o644)
        Path(temp.name).replace(output)
