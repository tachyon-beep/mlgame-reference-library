# PlayingCard
The standard card face (63 × 88mm, poker size) for the Crew deck, the Channel deck, the six friends, specialists, holdings and powers.

**Consumer provides:** deck (`crew` or `channel`), the card ID, the Supply cost (leave it out for cards that have none, such as friends, specialists and holdings), the name, the type line, any capability boxes, the rules text, one or two sentences of flavour, and the footer label (deck or directory name).

- Size `card-std-w` × `card-std-h`, with `card-bleed` outside the trim and `card-safe` inside it. Die-cut corners use `radius-card`. Everything printed on the card is square.
- **Deck band:** the decks differ by lightness, not only hue. Crew deck (C cards and friends): a light `deck-crew` band with `on-deck-crew` text and a `rule-tribar`-thick `deck-crew-mark` rule under it; the cost is a white numeral in an `ink` square. Channel deck (W, S, H and X cards): a dark `deck-channel` band with `on-teal` text; the cost is an `ink` numeral in a white square. Both show the ID on the left and the cost on the right.
- **Deck name in words:** every card prints its deck or directory name in the footer (`card-foot`), so the deck never depends on colour.
- **Text:** the name in `card-title`; the type line in `card-type` in `ink`, over a rule in the deck's colour ("TOOL · 1 COPY", "REPLY · 2 COPIES", "SPECIALIST · F2 BOOKING DESK").
- **Art window:** a `paper-warm` mat across the safe width, 24mm tall, under the type line. Leave it as an empty mat until the art for that card exists. Never fill it with an illustration made for the manual.
- **Capabilities:** always as `card-capability` boxes with the two-letter code (Wi Pr Vo Ha Me Si), never as colour. Words such as "External", "Add" and "or" sit between boxes in `card-rules`.
- **Power cards** in the Channel deck print their directory stats (Faction, Intervention, Drive, Anchor) under the type line, so the player never needs to look them up.
- **Directory cards** (specialists, holdings) give their values as a bold-label list (Move, Pay, Anchor; Hire, Helper) in place of a cost.
- **Friends:** effort is shown as square `rust` pips, and the "At the table" line becomes the flavour.
- **Flavour:** `card-flavour`, pinned to the bottom above a `static` hairline. Keep it to two sentences.
- **Don't:** don't shrink rules text below `card-rules` (8pt). If the text doesn't fit, move the detail to the rulebook's card reference and print a short summary on the card. Check every new layout in greyscale.
