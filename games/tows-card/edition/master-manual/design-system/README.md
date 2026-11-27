The One Who Stayed is a two-player card game. One seat plays six friends finishing one job a night in Bellweather; the other runs Channel 47 and its programme schedule. This system dresses everything the game prints or shows: cards, slips, programme panels, tokens, the rulebook, and any screen that stands in for them.

## Four rules everything follows

1. **Paper and signal.** There are two materials. Paper is anything a person can hold: a label, a slip, a page. It is `paper-card` with `ink` on it, and its corners are `radius-label` or `radius-card`. Signal is anything the station puts out. It is a `world` fill with `on-world` on it, and its windows are 4:3 with `radius-tube` corners. Keep them apart: no tube corners on paper things, no hairline boxes on signal things.
2. **Colour says whose and when. Shape says what.** `crew` is the friends. `world` is the station. `tally` is live, due or breaking. Nothing else is coloured. Capabilities, phases, factions and keywords are told apart by glyph, code and word, never by hue.
3. **It survives the photocopier.** Every distinction still reads in one ink on plain paper. The seats differ by structure: World fills its band and inverts the ground; the crew leaves its band open above a rule. The dial ramp runs by lightness. A state always carries a word.
4. **The dial is where it comes loose.** Everything sits in register except what belongs to a dial position. From II onward the colour plate slips from the key plate, right and down, by that position’s drift: `drift-2` at II up to `drift-5` at V. Use drift nowhere else, and never past `drift-5`.

## Voice

- Write the way the town talks: plain, present tense, concrete. A person does a small thing with their hands. *“Heather labels every lead at both ends.”*
- The Host is warm and never threatens. It offers; the person asked decides. *“Hello, Mara. We left the kitchen light on for you. You don’t have to tell us where you’ve been.”* Set anything the Host says in `host`.
- The World is not a villain. Write no menace, gore or jump scares. The unease is an ordinary room where somebody else has already decided for you.
- The station does real good, and that is why it can ask for more. Give every desk a reason a fair person would accept: a full slot, an answered call, a warning that reached someone.
- Channel 47 keeps ordinary hours, about seven until two. “After midnight” is the hour the old signal came back; it is history, and the name of the dark theme. Do not write as if the station only broadcasts at night.
- Do not settle who is at the desk. A visiting producer and an inexplicable voice produce the same public evening. Neither Jo’s whereabouts nor tonight’s operator gets a reveal.
- Stakes are the next morning: a conversation at breakfast, a listing still in a shop window, a bus fare spent on the wrong place. *“Vee asking the driver for a pencil so she can strike her name off the pickup sheet is a complete ending.”*
- The Basin is four townships: Bellweather, Garnet Crossing, Alder Landing and Morrow Flat. People are the faces you say hello to, not a census.
- Rules text is imperative, one instruction to a sentence: *“The crew has six cues. Spend one cue per Night action until the Night ends.”*
- Capitalise game terms when they are terms: Secure, Salvage, Hold, Drive, Night, Aftermath, the World. The crew is lower case.
- Spell as the rulebook does: programme, favour, neighbour, cancelled, labelled.
- Card names are title case and read like a listing or something somebody said: *Somebody Else Reads the Credits*, *Tea Before the Bus*.
- IDs are a letter and two digits, unspaced: C14, W01, P02, H16, S03, X00. Factions are F1 to F8. Dial positions are Roman: I, II, III, IV. Every other number is a numeral, small ones included: 2 Supplies, 1 effort.
- Write a capability in full in a sentence (Wiring 2) and as its code in a route (Wi2). In writing, join clauses with a plus: Wi3 + Pr1. As chips, set them side by side; side by side means all of them, and an either-or is spelled out with “or”.
- Curly quotes and apostrophes. A spaced middle dot separates items in a slug: CREW · TOOL. No exclamation marks, no emoji.

## Colour

