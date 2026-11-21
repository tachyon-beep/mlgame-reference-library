"""Exercise the publication gate with invented text and a simulated renderer."""
from contextlib import nullcontext, redirect_stderr, redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from scripts import wiki_overlap_audit as audit


RULE = "m.paper_clock"
ARTICLE = {"kind": "article", "id": RULE, "text": "Turn the paper dial.", "labels": ["Dial"]}
CATALOGUE = {"kind": "catalogue", "page": 1, "ids": [RULE], "text": "Library", "labels": ["Search"]}


def run_gate(source, rows, renderer_status=0, record_label="Paper clock"):
    """Feed synthetic data at the two I/O boundaries; run the real CLI and diagnostics."""
    with TemporaryDirectory() as directory:
        corpus = Path(directory) / "mechanics.json"
        library = Path(directory) / "index.html"
        records = [{"id": RULE, "label": record_label}]
        corpus.write_text(json.dumps({"mechanics": records}))
        library.write_text('<script type="application/json" id="data">' + json.dumps(records) + '</script>')
        child = Mock(stdout=map(json.dumps, rows))
        child.wait.return_value = renderer_status
        report = StringIO()
        with (
            patch.object(audit, "CORPUS", corpus),
            patch.object(audit.screen, "source_pages", return_value=[(1, source)]),
            patch.object(audit.screen, "SOURCE_PAGES", 1),
            patch.object(audit.subprocess, "Popen", return_value=nullcontext(child)),
            patch.object(audit.sys, "argv", ["wiki_overlap_audit", "--html", str(library)]),
            redirect_stdout(report), redirect_stderr(report),
        ):
            return audit.main(), report.getvalue()


class PublicationAuditTests(unittest.TestCase):
    def test_name_in_structured_field_and_visible_label_fails_without_echoing_it(self):
        with patch.object(audit.screen, "NAMES", re.compile(r"\bamber[\s-]+wharf\b")):
            status, report = run_gate("Sleepy lime ribbons", [
                dict(ARTICLE, labels=["section::amber::wharf"]), CATALOGUE],
                record_label="tile_amber.wharf")
        self.assertEqual(status, 1)
        self.assertIn(f"product or setting identifier | field {RULE} label[1]", report)
        self.assertIn(f"product or setting identifier | UI label {RULE}", report)
        self.assertNotIn("amber", report.casefold())
        self.assertNotIn("wharf", report.casefold())

    def test_only_consecutive_source_windows_extend_a_match(self):
        words = "Copper swans carry violet parcels under quiet yellow lanterns".split()
        candidate = " ".join(words)
        # Both eight-token windows occur on one page, separated by an unrelated word.
        split = " ".join(words[:8] + ["elsewhere"] + words[1:])
        index = audit.SourceIndex([(9, split)])
        self.assertEqual(index.matches(candidate), {(0, 8, False): {(9, 9)}, (1, 8, False): {(9, 9)}})
        # The same nine words really are consecutive here, across a page boundary.
        index = audit.SourceIndex([(9, " ".join(words[:4])), (10, " ".join(words[4:]))])
        self.assertEqual(index.matches(candidate), {(0, 9, False): {(9, 10)}})

    def test_numeric_and_dice_overlap_is_reported_but_an_ordinary_word_fails(self):
        numbers = "107 206 305 404 503 602 701"
        for last, expected_status, kind in [("2d6", 0, "numeric/dice"), ("violet", 1, "text")]:
            with self.subTest(last=last):
                passage = numbers + " " + last
                status, report = run_gate(passage, [dict(ARTICLE, text=passage), CATALOGUE])
                self.assertEqual(status, expected_status)
                self.assertIn(f"{kind} | article {RULE} | token 1 | length 8 | PDF 1", report)
                self.assertNotIn(passage, report)

    def test_rendered_only_short_markers_fail_and_are_redacted(self):
        digest = hashlib.sha256(b"saffron armchair").hexdigest()
        with (
            patch.object(audit.screen, "NAMES", re.compile(r"\bheliotown\b")),
            patch.object(audit.screen, "PRIVATE_HEADING_PAIRS", {digest}),
        ):
            status, report = run_gate("Sleepy lime ribbons", [
                dict(ARTICLE, labels=["HELIOtown"]), dict(CATALOGUE, labels=["SAFFRON–Armchair"])])
        self.assertEqual(status, 1)
        self.assertIn(f"product or setting identifier | UI label {RULE}", report)
        self.assertIn("private item heading | UI label page 1", report)
        for word in ("heliotown", "saffron", "armchair"):
            self.assertNotIn(word, report.casefold())

    def test_incomplete_article_or_catalogue_or_failed_renderer_exits_two(self):
        for rows, exit_code in [([ARTICLE], 0), ([CATALOGUE], 0), ([ARTICLE, CATALOGUE], 1)]:
            with self.subTest(rows=[row["kind"] for row in rows], exit_code=exit_code):
                status, report = run_gate("Quiet lime ribbons", rows, renderer_status=exit_code)
                self.assertEqual(status, 2)
                self.assertIn("Audit incomplete.", report)


if __name__ == "__main__":
    unittest.main()
