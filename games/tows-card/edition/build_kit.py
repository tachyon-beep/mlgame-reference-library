# SPDX-License-Identifier: MIT
"""Build the illustrated Bellweather PDFs and self-contained two-seat print kits."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
GAME = HERE.parent
PACK = GAME / "playtest"
REPO = GAME.parents[1]
OUT = HERE / "master-manual/build/kit"
sys.dont_write_bytecode = True
sys.path.insert(0, str(PACK))
import build as cards
import references as refs

CUT = refs.BREAK
REVISION = "r13"
ISSUED = "27 November 2026"
# Public names of the document set. The Rulebook and the Lore Guide lead; the rest derive from them.
RULEBOOK = f"TOWS-Comprehensive-Rulebook-{REVISION}"
PRINT_KIT = f"TOWS-Print-Kit-{REVISION}"
HOW_TO_PLAY = "TOWS-How-to-Play.pdf"
CARD_REFERENCE = "TOWS-Card-Reference.pdf"
FONT_NOTICE = Path("/usr/share/doc/fonts-dejavu-core/copyright")
ART = {0: "cb3635bd2bb9681281bf2b4ef6803be662f29d5cb169675ea494a5438b6faa62",
       2: "6cb5f01e95fab32fdc761f5bca49873a9e34b161a452793b550f011eb516bb48",
       3: "cc4ac5df02434525e7feec62ed74692827e992bd06dff0a211035e89b49f36d6",
       4: "10abffa2128e85eb0edfd3bd0adb46f1fb23c4c190f0f84975063974b70a1893"}
CONTENTS = (
    ("using-this-book", "Using this book", ()),
    ("bellweather", "Bellweather", ()),
    ("rules-of-play", "Rules of play",
     (("rule-setup", "Setup"), ("rule-dawn", "Dawn"), ("rule-day", "Day"),
      ("rule-dusk", "Dusk"), ("rule-night", "Night"), ("rule-aftermath", "Sign-Off"))),
    ("reading-the-board-from-either-side", "Reading the board from either side",
     (("table-plan-the-opening-of-the-ordinary-deal", "Sample opening"),
      ("a-cue-sheet-for-the-attempt", "Attempt cue sheet"))),
    ("the-one-who-stayed-rules-desk", "Rules desk",
     (("timing-appendix", "Timing appendix"),)),
    ("rulings-and-arranged-examples", "Rulings and arranged examples",
     (("rulings-from-an-ordinary-deal", "Rulings from an ordinary deal"),)),
    ("glossary-and-table-index", "Glossary and table index", ()),
    ("card-reference", "Card reference",
     (("by-name", "Name index"), ("P01", "Program reference"))),
    ("setup-and-table-reference", "Setup and table reference",
     (("night-and-aftermath", "Night and sign-off"),)),
    ("credits-and-edition-record", "Credits and edition record", ()),
)
HEADER = r"""
\usepackage{fancyhdr,titlesec,graphicx}
\definecolor{station}{HTML}{194C50}
\definecolor{amber}{HTML}{854213}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\sffamily\color{station} CHANNEL 47\quad /\quad BELLWEATHER BASIN}
\fancyhead[R]{\small\sffamily\color{station} ILLUSTRATED PLAYTEST}
\fancyfoot[L]{\footnotesize\sffamily THE ONE WHO STAYED\quad /\quad 27 NOVEMBER 2026\quad /\quad r13 RC1}
\fancyfoot[R]{\sffamily\thepage}
\titleformat{\section}{\Large\bfseries\sffamily\color{station}}{}{0pt}{}
\titleformat{\subsection}{\large\bfseries\sffamily\color{station}}{}{0pt}{}
\titleformat{\subsubsection}{\normalsize\bfseries\sffamily\color{amber}}{}{0pt}{}
\setlength{\headheight}{14pt}
\setcounter{tocdepth}{1}
\AtBeginDocument{\hypersetup{colorlinks=true,linkcolor=station,urlcolor=station,pdftitle={The One Who Stayed — Bellweather Playtest}}}
"""


def doc(folder, name):
    return (folder / (name + ".md")).read_text().strip()


def kit_links(source):
    # Packaged documents must refer to actual handouts, including when printed offline.
    files = {"learn-to-play.md":"01 Learn to Play", "table.md":"First Night / Table",
             "crew.md":"First Night / Crew", "world.md":"First Night / World",
             "results.md":"First Night / Outcomes", "rulebook.md":"09 Illustrated Rules",
             "decks.md":"09 Illustrated Rules, Card Reference"}
    return re.sub(r"\[([^\]]+)\]\(([^)]+\.md)\)",
                  lambda m: f"{m[1]} ({files[Path(m[2]).name]})", source)


def raw(latex):
    return "\n\n```{=latex}\n" + latex + "\n```\n\n"


def picture(path, width="0.88", height="0.55"):
    return rf"\includegraphics[width={width}\linewidth,height={height}\textheight,keepaspectratio]{{{path}}}"


def cover(art, title, note=""):
    return raw(r"\thispagestyle{empty}\begin{center}{\small\sffamily\bfseries\color{station}CHANNEL 47"
               r"\quad /\quad AFTER MIDNIGHT}\par\vspace{4mm}" + picture(art / "plate-000.jpg","1","0.65")
               + r"\par\vspace{3mm}{\Huge\bfseries\sffamily The One Who Stayed}\par\medskip "
               + rf"{{\Large\sffamily\color{{station}} {title}}}\par "
               + (rf"\medskip{{\small\sffamily {note}}}\par " if note else "") + r"\vfill "
               + r"{\small BELLWEATHER BASIN\qquad 27 NOVEMBER 2026\qquad r13 RC1}\end{center}\clearpage")


def contents():
    lines = [r"\DeskSection{CONTENTS}\DeskContentsHead"]
    for key, title, entries in CONTENTS:
        lines.append(rf"\DeskContentsGroup{{{key}}}{{{title}}}")
        for anchor, label in entries:
            lines.append(rf"\DeskContentsItem{{{anchor}}}{{{label}}}")
    return raw("\n".join(lines)+r"\clearpage")


def section(mark, source, new_page=True):
    return (CUT if new_page else "") + raw(rf"\DeskSection{{{mark}}}") + source + "\n\n"


MORROW_FLAT = HERE / "art" / "morrow-flat-street.png"


def plate(art, n, heading, caption, level=2):
    source = MORROW_FLAT if n == 4 else art / f"plate-{n:03}.jpg"
    return ("#" * level + f" {heading}\n" +
            raw(rf"\begin{{DeskPlate}}{{{source}}}") +
            caption + raw(r"\end{DeskPlate}"))


STUDIES = HERE / "art" / "bellweather-studies"
PROGRAMME_STUDIES = {
    "P05": ("02-after-vees-goodbye", "The repair bench after Vee’s goodbye."),
    "P06": ("03-water-in-the-edit-suite", "The boxes need the same dry desk as tonight’s recording."),
    "P08": ("04-the-back-loading-step", "The loading step gives the caller a little privacy."),
    "P22": ("22-the-announcement-is-still-running", "One possible airing. The volunteer has locked up. The announcement is still running.", STUDIES.parent / "bellweather-studies-02"),
    "P24": ("07-one-song-tonight", "One guest came to sing one song."),
    "P25": ("06-the-weather-repeat", "The high bend at Garnet Crossing. When was the last report?"),
}


# Plain-language names for each route, set beside the dial where a programme
# asks the table to choose a route at every stage.
ROUTE_CAPTIONS = {
    "P24": ("| Stage | Route A | Route B |\n|---|---|---|\n"
            "| Approach | Call the booth | Ask the guest privately |\n"
            "| Undertaking | Cue the announcer | Patch in the maker’s tape |\n"
            "| Securing | Read the billing back | Send the closing cue |\n"),
}


def study(art, name, caption, source_dir=STUDIES):
    from PIL import Image
    target = art / (name + ".jpg")
    with Image.open(source_dir / (name + ".png")) as source:
        source.thumbnail((1200, 1200))
        source.convert("RGB").save(target, quality=88)
    return raw(r"\begin{DeskStudy}{" + str(target) + "}") + caption + raw(r"\end{DeskStudy}")


def programme_layout(reference, art):
    # Keep the playtest reference generator as the authority for every entry.
    # Numbered sections are kept whole and flow down the page in print order.
    preceding, first_entry, programmes = reference.partition("## P01 ")
    entries = (first_entry + programmes).split(CUT)
    formatted = [raw(r"\begin{DeskProgramme}") + entry.replace(refs.PROGRAMME_KEY, "") + raw(r"\end{DeskProgramme}")
                 for entry in entries]
    legend = ("**Program key.** ★ marks the hard route. † marks the route closed while tight unless a seal keeps it open. "
              "Wi Wiring · Pr Privacy · Vo Voice · Ha Hands · Me Memory · Si Signal.")
    companion = doc(HERE, "programme-endings")
    body, coda = companion.split("## After a particularly hard game\n")
    outcomes = dict(re.findall(r"^## (P\d+) — [^\n]+\n\n(.*?)(?=^## |\Z)", body, re.M | re.S))
    ids = [entry.split()[1] for entry in entries]
    if list(outcomes) != ids:
        raise ValueError("Programme endings must match the reference cards in order")
    pages = []
    for ident, card in zip(ids, formatted):
        if ident in ROUTE_CAPTIONS:
            arrivals = re.search(r"^\*\*Arrivals:\*\*[^\n]*\n", card, re.M)
            card = card[:arrivals.end()] + "\n" + ROUTE_CAPTIONS[ident] + "\n" + card[arrivals.end():]
        inset = study(art, *PROGRAMME_STUDIES[ident]) if ident in PROGRAMME_STUDIES else ""
        pages.append(inset + card + "### Possible endings\n\n" + outcomes[ident].strip()
                     + raw(r"\vfill") + legend)
    reading_note = ("**Reading the endings.** The result fixes the score and rewards. Start with what actually aired. "
                    "Use the clause you conceded or the job you left running to decide what happened to someone. "
                    "Use a printed ending when its events follow from your play. "
                    "Both players can supply a resident’s answer if it fits what you established. "
                    "If you agree the crew reached the shopkeeper but disagree about her answer, keep the call. "
                    "Leave her answer open and score the program as usual. "
                    "A score cannot give consent or undo a refusal.\n\n")
    return (preceding + raw(r"\DeskSection{PROGRAM REFERENCE}") + reading_note + CUT.join(pages)
            + CUT + "## After a particularly hard game\n" + coda.split("\n---")[0])


def prelude_cards():
    """The four prelude cards as manual text: one route per table row."""
    text = doc(PACK, "prelude")
    text = text[text.index("## O0 "):text.index("## Design record")]
    out = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")] if line.startswith("|") else []
        if cells and cells[0] == "Position":
            out.append("| Row | Route | " + " | ".join(cells[1:]) + " |")
        elif cells and set(cells[0]) == {"-"}:
            out.append("|---|---|" + "---|" * (len(cells) - 1))
        elif cells:
            for route in (0, 1):
                out.append(f"| {cells[0]} | {'AB'[route]} | "
                           + " | ".join(c.split("<br>")[route][3:] for c in cells[1:]) + " |")
        else:
            out.append(re.sub(r"^## (O\d) — ", r"### \1 · ", line))
    return "## The prelude cards\n\n" + "\n".join(out).strip() + "\n\n"


def source_manual(art):
    basic = doc(PACK,"rulebook").split("### Playtest edition credits")[0]
    basic = basic[basic.index("### Put the town"):].replace("### ", "## ")
    anchors = {"Put the town on the table":"setup", "1. Dawn":"dawn", "2. Day":"day", "3. Dusk":"dusk",
               "4. Night":"night","5. Sign-Off":"aftermath","Timing and piece reference":"terms"}
    for number, (heading, anchor) in enumerate(anchors.items()):
        title = re.sub(r"^\d+\. ", "", heading)
        basic = basic.replace("## "+heading+"\n", f"## RP-{number} · {title} {{#rule-{anchor}}}\n")
    basic = basic.replace("## RP-1 · Dawn {#rule-dawn}\n", prelude_cards() + "## RP-1 · Dawn {#rule-dawn}\n")
    manifest = ("**Components.** Two 40-card draw decks. Thirty program draw slips (19 minor, 11 major) "
                "and 30 matching public panels. Six starting friends, five starting or token-only fixture profiles "
                "(X00–X04), 16 specialist profiles and 28 holding profiles. Use numbered markers for individual pieces "
                "and preparations. Keep the crew kit mat, score ledger, counters and a pencil within reach. "
                "Token supplies are unlimited.")
    start = basic.index("Print cards.pdf")
    end = basic.index("\n\n", start)
    basic = (basic[:start] + manifest + " Display each live program’s panel where both seats can read it. "
             "Use identical opaque sleeves or folded paper for hidden cards. Track positions, effort, Fatigue, uses, "
             "Strain, Drives, preparation, Notes, seals and point tokens. Keep both Supply totals "
             "visible. Wi Wiring · Pr Privacy · Vo Voice · Ha Hands · Me Memory · Si Signal."
             + basic[end:])
    glossary = doc(HERE, "glossary")
    addresses = {"Night":"rule-night","Day":"rule-day","Dusk":"rule-dusk","Dawn":"rule-dawn",
                 "Sign-Off":"rule-aftermath","Terms":"rule-terms","Zones":"zones"}
    addresses.update({f"RD-{i}": f"rd-{i}" for i in range(1, 14)})
    addresses.update({"Concessions":"attempt-outcomes","Recovery procedure":"recovery-procedure"})
    lookup = doc(PACK,"lookup").replace("### Objects, places and memory","### Objects, places and memory {#zones}")
    for term, dest, definition in [("Called Away", "term-stun", "Called Away"), ("Once Only", "term-keywords", "Keywords"),
                                   ("Barred", "term-keywords", "Keywords")]:
        basic = basic.replace(f"- **{definition}.**", f"- `\\phantomsection\\label{{{dest}}}`{{=latex}}**{definition}.**", 1)
        glossary = re.sub(rf"(^\| {term} \|[^\n]+)\| Terms \|", lambda match: match[1] +
                          rf"| [Terms](#{dest}), p. \pageref{{{dest}}} |", glossary, flags=re.M)
    for label, dest in addresses.items():
        link = rf"[{label}](#{dest}), p. \pageref{{{dest}}}"
        glossary = glossary.replace("| " + label + " |", "| " + link + " |")
        lookup = lookup.replace("(" + label + ") |", "(" + link + ") |")
    rulings = doc(PACK,"rulings").replace("## Working an anchor","## Working an anchor {#anchors}").replace(
        "## Sealing a route before it tightens","## Sealing a route before it tightens {#seals}")
    ref = refs.card_reference(grid=True).replace("# The One Who Stayed • Card Reference","# Card reference")
    ref = ref.replace(CUT + "## Holdings and their helpers", "\n\n## Holdings and their helpers")
    ref = ref.replace("## Name index","## Name index {#by-name}")
    ref = ref.replace("### W13 · The Outside-Broadcast Cart {#W13}",
        "### W13 · The Outside-Broadcast Cart {#W13}\n\nPreparation and recovery: see [Day](#rule-day) and [Sign-Off](#rule-aftermath).")
    front = doc(HERE, "bellweather").replace("[Learn to play](learn-to-play.md)", "**Learn to Play**").replace(
        "../playtest/rulebook.md", "#rules-of-play").replace("../playtest/decks.md", "#card-reference")
    front = front.replace("## The friends",plate(art,2,"A room worth opening","The Lantern Room before the red light.")+"## The friends")
    guide = doc(HERE,"desk-guide").replace("## A room with two clocks",
        plate(art,3,"The all-clear","Garnet Crossing. The dispatcher at the fire shed needs a fresh report from the high bend. Nobody in the turning circle can see whether the road has iced over. On [P25 The Weather Desk](#P25), listen for the time the report was made.")+"## A room with two clocks")
    guide = guide.replace("## A cue sheet for the attempt", CUT + "## A cue sheet for the attempt")
    guide = guide.replace("Follow the actual calls in *Rulings from an ordinary deal*.",
        r"Follow [the recorded Cycle 6 calls](#cycle-six-calls) on p. \pageref{cycle-six-calls}.")
    examples = doc(PACK,"worked-examples").replace("• Cycle 6, The Last Clean Copy\n",
        "• Cycle 6, The Last Clean Copy {#cycle-six-calls}\n")
    desk = doc(HERE,"rules-desk").replace("## 11. Factions, arrival entries and holdings\n",
        raw(r"\Needspace{.43\textheight}")+"## 11. Factions, arrival entries and holdings\n\n"+
        plate(art,4,"The last pickup","Morrow Flat. The general store and the clinic serve people on different shifts. An announcement that reaches every television can still miss the person who needed a ride. With [H18 Call the Club](#H18) at home, pay 2 Supplies to Ask for the Club Volunteer. Choose their capability when you Ask.", level=3))
    desk = re.sub(r"^## (\d+)\. (.+)$", r"## RD-\1 · \2 {#rd-\1}", desk, flags=re.M)
    desk = desk.replace("**Recovery.**", r"`\phantomsection\label{recovery-procedure}`{=latex}**Recovery.**")
    basic = basic.replace("7. **Check.**", r"7. `\phantomsection\label{attempt-outcomes}`{=latex}**Check.**")
    guide = guide.replace("Read down the first column", raw(r"\BoardMap") + "Read down the first column")
    guide = guide.replace("The fixture card shows", raw(r"\PanelGuide") + "The fixture card shows")
    guide = guide.replace("## The last cue •", CUT + "## The last cue •")
    guide = guide.replace("Example table talk at", raw(r"\AttemptMap") + "Example table talk at")
    table_reference = quick().replace("# The One Who Stayed — table reference", "# Setup and table reference", 1)
    # Keep the panel example beside the panel key on the setup reference page.
    example = next(line for line in table_reference.splitlines() if line.startswith("**Example —"))
    table_reference = table_reference.replace(example + "\n\n", "").replace(
        r"\newpage", example + CUT, 1)
    table_reference = table_reference.replace("## Six cues:", raw(r"\small") + "## Six cues:", 1)
    opener = ("# Using this book\n\nTwo players share a table. The Crew player takes the six friends trying to finish a job before morning. The World player runs Channel 47 and its program schedule. Each Night the crew can visit one program. Both players score after the Night ends. When either score reaches 10 at that check, the higher total wins. A match also ends after the tenth Night. Equal totals draw.\n\nFor your first game open **00 Start Here** in the r13 play kit. Read the Table sheet together and your own seat sheet privately. "
              r"For an ordinary match, start at [setup](#rule-setup), p. \pageref{rule-setup}. During play, find a card in the [name index](#by-name), p. \pageref{by-name}, "
              r"or look up a disputed term in the [glossary](#glossary-and-table-index), p. \pageref{glossary-and-table-index}. "
              "Each diagram and example starts from its own position. Reset the board when an example tells you to.\n\n")
    subtitle = "Comprehensive Rulebook"
    front = front.replace("At the far end of the main street", study(art, "08-behind-the-dryers",
        "Bellweather’s old cable counter is a laundromat now.") + "At the far end of the main street")
    front = front.replace("Across town the town library", study(art, "01-the-last-clean-copy",
        "Two reels carry the same label at the library.") + "Across town the town library")
    guide = guide.replace("## The last cue", study(art, "10-spares-on-the-counter",
        "Viewers leave spares on the public counter. Either desk can collect them.") + "## The last cue")
    rulings = rulings.replace("## The call dispatch can count", "## The call dispatch can count\n" +
        study(art, "09-the-request-count", "Dispatch records the request. The check mark gives no passenger’s name."))
    front = front.replace("## The station and the town", CUT + "## The station and the town", 1)
    opener += ("In the [program reference](#P01), each panel shares a page with three possible endings. "
               "Use the one that fits how the Night played out. A program airs when it is due on its final panel. "
               "An opening shows what is already in motion. The dial tells you when the deadline falls. An unattended program can still be running tomorrow.\n\n")
    return "".join([
        raw(rf"\DeskCover{{{art / 'plate-000.jpg'}}}{{{subtitle}}}"),
        contents(),
        section("BELLWEATHER", opener + front, new_page=False),
        section("RULES OF PLAY", "# Rules of play\n\nA match lasts up to ten cycles. Each cycle has five phases. Both players receive income at Dawn. From the second Dawn onward, programs also advance. During Day the players take turns preparing. At Dusk the crew chooses whether to go out and who will go. At Night the crew can attempt one program. At Sign-Off both seats settle departures and score.\n\n" + basic + CUT + lookup),
        section("AT THE BOARD", guide),
        section("RULES DESK", desk),
        section("RULINGS", rulings + CUT + examples),
        section("GLOSSARY", glossary),
        section("CARD REFERENCE", programme_layout(ref, art)),
        section("TABLE REFERENCE", raw(r"\begingroup\setlength{\parskip}{.28em}") +
                table_reference + raw(r"\endgroup")),
        section("CREDITS", credits()),
    ])


def quick():
    return re.sub(r"^---.*?---\s*","",doc(PACK,"quick-reference"),flags=re.S)


def how_to_play(art):
    """One booklet for a first game: the guided first Night, its four sheets and the table reference.

    A derived book. It restates the Rulebook and says on its cover which revision it was built from.
    """
    # The linked sheets are bound in below, so their links become plain words.
    guide = re.sub(r"\[([^\]]+)\]\([^)]+\.md\)", r"\1", doc(HERE, "learn-to-play"))
    note = (rf"Built from the TOWS Comprehensive Rulebook {REVISION}, {ISSUED}. "
            r"This booklet adds no rules.\\Where the two differ, the Rulebook is right.")
    order = ("**In this booklet.** Learn to play walks two people through one Night. "
             "The four sheets it asks for follow it. The Table sheet is shared. The Crew sheet and the World sheet are "
             "private to their seats, so each starts on its own page. Leave the results sheet, After the sign-off, "
             "unread until you have played. The table reference at the back is for ordinary matches.\n\n")
    first = GAME / "first-broadcast"
    parts = [order + guide, *(doc(first, key) for key in ("table", "crew", "world", "results")), quick()]
    title = raw(r"\hypersetup{pdftitle={The One Who Stayed: How to Play}}")
    return title + cover(art, "How to Play", note) + CUT.join(parts) + "\n"


def credits():
    return """# Credits and edition record

