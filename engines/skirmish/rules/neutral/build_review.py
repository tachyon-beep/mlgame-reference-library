"""Render the neutral JSON collections as a source-linked, offline review document."""
from html import escape
import csv
from io import StringIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

HERE = Path(__file__).resolve().parent
PDF = "../necromunda_Official-Rules.pdf"
SECTIONS = ("mechanics", "terms", "relationships")


def read_collections():
    groups = {key: {} for key in SECTIONS}
    for group in SECTIONS:
        source = HERE / f"{group}.json"
        for rec in json.loads(source.read_text(encoding="utf-8"))[group]:
            if rec["id"] in groups[group]:
                raise ValueError(f'Duplicate entry {rec["id"]} in {source.name}')
            if not rec.get("pages") or any(type(p) is not int or not 1 <= p <= 490 for p in rec["pages"]):
                raise ValueError(f'Missing or invalid source location for {rec["id"]}')
            groups[group][rec["id"]] = rec
    return groups


def render(groups, locators, uncertainties, compilation_notes, coverage):
    names = {key: rec.get("label", key.split(".", 1)[-1].replace("_", " ").capitalize())
             for group in groups.values() for key, rec in group.items()}

    def ref(key):
        if key not in names:
            return escape(key)
        return f'<a href="#{escape(key)}">{escape(names[key])}</a>'

    def parameter(value):
        if value is None:
            return "No listed value"
        if isinstance(value, dict):
            return '<dl>' + ''.join(
                f'<dt>{escape(key.replace("_", " "))}</dt><dd>{parameter(item)}</dd>'
                for key, item in value.items()
            ) + '</dl>'
        if isinstance(value, list):
            return '<ul>' + ''.join(f'<li>{parameter(item)}</li>' for item in value) + '</ul>'
        return ref(value) if isinstance(value, str) else escape(str(value))

    records = []
    for category in SECTIONS:
        records.append(f'<section id="{category}"><h2>{category.capitalize()} ({len(groups[category])})</h2>')
        for key, rec in sorted(groups[category].items(), key=lambda item: names[item[0]].casefold()):
            source_links = []
            for p in rec["pages"]:
                label = locators.get(key, {}).get(str(p))
                caption = f"p. {p} · {escape(label)}" if label else f"p. {p}"
                source_links.append(f'<a href="{PDF}#page={p}">{caption}</a>')
            links = ' · '.join(source_links)
            fields = []
            for name, label in (("context", "Applies in"), ("timing", "When"), ("actor", "Actor"), ("conditions", "Requires"),
                                ("choice", "Choice"), ("check", "Check"), ("exceptions", "Exceptions"),
                                ("parameters", "Rule values"), ("roles", "Roles"), ("refs", "Related entries")):
                value = rec.get(name)
                if not value:
                    continue
                if name == "context":
                    body = escape(value.replace("_", " ").capitalize())
                elif name == "actor":
                    body = ref(value)
                elif name == "parameters":
                    body = parameter(value)
                elif name == "roles":
                    body = '<ul>' + ''.join(f'<li>{escape(v["role"].replace("_", " "))} — '
                        f'{ref(v["term"])} ({escape(v["cardinality"])})</li>' for v in value) + '</ul>'
                elif name == "refs":
                    body = ' · '.join(ref(v) for v in value)
                elif isinstance(value, list):
                    body = '<ul>' + ''.join(f'<li>{escape(v)}</li>' for v in value) + '</ul>'
                else:
                    body = escape(value)
                fields.append(f'<dt>{label}</dt><dd>{body}</dd>')
            if key in uncertainties:
                fields.append(f'<dt>Source ambiguity</dt><dd>{escape(uncertainties[key])}</dd>')
            if rec.get("lookup_table") == "skill-sets.json":
                table = json.loads((HERE / "skill-sets.json").read_text(encoding="utf-8"))
                fields.append('<dt>Die outcomes</dt><dd><a href="skill-sets.json">Machine-readable lookup</a>')
                for group, slots in table["groups"].items():
                    if group in table["extended_groups"]:
                        continue
                    fields.append(f'<details><summary>{escape(group.capitalize())}</summary><ol>')
                    for slot in slots:
                        effects = ' · '.join(ref(k) for k in slot["refs"])
                        if slot.get("scarcity_replaces_refs"):
                            effects += ' (scarcity campaign: ' + ' · '.join(ref(k) for k in slot["scarcity_replaces_refs"]) + ')'
                        fields.append(f'<li value="{int(slot["face"])}">{effects}</li>')
                    fields.append('</ol></details>')
                fields.append('</dd>')
            for note in compilation_notes.get(key, []):
                fields.append(f'<dt>Compilation clarification (YAQ)</dt><dd>{escape(note["explanation"])} '
                              + ' · '.join(f'<a href="{PDF}#page={p}">p. {p}</a>' for p in note["pages"]) + '</dd>')
            aliases = ''.join(f'<span id="{escape(alias)}"></span>' for alias in rec.get("aliases", []))
            audit_attr = ' data-source-ambiguity' if key in uncertainties else ''
            records.append(f'<article id="{escape(key)}"{audit_attr}>{aliases}<h3>{escape(names[key])}</h3>'
                           f'<p>{escape(rec.get("effect", rec.get("description", "")))}</p>'
                           f'<p class="source">Original rule · {links}</p><dl>{"".join(fields)}</dl>'
                           f'<small>{escape(key)}</small></article>')
        records.append('</section>')
    search_script = (HERE / "review_search.js").read_text(encoding="utf-8")
    page_ranges = json.dumps(coverage, ensure_ascii=False).replace("<", "\\u003c")
    return '''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Neutral rules · Source review</title>
<style>body{font:1rem/1.5 system-ui,sans-serif;max-width:56rem;margin:2rem auto;padding:0 1rem;color:#202b33}
a{color:#125a7c}h1,h2,h3{line-height:1.2}article{padding:1rem 0;border-top:1px solid #c7d2d6}
@media screen and (scripting:enabled){article{content-visibility:auto;contain-intrinsic-block-size:auto 35rem}}
article h3{margin:0}article p{margin:.5rem 0}dt{font-weight:600}dd{margin:0 0 .4rem}ul{margin:.15rem 0}
small,.source{color:#40515a}article:target{background:#f2f8fa}nav a{margin-right:1rem}
#search-tools{margin:1rem 0}#rule-search{font:inherit;width:100%;max-width:32rem;padding:.4rem}
#search-tools label{display:block;font-weight:600}#matches{display:block}</style>
<main><h1>Neutral rules</h1><p>Review each entry against the cited page of the supplied local PDF.</p>
<div id="search-tools" hidden><label for="rule-search">Search entries</label>
<input id="rule-search" type="search" placeholder="Term, rule ID or page (e.g. p. 28)">
<label><input id="ambiguity-only" type="checkbox"> Only rules with source ambiguities</label>
<output id="matches" aria-live="polite"></output>
<p id="page-coverage" hidden><a id="page-source" href="''' + PDF + '''"></a> · <span id="page-scope"></span><br>
<span id="page-note"></span></p></div>
<nav aria-label="Collections"><a href="#mechanics">Mechanics</a><a href="#terms">Terms</a>
<a href="#relationships">Relationships</a><a href="coverage.csv">Coverage ledger</a></nav>''' + ''.join(records) + (
        f'</main><script type="application/json" id="coverage-ranges">{page_ranges}</script>'
        f'<script>{search_script}</script></html>\n')


