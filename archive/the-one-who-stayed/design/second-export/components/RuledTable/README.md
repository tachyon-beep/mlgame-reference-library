# RuledTable
The plain booktabs-style table used for the glossary, cue sheets, transformations and score ledgers.

**Consumer provides:** a header row and body rows; mark numeric score columns `num` to right-align them.

- Text in `body`, `ink`; no fills, no vertical rules.
- `rule-table-top` in `ink` above the header, `rule-table-mid` in `ink` under it and under the last row.
- Header labels are plain weight, sentence case ("Term", "Meaning in Bellweather", "Rule").
- Use `RouteTable` instead when the rows are dial positions I–IV.
