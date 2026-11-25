# ProgrammePanel

A programme’s public panel: the dial rows and the routes through each stage.

Provide `id`, `title`, `tier`, `faction`, `hold`, `final`, `tightFrom`, `secure`, `conclusion`, and `rows`: one object per dial position with `approach`, `undertaking` and `securing`, each a list of routes in the card reference’s notation (`'★ A: Wi3 + Pr1'`, `'B†: Ha3'`). `arrivals` and `reward` fill the footer. A row may carry an `effect` line.

- Each row’s plate carries its numeral and its Hold, Tight and Final marks, so the rows are the dial. A tight row has a heavy top edge.
- A printed panel has no `position`. Set it for diagrams and digital play: the row is shaded, routes shut by tightness are greyed, and the title slips by that position’s drift.
- Give a row’s `effect` as the rule alone. Its flavour stays in the rulebook.
- Secure and Concludes sit top right in the colour of the seat that scores them.
- `seals` records which route a seal has shut on a stage: `{ approach: 'B' }`.
- `variant="slip"` is the small draw slip: ID, title, tier, dial.
- Keep both routes of a stage in one cell, A over B. Do not add columns.
- The panel belongs to neither seat. It takes no seat colour.
