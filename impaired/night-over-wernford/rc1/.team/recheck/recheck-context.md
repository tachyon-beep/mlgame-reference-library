# Re-check round — revised rulebooks vs the 68 findings

## Situation

The user has replaced the two rulebooks with revised versions:

| File | Old (baseline, in `old/` and git HEAD) | New (working tree) | Lines old→new |
|---|---|---|---|
| `manual.md` | 2,517 lines | 2,550 lines | +33 |
| `manual2.md` | 2,798 lines | 2,832 lines | +34 |

**Line endings:** the new files are **CRLF**; the old files are LF. `git diff` therefore shows every line changed — do not use plain `git diff` to find edits. Use the extracted digests instead:

- `.team/recheck/changes-m1.md` — 73 hunks: every semantic edit, old→new, tagged with its section.
- `.team/recheck/changes-m2.md` — 90 hunks for Manual 2 (includes its unique front matter/tutorial).
- Raw old files: `old/manual.md`, `old/manual2.md` (md5-identical to git HEAD).

**New structure:** one new section was added: `# Timing and edge cases` now starts with **"Compulsory events within actions"** (before "Reading changed requirements"). Otherwise the chapter structure is unchanged.

**Manual pair drift:** new Manual 1 and new Manual 2 Part One are identical **except one line** in the departure rule ("Its seals and Steered marker go with it." in M1 vs "Its seals go with it." in M2). Part Three, back matter and glossary are identical between the manuals. So: verify fixes in `manual.md`; note when a fix is present in one manual only, and when Manual 2-only text (front matter/tutorial/examples) contains something different.

**Known large redesigns in the revision (from the Lead's first pass) — these can change or supersede findings:**

1. **Steer redesigned:** the lifetime "once per Situation" limit and the Steered marker appear to be removed; Steer is now once per Day, repeatable on later Days (e.g. `manual.md:322`, `:431`). Stale references remain at `manual.md:54` ("each Situation can be Steered only once in its life") and `:868` ("Its seals and Steered marker go with it").
2. **Grog source records removed:** table conventions now say "Grogs need no source record" (`manual.md:124`); the old `source holding` / `source link` / `live profile` vocabulary may be gone or reduced. Check for leftovers.
3. **New appendix "Compulsory events within actions"** (`manual.md:2312`) and new break/anchor text (`manual.md:739`, `:745–747`) — likely aimed at EDGE-02, EDGE-03 and EDGE-04.
4. **Hold row rewritten** (`manual.md:202`) — likely aimed at GAP-01.
5. `Hold markers`, `pending points`, `one-shot`, `liquidation`, `copy limits`, `muster point` still appear in the new text (checked), so those findings may be unfixed.

## Your task

For **each finding assigned to you** (list in your message), determine its status against the **new** rules text:

| Status | Meaning |
|---|---|
| **FIXED** | The new text resolves the finding (quote the new rule that fixes it; the old ambiguity/contradiction is gone) |
| **PARTIAL** | The main issue is addressed but a residual reference, one-manual drift, or a remaining sub-case keeps it open |
| **NOT FIXED** | No relevant change; the old problematic text remains (cite it in the new file) |
| **SUPERSEDED** | The system was redesigned so the finding no longer applies (explain what replaced it and whether the replacement is itself specified) |
| **REGRESSED** | The revision makes the finding worse or introduces a direct contradiction |

Also report **new issues introduced by the revision** in your domain: stale references to removed systems, contradictions between changed and unchanged text, rules that now depend on a removed marker/record, updated examples that no longer match the rules, and Manual 1 vs Manual 2 drift. These are separate from the 68 findings — label them `NEW-<DOMAIN>-NN`.

## Evidence rules

- Cite the **new** file and line + a 3–25-word verbatim quote, e.g. `manual.md:322 "The same Situation may be Steered again on a later Day."`
- Verify the quote at that exact line before writing it (the files are CRLF: match on text content, not line endings).
- For NOT FIXED rows, cite the new location of the unchanged text.
- For SUPERSEDED rows, cite the new replacement rule and say whether it is complete.
- Do not edit `manual.md`, `manual2.md`, other analysts' files or the analysis reports. Write only your re-check file.

## Output

Write one file per domain (paths in your message), structured as:

1. **Status table** — `ID | Status | New location | New evidence (quote) | Change / residual issue | Was it in both manuals?`
2. **New issues** — `NEW-DOMAIN-NN | Severity | New location | Evidence | Problem | Suggested fix`
3. **Coverage note** — what you checked (old vs new), what you could not resolve.

Finish by messaging `lead` with: counts by status, the IDs still open (NOT FIXED / PARTIAL / REGRESSED), the count of new issues, and the file path. Keep it under 250 words.

## Reference material

- Consolidated findings + recommended fixes: `.team/register.csv` (columns `id,type,severity,subsystem,location,evidence,issue,fix,source`).
- Raw domain rows: your previous `.team/findings-*.md`.
- Old evidence is still valid against `old/*.md`; the `location` column in `register.csv` points at the OLD line numbers.
- The Lead's proposed fixes are in `.team/register.csv` (`fix` column) and `systems-analysis.md` §9 — use them as the acceptance criterion for "FIXED".