The Bellweather illustration studies and program endings were developed for The One Who Stayed project. The studies use OpenAI image generation from original scene briefs, 25–26 November 2026 (CC BY 4.0).

The One Who Stayed project • illustrated edition r13, release candidate 1 • 27 November 2026. *The One Who Stayed*, by The One Who Stayed project. [Original source](https://github.com/tachyon-beep/ml_card_game). [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). When sharing, credit the project, include the source and license links, and indicate any changes. Retain notices of earlier changes. This edition applies CC BY 4.0 to copyrightable Bellweather theme material. Earlier CC0 1.0 dedications continue to apply to the material they covered, including the four concept paintings and the quoted cover invitation. The annotated ordinary-deal analysis uses CC BY 4.0. Neutral data uses CC0, build code uses MIT and embedded fonts carry their own notices.

Release candidate 1 of r13 adds the prelude, Before the Schedule; Jo’s farewell as P10; desks printed on programs; one-turn Fatigue; printed effort 3 with no Regroup or signal reserve; face-up specialists; point tokens on each program; the card keywords Advance and Rewind, Home, Familiar and Please Stand By; and the TOWS names for shared engine terms (among them Listings, Take, Ratings, Sign-Off, Airs, Talked Over and Clear Out). Each change was solver-checked; the combined package had one solver pass before release. Human playtests are pending. This edition was produced with AI assistance. The cover, Lantern Room, Garnet Crossing and Morrow Flat are project concept paintings from *The One Who Stayed*, illustrated concept bible v2.1, pages 1, 6, 16 and 18. The current Morrow Flat painting adapts the original to place the copper mine beyond the ridge (The One Who Stayed project, CC BY 4.0). The cover invitation is from page 3 of that bible. The lines in the attempt cue sheet are illustrative table talk written for this edition.

This release brings together the ordinary playtest rules, seven worked calls from the six-cycle deal, arranged timing rulings, the full card directory, a guided first Night and print components. The four featured first-night outcomes are scripted checks. The six-cycle deal was played by one reviewer with both hands visible. Later private-hand agent playtests used the revised table sheets. Human teaching and physical print tests are pending.
"""


def render(src, path, paper, work, small=False, illustrated=False):
    md = work / (path.stem+".md")
    md.write_text(src)
    header = HERE/"illustrated-rules.tex" if illustrated else work/"header.tex"
    geometry = "hmargin=21mm,top=23mm,bottom=21mm" if illustrated else (
        "margin=14mm" if small else "margin=19mm")
    mainfont = "DejaVu Serif" if illustrated else "DejaVu Sans"
    arguments = ["pandoc",str(md),"--pdf-engine=xelatex","-H",str(header),"-V",
                 f"papersize:{paper}","-V","geometry:"+geometry,
                 "-V","fontsize=10pt",f"-Vmainfont={mainfont}","-V","sansfont=DejaVu Sans",
                 "-V","monofont=DejaVu Sans Mono","-o",str(path)]
    if illustrated:
        arguments.extend(["-H", str(HERE/"teaching-diagrams.tex"), "--lua-filter",str(HERE/"illustrated-rules.lua")])
    subprocess.run(arguments,check=True,stdout=subprocess.DEVNULL)


def framed(inside, height=78, width=57):
    return rf"\fitcard{{{height}mm}}{{{width}mm}}{{" + inside + "}"


def label(text):
    return r"{\footnotesize\bfseries\color{station}"+cards.tex(text)+r"}\par\smallskip "


def faces():
    result=[]
    fiction = refs.profile_fiction()
    directory = doc(PACK,"directory")
    for group in directory.split("\n## ")[1:]:
        heading = group.splitlines()[0]
        table = refs.rows(group)
        for row in table[2:]:
            values = [r"\textbf{"+cards.tex(k)+".} "+cards.tex(v) for k,v in refs.power_fields(heading,table[0],row)]
            ident = row[0].split()[0]
            if ident in fiction:
                values.append(r"\footnotesize\itshape " + cards.tex(fiction[ident]))
            result.append(framed(label("CHANNEL 47 / "+heading.upper())+r"\large\bfseries "+cards.tex(row[0])+
                                 r"\par\medskip\normalfont\sffamily\small "+r"\par\smallskip ".join(values)))
    return cards.sheets(result,3,3)


def slips():
    blocks=doc(PACK,"programmes").split("\n## ")[1:]
    labels=[]
    for block in blocks:
        title=block.splitlines()[0]
        tier=re.search(r"\*\*(Minor|Major)\.",block)[1]
        labels.append(framed(label("CHANNEL 47 / PROGRAM")+r"\large\bfseries "+cards.tex(title)+r"\par\medskip\normalfont "+tier,35))
    return cards.sheets(labels,3,6)


def cut_pdf(body, path, paper, work):
    hdr=cards.HEADER.replace("a4paper",paper+"paper").replace("margin=10mm","margin=8mm").replace(
        r"\begin{document}",r"\usepackage{xcolor}\definecolor{station}{HTML}{194C50}\begin{document}")
    src=work/(path.stem+".tex")
    src.write_text(hdr+body+"\n\\end{document}")
    subprocess.run(["xelatex","-halt-on-error","-interaction=batchmode",src.name],cwd=work,check=True,stdout=subprocess.DEVNULL)
    log=src.with_suffix(".log").read_text()
    if "Overfull" in log or "Missing character:" in log:
        raise ValueError("Layout error in "+path.name+": "+" ".join(l for l in log.splitlines() if "Overfull" in l or "Missing character:" in l))
    shutil.copyfile(src.with_suffix(".pdf"),path)


def tokens():
    ledger = r"""\section*{Channel 47 / night ledger}
\textbf{Edition r13}\quad Crew player: \hrulefill\quad World player: \hrulefill\par\bigskip
\small Mark points on the score track as they happen and check for 10 at the end of each Sign-Off. Each live program carries its airing award as point tokens, one marked as its Ratings token: a paid Ratings moves that token to the World, and an airing scores what is left.\par\bigskip
\begingroup\setlength{\tabcolsep}{3pt}
\begin{tabularx}{\linewidth}{r|X|c|c|p{36mm}|c|c|c|c}
Cycle & Target / outcome & \shortstack{Crew\\award} & \shortstack{Airing\\points} & Zero-point airings (names or IDs) & Ratings & \shortstack{Other\\World} & \shortstack{Crew\\total} & \shortstack{World\\total}\\\hline
""" + "\n".join(str(i)+r" & & & & & & & & \\[3mm]\hline" for i in range(1,11))+r"""\end{tabularx}\endgroup
\par\medskip\textbf{Sign-Off.} Keep the live programs in one row, oldest on the left; new programs enter on the right and the row closes up when one leaves. Sweep left to right for steps 2--5.\par\smallskip
Still live after departures: \rule{11mm}{.4pt}\qquad Step 6 bumps, if any (IDs): \hrulefill\par
\section*{Tonight's job}
Program \hrulefill\qquad Dial \hrulefill\qquad Placed Plans \hrulefill\par\medskip
Party \hrulefill\par\medskip
\textbf{Ready kit} \hrulefill\qquad \textbf{Used this Night} \hrulefill\par
Use the kit mat on page 2 for cards or numbered markers.\par\medskip
Cues spent: \quad 1 \quad 2 \quad 3 \quad 4 \quad 5 \quad 6 \qquad Responses spent: \quad 1 \quad 2 \quad 3\par\medskip
Stage: Approach / Undertaking / Securing \qquad Conceded clauses so far: \hrulefill\par\medskip
\textbf{Take or anchor.} Route / anchor \hrulefill\quad Leader \hrulefill\par
Name one leader and reserve 1 effort before World acts. Keep that leader for the attempt. After any local Notes, World intervenes or passes. \textbf{World Plan from hand:} pay printed cost + 1 Supply (Costly 1), once per Night. A prepared Plan here costs 0 to invoke. Crew then plays one matching Reply or passes. Apply surviving effects, then allocate. \textbf{One capability per source per attempt.} For each contributing friend, tool, helper or Reply, choose one capability and match it to one clause. Several sources can add to the same clause. \textbf{Retry:} reread the printed route at the current dial. Reapply ongoing effects; changes limited to the previous attempt have expired.\par\medskip
Crew Supplies \hrulefill\quad World Supplies \hrulefill\par\medskip
Day actions left: crew \hrulefill\quad World \hrulefill\quad Steer used? \hrulefill\par\medskip
\textbf{At home.} Holdings \fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}} \quad Waiting helpers \fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}} \quad Carried tonight \fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}. Mark each Club Volunteer’s chosen capability.\par\medskip
\textbf{In each zone.} One fixture, one holding, four shared support places. Mark strain, use and Drive separately.\par\medskip
\textbf{Standby / unbound.} Keep World permanents on standby face up; record unbound prepaid slips and any known identities.\par\medskip
What changed for morning? \hrulefill
"""
    mat = r"""\section*{Channel 47 / crew kit mat}
