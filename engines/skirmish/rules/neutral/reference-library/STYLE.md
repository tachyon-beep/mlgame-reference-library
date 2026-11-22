# ML Game Reference Library style guide

**Working edition 0.1 · 22 November 2026**

Write for two readers. A player opens a page to decide what happens next. A researcher returns to the same page to reproduce the decision and cite its basis. Let the player find the action quickly and let the researcher follow it to a precise specification.

## Volume identity and typography

Use *ML Game Reference Library* as the series name and a short subject title for each volume. The cover identifies the series, volume and purpose. The citation page identifies the text edition and any upstream source revision separately. Give a citation example that readers can copy.

Use the shared stylesheet. Set discussion in serif type, tables and navigation in sans serif, and stable identifiers in monospace. Use sentence case and headings readers can look up, such as “Determine priority”. Reserve the accent colour for navigation and structural rules. Every distinction must remain intelligible in grayscale.

The current A4 template has a 176 mm text area, 10.5 pt body text and a 9.5 pt minimum for table cells. Reorganize a crowded table before reducing type. Reserve small type for folios, identifiers and ancillary references.

## Two chapter patterns

**Genre reference.** Open with the decision or procedure the chapter enables. Pair each plain-English explanation with the specification for that rule or group. Identify the actor, trigger, choices, checks, resulting state and relevant exceptions. Put an exception beside the step it changes. Keep stable rule IDs and source references with the specification. Use the glossary term consistently in prose, tables and worked examples.

**Conceptual or cross-game study.** Give the reader a position and ask for a prediction before showing the outcome. Play the baseline, identify the change, then compare results. Name what stayed fixed. In *Timing and Commitment*, changing which carrier acts first and changing the defender’s policy are separate comparisons. Label player policies, authored positions and experimental variants so readers can reconstruct each run.

| Reader task | Preferred presentation |
| --- | --- |
| Carry out a procedure | Numbered steps in play order. Put prerequisites before the choices that depend on them. |
| Choose an action | A decision table or short branch list. Put a compulsory override before ordinary choices. |
| Compare profiles or formats | One matrix with consistent labels, units and orientation. Attach exceptions to the affected entries. |
| Find a rule during play | A finder keyed to the reader’s question, such as the timing window, with destinations for the full rules. |
| Resolve conflicting accounts | Give both readings, their source references, when a ruling is needed and what the organizer should record. |
| Reproduce an experiment | Supply the initial state, inputs or policies, changed condition, observation point and expected result. |

**Worked editorial example.** In the Skirmish action menu, place posture, action, cost and repeatability together. A suppressed unit can stand for one slot. Tell the reader to consult its new posture when choosing the second action. Keep the exception and the link to the full standing procedure beside that choice. See Book p. 24 of Skirmish text edition SK-43e2766d47e2.

## Navigation and evidence

Use **Book p.** or **Book pp.** for a destination in the current volume and **Source p.** or **Source pp.** for evidence in the compilation. A column heading can qualify every number beneath it. Name the volume in a cross-volume reference. Use a descriptive link online and a verified folio in print. Generate book folios from named destinations when publishing.

For example, a roster finder can have columns for *Profiles · Book p.*, *Skills · Book p.*, *Prices · Book p.* and *Source pp.*. A source citation can read “Test a unit rating · `m.characteristic_check` · Source pp. 6–7”. Keep the full rule in one place and index it wherever a reader needs it.

## Tables and figures

- Put the entry identifier at the start of each row. Align columns consistently across tables serving the same task. Include units and preserve distinctions such as 4 versus 4+, zero, an absent field and an empty collection.
- Use semantic column headers with explicit scope. Repeat headers after page breaks. Keep a short decision table together when splitting it would hide alternatives. Divide a wide matrix into meaningful groups and repeat its complete row key in every group.
- Give a table a descriptive caption when its heading alone cannot identify it. Keep the caption with the header and first data row. Give a long table enough identifying context on continuation pages.
- Use a figure when spatial relationships, sequence or branching would otherwise require reconstruction from prose. Label the features that affect the decision. Provide a caption and text equivalent. Keep exact dimensions or coordinates available for replay.
- Preserve timing and scope when condensing. For an encounter, use *When to stop*, *How to decide the winner* and *What else to record*. Include the tie case and the point at which the test occurs.

