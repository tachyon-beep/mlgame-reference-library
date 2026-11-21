"""Offline source-overlap audit of the generated private rule library.

Requires pypdfium2, Node, Playwright and Chromium. From the project root run
    python scripts/wiki_overlap_audit.py
Exit 0 for numerical/dice matches only, 1 for a checked name, private heading or other eight-token match,
or 2 if the complete scan or render could not be verified. No matched text
is written to the report. See rules/wiki/README.rst for scope and setup.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys

if __package__:
    from . import wiki_check as screen
else:
    import wiki_check as screen


ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "rules/neutral/wiki/index.html"
CORPUS = ROOT / "rules/neutral/mechanics.json"
RENDERER = Path(__file__).with_name("wiki_render_text.cjs")
DIE = re.compile(r"\d*d\d+")
RULE_ID = re.compile(r"m\.[a-z0-9_]+")


class EmbeddedJSON(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.reading = False
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("id") == "data" and attrs.get("type") == "application/json":
            self.reading = True
            self.blocks.append("")

    def handle_data(self, data):
        if self.reading:
            self.blocks[-1] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading = False


class SourceIndex:
    """Store offsets to verify that a run is consecutive at one source location."""
    def __init__(self, pages):
        self.streams = [[], []]
        self.page_at = [[], []]
        self.starts = defaultdict(list)
        self.page_count = 0
        for number, page in pages:
            normal = screen.normalized(page)
            if not screen.WORDS.search(normal):
                raise ValueError("Empty source page")
            self.page_count += 1
            for mode in (0, 1):
                words = self.streams[mode]
                for word, _ in screen.tokens(normal, bool(mode)):
                    words.append(word)
                    self.page_at[mode].append(number)
                    if len(words) >= screen.RUN:
                        self.starts[tuple(words[-screen.RUN:])].append((mode, len(words) - screen.RUN))

    def matches(self, text):
        normal = screen.normalized(text)
        # Without a line-end hyphen, the two candidate readings are identical.
        forms = [screen.WORDS.findall(normal)]
        if screen.WRAP.search(normal):
            forms.append([w for w, _ in screen.tokens(normal, True)])
        matches = defaultdict(set)
        for words in forms:
            ranges = defaultdict(set)
            for i in range(len(words) - screen.RUN + 1):
                key = tuple(words[i:i + screen.RUN])
                for mode, pos in self.starts.get(key, ()):
                    source = self.streams[mode]
                    if i and pos and words[i - 1] == source[pos - 1]:
                        continue
                    n = screen.RUN
                    while i + n < len(words) and pos + n < len(source) and words[i + n] == source[pos + n]:
                        n += 1
                    ranges[i, i + n].add((self.page_at[mode][pos], self.page_at[mode][pos + n - 1]))
            # A shorter run at the same candidate location can match additional
            # pages. Report pages where the full length really occurs.
            furthest = -1
            for start, end in sorted(ranges, key=lambda span: (span[0], -span[1])):
                if end <= furthest:
                    continue
                furthest = end
                numeric = all(t.isdecimal() or DIE.fullmatch(t) for t in words[start:end])
                matches[start, end - start, numeric].update(ranges[start, end])
        return matches


def string_values(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, dict)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from string_values(item)


def mechanic_ids(records):
    ids = [r["id"] for r in records]
    if not ids or len(set(ids)) != len(ids) or not all(RULE_ID.fullmatch(key) for key in ids):
        raise ValueError("Invalid mechanic IDs")
    return set(ids)


def audit(path):
    data = path.read_bytes()
    parser = EmbeddedJSON()
    parser.feed(data.decode())
    parser.close()
    raw, = parser.blocks
    records = json.loads(raw)
    expected = mechanic_ids(json.loads(CORPUS.read_text())["mechanics"])
    if mechanic_ids(records) != expected:
        raise ValueError("Catalogue differs from registered inventory")
    index = SourceIndex(screen.source_pages(screen.SOURCE))
    if index.page_count != screen.SOURCE_PAGES:
        raise ValueError("Incomplete source")
    digest = hashlib.sha256(data).hexdigest()
    print("Library SHA-256", digest, flush=True)
    counts = Counter()
    # Even a future mechanic ID containing a flagged name must not reveal it in diagnostics.
    locations = {key: "record " + str(i) if any(screen.named_markers(key.replace("_", " "))) else key
                 for i, key in enumerate(sorted(expected), 1)}

    def check(kind, location, candidate):
        if kind != "embedded JSON":
            for line, label in sorted(set(screen.named_markers(screen.normalized(candidate).replace("_", " ")))):
                counts[kind, label] += 1
                print(f"{label} | {kind} {location} | line {line}", flush=True)
        for (offset, length, numeric), pages in sorted(index.matches(candidate).items()):
            classification = "numeric/dice" if numeric else "text"
            counts[kind, classification] += 1
            sources = ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in sorted(pages))
            print(f"{classification} | {kind} {location} | token {offset + 1} | length {length} | PDF {sources}")

    check("embedded JSON", "", raw)
    fields = 0
    for record in records:
        for top, value in record.items():
            # Only emit known structural field names, even for unexpected input.
            field = top if top in {"id", "label", "context", "timing", "actor", "conditions", "choice",
                                   "check", "effect", "exceptions", "table", "related", "qualified"} else "other"
            for i, item in enumerate(string_values(value), 1):
                fields += 1
                check("field", f"{locations[record['id']]} {field}[{i}]", item)

    seen, listed = set(), set()
    pages = 0
    with subprocess.Popen(["node", str(RENDERER), str(path.resolve()), digest], stdout=subprocess.PIPE,
                          encoding="utf-8") as child:
        try:
            for line in child.stdout:
                row = json.loads(line)
                if not isinstance(row["text"], str) or not row["text"].strip():
                    raise ValueError("Empty rendered article")
                if row["kind"] == "article" and row["id"] in expected and row["id"] not in seen:
                    seen.add(row["id"])
                    location = locations[row["id"]]
                    check("article", location, row["text"])
                elif row["kind"] == "catalogue" and row["page"] == pages + 1:
                    ids = row["ids"]
                    if not ids or len(set(ids)) != len(ids) or not set(ids) <= expected - listed:
                        raise ValueError("Unexpected catalogue entries")
                    listed.update(ids)
                    pages += 1
                    location = f"page {pages}"
                    check("catalogue", location, row["text"])
                else:
                    raise ValueError("Unexpected render output")
                if not isinstance(row["labels"], list) or not row["labels"]:
                    raise ValueError("Missing human-facing labels")
                for i, label in enumerate(row["labels"], 1):
                    check("UI label", f"{location} [{i}]", label)
        except BaseException:
            child.kill()
            raise
        if child.wait() or seen != expected or listed != expected:
            raise ValueError("Incomplete browser run")
    print(f"Checked {index.page_count} source pages, {fields} string values, {len(seen)} article routes "
          f"and {pages} unfiltered catalogue pages.")
    for kind in ("embedded JSON", "field", "article", "catalogue", "UI label"):
        line = f"{kind}: {counts[kind,'numeric/dice']} numeric/dice; {counts[kind,'text']} text"
        if kind != "embedded JSON":
            line += (f"; {counts[kind,'product or setting identifier']} name lines"
                     f"; {counts[kind,'private item heading']} private heading lines")
        print(line + ".")
    return int(any(label != "numeric/dice" and n for (_, label), n in counts.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--html", type=Path, default=LIBRARY, help="offline library HTML to audit")
    args = parser.parse_args()
    try:
        return audit(args.html)
    except ImportError:
        print("Audit incomplete. Install pypdfium2 in the chosen Python environment.", file=sys.stderr)
    except Exception:
        # Parser and browser exceptions may contain the candidate or source.
        print("Audit incomplete. Check the source and library revisions, Node, Playwright and Chromium.",
              file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
