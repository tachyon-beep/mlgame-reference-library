# ML Game Reference Library style guide

**Edition 0.3 · 23 November 2026**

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

Place the contents immediately after the cover. Group chapters and appendices under a visible Contents heading and bookmark. Give each group a labeled Book page column. In a genre reference, give a first-time reader a route from setup into play and a returning reader a route to a ruling. In a conceptual study, lead the reader from the initial position through a prediction, a baseline run and a changed decision to the observed result. State the observation point. Introduce each policy or rule change separately so the reader can replay the comparison.

Use **Book p.** or **Book pp.** for a destination in the current volume and **Source p.** or **Source pp.** for evidence in the compilation. A column heading can qualify every number beneath it. A dense related-rule list may use one visible **Book pages** label, with a verified folio beside each rule name. Keep the name and its number in reading order. Give instructions to turn elsewhere, finder entries and rule citations a printable locator. When citing a rule from another volume, name its title and text edition and give the stable rule ID. Qualify any printed folio with the cited volume. A clearly scoped introductory line can identify the edition for a group of citations. Use a descriptive link online and a verified folio in print. Generate book folios from named destinations when publishing.

For example, a roster finder can have columns for *Profiles · Book p.*, *Skills · Book p.*, *Prices · Book p.* and *Source pp.*. A source citation can read “Test a unit rating · `m.characteristic_check` · Source pp. 6–7”. Keep the full rule in one place and index it wherever a reader needs it.

## Tables and figures

- Put the entry identifier at the start of each row. Align columns consistently across tables serving the same task. Include units and preserve distinctions such as 4 versus 4+, zero, an absent field and an empty collection.
- Use semantic column headers with explicit scope. Repeat headers after page breaks. Keep a short decision table together when splitting it would hide alternatives. Divide a wide matrix into meaningful groups and repeat its complete row key in every group.
- Give a table a descriptive caption when its heading alone cannot identify it. Keep the caption with the header and first data row. Give a long table enough identifying context on continuation pages.
- Use a figure when spatial relationships, sequence or branching would otherwise require reconstruction from prose. Label the features that affect the decision. Provide a caption and text equivalent. Keep exact dimensions or coordinates available for replay.
- Preserve timing and scope when condensing. For an encounter, use *When to stop*, *How to decide the winner* and *What else to record*. Include the tie case and the point at which the test occurs.

## Design for the lookup a reader is making

**Label the value where the decision happens.** A player choosing a profile should be able to point to its damage or supply target with one finger. Give independently compared values their own named columns. Put the unit in the header or in a single line immediately above the table. Keep a range and its hit modifier together when they are used as one lookup. Align comparable numbers to the same edge and keep the column order consistent across equipment families.

For example, a cell reading `3 / 0 / 1 / 5` makes readers count positions and remember which die to roll. The same entry for Reference Automatic Firearm 1 reads directly across the following columns.

| Strength | Save modifier | Damage | Supply target |
| ---: | ---: | ---: | ---: |
| 3 | 0 | 1 | 5+ |

Keep a threshold’s plus sign, a modifier’s sign and an explicit zero. Define the meaning of a dash close to the table. If a characteristic is absent, leave the dash in that characteristic’s column. Readers should be able to tell a zero modifier from an unavailable save or a missing supply value. If this layout is too wide, split the table by decision and repeat the full item and mode key in each part.

**Arrange entries in the order readers search.** For an equipment lookup, put numbered members of a family in numerical order and keep all modes of the same item adjacent. For a purchase decision, group by permitted category and list the alternatives in price order. Preserve source order when it carries meaning, including activation steps and die faces. Label an attachment’s host on the same row. On a roster sheet, keep the member, cost, purchased items and starting skill together. State the team size, credit ceiling, total spent or balance, and treatment of issued gear on the sheet a player will print.

**Finish each lookup.** From a price list, give the reader the relevant profile tables. From a profile, give the property-code ranges used on that page, each with a linked, printable folio. When the full ruling is a likely next step, put its linked page on the property row under a column naming the cited volume. A source list beneath the table can carry the longer stable IDs. Readers should never have to match two lists by counting down both. Scope each group to entries available from that list. Use one small lookup line near the data when repeating a full locator in every cell would obscure the comparison.

**Keep the setup together.** On a deployment sheet, give the diagram and the coordinate table the same origin, axes, units and unit labels. Put each unit or symmetric pair on its own row. Label shared coordinates explicitly. A reader should be able to place unit 7 directly from the sheet.

**Make replays comparable.** Give each replay a short name. Show the changed conditions and the measured outcomes in a compact table, then use the same replay names in an ordered trace of the decisions. Keep the reset position and replay instructions within a single lookup of the results.

