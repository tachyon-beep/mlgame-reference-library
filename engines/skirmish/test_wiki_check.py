"""Synthetic editorial fixtures. No excerpts or derived text from the real source."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import hashlib
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import wiki_check


FIXTURE = "Marmalade telescopes invite quiet daisies past the lilac bakery."
CLEAN = "Turn the violet tile clockwise and move it into the empty circle."


class PreflightTests(unittest.TestCase):
    def test_short_names_in_structured_labels_keep_word_and_sentence_boundaries(self):
        names = re.compile(r"\b(?:heliotown|amber[\s-]+wharf)\b", re.I)
        draft = "\n".join(("quiet_heliotown_route", "tile.amber.wharf.path", "amber::wharf",
                           "amber/wharf", "amber_wharf", "amber–wharf", "prefixheliotownsuffix",
                           "amber. Wharf", "amber.\nWharf", "amber.wharfbird"))
        with patch.object(wiki_check, "NAMES", names):
            _, findings = wiki_check.screen(draft, [(1, CLEAN)])
        lines = [line for line, kind, _, _ in findings if kind == "product or setting identifier"]
        self.assertEqual(lines, [1, 2, 3, 4, 5, 6])

    def test_short_private_headings_and_citations_are_redacted(self):
        pair = hashlib.sha256(b"marmalade telescopes").hexdigest()
        with patch.object(wiki_check, "PRIVATE_HEADING_PAIRS", {pair}):
            _, findings = wiki_check.screen("MARMALADE–Telescopes\nSee pp. 17–18", [(1, CLEAN)])
        self.assertEqual(findings, [(1, "private item heading", 0, 0), (2, "source locator", 0, 0)])

    def test_wrong_source_revision_is_rejected_before_extraction(self):
        with TemporaryDirectory() as directory:
            other = Path(directory) / "other.pdf"
            other.write_bytes(b"A different file")
            with self.assertRaisesRegex(ValueError, "Unexpected source revision"):
                list(wiki_check.source_pages(other))

    def test_normalized_boundary_and_first_draft_line(self):
        text = "An independent heading.\nMARMALADE, TELESCOPES invite\nquiet daisies past the lilac."
        self.assertEqual(wiki_check.screen(text, [(6, FIXTURE)]), (1, [(2, "word overlap", 6, 6)]))
        seven = "Marmalade telescopes invite quiet daisies past the."
        self.assertEqual(wiki_check.screen(seven, [(1, FIXTURE)])[1], [])

    def test_contiguous_words_across_pages_and_wrapped_word(self):
        pages = [(8, "Marmalade telescopes invite quiet"), (9, "dai-\nsies past the lilac bakery.")]
        self.assertEqual(wiki_check.screen(FIXTURE, pages)[1], [(1, "word overlap", 8, 9)])
        self.assertEqual(wiki_check.screen("Marma-\nlade telescopes invite quiet daisies past the lilac.",
                                          [(3, FIXTURE)])[1], [(1, "word overlap", 3, 3)])
        # Retain the second interpretation when the source actually contains two words.
        wrapped = "glow-\nworm basket meadow piano river scarf tumble"
        self.assertTrue(wiki_check.screen("glow worm basket meadow piano river scarf tumble",
                                         [(1, wrapped)])[1])

    def test_links_assets_paths_and_identifiers(self):
        examples = [
            ("<img alt='x'>", "HTML"), ("<!-- decorative -->", "HTML"),
            ("[continue](#stage)", "link or asset"), ("![[diagram]]", "link or asset"),
            ("https://example.invalid/", "link or asset"), ("[item][target]", "link or asset"),
            ("www.example.invalid", "link or asset"), (".. image:: tiles", "link or asset"),
            ("[item]\n(target)", "link or asset"), ("Go to #scoring", "link or asset"),
            ("Open ../board", "file or path"), (r"C:\working\demo", "file or path"),
            ("assets/tiles", "file or path"), ("board.png", "file or path"),
            ("m.recovery_roll", "internal rule reference"),
            ("GAMES WoRkShOp", "product or setting identifier"),
            ("VAN-SAAR", "product or setting identifier"), ("Underhive", "product or setting identifier"),
        ]
        for content, kind in examples:
            with self.subTest(content=content):
                findings = wiki_check.screen("Heading\n" + content, [(1, FIXTURE)])[1]
                self.assertIn((2, kind, 0, 0), findings)

    def test_ordinary_text_and_printable_fractions(self):
        draft = "# Recovery\nUse 1/2 an allowance and/or one token.\n" + CLEAN
        self.assertEqual(wiki_check.screen(draft, [(1, FIXTURE)]), (1, []))

    def test_non_leaking_cli_and_fail_closed(self):
        with TemporaryDirectory() as directory:
            draft = Path(directory) / "draft.txt"
            draft.write_text(FIXTURE)
            stdout, stderr = StringIO(), StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                with patch.object(wiki_check, "source_pages", return_value=[(17, FIXTURE)]):
                    self.assertEqual(wiki_check.main([str(draft)]), 1)
                for source in ([], [(1, FIXTURE), (2, " \n")]):
                    with patch.object(wiki_check, "source_pages", return_value=source):
                        self.assertEqual(wiki_check.main([str(draft)]), 2)
                for error in (ImportError(FIXTURE), RuntimeError(FIXTURE)):
                    with patch.object(wiki_check, "source_pages", side_effect=error):
                        self.assertEqual(wiki_check.main([str(draft)]), 2)
                draft.write_text(CLEAN)
                with patch.object(wiki_check, "source_pages", return_value=[(1, FIXTURE)]):
                    self.assertEqual(wiki_check.main([str(draft)]), 0)
                draft.write_bytes(b"\xff\xfe")
                self.assertEqual(wiki_check.main([str(draft)]), 2)
            self.assertIn("Draft line 1: word overlap, source page 17", stdout.getvalue())
            self.assertNotIn("marmalade", (stdout.getvalue() + stderr.getvalue()).casefold())


if __name__ == "__main__":
    unittest.main()
