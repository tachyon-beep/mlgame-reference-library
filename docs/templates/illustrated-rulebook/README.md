# Illustrated rulebook template

[Editable starter](starter.md) · [Layout source](layout.tex) · [Supplied 73-page A4 visual reference](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/design/Bellweather-design-reference.pdf)

For current Bellweather production use the [master manual pipeline](../../../games/tows-card/edition/master-manual/README.md). The files below document the earlier generic template.

## Earlier Bellweather design system

Use the [design guide](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/design/second-export/README.md) for voice, typography, colour, page furniture and card layouts. The [token reference](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/design/second-export/api/tokens.md), [editable token values](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/design/second-export/tokens.json), [component styles](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/design/second-export/components/bundle.css) and [component manifest](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/design/second-export/manifest.json) accompany the HTML examples. The package also includes four Bellweather illustrations and six DejaVu font files. See the [project asset register](../../../games/tows-card/edition/assets.md) and the credits on page 73 of the reference PDF for provenance.

The guide identifies illustrated A4 edition **r8** as its source. The **r10** PDF above is the later visual reference. For a new game, reuse the layout patterns and write the setting, examples and card text for that game. For precise r10 pagination, the revised r10 manuscript and print build inputs are still needed.

The archived directory contains all 55 files from the second export. Fourteen files changed. The revised card specification uses a light Crew band and back, a dark opposing band and back, written deck labels, and Faction, Intervention, Drive and Anchor on deck powers. Its examples call the opposing seat **Channel**. The [reviewed r10 manual](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/print-editions/r10-editorial/language-review/README.md) uses **World**. When applying these components to that manual, use its seat name in player-facing labels.

Second export SHA-256: `b0c20cf3900e23cb0fda3940b7ef0b91d15e9f1aea5b4a6cbc95bef842babb3b`. The [first export](https://github.com/tachyon-beep/mlgame-reference-library/blob/c62cd317043a29e3f576c6f84187f7cec9af0c8b/archive/the-one-who-stayed/design/first-export/Bellweather-design-system-first-export.zip) is preserved with SHA-256 `93d10d762a3e6241327a85469ae4c830e82b63bc4d67b312acf3cc32d653116a`.

## Build the editable starter

Copy the starter and layout into a working directory. Edit the book fields at the top of the starter. To add cover art, put its credited image path in the first argument of `\DeskCover{}{...}`. Run from the directory containing both files with Pandoc, XeLaTeX and the DejaVu fonts installed.

```sh
pandoc starter.md --pdf-engine=xelatex -o manual.pdf
```

Use the reference’s printed pages when extending the starter. Page 1 pairs the title with artwork and a short invitation. Page 2 gives a linked contents list. Pages 8–9 show the opening and cue sheet. Page 51 shows two complete programme entries, each with its own symbol key, full-width route matrix and marked closures. Pages 71–72 collect procedures for use at the table. Page 73 records credits. The starter supplies editable examples for the cover, navigation, rules and reference pages. The existing [Bellweather builder](../../../games/tows-card/edition/build_kit.py) and [Lua filter](../../../games/tows-card/edition/illustrated-rules.lua) are additional sources for data-driven components.

The reference PDF is the unchanged user-supplied design-system export of *The One Who Stayed*, credited to The One Who Stayed project. See its page 73 for CC BY 4.0, earlier CC0 material, artwork provenance and font notices. Its SHA-256 is `e18ebeee3bc9c1998affffa1be99b7ca36a052cc2896342e969fd178909f9ed3`. It differs from the issued r10 kit. The layout adapts the [project’s MIT-licensed Bellweather header](../../../games/tows-card/edition/illustrated-rules.tex) with editable book fields. It is a reconstruction for new work. The exact revised manuscript, layout inputs and build settings would be needed to reproduce that particular export from source.
