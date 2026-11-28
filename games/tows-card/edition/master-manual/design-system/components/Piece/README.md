# Piece

A station piece on a slip: a power, specialist, holding or helper, for either seat.

Provide `kind`, `seat`, `id` and `name`. Then what that kind prints: `faction`, `pay` and `move` for a specialist, `hire` and `helper` for a holding, `strain` for a power, `text` for its effect, `anchor` as `'Si2 + Me1'`.

- Slips are half a card. Keep the name to two lines.
- `temporary` marks a holding that leaves with its programme. `used` marks a piece that has acted this Night.
- A slip has room for a short effect and little else. In a reference, set `grow` so the longer specialists and their flavour are not cut; on a printed slip, leave flavour to the directory.
- `faceDown` shows the back; add `marker` for its number. The identity under a marker stays off the table.
- Write the faction as code and name: `F5 Night Shift`.
