#!/usr/bin/env python3
"""Typeset the card engine rules as a standards-style PDF.

Reads ../card-engine-rules.md and ../SERIALS.md, and writes
../docket-<serial>-<UTC time>.pdf. The rule text is reproduced without
change: this script only adds layout, a contents list, running heads and an
index of the emphasised terms. Run with --check to compare the words of the
finished PDF against the source.

Needs: pandoc, WeasyPrint (pip install weasyprint), the Liberation fonts,
and pdftotext for --check.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "card-engine-rules.md"
SERIALS = HERE.parent / "SERIALS.md"
CSS = HERE / "spec.css"

RULE_ID = r"[A-Z]{2}-\d\d"
ROMAN = re.compile(r"^[IVX]+(, [IVX]+)*$")
# Emphasised phrases that are labels or emphasis, not terms. Left out of the index.
NOT_TERMS = {
    "these rules", "its local power", "a local specialist",
    "a local setter helper", "a plan prepared here", "a plan from hand",
    "the finale", "refill", "recovery", "check victory",
}


def pandoc(md: str) -> str:
    return subprocess.run(
        ["pandoc", "-f", "gfm-gfm_auto_identifiers", "-t", "html", "--wrap=none"],
        input=md, capture_output=True, text=True, check=True,
    ).stdout


def plain(fragment: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(HERE), *args], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def read_source():
    text = RULES.read_text(encoding="utf-8")
    m = re.match(r"# ([^\n]+)\n\n\*([^\n]+)\*\n\n(.*?)\n(## .*)\n---\n\n([^\n]+)\n\Z", text, re.S)
    if not m:
        sys.exit("card-engine-rules.md no longer has the expected outline")
    title, meta, intro, body, licence = m.groups()
    mv = re.search(r"serial (\d{4}) · version (\d{4}\.\d{8}T\d{4}Z)", meta)
    if not mv:
        sys.exit("no serial and version in the header line")
    return text, title, meta, intro, body, licence, mv.group(1), mv.group(2)


def serial_record(serial: str, version: str):
    text = SERIALS.read_text(encoding="utf-8")
    row = re.search(rf"^\| {serial} \| ([^|]+) \|.*\| ([A-Z]+) \|$", text, re.M)
    if not row:
        sys.exit(f"serial {serial} is not in SERIALS.md")
    if f"| {version} |" not in text:
        sys.exit(f"version {version} is not in SERIALS.md")
    return row.group(1).strip(), row.group(2).strip().capitalize()


def transform(body_html: str):
    """Mark up sections, rules, cross-references and emphasised terms."""
    toc, terms = [], []
    seen_terms = set()

    # Sections.
    def h2(m):
        inner = m.group(1)
        label = plain(inner)
        ma = re.match(r"(Appendix [A-Z])\. (.*)", inner, re.S)
        mn = re.match(r"(\d+)\. (.*)", inner, re.S)
        if ma:
            sid, num, rest = "sec-" + ma.group(1)[-1], ma.group(1) + ".", ma.group(2)
        elif mn:
            sid, num, rest = "sec-" + mn.group(1), mn.group(1), mn.group(2)
        else:
            sys.exit(f"unnumbered section: {label}")
        toc.append(("sec", sid, num.rstrip("."), rest))
        cls = ' class="app"' if ma else ""
        return (f'<h2 id="{sid}"{cls} data-head="{html.escape(label, quote=True)}">'
                f'<span class="num">{num}</span> {rest}</h2>')
    out = re.sub(r"<h2>(.*?)</h2>", h2, body_html, flags=re.S)

    n3 = [0]
    def h3(m):
        n3[0] += 1
        sid = f"sub-{n3[0]}"
        toc.append(("sub", sid, "", m.group(1)))
        return f'<h3 id="{sid}">{m.group(1)}</h3>'
    out = re.sub(r"<h3>(.*?)</h3>", h3, out, flags=re.S)

    # Rules. The identifier is lifted into the margin; the words are untouched.
    rule_ids = []
    def rule(m):
        rid, name = m.group(1), m.group(2)
        rule_ids.append(rid)
        label = html.escape(f"{rid} {plain(name).rstrip('.')}", quote=True)
        return (f'<p class="rule" id="{rid}" data-label="{label}">'
                f'<span class="rid">\x00{rid[:2]}\x01{rid[3:]}</span>'
                f'<strong class="rt">{name}</strong>')
    out = re.sub(rf"<p><strong>({RULE_ID}) (.*?)</strong>", rule, out, flags=re.S)
    if len(rule_ids) != len(set(rule_ids)):
        sys.exit("duplicate rule identifier")
    expected = re.findall(rf"^\*\*({RULE_ID}) ", RULES.read_text(encoding="utf-8"), re.M)
    if rule_ids != expected:
        sys.exit("rule identifiers found do not match the source")

    # Links to sibling files become plain document names; the appendix link is internal.
    out = re.sub(r'<a href="([A-Z-]+\.md)">(.*?)</a>', r'<span class="docref">\2</span>', out)
    out = re.sub(r'href="#appendix-([a-z])-[a-z-]+"', lambda m: f'href="#sec-{m.group(1).upper()}"', out)

    # Walk the text: link rule citations, collect emphasised terms.
    known = set(rule_ids)
    parts = re.split(r"(<[^>]+>)", out)
    cur_rule, cur_sec, in_strong, in_code, in_a = None, None, None, False, False
    buf_start = 0
    for i, part in enumerate(parts):
        if part.startswith("<"):
            mr = re.match(r'<p class="rule" id="([^"]+)"', part)
            ms = re.match(r'<h2 id="([^"]+)"', part)
            if mr:
                cur_rule = mr.group(1)
            elif ms:
                cur_sec, cur_rule = ms.group(1), None
            elif part == "<strong>":
                in_strong, buf_start = i, i
            elif part == "</strong>" and in_strong is not None:
                term = plain("".join(parts[in_strong + 1:i]))
                key = term.lower()
                if (re.search(r"[a-z]", term) and not term.endswith((":", "."))
                        and not ROMAN.match(term) and key not in NOT_TERMS
                        and key not in seen_terms and cur_sec != "sec-16"):
                    seen_terms.add(key)
                    tid = f"term-{len(terms) + 1}"
                    parts[in_strong] = f'<strong id="{tid}">'
                    terms.append((term, tid, cur_rule, cur_sec))
                in_strong = None
            elif part == "<code>":
                in_code = True
            elif part == "</code>":
                in_code = False
            elif part.startswith("<a "):
                in_a = True
            elif part == "</a>":
                in_a = False
        elif not in_a:
            def cite(m):
                return f'<a class="xr" href="#{m.group(0)}">{m.group(0)}</a>' if m.group(0) in known else m.group(0)
            parts[i] = re.sub(rf"\b{RULE_ID}\b", cite, part)
    out = "".join(parts)
    out = re.sub(r'<p( class="rule"[^>]*)?>((?:(?!</p>).)*)</p>(\s*)(?=<(?:table|ul|ol)\b)',
                 lambda m: f'<p{m.group(1) or ""} data-keep="1">{m.group(2)}</p>{m.group(3)}', out, flags=re.S)
    out = re.sub(r"\x00([A-Z]{2})\x01(\d\d)", r"\1-\2", out)

    # Short tables stay on one page.
    def table(m):
        return m.group(0).replace("<table", '<table class="short"', 1) if m.group(0).count("<tr") <= 10 else m.group(0)
    out = re.sub(r"<table.*?</table>", table, out, flags=re.S)

    # Rules into the contents list, under their sections.
    order = []
    for m in re.finditer(r'<h2 id="([^"]+)"|<h3 id="([^"]+)"|<p class="rule" id="([^"]+)" data-label="([^"]+)"', out):
        if m.group(1):
            order.append(next(t for t in toc if t[1] == m.group(1)))
        elif m.group(2):
            order.append(next(t for t in toc if t[1] == m.group(2)))
        else:
            rid = m.group(3)
            order.append(("rule", rid, rid, m.group(4)[len(rid) + 1:]))
    return out, order, terms


def build_html():
    text, title, meta, intro, body, licence, serial, version = read_source()
    issued, status = serial_record(serial, version)
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    commit = git("log", "-1", "--format=%h", "--", str(RULES))
    library = meta.split(" · ")[0]

    body_html, toc, terms = transform(pandoc(body))
    intro_html = pandoc(intro)
    licence_html = pandoc(licence)

    toc_rows = ['<a class="toc-front" href="#introduction"><span>Introduction</span></a>']
    for kind, tid, num, label in toc:
        if kind == "sec":
            toc_rows.append(f'<a class="toc-sec" href="#{tid}"><span class="n">{num}</span><span>{label}</span></a>')
        elif kind == "sub":
            toc_rows.append(f'<a class="toc-sub" href="#{tid}"><span>{label}</span></a>')
        else:
            toc_rows.append(f'<a class="toc-rule" href="#{tid}"><span class="n">{num}</span><span>{label}</span></a>')
    toc_rows.append('<a class="toc-sec" href="#index"><span class="n">Index</span><span>Emphasised terms</span></a>')

    idx = []
    for term, tid, rid, sec in sorted(terms, key=lambda t: t[0].lower()):
        where = rid or ("Section " + sec[4:] if sec else "")
        idx.append(f'<a class="ix" href="#{tid}"><span>{html.escape(term)}</span> <span class="w">{where}</span></a>')

    control = [
        ("Serial", serial),
        ("Version", version),
        ("Status", status),
        ("Serial issued", issued),
        ("Source text", "engines/card/rules/card-engine-rules.md"),
        ("Source commit", commit or "not recorded"),
        ("Source SHA-256", f'<span class="sha">{sha[:32]}<br>{sha[32:]}</span>'),
        ("Register", "engines/card/rules/SERIALS.md"),
    ]
    control_rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in control)

    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{html.escape(title)} - serial {serial}, version {version}</title>
<meta name="author" content="{html.escape(library)}">
<meta name="description" content="Serial {serial}, version {version}">
<link rel="stylesheet" href="{CSS.name}">
<style>:root {{ --head: "{html.escape(title)} · Serial {serial} · Version {version}"; }}</style>
</head><body>
<section class="cover">
  <div class="cover-top"><span>{html.escape(library)}</span><span>Serial {serial}</span></div>
  <div class="cover-kind">Reference rules</div>
  <h1>{html.escape(title)}</h1>
  <div class="cover-sub">Serial {serial} · Version {version}</div>
  <table class="control">{control_rows}</table>
  <div class="cover-foot">{licence_html}</div>
</section>
<section class="front">
  <h2 class="plain" id="edition" data-head="This edition">This edition</h2>
  <p>This document is a typeset edition of the source text at the serial and version shown on the title page. The text of every rule is reproduced without change. The contents list, the running heads and the index are generated from the source text and add no rule. Where this edition and the source text differ, the source text decides.</p>
  <h2 class="plain" id="contents" data-head="Contents">Contents</h2>
  <nav class="toc">{''.join(toc_rows)}</nav>
</section>
<section class="main">
  <h2 class="plain" id="introduction" data-head="Introduction">Introduction</h2>
  {intro_html}
  {body_html}
</section>
<section class="index">
  <h2 class="plain" id="index" data-head="Index of emphasised terms">Index of emphasised terms</h2>
  <p class="note">Each term the rules print in bold, with the rule where it first appears so. This index is generated from the text and adds no rule.</p>
  <nav class="ixlist">{''.join(idx)}</nav>
</section>
</body></html>"""
    return doc, version, body, intro, terms


