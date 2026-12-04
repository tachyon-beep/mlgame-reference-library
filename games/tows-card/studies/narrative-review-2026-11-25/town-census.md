# Bellweather Basin town census

The census is the writer’s first lookup for who knows whom, which door they can reach, and what was already true before tonight. It covers Bellweather, Rill Crossing, Alder Reach and Morrow Flat. It is an open inventory of residents and places evidenced in the extant sources. The books give no total population or complete roll of households.

Use the [narrative contract](01-narrative-contract.md) to decide what a detail contributes to a scene. Use this census to record what the detail establishes and who can know it. Saving Cal’s recording preserves his earlier observation of ice. Whether the bend is safe now remains open.

| Find | Working register |
|---|---|
| People, anonymous people with consequential relationships, family ties, ages and roles | [People and households](census-people.md) |
| Individually attested parent/child and sibling links, age by occasion, population minima and repeatable checks | [Age and family claim ledger](census-claims.md) |
| Settlements, streets, buildings, routes, shared infrastructure and uncertain locations | [Places and routes](census-places.md) |
| Historical anchors, recurring objects, public records, specimen schedules and scenario-dependent events | [Events and records](census-events.md) |
| The first cross-references for the three pilots | [Pilot entries](05-town-census-pilot.md) |
| Named factions, crew capability profiles, station roles, holdings and their helpers | [Station directory](../../playtest/directory.md) |
| The thirty programme situations and their possible state changes | [Programme register](../../playtest/programmes.md) |
| Plans, powers, tools and attachments | [Deck register](../../playtest/decks.md) |

## Adding a fact while writing

1. Look up the existing name, alternative description, workplace or route. Record the claim at the level the source supports. A source may identify a resident’s employer without identifying their home. Link an existing game ID if relevant. Use a stable descriptive label for an unnamed person; keep it when a name is later approved.
2. Give the fact a source and time or occasion. Mark it **released**, **sourced candidate**, **new proposal**, or **disputed**. Where sources disagree, keep the alternatives visible and say which one the released scene uses. An observation, memory, or listing belongs to the person or document making it; it may be mistaken inside the story.
3. Record family relationships once in the people register, with both ends identifiable. Distinguish parent, child, sibling, partner, guardian, carer, lodger and co-resident. For a move, separation, adoption or changed care arrangement, record when it applies. For a newly invented family, decide only the members the scene actually establishes.
4. Check the proposed fact against existing appearances before adding it to a player page. The editor records adoption on the specific fact. The remaining biography stays at its previous status. A match-specific ending goes in the replay, with the people or events linked back here.

## Household and continuity checks

| Before accepting a claim | Apply it to this setting |
|---|---|
| Derive confirmed counts from distinct people in the stated role and period. An explicit total must be a non-negative integer and at least as large as the named members. Keep an unknown total blank. Distinguish a minimum from an exhaustive count. | The woman expected at the surgery has **at least one child** in the candidate scene. Counting the named-character roster would yield zero named children and erase her son. Her total number of children and his other family ties are unknown. |
| Check both directions of a new parent/child edge. Resolve aliases before counting. Reject self-parentage and ancestry cycles. Check dates for impossible sequences; send surprising ages, unusually large families or overlapping arrangements to editorial review with the sources. | Adding Jules as the son’s parent on the strength of the proposed lift would create an unsupported relationship. A driver, a parent and a current household member are three separate claims. No arbitrary two-parent household maximum is imposed. |
| Distinguish the same person changing address from two people with similar roles. Check whether the venues, dates, travel and access fit. | Her room at the quarters was reassigned last month. She still takes shifts in town, and her son is expecting her at the surgery. Two tokens using the same specialist profile do not establish twin residents, kinship or simultaneous shifts by one named employee. |
| Check that later evidence is available at the time a character uses it. Mark disputed authorship or identity explicitly. | A road worker can vouch for ice when they saw it; the same recording replayed five hours later is no fresh observation. A voice that sounds like Jo does not settle who answered. |

When two existing claims collide, record both sources beside the affected entry, identify the scenes that depend on them and let the editor resolve the smallest disputed fact. Do not silently invent a second household, street name or historical event to make both passages work.

## Source editions and open questions

Use the [r6 illustrated manual](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/print-editions/r6/The-One-Who-Stayed-2026-11-25-r6-Illustrated-Rules-A4.pdf) as the historical baseline for this register. The issued r7 rules and player text are pinned separately in the [audit](08-r7-narrative-contract-audit.md#edition-key). Its plates *The all-clear* and *The last pickup* also contain setting evidence. Use the live [programme file](../../playtest/programmes.md), [deck file](../../playtest/decks.md), [directory](../../playtest/directory.md) and [profile fiction](../../playtest/profile-fiction.md) for the issued r7 narrative. “Approved” or “revised” in these registers identifies an r7 adoption of that particular claim. All other candidate details retain their previous status. The [concept bible](../../externalities/the-one-who-stayed-concept-bible-v2.1.pdf) supplies the numbered candidate passages. References to the earlier consolidated bible, setting guide and original lore in the existing registers retain the edition and page or heading supplied with those sources.

The town roll currently contains twenty-six named humans across the opening and setting sources. Nine have a name and a specific story role in the revised opening or weather and repair-club scenes (the six, Jo, Vee and Cal). C25 also uses the name Kit. Its identification with the courier requires specific evidence. Neither the roll nor the specialist counter supply measures the basin’s population. The original friends’ current ages, family totals and home addresses, the rider’s identity, the current state of the high bend and the identity of the Host remain open.

For each narrative change, update the affected register in the same edit and run the [age and kinship checker](check_census.py) if a claim changes. The [r7 editorial record](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/games/tows-card/narrative-review-2026-11-25/07-editorial-record.md) maps component IDs back to their scenes.

The [r8 remediation record](10-r8-remediation-results.md) identifies later adoptions in the people, places and events registers. R7 remains the baseline for the historical audit.
