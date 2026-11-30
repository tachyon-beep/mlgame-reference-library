"""Explain the Door key and identify the encounters in the read-aloud table."""

import pikepdf as pdf

from alice.build import edit_page, font_map, require


DOOR_KEY = [
    {
        "was": "When Alice commits to a Door, Wonderland reads its opening aloud. Alice may answer in her own",
        "now": "When Alice commits, Wonderland reads the opening aloud. Alice may answer in her own words.",
    },
    {
        "was": "words. At Prize-Giving, read the matching ending for each clean finish, muddle or Sentence (p.",
        "now": "At Prize-Giving, read the ending for each clean finish, muddle or Sentence (p. 14).",
    },
    {
        "was": "14).",
        "now": "For Clean / Sentence 2/2, set out 2 tokens. A clean finish pays Alice 2 plus 1 per invented rule.",
    },
    {
        "was": "At each stage of an ordinary Door, choose an open route. From the row named on the Tight line onwards,",
        "now": "Choose an open route at each stage. “Tight from III · A / B / B” leaves only A, then B, then B open",
    },
    {
        "was": "use its three letters in stage order. An invented rule takes precedence at its stage.",
        "now": "from row III onwards. An invented rule overrides the Tight line at its own stage.",
    },
]

# Existing MCIDs in the first column of both outcome tables on printed p. 64.
# Keep the printed codes, then set the titles on the cells' unused baselines.
OUTCOMES = {
    19: ("O2", ["“EAT ME”"]),
    24: ("O3", ["The Fan and", "the Gloves"]),
    36: ("T1", ["Who Stole", "the Tarts?"]),
    42: ("T2", ["Alice’s Evidence"]),
    48: ("T3", ["Sentence First"]),
}


def _name_outcomes(page):
    stream = page.Contents[2]
    operations = list(pdf.parse_content_stream(stream))
    glyphs = {
        char: code.to_bytes(2)
        for code, char in font_map(page.Resources.Font["/F10"]).items()
    }
    found = set()
    for index in reversed(range(len(operations))):
        args, command = operations[index]
        if str(command) != "BDC" or "/MCID" not in args[1]:
            continue
        mcid = int(args[1].MCID)
        if mcid not in OUTCOMES:
            continue
        cell = operations[index : index + 9]
        pattern = [str(op) for _, op in cell]
        require(
            pattern == ["BDC", "BT", "Tf", "Tm", "Tj", "Td", "Tj", "ET", "EMC"],
            f"Unexpected drawing instructions in outcome cell {mcid}",
        )
        code, lines = OUTCOMES[mcid]
        require(
            mcid not in found
            and str(cell[2].operands[0]) == "/F10"
            and bytes(cell[4].operands[0]) + bytes(cell[6].operands[0])
            == b"".join(glyphs[c] for c in code),
            f"Expected encounter {code} in cell {mcid}",
        )
        found.add(mcid)
        matrix = list(cell[3].operands)
        require(
            matrix[:4] == [1, 0, 0, -1], f"Unexpected baseline for encounter {code}"
        )
        additions = []
        for line_number, line in enumerate(lines, 1):
            # The source text is in CSS pixels on a top-down Chromium page.
            baseline = matrix[5] + 17 * line_number
            additions.append(([*matrix[:5], baseline], pdf.Operator("Tm")))
            additions.append(
                ([pdf.String(b"".join(glyphs[c] for c in line))], pdf.Operator("Tj"))
            )
        operations[index + 7 : index + 7] = additions
    require(found == OUTCOMES.keys(), "Missing encounter labels on printed page 64")
    stream.write(pdf.unparse_content_stream(operations))


def apply_lookup_edits(book):
    """Apply to the frozen 94-page book before prepending the learning guide."""
    require(len(book.pages) == 94, "Expected the numbered reference and its cut sheets")
    edit_page(book.pages[33], DOOR_KEY, "", None)
    _name_outcomes(book.pages[63])