def words(s: str):
    s = s.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl")
    return re.findall(r"[A-Za-z0-9]+", s)


def check(pdf: Path, intro: str, body: str) -> bool:
    """Every word of the source appears in the PDF's rules pages, the same number of times."""
    src = subprocess.run(["pandoc", "-f", "gfm", "-t", "plain", "--wrap=none"],
                         input=intro + "\n\n" + body, capture_output=True, text=True, check=True).stdout
    # Crop the running head and foot (A4 at 72 dpi: 595 x 842).
    out = subprocess.run(["pdftotext", "-layout", "-x", "0", "-y", "58", "-W", "595", "-H", "722",
                          str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    start = out.index("Introduction", out.index("Emphasised terms"))
    end = out.rindex("Index of emphasised terms")
    got = collections.Counter(words(out[start:end]))
    want = collections.Counter(words(src))
    got["Introduction"] -= 1  # the one heading this edition adds
    # A table that runs over a page repeats its heading row; those words may be surplus.
    heads = set(words(" ".join(re.findall(r"^(\|.*\|)\n\|---", intro + "\n" + body, re.M))))
    missing = {w: (want[w], got[w]) for w in want if got[w] < want[w]}
    extra = {w: (want[w], got[w]) for w in got if got[w] > want[w]}
    bad = {**missing, **{w: c for w, c in extra.items() if w not in heads}}
    if bad:
        print("WORD CHECK FAILED (word: source count, PDF count)")
        for w, c in sorted(bad.items()):
            print(f"  {w}: {c[0]}, {c[1]}")
        return False
    if extra:
        print("repeated table heading words:", ", ".join(f"{w} +{c[1] - c[0]}" for w, c in sorted(extra.items())))
    print(f"word check passed: {sum(want.values())} words, {len(want)} distinct")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare the PDF's words with the source")
    ap.add_argument("--html", action="store_true", help="also keep the intermediate HTML")
    args = ap.parse_args()

    from weasyprint import HTML
    doc, version, body, intro, terms = build_html()
    pdf = HERE.parent / f"docket-{version.replace('.', '-')}.pdf"  # <name>-<serial>-<UTC time>
    if args.html:
        (HERE / "spec.html").write_text(doc, encoding="utf-8")
    HTML(string=doc, base_url=str(HERE)).write_pdf(str(pdf), pdf_identifier=version.encode())
    print(f"wrote {pdf} ({len(terms)} index terms)")
    if args.check and not check(pdf, intro, body):
        sys.exit(1)


if __name__ == "__main__":
    main()
