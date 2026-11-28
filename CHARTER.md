# Reference card game project charter

The project designs distinctive asymmetric card games for people to download, print and play. An original reference edition should be fun at the table, support different settings and give ML researchers a reproducible training environment. Its specification must let an independent team implement a referee, reproduce a match and explain a disputed decision. An amateur experimenter should be able to download the edition, run a baseline, change one rule, and compare the results on an ordinary laptop.

The card game is one entry in a proposed corpus of standard games that will also include skirmish gaming. Across the corpus, a researcher should be able to identify the game edition, the scenario, the information available to each player, and the experimental change. Each game defines the mechanics its own domain requires.

## What an edition promises

Null Signal Games’ *Netrunner Comprehensive Rules* v26.03, effective 2 March 2026, are the pinned source for a separate rules-as-written reference. A full TLA+ specification existed before the Nyx server loss. A verified selection from an older backup contains modules for sections 1–10 and timing oracles. The [recovery assessment](engines/card/spec/coverage/RECOVERY-ASSESSMENT.md) records its scope and limits. Cite the publisher’s clauses and report which interpretations, properties and bounds have been checked in the reconstruction. Original editions choose their own mechanics and can enter playtesting while that review continues. [Null Signal Games’ v26.03 rules (PDF)](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

**Exhaustive means that the edition answers every rules question reachable under its declared mechanics, card pool, and setup.** This includes uncommon interactions, interrupted actions, conflicting effects, hidden information, and end conditions. Where tabletop play would rely on judgement, the edition supplies a ruling or explicitly assigns a choice to a participant. An unresolved reachable case is a specification gap.

Each edition stands on its own. Later changes to the source game have no automatic effect. Researchers may publish variants against a named edition. Maintainers may adopt a variant in a later edition when its research or play value justifies the change. Earlier editions and their conformance cases remain available for reproducing earlier experiments.

## What we publish

1. **Rules and evidence.** Publish each original edition’s neutral rules, reference semantics and conformance cases. Explain which source mechanics it adopts, adapts or omits. The [NSG clause map](engines/card/spec/coverage/README.md) documents the reference rules and the available verification evidence.
2. **Mechanics wiki for designers.** Build towards a catalogue on the order of a hundred mechanics. For each, explain what changes in a named game and what a designer should watch for. Link rulings on difficult interactions, measured effects on agent play and observations from the table when available. Identify predictions that still need testing and cite existing design vocabulary.
3. **Worked ML example.** Publish the model design, code, experiment configuration and a replayable sample game on a named edition or variant.
4. **Theme packs.** Publish a nominal card set and sample games for each supported setting. Include teaching and print materials, mechanical IDs, asset provenance and credits.

5. **Vendor-neutral print files.** Offer A4 and US Letter 3-by-3 home sheets with crop marks, plus individual 300 dpi assets at 63.5 × 88.9 mm trim with 3 mm bleed per edge. Separate home sheets from full-bleed printer assets.

## Candidate themes

The six candidates are **Ars Magica**, **Eclipse Phase**, **Mausritter**, **Alice in Wonderland**, **Cthulhu Mythos**, and **generic public-access television horror**. Eclipse Phase is the intended first pack. The Ars Magica presentation proposal is distinct from the lost, unfinished Ars Magica candidate rules. The reported *Night Over Wernford* (K3) draft describes a distinct game with its own mechanics. Treat it as a candidate sibling game in the corpus. Velma holds two historical PDFs, the 88-page K3 Guided Edition Draft 1 and the 67-page AMRunner Six-Pack Narrative Bible. The separate unfinished_game.md draft identifies itself as RC1.0. Both PDFs are older sources for a future rebuild. Their contents and the RC1.0 label confer no authority on the rebuilt rules. For the Cthulhu Mythos candidate, select and document individual source stories and create original art. Later authors’ additions and RPG-specific material require their own provenance.

**Alice in Wonderland.** Use Lewis Carroll’s original story and a documented historical edition of John Tenniel’s illustrations as the source palette. The Queen’s court could prepare a verdict while Alice works her way through witnesses and contradictory evidence. Use the selected edition as the visual reference for new illustrations. The Library of Congress identifies its digitised 1885 edition as public domain. [Carroll and Tenniel, 1885 edition](https://www.loc.gov/item/16005942/)

**1990s public-access television horror.** Explore an original setting built around a community cable station, its volunteers and the programmes they make. The [theme research note](docs/wiki/PUBLIC-ACCESS-HORROR.md) records historical sources, community-fiction precedents and a possible treatment. Both themes are candidates for presentation over the same neutral rules.

## Access and rights

The project has no commercial activity. Anyone may use its work for any purpose, and faithful mirrors are welcome. The neutral release must be adoptable by a research lab without legal review, and an edited copy must not pass as the original.

Neutral rules, specification prose, coverage analysis, the mechanics wiki, design and ML analysis, and annotated games use CC BY 4.0. Copies must link back and say when they have been changed. Card data, fixtures, replays, conformance cases and clause tables are dedicated to the public under CC0 1.0. Rules code, TLA+ specifications and ML code use MIT. The project does not use share-alike or GPL terms for its own original work. Each release identifies the files covered and any independently licensed dependencies, and publishes an edition ID and file hashes so any copy can be verified.

Contributors must hold the rights to what they submit. Authors study procedures and express them independently in original text, examples, diagrams, and data. The licences extend only to rights the contributors hold. Track third-party dependencies, model weights and assets by provenance. [Licensing details](LICENSING.md)

Theme packs carry their own credits and terms. For the Eclipse Phase pack, record the source and licence of each adapted asset and follow the publisher's attribution, noncommercial, and share-alike terms where applicable. Keep the pack optional through installation, play, evaluation, and redistribution. The neutral release must contain everything a researcher needs for those activities. [Posthuman Studios licensing terms](https://eclipsephase.com/cclicense/)

## How we will recognise success

- An independent implementer can resolve published interactions, including each seat's observations, using the neutral edition alone. A disagreement can be traced to a particular rule, fixture, or implementation.
- A newcomer can reproduce the small baseline comparison offline after download, on a CPU laptop, without an account, GPU, paid service, or themed assets. The release gives the hardware, elapsed time, and expected result for that example.
- A researcher can publish a change to the rules or observation conditions, identify its parent edition, and rerun the original comparison. Someone else can tell precisely what changed.
- Two people can play the starter decks using the themed materials. Given the same decisions and chance outcomes, both presentations produce the same mechanical history.

Mausritter has a dedicated third-party licence. Verify permissions for each proposed pack and generated print file before assigning its licence. [Mausritter third-party licence](https://mausritter.com/third-party-licence/)

The [architecture and repository proposal](engines/card/ARCHITECTURE.md) sets out how the card-game repository could meet these commitments.
