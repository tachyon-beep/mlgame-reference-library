# Typeset edition of the card engine rules

Builds a standards-style PDF of [../card-engine-rules.md](../card-engine-rules.md): title page with serial and version, contents, rule identifiers in the margin, running heads, and an index of the terms the rules print in bold.

The PDF is a derived copy. It changes no rule and is never authoritative: where it and the source text differ, the source text decides (rule AU-01). Do not edit the PDF or fix wording here; change the source text as a new version, then rebuild.

| File | What it is |
|---|---|
| `build.py` | Reads the rules and `SERIALS.md`, writes `../card-engine-rules-<version>.pdf` |
| `spec.css` | The layout |

## Building

```
pip install weasyprint
python3 engines/card/rules/typeset/build.py --check
```

Needs pandoc, WeasyPrint and the Liberation fonts; `--check` also needs pdftotext. The serial and version come from the header line of the rules, and the build stops if `SERIALS.md` does not list that version.

`--check` compares the words of the finished PDF's rules pages with the source text and fails on any word that is missing, added or changed. The only surplus it accepts is a table heading row repeated where a table runs over a page.

## What the edition adds

Nothing that is a rule. It adds a title page, a short note on the edition, the contents list, the heading "Introduction" over the opening paragraphs, running heads and the index. Links to sibling files are printed as file names.

After a new version of the rules is published, rebuild, commit the new PDF beside the old one, and add it to the "Typeset editions" table in `SERIALS.md`.
