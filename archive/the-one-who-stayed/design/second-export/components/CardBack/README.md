# CardBack
The backs of the two draw decks: one light, one dark, each with the name and the deck's own subtitle.

**Consumer provides:** the deck (`crew` or `channel`). The text is fixed: the kicker "CHANNEL 47 / AFTER MIDNIGHT", the name, and the deck subtitle from the rulebook ("Crew deck · People who pick up" or "Channel deck · Tonight on Channel 47").

- **Crew:** a light `deck-crew` ground with `on-deck-crew` text and a tri-bar in `deck-crew-mark`, `static` and `ink`.
- **Channel:** a dark `deck-channel` ground with `on-teal` text and a tri-bar in `paper`, `static` and `paper`.
- A shuffled pile sorts by lightness alone, so the backs work for colour-blind players and in poor light. Both run into `card-bleed`.
- Backs must be identical within a deck: no IDs or copy counts.
