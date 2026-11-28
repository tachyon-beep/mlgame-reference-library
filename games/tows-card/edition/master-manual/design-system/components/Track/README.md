# Track

A numbered track with one value marked, or everything up to a value filled.

Provide `max`, `value` and a `label`. `min` defaults to 0.

- `mode="marker"` marks one cell: scores, Supplies, Strain. `mode="fill"` fills up to the value: cues spent.
- `seat` paints the marked cell in that seat’s colour. Leave it off for shared tracks.
- `alertFrom` keylines the cells from that number on in `tally`: 3 on a Strain track, 10 on a score.
- One track to a line, label to the left. Do not wrap a track.