**Put the task in the directory.** Group contents under decisions such as “Play an issued roster”, “Build a team” and “Resolve a property”. Where two destinations have similar names, put the distinguishing fact in the label. “Faction 1 · six units” and “Faction 1 · ten units” support a choice before either page is opened. Keep each group’s page heading visible. In a multicolumn directory, follow one column to its foot before continuing at the next column’s head.

**Provide one way into the set.** Place a one-page *Start here* guide at the root of the download. For each reader task, give the first action and a short sequence of destinations. A paper reader needs the volume title and Book page at each handoff. A screen reader or PDF reader needs a descriptive link with the same destination. List the included text editions, keep the folder structure portable, and resolve folios against the PDFs being distributed.

**Proof by doing the task.** Start once with a ready-made sheet and once with a purchase. Follow the chain in print, then use the PDF links. Read a row with a positive modifier, a zero and a dash. Compare the same fields in a second profile. Check the far end of the table, a wrapped item name, the last contents entry, and the full roster in grayscale. From an extracted release, open a destination in each book and check its heading against the guide. Record the route, folios and edition so the next editor can repeat the check.

## Enforcement and adoption

**Automated in the Skirmish publisher.** The build checks corpus-to-chapter agreement, rule destinations, internal links and computed folios. At A4 print width it checks table and cell overflow, clipped topic folios, header words breaking across lines, scoped column headers and the 9.5 pt minimum for table cells. In the finished PDF it checks that every rule opens on the same page as its stable identifier and source citation. The finished-PDF checks also follow the Contents bookmark, verify the first-reader and equipment lookup routes and compare the related-rule lists in reading order with the authored rule names and their resolved folios. For each encounter table crossing a page break, check the repeated encounter name, source citation and next stage. The companion study check verifies the reading route and resolves its cross-volume citations against the cited PDF. Local publication and CI use the same Skirmish checks.

**Proof record.** Identify the volume, text edition, proof date and SHA-256 of the exact PDF inspected. Record browser preflight and finished-PDF checks separately. Keep earlier proofs under their original edition and fingerprint.

**Reviewed by an editor for each changed chapter.** Open the rendered spread at normal size and perform one task from the chapter. Follow a printed lookup to its destination, read one profile across its panels, or replay a worked decision using the stated inputs. Inspect a long heading and both pages of a real continuation. Recover the row key, applicable units and source on the second page. Follow a bookmark and read the extracted text of the spread in order. Check that the same distinctions remain legible in grayscale. Record the edition, folio, reader task and result with the review.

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

### Skirmish appendix review · SK-50afcb6b2d8d

| Appendix | Reader task checked in the printed edition |
| --- | --- |
| A · Glossary and relationships | From P on Book p. 1119, find *Panic neighbours* on p. 1146 and *Posture options* on p. 1147. Exactly one posture applies. The *Suppressed* row leads to the definition and its original citation on Book p. 1135, Source pp. 15, 22. All 212 entries keep the heading, identifier and citation together, and all 185 role-to-term references reach their printed definitions. |
| B · Skill and card lookup tables | From the skill finder on Book p. 1155, follow Logistics to p. 1157. In a scarcity campaign face 6 replaces both ordinary effects with a choice of +1 or +2 to a late-phase salvage roll on p. 274. The card table on p. 1161 keeps both compensation hire copies, Source p. 425, rows 12 and 13. Both lead to Book p. 1011. All ten skill tables fit intact and all 217 card rows match the corpus. |
| C · Encounter sequences | From the finder on Book p. 1166, turn to *Vault entry* on p. 1177. Equal entry counts draw at an ordinary finish. Voluntary morale failure followed by flight gives the opponent an immediate win. The stopping check identifies the two counting decisions that need a ruling. The continuation on p. 1178 repeats the encounter name and Source p. 354 beside the three campaign awards. All 51 finder entries and 581 procedure references were checked. |
| D · Worked battle | On Book p. 1198, locate B5 at (39, 21.75) inches, facing A5 across the same lane. Read the five target rows on p. 1199. B1–B4 become casualties and B5 remains on the board incapacitated. On p. 1200, side B leaves during flight. A wins 10–0 at round end. Page 1201 keeps the three boundary cases together. The eight-step fresh-game procedure occupies pp. 1201–1202. |

### Skirmish front-matter review · SK-ddafcb4e30b7

