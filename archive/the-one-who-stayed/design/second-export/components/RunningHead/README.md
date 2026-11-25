# RunningHead
The mono header and footer that frame every interior page of the manual.

**Consumer provides:** the left kicker (always `CHANNEL 47 / BELLWEATHER BASIN`), the right kicker (the current chapter, e.g. `RULES OF PLAY`), the edition line (`25 NOVEMBER 2026 / r8`), the section label and the page number.

- Header: `kicker` style in `channel-teal`, both ends of the `measure`, over a `rule-header` line in `channel-teal`, at `head-band` from the page top.
- Footer: `kicker` style in `folio` over a `rule-footer` hairline in `static`; page number bold, right-aligned, one line lower.
- Do: write kickers in sentence case in the source and let the style set them upper case.
- Don't: put a running head on the cover; the cover uses `TitleBlock` instead.
