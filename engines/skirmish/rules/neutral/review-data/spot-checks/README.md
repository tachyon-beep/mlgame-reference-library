# Independent final spot checks

The completed [Amber](review-amber.json), [Birch](review-birch.json) and [Cobalt](review-cobalt.json) reports contain the original draws, assessments and corrective retests. Combined verification passed after Parts III and IX signed off again.

## Reproducing the review

Once all eleven parts have signed off, each of three fresh reviewers runs `python3 rules/neutral/review-data/spot-checks/draw.py` independently and saves their decimal seed and draw. The script verifies the source PDF digest and samples six full pages and twelve separate paragraph pages uniformly without replacement for that reviewer. Overlap across reviewers is allowed.

Inspect each full page directly in the PDF, including numerical cells, sidebars and diagram instructions. For each paragraph page, enumerate prose paragraphs in visual reading order, including sidebars, notes and captions. Count a paragraph split between pages on the page where it starts. Read the continuation if selected. Preserve headings or column positions as location cues without reproducing the text. If a page has no prose paragraphs, record zero and check the page's table, diagram or other content as a full-page sample.

Rerun the script with the same `--seed` and one `--units PAGE=COUNT` per paragraph page. It independently selects a one-based paragraph number on each page, so adding a count for one page cannot change another page’s draw. Establish counts before consulting the corpus.

For each sampled unit record the physical PDF page, printed page, location, neutral summary, matching IDs or exclusion, and separate findings for mechanical fidelity and neutral expression. Exercise the relevant procedure with at least one discriminating input where it has an executable effect. Keep the original draw and findings when a check fails. Reopen the chapter, correct the corpus, obtain a new chapter signoff and have the reviewer retest the original failed check. Record both outcomes.

Save each completed report as `review-<reviewer>.json`. Store `reviewer`, `seed`, the complete `draw` and an array of `findings`. Each finding identifies `page`, `printed_page`, `sample_kind` (`full_page` or `paragraph`), `selected_unit` for a paragraph, `locator` and an original `summary`. Include `ids` or `exclusion`, both `mechanical` and `terminology` dispositions, and a `probe` object with `expected` and `observed` fields for executable rules. Explain any inapplicable probe. Preserve a failed check in `initial_failure`, followed by its `correction`, `new_chapter_signoff` and `retest`. Run `python3 rules/neutral/review-data/spot-checks/verify.py` to validate the completed set.