| Opening page | Reader task checked in the printed edition |
| --- | --- |
| Cover · p. 1 | Read the series, title and purpose in grayscale. The imprint identifies text edition `SK-ddafcb4e30b7` and source compilation revision 7.03 separately. Extracted text preserves their reading order. |
| Contents · Book p. 2 | Open the Contents bookmark. All ten chapter and four appendix folios match their destinations. A first-time player can find the prepared battle on Book p. 1197 or the fresh-game procedure on p. 1201. The campaign route takes the reader to the campaign index on p. 372 and then to roster founding on p. 277. |
| Reader guide · Book p. 3 | From the fourth step, follow the ending test to Book p. 782. An incapacitated unit on the board still counts. A sole remaining side wins and an empty board gives a draw. Follow the example citation to *Test a unit rating* on Book p. 5, `m.characteristic_check`, Source pp. 6–7. The rule confirms that a composure roll of 3 and 4 meets a 7+ target. |

All 31 printed references on the opening pages were matched to named destinations in the published PDF. The offline HTML chapter navigation returns directly to the contents directory.

### Skirmish whole-book review · SK-a44c35c2cf68

Proofed 23 November 2026. Final PDF, 1,236 A4 pages. SHA-256 `36a61b92f67c57adea2f6ec3284ec03b5ae2c83cafb41d4005596f1c2c1bd087`.

The review covered the opening pages, all ten chapters and all four appendices. All 2,388 mechanic headings share a printed page with their identifier and source citation. All 2,513 distinct printed destinations resolved. The PDF text also passed checks on all 226 topic-index entries, all 31 front-matter references and all 1,249 appendix links. All 1,560 rating values in 130 complete profiles matched the corpus, and all 659 rows of those profile tables were located in the printed edition. Selected page breaks and reader tasks were checked in grayscale.

| Pages and task | Result in the final PDF |
| --- | --- |
| Cover and contents, Book pp. 1–3 | The first-game route reaches the prepared crews on p. 1231 and the fresh-game procedure on p. 1235. The citation example leads to the rule heading and Source pp. 6–7 on Book p. 5. |
| Chapters I–III, Book pp. 4, 285, 523–524 | The battle topic index prints the complete folio beside long labels. Both roster-price panels retain the item key for the 60-credit, two-slot reach item. The market continuation retains Source p. 225 and offer 28, restraint sidearm, through all four column groups. Its profile is on Book p. 96. |
| Chapters IV–V, Book pp. 680, 719–740 and 776 | Compare movement of 6, 5, 6 and 3 inches with contact targets of 3+, 4+, 4+ and 5+ across four independent-unit builds. Each of the seven party matrices fits on one page. The leader’s equipment heading and table appear together on p. 724. The deputy’s total skill allowance on p. 776 distinguishes a one-day event from a two-day event. |
| Chapters VI–VIII, Book pp. 795, 816, 991 and 1007 | Ranked departures and board presence give distinct verdicts. Compare the ordinary 4+ protection with the contact unit’s 4+ unaffected by penetration. Follow the priority window to the low-light card on p. 1054. |
| Chapters IX–X, Book pp. 1120, 1133–1135 and 1150 | The historical setup finder identifies the original map on Source p. 480. Encounters 3 and 5 keep their number and stage on the following page. The register explains why the compilation contents lists Source p. 489 and the register itself starts on Source p. 490. |
| Appendices A–B, Book pp. 1153–1199 | Follow the posture entry to *Suppressed* on p. 1169. The Logistics finder leads to the scarcity replacement on p. 275. Both compensation cards on p. 1195 cite their separate source rows and lead to p. 1046. |
| Appendices C–D, Book pp. 1200–1236 | The Vault entry continuation on p. 1212 repeats the encounter name and Source p. 354. The worked crew’s Composure 8+ on p. 1231 leads to its definition on p. 1157. The five-target replay on p. 1233 produces a 10–0 win at round end on p. 1234. |

### Skirmish proof under guide 0.2 · SK-a44c35c2cf68

Proofed 23 November 2026. Published PDF, 1,236 A4 pages. SHA-256 `0d82331133293c58cfd74bafd304247ffff2a4e0cae80aebd7be36be8b0a33f2`. The [machine-readable proof](skirmish/proof.json) records the timestamp and individual continuation pages.

