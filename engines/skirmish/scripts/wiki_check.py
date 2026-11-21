"""Offline editorial preflight for an original plain-text wiki draft.

Usage (with pypdfium2 installed in the chosen Python environment):
    python scripts/wiki_check.py draft.txt

Exit 0 means no configured marker or eight-word match was found in extractable
text. Exit 1 reports findings. Exit 2 means the check could not be completed.
The screen does not establish originality, permission or rules accuracy.
"""

import argparse
from bisect import bisect_right
from collections import defaultdict, deque
from contextlib import closing
from pathlib import Path
import re
import sys
import unicodedata


SOURCE = Path(__file__).resolve().parents[1] / "rules" / "necromunda_Official-Rules.pdf"
RUN = 8
WORD = r"[^\W_]+"
WORDS = re.compile(WORD)
WRAPPED_WORDS = re.compile(WORD + r"(?:[-‐][^\S\n]*\n[^\S\n]*" + WORD + r")*")
WRAP = re.compile(r"[-‐][^\S\n]*\n[^\S\n]*")
# Named products, factions and places. Common game vocabulary stays usable.
NAMES = re.compile(
    r"\b(?:necromunda(?:n)?|warhammer|games[\s-]+workshop|underhive|hive[\s-]+(?:primus|secundus|mortis)|"
    r"escher|orlock|van[\s-]+saar|cawdor|delaque|goliath|palanite|helm[\s-]+mawr|helmawr|"
    r"corpse[\s-]+grinder|genestealer|spyrer|ash[\s-]+wastes[\s-]+nomads?|"
    r"ironhead[\s-]+squats?|spyrers?|ratskins?|scavv(?:y|ies)|redemptionists?|kal[\s-]+jerico|"
    r"adeptus[\s-]+(?:arbites|mechanicus)|sumpkrocs?|ambots?)\b", re.IGNORECASE)
MARKERS = {
    "HTML": re.compile(r"<!--|<!DOCTYPE\b|<\?xml\b|</?[a-zA-Z][\w:-]*(?:\s[^<>]*)?/?>", re.I),
    "link or asset": re.compile(
        r"(?:[a-z][a-z0-9+.-]*://|\b(?:www\.|mailto:|data:|file:|attachment:)|"
        r"!?\[[^\]]*\]\s*[\[(]|^\s*\[[^\]]+\]:|\[\[[^\]]+\]\]|"
        r"\x60[^\x60]*<[^>]+>\x60_|(?<!\w)#[a-z][\w-]*|^\s*\.\.\s+(?:_[^:]+:|"
        r"(?:image|figure|include|literalinclude|raw|download|embed|video|audio)::)|"
        r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|\b(?:[\w-]+\.)+[a-z]{2,63}\b)", re.I | re.M),
    "file or path": re.compile(
        r"(?:[a-z]:[\\/]|\\\\[^\s\\]+\\|(?<!\w)(?:~?|\.{1,2})/[\w.]|"
        r"\b(?!and/or\b)[\w.-]*[a-z][\w.-]*[\\/][\w.-]+|"
        r"\b[\w.-]+\.(?:pdf|rtf|txt|docx?|md|rst|html?|json|csv|ya?ml|zip|jpe?g|png|svg|gif|"
        r"webp|bmp|tiff?|mp[34]|mov|webm|wav|odt|pptx?|xlsx?)\b)", re.I),
    "internal rule reference": re.compile(r"\b[mrt]\.[a-z]+(?:_[a-z0-9]+)+\b"),
    "product or setting identifier": NAMES,
}


def normalized(text):
    return unicodedata.normalize("NFKC", text).casefold().replace("\u00ad", "")


def tokens(text, join_wraps):
    # Preserve the physical candidate line even when a word is joined over a wrap.
    starts = [0, *(match.end() for match in re.finditer("\n", text))]
    pattern = WRAPPED_WORDS if join_wraps else WORDS
    for match in pattern.finditer(text):
        yield WRAP.sub("", match[0]), bisect_right(starts, match.start())


def candidate_index(text):
    index = defaultdict(set)
    for joined in (False, True):
        window = deque(maxlen=RUN)
        for item in tokens(text, joined):
            window.append(item)
            if len(window) == RUN:
                index[tuple(word for word, _ in window)].add(window[0][1])
    return index


def source_pages(path):
    """Extract directly from the supplied local PDF. Never write the extraction to disk."""
    import pypdfium2

    with closing(pypdfium2.PdfDocument(str(path))) as document:
        for page_index in range(len(document)):
            with closing(document[page_index]) as page, closing(page.get_textpage()) as text:
                yield page_index + 1, text.get_text_bounded()


def screen(draft, pages):
    text = normalized(draft)
    if not WORDS.search(text):
        raise ValueError("Empty draft")
    findings = set()
    for label, pattern in MARKERS.items():
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            findings.add((line, label, 0, 0))
    index = candidate_index(text)
    windows = [deque(maxlen=RUN), deque(maxlen=RUN)]
    count = 0
    for page_number, raw in pages:
        page = normalized(raw)
        if not WORDS.search(page):
            raise ValueError("Page without extractable words")
        count += 1
        # Hold the trailing words across physical pages, in reading order.
        for joined, window in enumerate(windows):
            for word, _ in tokens(page, bool(joined)):
                window.append((word, page_number))
                if len(window) == RUN:
                    key = tuple(w for w, _ in window)
                    for line in index.get(key, ()):
                        findings.add((line, "word overlap", window[0][1], page_number))
    if not count:
        raise ValueError("No source pages")
    return count, sorted(findings)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("draft", type=Path, help="UTF-8 plain-text candidate")
    args = parser.parse_args(argv)
    try:
        draft = args.draft.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        print("Not checked: cannot read the UTF-8 draft.", file=sys.stderr)
        return 2
    try:
        if not WORDS.search(normalized(draft)):
            print("Not checked: empty draft.", file=sys.stderr)
            return 2
        pages, findings = screen(draft, source_pages(SOURCE))
    except ImportError:
        print("Not checked: run this script with a Python environment containing pypdfium2.", file=sys.stderr)
        return 2
    except Exception:
        # Native parser exceptions or malformed input paths can include source text.
        print("Not checked: the supplied PDF could not be fully extracted.", file=sys.stderr)
        return 2
    for line, kind, first_page, last_page in findings:
        location = ""
        if first_page:
            location = f", source page {first_page}" if first_page == last_page else f", source pages {first_page}–{last_page}"
        print(f"Draft line {line}: {kind}{location}")
    if findings:
        return 1
    print(f"No configured markers or {RUN}-word matches found across {pages} extracted pages. Editorial review still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
