# Card

A draw-deck card for either seat, face up or face down.

Provide `seat`, `id`, `title`, `cost` and `type` (Tool, Reply, Day, Power, Attachment, Plan). Then whichever the card has: `gives` (what a tool or contribution supplies, as `Pr2` or `Si2 / Me2`), `rows` for a power’s Intervention, Drive and Anchor, rules text as children, `flavour`, `keywords`, `window` (when a Reply opens), `copies`, `revision`.

- The seat sets the band: World fills it, crew leaves it open over a rule. Do not restyle the band.
- The type line leads with when the card is played. It is worked out from `type`; set `when` to override.
- Write capability chips in rules text as `{Si1}`. An anchor row takes `clauses: 'Wi2 + Me1'`.
- `art` adds one picture: a plate with square corners on a crew card, a 4:3 tube window on a World card. A card without one is finished.
- `grow` lets a card in a reference run taller than life size so that no text is cut. Leave it off for anything that will be cut out and played.
- `faceDown` shows the back. `marker` adds the numbered slip for a hidden piece in a diagram.
- Rules text stays above flavour. If the text does not fit, cut flavour before shrinking type.
- `onTable` adds the screen-only shadow. Leave it off for print.