| Evidence | Result |
| --- | --- |
| Browser preflight | A4 table widths, minimum type size, scoped headers and topic folios passed. Each linked entry in a related-rule list carried the shared Book pages label and a folio for its own destination. |
| Finished PDF | All 2,513 distinct printed destinations resolved. All 2,388 mechanic headings shared a page with their ID and source citation. All 11,151 related-rule entries appeared with their expected labels and folios in authored order. All 21 encounter-table continuations repeated the encounter name and source citation before the next stage. |
| Reader checks in grayscale | The Contents bookmark opened Book p. 2. The first-battle route reached the prepared crews on p. 1231, and the ruling route reached the citation guide on p. 3. On pp. 523–524, offer 28 kept its name, restraint sidearm, and the repeated heading identified Source p. 225. Across pp. 1211–1212 the Vault entry verdict precedes the campaign awards. The awards retain Source p. 354 and lead to Book pp. 864–865. The extracted text followed the same order. |
| Conceptual study and cross-volume citations | From the *Timing and Commitment* directory, follow the position, predict the claim count, and play north first and south first. The baseline yields one claim each. With the defender committed to the north lane, the runs yield two and one. Resetting the defender and changing the activation handoff yields two in either order. All counts are taken at the start of the final phase. All seven citations to six distinct *Skirmish* rules reached the specified rule IDs in this proof. |

### Timing and Commitment · TC-a41ee4e8cf79

Proofed 23 November 2026. Six A4 pages, SHA-256 `b48237dcc9ad5962bffe1609d1cdb8b9650240744e579b8b8ebb6dc39aefa61d`. Two independent reviewers checked the final [study PDF](timing-and-commitment/ML%20Game%20-%20Timing%20and%20Commitment.pdf). The [build record](timing-and-commitment/proof.json) identifies both inspected files.

| Reader task | Result |
| --- | --- |
| Follow the first-reader route | All six Contents links on Book p. 2 reached the intended heading. The position and coordinate table share p. 3. The ordinary handoff is stated at the prediction on p. 4 before the baseline on p. 5. On p. 6, north-first and south-first yield 1/1 for the baseline, 2/1 for the north guard and 2/2 for paired activations, counted at the start of the final phase. |
| Look up a cited rule | All seven citations on Book pp. 4–6 opened the specified Skirmish folio, with the named rule destination and printed stable ID in text edition `SK-a44c35c2cf68`. |
| Inspect the pages in grayscale | The cover bookmark gives the full title. The two lanes, west edge and defender on p. 3 remain distinguishable. The six replay rows fit on p. 6 and read in order. |

### Sample factions · SF-b0e6d79dba61

Proofed 23 November 2026. Seven A4 pages, SHA-256 `67c78449252b9882d4a8b105a7fcb9c75d3f259bcbe1120b492310578c9f19e3`. Each six-unit roster fits on one sheet, Book pp. 4–5. Each totals 460 credits. All twelve unit records were checked against their founding profiles and each officer’s skill against its primary access. The equipment register on p. 6 preserves the two firearms’ separate 5+ and 4+ supply targets. The [build record](sample-factions/proof.json) identifies the source edition and the roster and PDF checks.

### Sample factions drafting edition · SF-d238805fda3e

Proofed 23 November 2026. Twelve A4 pages, SHA-256 `ae4006c8f9bf696547a5f76dedb41c83164846f351b1ff93f0aa9538c4109be5`. The [proof record](sample-factions/proof.json) also identifies the distributed team catalogue by SHA-256.

On Book p. 8 the worked substitution costs 145 credits for the commander and 450 for the team. On p. 9 the two repeating sidearms retain separate supply targets and depletion effects. On p. 10 goggles cost 35 for Sample Faction 1 and 20 for Sample Faction 2. On pp. 11–12 rank and faction remain beside each starting skill, including both effects of fall recovery. The four tables were checked in reading order against the catalogue and inspected in grayscale. The PDF contains zero embedded images.

The two issued teams and 200 generated drafts passed the independent funding and skill rules. Across the drafts, every offered item and eligible skill was selected for each applicable faction. All 65 printed rule citations were checked in the cited Skirmish edition.

### Sample factions equipment and skill review · SF-449f71054e3b

Proofed 23 November 2026. Sixteen A4 pages, SHA-256 `e195d9d9a27896c0db682c47ca5815f71a034790af5e84bc07776eafef854708`. The [publication record](sample-factions/proof.json) identifies the matching schema 2 catalogue and the cited Skirmish PDF.

Book p. 10 preserves the positive save modifier and distinguishes an absent damage rating from zero. On pp. 10 and 14, single-hand use still costs two carrying slots. On p. 11 a deputy and a line member may each buy a specialist rifle. Assigning both to line members exceeds the shared allowance. On pp. 12 and 16 the custody kit gives a printed outcome through 6 and the optional skill modifier identifies the ruling needed for 7. All eight option tables were checked against the catalogue in reading order. The revised pages and Contents were inspected in grayscale. All 94 printed rule citations matched the cited edition.

