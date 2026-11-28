# IndexList

A contents list or an index: a label, an optional code, dot leaders and a page number.

Provide `entries`: `{ label, page, code?, href?, level? }`. `level` 0 is a chapter, 2 a line beneath it; leave it off for a plain index.

- `columns` sets the list in two or three columns. Entries never break across a column.
- The code is the card or programme ID and is set in `code`. The page number is always a numeral.
- Give `href` whenever the page can link: an entry is a link to its target.
- Sort an index as the project does: by name, ignoring a leading “The”.
