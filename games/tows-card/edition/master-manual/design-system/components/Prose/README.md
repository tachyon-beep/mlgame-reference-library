# Prose

Running text for the rulebook, set from a list of blocks so that every element carries its type style.

Provide `blocks`: `{ t: 'h2', text, code?, id? }`, `{ t: 'h3', text }`, `{ t: 'p', html }`, `{ t: 'quote', html }`, `{ t: 'ul' | 'ol', items: [{ html, n? }] }`, `{ t: 'table', head, rows, wide?, figures? }`, `{ t: 'plate', plate }`, or `{ t: 'node', node }` for anything else, such as a figure built from cards.

- `variant="rules"` sets text in `body`; `variant="lore"` sets it in `lore-book`. Rules a player must follow are never `lore`.
- `columns={2}` is for rules chapters. A table with `wide` spans both columns. Leave lore in one column at `page-measure`.
- A section code goes in `code`, not in the heading text: `{ t: 'h2', code: 'RP-4', text: 'Night' }`.
- Inline markup is `strong` for a term at its definition and `em` for a title. Nothing else.
- A table’s first column is the term or label. `figures` right-aligns the other columns for a score ledger.