## Enforcement and adoption

**Automated in the Skirmish publisher.** The build checks corpus-to-chapter agreement, rule destinations, internal links and computed folios. At A4 print width it checks table and cell overflow, header words breaking across lines, scoped column headers and the 9.5 pt minimum for table cells. Local publication and CI use the same checks.

**Reviewed by an editor for each changed chapter.** Open the rendered spread at normal size and perform one task from the chapter. Follow a printed lookup to its destination, read one profile across its panels, or replay a worked decision using the stated inputs. Inspect a long heading and a page break. Check that reading order and grayscale preserve the meaning. Record the edition, folio, reader task and result with the review.

Apply the guide to new and revised material. Existing chapters adopt the editorial conventions as they are revised. Record future decisions here and update the shared template when a convention can be checked consistently.

### Skirmish review · SK-43e2766d47e2

| Lookup | Printed task and result |
| --- | --- |
| Action menu · Book p. 24 | A suppressed unit can spend one slot to stand, choose facing, then consult its new posture. The full procedure is on Book p. 14. The panic override and all four posture rows fit on one page. |
| Roster finder · Book p. 281 | Read across roster D to find profiles on Book p. 298, skills on Book p. 299 and founding prices on Book p. 300. The final column gives Source pp. 103–104. All six rosters fit in one table. |
| Encounter directory · Book pp. 798–799 | Vault entry leads to its Appendix C sequence on Book p. 1160 and cites Source p. 354. The continuation repeats the setup and source column headings. All 51 setup destinations and all 18 roster destinations were checked in the rendered edition. |

### Skirmish chapter review · SK-ffd2451922d4

| Chapter | Reader task checked in the printed edition |
| --- | --- |
| I · Battle | On Book p. 5, read all five round steps together. Follow the activation step to the posture menu on Book p. 24. Read the source citations separately. |
| II · Rosters | On Book p. 282, compare roster A’s four contact targets across one row: 3+, 4+, 4+ and 5+. Read equipment conditions underneath. All six ordinary roster matrices reproduce the corpus values. |
| III · Campaigns | The format index on Book p. 372 leads to eight territory steps on Book p. 389 and nine alignment steps on Book p. 425. The enterprise objective draw occurs after choosing the encounter and before setting up the board. |
| IV · Moderated play | From Book p. 633, choose the founding assistance table and resolve a modified 9 on Book p. 634. The hybrid table retains its identity across Book pp. 635–636. Follow private objectives from agreement and dealing on Book p. 653 to resolution on Book p. 656. |
| V · Standalone games | Start with funding on Book p. 735. On Book p. 741, a deputy with the usual free skill has zero further one-day skill places or one further two-day place. |
| VI · Encounters | On Book pp. 761 and 781, compare a side that leads 4–3 in departures but leaves the board. Against a sole incapacitated opponent still present, it wins ranked departures and loses open presence. |
| VII · Independent units | On Book p. 954 an engaged pursuer fights. On Book p. 956 distinguish the evasive contact unit’s 4+ protection unaffected by penetration from the armoured infiltrator’s ordinary 4+. |
| VIII · Cards | From the windows on Book p. 969, use the priority table on Book p. 972 to find roster 099’s low-light card on Book p. 1019. Check that it is played after the priority roll in round two or later. The two compensation hire copies remain separate in Appendix B, Book p. 1159. |
| IX · Historical play | Book p. 1043 gives both income timings and a once-per-cycle record. Book p. 1087 keeps all six setup choices with their introduction. Roll 5 leads to the fifth layout on Book p. 1096 and the original map on Source p. 480. |
| X · Edition history | Choose current or historical play on Book p. 1116. The historical route lands on Book p. 1043. On Book p. 1117 the revision register opens with its first records and identifies the compiler handover separately. |
