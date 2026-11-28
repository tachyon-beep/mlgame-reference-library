# Dial

A programme’s dial: positions I to its final, with Hold, Tight and Final marked.

Provide `final` (3 to 5, default 4) and whichever of `hold` and `tightFrom` the programme prints. Add `position` only where the board state is being shown: a diagram, an example, a digital table.

Use it where the rows are not on show: slips, the queue, a diagram. A full panel needs no separate dial, because its rows carry the same plates.

- Each cell is an ink keyline over a colour plate from the `dial-1` to `dial-5` ramp. The plate slips by that position’s drift, so the last positions are visibly out of register and I is not.
- A heavy top edge means tight. The current position takes an outline.
- `size="sm"` drops the words and underlines the Hold cell; use it on slips and in the queue.
- Use the ramp and the drift for dial positions only.