- The ground is `paper`. Card, slip, panel and token stock is `paper-card`. Wells and the current dial row are `paper-shade`.
- Text is `ink`. Flavour and secondary copy are `ink-soft`. `ink-faint` is the lightest text allowed; use it for slugs, folios and closed routes.
- Divide with `rule`. Anything whose edge matters (a chip, a track cell, a token, an art window) takes `rule-strong`.
- **World:** fill the header band with `world`, set it in `on-world`, and run a `stroke-bar` of `lantern` under it. **Crew:** leave the band open and run a `stroke-rule` of `crew` under it; set the ID and cost ring in `crew`. Backs are the seat colour edge to edge.
- An outcome takes the colour of whoever scored. Secured is a `crew` stamp. Concluded is a `world` stamp. Salvaged is uncoloured and dashed. There is no green for success and no red for failure.
- `tally` marks only what is live, due or breaking: Fatigue, Strain 3, a score of 10. Never use it as an accent, and never put it on a `world` fill.
- `lantern` is a fill. For amber text on paper use `lantern-ink`.
- The dial ramp is `dial-1` to `dial-5` with its numerals in `on-dial-1` to `on-dial-5`. It steps by lightness, darker with each position on Paper and brighter on After midnight. Use the ramp only for dial positions.
- Two themes. **Paper** is the game as printed and the default. **After midnight** is for screens. In both, World inverts the ground: dark on Paper, lit on After midnight.
- On screens, keyboard focus is the `focus-ring` shadow: a 2px gap in `paper`, then a solid 2px ring in `focus`.

## Type

Three families, one job each.

- **Voice** is Newsreader. If the town or the Host says it, it is Voice: `wordmark`, `title-book`, `title-panel`, `title-card`, `host`, `lore-book`, `lore`.
- **Rules** is Atkinson Hyperlegible Next. If a player has to follow it, it is Rules: `heading`, `subheading`, `body`, `cell`, `rules`.
- **Codes** is Atkinson Hyperlegible Mono. If it is an ID, a number or a label, it is Codes: `figure`, `stamp`, `code`, `slug`. Set `slug` and `stamp` in capitals.

Set nothing a player must read below `rules`. Italic belongs to `host` and `lore` only. Put flavour in `lore`, in `ink-soft`, under a `rule` hairline and always below the rules text. A section code such as RP-4 or RD-7 is an ID: set it in `code` ahead of its `heading`. The star and the dagger are glyphs, not type: these fonts do not carry them, so use the `hard` and `tight` marks.

## Layout and print

- Draw everything at 1:1, 96 CSS px to the inch. Cards are `card-width` by `card-height`. Slips and station pieces are `slip-width` by `slip-height`, half a card. Programme panels are `panel-width` by `panel-height`. Tokens are `token-size` across.
- Pad cards with `space-4` and slips with `space-3`. A panel takes `space-4` at its sides and `space-3` top and bottom. All of these clear `print-safe`. Carry `world` and `crew` fills out to `print-bleed`.
- A card reads top to bottom: band (seat, ID, cost, name), type line (when, what), what it gives, rules, flavour, footer slug. Keep that order.
- Text first. Every card must be complete from the card reference alone. A picture is optional.
- A reference may let a card or slip run taller than life size (`grow`) so no text is cut. Anything meant to be cut out and played stays at its printed size.
- Borders, not shadows. `shadow-table` is for a card lying on a table on a screen, and never prints.
- No gradients, textures, scanlines, tape noise or fake wear. The only broadcast effect is drift.
- On screens nothing moves by default. A state may cross-fade in under 150ms. Never animate drift.

## Pictures

