# Two illustrated rulebooks at the table

The design benchmark was the [A4 comprehensive illustrated edition of Night Over Wernford](../../../../archive/night-over-wernford/print-editions/2026-11-24/Night-Over-Wernford-Comprehensive-Rules-2026-11-24-A4.pdf). The intended readers are two players learning a first Night and two players trying to settle a particular timing or route question mid-game.

| Reading task | What works in Wernford | What changed for Bellweather |
|---|---|---|
| Recognise the book and enter the setting | On p. 1 the masthead, opening fiction and painting work as an editorial composition. A reader sees the place and the title in one glance. | The station name, stacked title and lit Channel 47 set share a single cover composition. The warm paper, dark teal and rust accents take their colours from the station environment. |
| Find the way back to a section | The running section names and outer-edge markers keep dense interiors identifiable while flipping. On p. 18 the running furniture remains distinct from the rules. | The section name changes in the running head. A compact contents page gives page numbers for the Night sequence, cue sheet, timing appendix and indexes. A footer returns digital readers to contents. |
| Read a spread as part of the town | The cover and three interior paintings appear at editorial turns (pp. 1, 11, 42 and 81). Their surrounding text gives them a job in the book. | The Lantern Room introduces the friends. The Rill Crossing view accompanies the board-reading lesson. Morrow Flat sits with holdings and arrivals, where the caption connects reaching a resident with choosing a volunteer. |
| Consult an individual entry in play | On p. 55 a reader can distinguish the entry title, explanatory prose and reference data by shape and spacing. | Programme titles and prose precede a three-stage route matrix. Each alternative starts on its own line. Stars mark hard routes. Daggers mark the routes normally closed at tight positions. Both symbols remain legible in monochrome. One programme and its full matrix stay together. |
| Read several pages of procedure | Distinct serif and display voices, rules between blocks and generous white margins let the reader move between narrative and reference. | Serif body type carries long passages. Sans-serif stage labels and headings break up procedure. Compact monospaced labels carry the station identification, section and folio. Most interior space remains white for home printing. |

## Production

Edit the [manual builder](build_kit.py), [print typography](illustrated-rules.tex) or [programme table renderer](illustrated-rules.lua). The programme text and routes come from the existing card reference generator. The four Bellweather illustrations and their original JPEG hashes are listed in the [asset register](assets.md). The benchmark artwork belongs to Wernford’s separate theme pack.

From the repository root run:

```sh
python3 -B constructed-games/themes/the-one-who-stayed/edition/build_kit.py
```

The build produces an A4 and a US Letter PDF and embeds each in the corresponding [two-seat kit](../../../print-and-play/The-One-Who-Stayed/README.md). The edition remains r2 for rules purposes. This is a visual revision of that playtest edition.

## Friend-read proof

Astra reviewed nine rendered pages from the A4 edition against the project’s concept and setting material. The production pass checked both paper sizes. Five things changed for the reader.

- The cover now carries Channel 47’s invitation to Mara from the concept bible. The opening identifies Jo Bell as the original presenter and grounds the Host’s voice in Mara’s childhood call. It also places the other pictured towns in the Basin.
- The ordinary opening board fits on one page. Creation order runs down its first column. The adjacent cue sheet identifies the speakers’ words as example table talk and names the programme, dial and prepared cart. The score example links directly to the recorded turn.
- Each programme matrix marks its closed route with a dagger beside the route letter. The capability values remain readable if a seal makes that route the one the players need.
- The name index flows down the left column and then the right on each page. Both Archive Key entries retain their separate IDs. Contents links take readers to the page printed beside each entry.
- The Rill Crossing caption describes the obscured bend. The Morrow Flat caption separates earning a holding from paying to hire its volunteer. The rules heading stays beside the painting and its opening rules text.

The [three-page preview](../../../print-and-play/The-One-Who-Stayed/illustrated-rules-preview.jpg) shows the final A4 cover, the Rill Crossing plate and the page containing *The Last Clean Copy*. The build used Pandoc 3.6.4, XeTeX from TeX Live 2022, Poppler 22.02.0 and the DejaVu family. See the asset register above for the source PDF, terms and image checksums.

The final PDFs have 62 pages on A4 and 64 on US Letter. On both sizes the complete board is on page 6. The proof check compared all 30 programme entries with the prior manual by capability/value counts, checked each programme’s closure count against its source, and found all 213 dagger labels. All 23 contents entries resolve to their displayed folios. Each kit passed its checksum checks and contains a byte-identical copy of its standalone manual.

The review used rendered PDF pages. Screen-reader and PDF/UA conformance were not tested. Paper, printer margins, grayscale contrast in physical prints and the time human players take to find a ruling still need a physical table test.

Design analysis CC BY 4.0, The One Who Stayed project. Produced with AI assistance.