Keep this sheet beside the active program. At Dusk, put up to two carried tools or helpers in Ready.
Move a piece when you allocate its contribution. You can use a numbered marker in place of a card.\par\medskip
"""
    for title, hint in [
        ("Ready", "Available to allocate this Night."),
        ("Used this Night", "Leave the piece here through retries, even if the check failed or its contribution was talked over."),
    ]:
        mat += framed(label(title) + r"\small " + hint, height=96, width=180) + r"\par\medskip "
    mat += r"At attempt close remove consumed Once Only pieces. At Night end resolve the outcome before returning surviving kit."
    marks=[]
    for title,count in [("Support / token",16),("Crew Plan",3),("World Plan",3),("Dial",7),("Notes",10),
                        ("Ratings token",6),("Point",12),("Seal / stage / route",9),("Use / Drive",12),("Strain",6),
                        ("Fatigue",6),("Effort",6),("Other / Away",6)]:
        for i in range(1,count+1):
            content = label(title)+str(i)+r"\quad\hrulefill"
            marks.append(framed(content,12,40))
    private=[framed(label("FOLD / PRIVATE IDENTITY")+r"Piece no. \hrulefill\par ID \hrulefill",19,56) for _ in range(18)]
    return ledger+r"\newpage "+mat+r"\newpage "+cards.sheets(marks,4,13)+r"\newpage "+cards.sheets(private,3,6)


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def make(paper, display, art, work, manuscript):
    work.mkdir()
    kit=work/"kit"; kit.mkdir()
    (work/"header.tex").write_text(HEADER)
    render(doc(HERE,"start"),kit/"00-Start-here.pdf",paper,work)
    render(cover(art,"Learn to play")+kit_links(doc(HERE,"learn-to-play")),kit/"01-Learn-to-Play.pdf",paper,work)
    crew,world=cards.deck_pages()
    for body,name in [(crew,"02-Crew-deck"),(world,"03-World-deck"),(slips(),"04-Programme-draw-slips"),
                      (cards.programme_pages().replace("[128mm]","[124mm]"),"05-Programme-panels"),
                      (cards.opener_pages().replace("{128mm}","{124mm}"),"05b-Prelude-cards"),
                      (faces(),"06-Station-pieces"),(tokens(),"07-Tokens-and-ledger")]:
        cut_pdf(body,kit/(name+".pdf"),paper,work)
    render(quick(),kit/"08-Quick-reference.pdf",paper,work,small=True)
    render(manuscript,kit/"09-Illustrated-rules.pdf",paper,work,illustrated=True)
    first=kit/"First Night";first.mkdir()
    for key,target in [("table","Table"),("crew","Crew"),("world","World"),("results","Outcomes")]:
        render(doc(GAME/"first-broadcast",key),first/(target+".pdf"),paper,work,small=True)
    test = kit / "Unaided session"
    test.mkdir()
    for source, title in [("session","01-Session-instructions"), ("response","02-Player-record")]:
        render(doc(HERE,source),test/(title+".pdf"),paper,work,small=True)
    shutil.copyfile(FONT_NOTICE,kit/"Font-notices.txt")
    (kit/"Credits.txt").write_text(credits().replace("# ","")+"\n")
    entries=sorted(p for p in kit.rglob("*") if p.is_file())
    (kit/"SHA256SUMS.txt").write_text("".join(checksum(p)+"  "+p.relative_to(kit).as_posix()+"\n" for p in entries))
    archive=OUT/f"{PRINT_KIT}-{display}.zip"
    with ZipFile(archive,"w",ZIP_DEFLATED) as z:
        for path in [*entries,kit/"SHA256SUMS.txt"]:
            z.write(path,path.relative_to(kit))
    # The A4 copy is the intermediate proof the master manual is imported from; Letter is published as typeset here.
    shutil.copyfile(kit/"09-Illustrated-rules.pdf",OUT/f"{RULEBOOK}-{display}.pdf")
    if display == "A4":
        render(how_to_play(art),OUT/HOW_TO_PLAY,paper,work,small=True)
        refs.render(refs.card_reference(),"card-reference",work,publish=False)
        shutil.copyfile(work/"card-reference.pdf",OUT/CARD_REFERENCE)


def main():
    if sys.argv[1:] not in ([], ["--lore-review-a4"], ["--review-a4"]):
        raise SystemExit("Usage: build_kit.py")
    OUT.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as td:
        work=Path(td)
        subprocess.run(["pdfimages","-j",str(REPO/"externalities/the-one-who-stayed-concept-bible-v2.1.pdf"),str(work/"plate")],check=True)
        assert all(checksum(work/f"plate-{i:03}.jpg")==value for i,value in ART.items())
        manuscript = source_manual(work)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[pool.submit(make,paper,display,work,work/display,manuscript) for paper,display in [("a4","A4"),("letter","Letter")]]
            for job in futures: job.result()
    files=sorted([*OUT.glob("*.pdf"), *OUT.glob(PRINT_KIT+"*.zip")])
    (OUT/"SHA256SUMS.txt").write_text("".join(checksum(p)+"  "+p.name+"\n" for p in files))


if __name__=="__main__":
    main()