- The art library is the 26 plates under Plates. Use them as they are. Do not restyle, tint or crop a plate to another shape, and do not lay type over one.
- A plate is a paper thing. Keep its own proportions (3:2, 2:3 or near square), give it `radius-label` corners and a `rule-strong` hairline, and set it with `Plate`.
- Under a plate goes its number and title in `slug`, then its caption in `lore`. Use the caption the project wrote. Where it wrote none, the title stands alone; do not invent one.
- On a crew card a picture is a plate. On a World card it sits in a 4:3 window with `radius-tube` corners, because there it is what went out.
- A new picture has to sit beside the library: an ordinary room in use, someone part-way through a small job and looking at the work or at each other, never at the viewer. Light is a lamp or late sun against teal and dusk blue. Most frames hold a set, a telephone or a tape somewhere. Nothing monstrous, and no menace in the picture itself.
- Credit every plate as the library does: The One Who Stayed project, CC0 1.0 for plates 1 to 3 and CC BY 4.0 for plates 4 to 26. A book lists the plates it uses.
- A card or page without a picture is finished.

## The manual

- Pages are `page-width` by `page-height` with `page-margin` at the sides, 22mm above and 20mm below. The ground is `paper`; a white ground is the print variant.
- Every page but the cover carries a running head (station left, chapter right) and a foot (date and revision left, folio right), set as `Slugline`.
- The cover is the one page set in After midnight: the wordmark in `glow`, plate 1 beside it, the Host’s invitation at the foot.
- A chapter opens with `Chapter`. Lore runs in one column no wider than `page-measure`, in `lore-book`, with plates across the page or out in the margin. Rules run in two columns, in `body`. A chapter that is mostly figures and tables runs in one column.
- Set all running text with `Prose`, so each element carries its type style.
- In a reference, cards sit nine to a page at 90% and slips sixteen to a page at 95%. A programme takes a page: its opening in `lore-book`, its panel at life size, then `Endings`. When those outrun the page, the endings open the next one. Nothing on a card, slip or panel is shrunk to fit.
- Write a page reference as “p. 12” and make it a link. Contents and indexes are `IndexList`.

## Marks

- Every mark is a solid, single-ink shape on a 24 grid, with holes knocked out and no stroke thinner than 1.8. As files they are `ink`; in components use `Glyph`, which takes the current text colour.
- **Capabilities:** plug (Wiring), lock plate (Privacy), speech balloon (Voice), open hand (Hands), cassette (Memory), transmitter (Signal). A capability always travels as glyph and code, with its level where it has one. Never show the glyph alone.
- **Seats:** the tag is the crew; the tube is the World.
- **Table:** star (hard route), dagger (closed while tight), no-entry (seal), tin (Supply), eye (Notes), pip (effort), half pip (Fatigue), bolt (Called Away), tick (used). **Phases:** Dawn, Day, Dusk, Night, Aftermath.
- Factions have no colour and no glyph. Write the code and the name: F1 Tape Library.
- The wordmark is the game’s name in `wordmark`, with a second impression of “Stayed” in `lantern`. Use the files under Ident or the `Wordmark` component; do not rebuild it. The Channel 47 bug belongs to the station: World backs and station paperwork only, never in place of the wordmark.
- No emoji, no icon fonts, no outside icon sets. A new mark is drawn to the same rules.

## Which component for which thing

| On the table | Component |
| --- | --- |
| Crew or World draw-deck card, either face | `Card` |
| One of the six friends | `FriendCard` |
| Power, specialist, holding or helper | `Piece` |
| Programme panel or draw slip | `ProgrammePanel` |
| A requirement such as Wi3 | `Capability` |
| A route such as ★ A: Wi3 + Pr1 | `Route` |
| A programme’s dial on a slip, in the queue or in a diagram | `Dial` |
| Supplies, Notes, Fatigue, seals, numbered markers | `Token` |
| Cues, scores, Strain | `Track` |
| Keywords and outcomes | `Stamp` |
| The five phases and who acts first | `PhaseStrip` |
| Running heads, examples and rulings, the Host’s lines, the name | `Slugline`, `Callout`, `HostLine`, `Wordmark` |
| A painting from the art library | `Plate` |
| A chapter opening, running text, tables | `Chapter`, `Prose` |
| A programme’s possible endings | `Endings` |
| Contents, the name index | `IndexList` |

`Route` and `ProgrammePanel` read the card reference’s own notation, so a panel can be set straight from its entry.
