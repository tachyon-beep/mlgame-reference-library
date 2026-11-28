# Licensing

The project has no commercial activity: no sales, sponsorships or print-shop arrangements. Anyone may use its work for any purpose, including commercial research and products. Faithful mirrors are welcome. The terms below are meant to keep two things true: a lab can adopt the neutral release without legal review, and an edited copy cannot pass itself off as the original.

These are the intended terms for the first release. Each release will list the files it covers and any independently licensed dependencies.

## Terms by component

| Component | Licence | Why |
|---|---|---|
| Neutral rules, specification prose, coverage analysis, mechanics wiki, design and ML analysis, architecture prose, annotated games | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Copies must link back and must say when they have been changed |
| Reference card data, neutral fixtures, replays, conformance cases, clause tables | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Data gets embedded everywhere; published hashes protect its integrity |
| Rules code, referee, TLA+ specifications, check scripts, ML code, renderers | [MIT](https://opensource.org/license/mit) | Standard permissive code licence; the copyright notice acts as light attribution |
| Theme packs and printable outputs | Each pack's own terms | Set by its sources; see below |

The project does not use GPL, AGPL or share-alike terms for its own original work. Those terms deter the research labs the neutral release is for.

## Theme packs

A theme maps neutral IDs to presentation and declares a licence for each asset. Themes never form part of the neutral research release, and a researcher can install, play, evaluate and redistribute without any of them.

- **Night Over Wernford** is Ars Magica–derived content under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), as the [Ars Magica Open License](https://atlas-games.com/arsmagica/openars) requires. Keep its names, text and art out of the specification, fixtures, conformance cases, baselines, replays and tutorials.
- **The Alice theme** (working title *Sentence First*) draws on Carroll's 1865 text and Tenniel's illustrations as printed in the documented 1885 edition, which are in the public domain. Avoid later adaptations, including Disney's, and *Through the Looking-Glass* unless a pack chooses it deliberately. The project's own additions use the terms in the table above.
- **The One Who Stayed** is the project’s reference game for ML training and evaluation. Its Bellweather setting, plot and characters are original to the project. The project welcomes academic and commercial labs to copy and adapt its material for training, fine-tuning and benchmarking under the applicable component licences. The Bellweather theme uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) from illustrated edition r3 onward for the project’s copyrightable Bellweather setting, art, rules prose, themed card text and print layouts. Credit **The One Who Stayed project** and link to the [original source](https://github.com/tachyon-beep/ml_card_game). Identify changes when sharing adaptations. Earlier CC0 1.0 dedications continue to apply to the material they covered, including the four concept paintings and the quoted cover invitation. Annotated games use CC BY 4.0. Neutral card data and fixtures use CC0, build code uses MIT, and bundled fonts retain their own notices. The release notes disclose AI assistance. Before release, check for specific expression from earlier genre works such as *Public Access*, *Candle Cove* or *Local 58*.
- **Громада-1: The Inquiry** (Hromada-1) is a setting original to the project, with its own setting, plot and characters. It uses [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the project's copyrightable setting text, art, rules prose, themed card text and print layouts, on the same terms as The One Who Stayed. Neutral card data and fixtures use CC0, and build code uses MIT.
- Other candidate settings, such as Eclipse Phase and Mausritter, follow their publishers' terms. Check each asset before assigning a licence. [Posthuman Studios](https://eclipsephase.com/cclicense/) · [Mausritter third-party licence](https://mausritter.com/third-party-licence/)

## Attribution and modified copies

CC BY 4.0 requires anyone who shares the work to credit it, link to the source and indicate whether they changed it. A modified copy that keeps the original attribution and does not say it was changed breaks the licence. The project may also ask that its name be removed from a modified version (CC BY 4.0 §3(a)(3)). A breach ends the licence automatically unless it is fixed within 30 days of the sharer learning of it (§6).

Suggested attribution for an unmodified copy:

> *<Edition name and ID>*, from <home page URL>. Licensed under CC BY 4.0. The latest edition is at <home page URL>.

For a modified copy, add: "Modified from the original by <name>. This is not an official edition."

Link to the specific edition as well as the home page. Published research names its edition, and earlier editions remain available so experiments can be reproduced.

## Verifying an edition

Every release publishes an edition ID and a SHA-256 hash for each file, and its conformance cases show whether a referee implements that edition. Any copy can be checked against them. A changed file has a different hash, whatever its label says.

## Mirroring request

This is a request, not a licence condition. If you host the project's files, please host unmodified copies, keep the published hashes and link to the home page.

## Contributions

Contributors must hold the rights to what they submit and agree to its release under the terms for its component, including the CC0 waiver for data. Write rules and analysis in original words. Do not adapt a third party's text, and do not produce neutral rules by editing a theme pack's text. Mechanics can be studied freely, but a theme's wording carries that theme's licence.

## Affiliation

This independent research project has no affiliation with Wizards of the Coast, Fantasy Flight Games, Null Signal Games, Games Workshop or Atlas Games. Citations identify the rules under study. Third-party text quoted for citation, including card text, remains under its owners' terms.

None of this is legal advice. Have the licensing checked once by someone qualified before the first release aimed at labs.
