The visual system of *The One Who Stayed*, a two-player game about six friends, a revived cable station and the town of Bellweather. It is taken from the illustrated comprehensive rules (A4, edition r8). Use it for the manual, its print kit and other printed material for the game. Set everything in DejaVu, print on white paper, and use teal for structure. Rust is the only warm accent.

## Content fundamentals

**Voice.** Write plain, declarative and present tense. Rules speak to the players as "you" or name the seat: "the crew", "the Channel", "Either seat". Fiction and rules are kept apart. Story passages are concrete and quiet, with no exclamation marks: "Years later the counter is a laundromat, the children have jobs and lives of their own, and Channel 47 comes on again after midnight." Rules state one step per sentence: "Shuffle only the minor programmes. Deal five in order, face up."

**Consent is part of the voice.** The fiction always keeps a person's choice separate from what the station can do: "A copy, an address and permission to broadcast are three different things." Never write copy that treats an invitation as agreement, or a broadcast as permission.

**Spelling and case.** Use Commonwealth spelling: programme, favour, catalogued, colour. Headings are in sentence case ("Put the town on the table"). Card and programme names are in title case ("The Last Clean Copy"). Kickers are typed in sentence case and set in upper case by the `kicker` style.

**Notation.**
- Card IDs are a letter and two digits, written before the name: P02 The Last Clean Copy, W13 The Outside-Broadcast Cart, H14 Loading-Door Rota, C05 Late-Band Receiver, X00 The Archivist. In indexes the order is reversed: `The Foldout Table · P05`.
- Dial positions use Roman numerals I–IV. Rules sections use Arabic numbers ("13. Paying and reading card effects").
- Capabilities use two-letter forms with a number: Wi Wiring, Pr Privacy, Vo Voice, Ha Hands, Me Memory, Si Signal → "★ A: Me2 + Vo1".
- Page references are written "p. 32". Lists of values are separated with " · ". A heading that names a programme puts a spaced em dash after the ID: "P01 — The Weather Loop".
- Use ★ for the hard route and † for a route that closes at a tight position. Use curly quotes and real ellipses.
- No emoji, ever.

## Visual foundations

**Colour.** The page is `paper`. Text is `ink`. All structure is `channel-teal`: `h1` and `h2` headings, the running head and its rule, route-table bands, and the long run of the tri-bar. `rust` is used in only three places: the cover subtitle, run-in `h3` sub-heads, and the tri-bar's lead segment. `static` (grey-green) is for hairlines only and never carries text. `tint` stripes alternate route-table rows. `paper-warm` is used only for the mat behind an inset illustration. `folio` (true black) sets the footer line. Colour never carries meaning by itself: pair it with lightness, a word or a code. Measured contrast on `paper`: `ink` 15.3:1, `channel-teal` 10.4:1, `rust` 7.3:1, `on-teal` on teal 10.4:1.

**Type.** The manual uses one superfamily, DejaVu, in three cuts:
- Serif for reading: `body` 10/12pt, `caption` italic, `epigraph` italic, and `body-small` for the name index.
- Sans bold for structure: `cover-title`, `cover-subtitle`, `h1`, `h2`, `h3`, plus `table-sans` for route tables.
- Mono bold upper case for furniture: `kicker`.

Bold serif is reserved for run-in labels such as "Minor.", "Faction:" or a friend's name at the start of a paragraph. Don't bring in other faces.

**Layout.** A4, single column, with `page-margin` (21mm) on both sides and a `measure` of 168mm. Every interior page has `RunningHead`: the kicker over a `rule-header` line at the top, and a `rule-footer` hairline with the date, section and folio at the bottom. Chapters open at the top of a page with an `h1`. Paragraphs are separated by `para-gap` rather than indents. Lists hang at `indent-list`.

**Shape.** There is no rounding (`radius-none`), no shadow and no gradient. Separation comes from rules and flat fills: booktabs rules (`rule-table-top`, `rule-table-mid`) in `ink` for ruled tables, and a teal band with tint rows for route tables.

**Imagery.** The illustrations are warm, painterly night and dusk scenes of the Basin: studio sets, a fire shed in frost, a country high street. They show people at work, seen from behind or at a distance. Inset images sit on a `paper-warm` mat with an italic caption beside them (`FigureMat`). The cover image runs unmatted beside the `TitleBlock`. Captions name the place first, then the situation: "Rill Crossing. The dispatcher at the fire shed needs a fresh report from the high bend."

**Motion.** The manual is a print piece, so there is no motion.

## Iconography

The manual has no icon set and no logo. The game's name is always set in type: `cover-title` on the cover, plain text elsewhere. The `TriBar` is the only graphic mark. Meaning comes from glyphs set in the text face: ★ (hard route), † (closes when tight), · (list separator), and the Roman dial numerals. If a symbol is needed, use one of these glyphs rather than drawing an icon.

## Game cards

The game uses the manual's palette and type. Each card has two print sizes: standard cards are 63 × 88mm (`card-std-w` × `card-std-h`), and programme cards are 70 × 120mm (`card-lg-w` × `card-lg-h`). Every card has 3mm of `card-bleed` and a 3mm `card-safe` margin. The `radius-card` die-cut is the only rounded corner in the system.

- **The two decks differ in lightness first and hue second.** Crew cards (C cards and the six friends) have a LIGHT band (`deck-crew`) with a heavy `deck-crew-mark` (rust) rule under it and a light back. Channel cards (W, S, H and X cards) and every programme have a DARK band (`deck-channel`) and a dark back. The two read apart in greyscale (9.1:1), and the footer names the deck in words. Check any new card type in greyscale before adding it.
- **Never let hue alone carry meaning,** on a card or a page. Rust and teal are almost equally dark, so whenever two things must be told apart they also differ in lightness, a word, a letter code or a shape.
- Capabilities always print as `card-capability` boxes with the two-letter code (Wi 2), never as colours or icons.
- Rules text uses `card-rules`, and story text uses `card-flavour` under a `static` hairline. The card carries what a player needs across the table. Exceptions and the full story stay in the rulebook.
- Art sits in a square `paper-warm` window under the type line. Card art has not been made yet, so the window stays empty.


- Pages: `RunningHead`, `TriBar`
- Cover: `TitleBlock`, `Epigraph`
- Illustration: `FigureMat`
- Tables: `RuledTable` (glossary, cue sheets, ledgers) and `RouteTable` (dial positions)
- Card reference: `ProgrammeEntry`
- Navigation: `LeaderIndex` (contents and name index)
- Game cards: `PlayingCard`, `ProgrammeCard`, `CardBack`