The independent founding and skill rules accepted the issued rosters and 500 distinct seeded drafts per faction. Each faction’s sample covered every available purchase and eligible starting skill. With the issued equipment fixed, the 77 legal pairs of commander and deputy skills for Sample Faction 1 and 66 pairs for Sample Faction 2 each retained the 460-credit roster value.

### Sample factions full founding lists · SF-b7089a76ba86

The 41-page edition has SHA-256 `d3fb7f038346529dc23639647cc9fdfdfbc174ce97c59b3999276a37149033a0`. The finished-PDF check located 301 table rows including headers, verified 208 Skirmish citations and found zero embedded images. Grayscale inspection covered the two-column contents, rank-access matrix, price register, profile and skill tables, and both ten-unit sheets. Each full roster fits on its own page, Book pp. 40–41. [Publication proof](sample-factions/proof.json)

The two full sheets each total 1,250 credits. The original six-unit sheets each total 460. Independent founding and skill procedures accepted all four issued drafts and 2,000 generated drafts. The 500 full-format draws per faction were distinct after ignoring unit and purchase order and covered every one of its 39 purchases. All 216 pairs of commander and deputy skills per faction passed with the issued six-unit equipment.

### Reader lookup and library distribution · guide 0.3

Proofed 23 November 2026. *Sample factions* edition `SF-b457ab31166f` has 41 A4 pages, SHA-256 `66f9639202cb6441e8962f42b0bbe82b3bbfd1ee4f3ffad339a2fded906da587`. The [publication record](sample-factions/proof.json) covers 301 option-table rows including headers, 49 printed internal lookups, 208 Skirmish rule citations and the image-free interior.

| Reader task | Result in the distributed edition |
| --- | --- |
| Buy and resolve one item | Book p. 11 lists Contact Item 8 at 20 credits and one slot. Its Contact locator leads to Book p. 19. Read across to damage 1 and property P26. The property register leads to Book p. 38, where the same row gives the reaction effect and its full ruling on Skirmish, Book p. 247. |
| Compare numerical profiles | On Book p. 17 the two automatic firearms both have strength 3, save modifier 0 and damage 1. Their separate supply targets read 5+ and 4+. On Book p. 19 Contact Item 1 has save modifier +1 and a dash under supply. All of these distinctions remain visible in grayscale. |
| Print a roster | The grouped contents on Book p. 2 directs the six-unit player to Book pp. 4–5 and the ten-unit player to Book pp. 40–41. The full Faction 1 sheet keeps all ten members, their costs and the assigned optic on the same page. |
| Start from the ZIP | The one-page [library guide](Start%20here.pdf) has SHA-256 `e9eedfa8d03bd9b7c7c3170871a3822e54909ad4d9d5c07be1f1c12bffa16883`. All nine relative links in the extracted guide resolved to the named destinations in the three packaged PDFs. The four issued rosters validated with the extracted builder. |

### Three-volume library · guide 0.3

Proofed 23 November 2026. The Skirmish publisher matched all 291 equipment modes across their ratings and properties tables and checked 2,388 rule citations. The deployment sheet on Book p. 1213 fits the plan, ten labelled unit pairs and both objectives on one page. The study presents the three replay conditions and all six activation traces together on Book p. 6.

| Volume and text edition | Reader task checked in the release | PDF SHA-256 |
| --- | --- | --- |
| [Skirmish](skirmish/proof.json) · `SK-0556f6c1a0a2` | Follow the founding price on Book p. 265 to the equipment profile on p. 104 and its variable-hit ruling on p. 233. | `8f469ffe076412d69c9a35381c2f4c76731b7da7d94cf1da77223b19b9db7fc1` |
| [Timing and Commitment](timing-and-commitment/proof.json) · `TC-391044970e10` | Start on Book p. 2, set the position on p. 3 and follow the six steps through p. 6. From the results, return to setup or any of the three replay instructions. All seven rule citations match the bundled Skirmish. | `8e4f860869e10012da1ce4e9b6eadc5a67caed57a2d53c5b762b6ab9415f5131` |
| [Sample factions](sample-factions/proof.json) · `SF-317f9322bf2a` | Match property P26 to its resolution on Book p. 38 and full ruling on Skirmish p. 228. The four issued rosters validate with the extracted builder. | `7069fff5359d6dbdb3be09f28eb7961449abc7d675b39e44b9eb0c9ad57d2ad3` |

All nine destinations in the extracted *Start here* guide matched their named headings and printed folios. The fresh-game route leads from the two six-unit sheets on *Sample factions* pp. 4–5 to *Skirmish* p. 1216.