def publish(filename, content):
    # Serve either complete revision when a browser and a rebuild overlap.
    path = HERE / filename
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=HERE, delete=False) as tmp:
        tmp.write(content)
    ready = Path(tmp.name)
    ready.chmod(0o644)
    ready.replace(path)


def review_files(groups):
    locator_path = HERE / "review-data" / "source-locators.json"
    locators = json.loads(locator_path.read_text(encoding="utf-8")) if locator_path.exists() else {}
    records = {key: record for group in groups.values() for key, record in group.items()}
    for key, pages in locators.items():
        if key not in records or not set(pages) <= {str(p) for p in records[key]["pages"]}:
            raise ValueError(f"Source heading has no corresponding entry and page: {key}")
    with (HERE / "rule-audit.csv").open(encoding="utf-8", newline="") as audit:
        uncertainties = {r["id"]: r["mechanical_note"] for r in csv.DictReader(audit)
                         if r["mechanical"] == "source_ambiguity"}
    notes = {}
    path = HERE / "review-data" / "compilation-notes.json"
    if path.exists():
        for note in json.loads(path.read_text(encoding="utf-8"))["notes"]:
            key = note["id"]
            if key not in records or not note["pages"] or not set(note["pages"]) <= set(records[key]["pages"]):
                raise ValueError(f"Compilation note has no corresponding entry and page: {key}")
            notes.setdefault(key, []).append(note)
    with (HERE / "source-concordance.csv").open(encoding="utf-8", newline="") as concordance:
        term_cues = {row["term_id"]: row["source_lookup"] for row in csv.DictReader(concordance)}
    with StringIO(newline="") as dst:
        writer = csv.writer(dst, lineterminator="\n")
        writer.writerow(("entry_id", "pdf_page", "section_heading", "source_href", "printed_page", "term_lookup_cues"))
        for group in groups.values():
            for key, record in sorted(group.items()):
                for page in record["pages"]:
                    cue_terms = [key] if key in term_cues else [role["term"] for role in record.get("roles", [])]
                    cues = list(dict.fromkeys(term_cues[term] for term in cue_terms))
                    writer.writerow((key, page, locators.get(key, {}).get(str(page), ""), f"{PDF}#page={page}",
                                     page, " | ".join(cues)))
        with (HERE / "coverage.csv").open(encoding="utf-8", newline="") as ledger:
            coverage = [dict(first=int(row["pdf_first"]), last=int(row["pdf_last"]),
                             scope=row["scope"], status=row["status"], note=row["pending"] or row.get("review_note", ""))
                        for row in csv.DictReader(ledger)]
        return {"source-index.csv": dst.getvalue(), "review.html": render(groups, locators, uncertainties, notes, coverage)}


if __name__ == "__main__":
    groups = read_collections()
    for filename, contents in review_files(groups).items():
        publish(filename, contents)
    print(", ".join(f"{len(groups[key])} {key}" for key in SECTIONS))
