# SPDX-License-Identifier: MIT
"""Build the A4 desk-playtest packet from its Markdown sources (Pandoc and XeLaTeX)."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from references import banded_rows, deck_power_text, profile_fiction, build_references, public_programme_text, route_names, supply_cost

ROOT = Path(__file__).resolve().parent
HEADER = r"""\documentclass[10pt]{article}
\usepackage[a4paper,margin=10mm]{geometry}
\usepackage{fontspec,tabularx,array,graphicx}\usepackage[normalem]{ulem}
\setsansfont{DejaVu Sans}
\renewcommand{\familydefault}{\sfdefault}
\pagestyle{empty}\setlength{\parindent}{0pt}\setlength{\fboxsep}{2mm}
\newsavebox{\cardcontents}
\newcommand{\fitcard}[3]{%
  \sbox{\cardcontents}{\begin{minipage}[t]{#2}\raggedright #3\end{minipage}}%
  \fbox{\begin{minipage}[t][#1][t]{#2}%
    \ifdim\dimexpr\ht\cardcontents+\dp\cardcontents\relax>#1\relax
      \resizebox*{!}{#1}{\usebox{\cardcontents}}%
    \else\usebox{\cardcontents}\fi
  \end{minipage}}}
\begin{document}
"""


def tex(value):
    replacements = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "$": r"\$"}
    return "".join(replacements.get(char, char) for char in value.replace("**", ""))


def sheets(cards, across, down):
    pages = []
    per_page = across * down
    for start in range(0, len(cards), per_page):
        page = cards[start:start + per_page]
        rows = [r"\noindent " + "%\n".join(page[i:i + across]) + r"\par\nointerlineskip"
                for i in range(0, len(page), across)]
        pages.append("\n".join(rows))
    return "\n\\newpage\n".join(pages)


def deck_pages():
    fiction = profile_fiction()
    powers = deck_power_text((ROOT / "directory.md").read_text())
    decks = {"C": [], "W": []}
    for line in (ROOT / "decks.md").read_text().splitlines():
        if not re.match(r"\| [CW]\d\d \|", line):
            continue
        ident, name, count, cost, effect = [s.strip() for s in line.strip("|").split("|")]
        side = "CREW" if ident[0] == "C" else "WORLD"
        if effect.startswith("Fixture."):
            effect = powers[ident]
        card = (r"\fitcard{82mm}{57mm}{"
                + rf"\small {side} · {ident}\hfill {supply_cost(cost)}\par\medskip "
                + rf"\large\textbf{{{tex(name)}}}\par\medskip\normalsize {tex(effect)}"
                + r"\par\smallskip\footnotesize\itshape " + tex(fiction[ident])
                + "}")
        decks[ident[0]].extend([card] * int(count))
    assert [len(d) for d in decks.values()] == [40, 40]
    return [sheets(cards, 3, 3) for cards in decks.values()]


def programme_pages():
    cards = []
    blocks = re.split(r"(?m)^## ", (ROOT / "programmes.md").read_text())[1:]
    for block in blocks:
        title, _, body = block.partition("\n")
        lines = [line for line in body.splitlines() if line.strip()]
        description = [line for line in lines if not line.startswith(("|", "**Routes:**"))]
        names = route_names(body)
        heads = " & ".join(
            r"\shortstack[l]{" + stage + "".join(r"\\ {\scriptsize\itshape " + letter + r"\enspace " + tex(text) + "}"
                                                 for letter, text in names[stage].items()) + "}"
            for stage in ("Approach", "Undertaking", "Securing"))
        table = []
        effects = []
        for label, stages, _ in banded_rows(body):
            cells = [tex(label)]
            for parts in stages:
                routes = []
                for prefix, clauses, closed in parts:
                    text = tex(prefix.replace("◆ ", "★")) + " + ".join(
                        (r"\textbf{" + tex(c) + "}") if risen else tex(c) for c, risen in clauses)
                    for name, short in {"Wiring":"Wi", "Signal":"Si", "Hands":"Ha", "Privacy":"Pr",
                                        "Memory":"Me", "Voice":"Vo"}.items():
                        text = text.replace(name + " ", short)
                    routes.append(r"\sout{" + text + "}" if closed else text)
                cells.append(r"\shortstack[l]{" + r"\\".join(routes) + "}")
            table.append(" & ".join(cells) + r" \\ \hline")
        for line in lines:
            if not re.match(r"\| [IV]+[ (]", line):
                continue
            dial, *routes, effect = [s.strip() for s in line.strip("|").split("|")]
            if effect != "—":
                effects.append(r"\textbf{" + dial.split()[0] + ".} " + tex(effect))
        assert table, title
        card = (r"\fbox{\begin{minipage}[t][128mm][t]{183mm}\raggedright "
                + r"\large\textbf{" + tex(title) + r"}\par\smallskip\small "
                + r"\par\smallskip ".join(tex(public_programme_text(t)) for t in description)
                + r"\par\smallskip\begin{tabularx}{\linewidth}{lXXX} Dial & " + heads + r" \\ \hline "
                + "\n".join(table) + r"\end{tabularx}\par\smallskip "
                + r"\par ".join(effects) + r"\par\smallskip\footnotesize\textbf{Room here.} Fixture \fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}} \quad Holding \fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}} \quad Support \fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}}\fbox{\rule{0pt}{1.5mm}\hspace{1.5mm}} \quad (specialists and local helpers share support)"
                + r"\par\smallskip\footnotesize ★ Hard route. Struck through = closed unless opened by a seal. Positions that ask the same share a row; bold = rose since the row above. Wi Wiring · Pr Privacy · Vo Voice · Ha Hands · Me Memory · Si Signal.\end{minipage}}")
        cards.append(card)
    assert len(cards) == 30
    return sheets(cards, 1, 2)


def opener_pages():
    """The prelude: O0 is read aloud; O1-O3 use two dial rows and are never tight."""
    cards = []
    text = (ROOT / "prelude.md").read_text().split("\n## Design record")[0]
    for block in re.split(r"(?m)^## (?=O\d )", text)[1:]:
        title, _, body = block.partition("\n")
        lines = [line for line in body.splitlines() if line.strip()]
        rows = []
        for line in lines:
            if not re.match(r"\| I+ \|", line):
                continue
            dial, *routes = [s.strip() for s in line.strip("|").split("|")]
            cells = [dial]
            for route in routes:
                route = route.replace(" AND ", " + ")
                for label, short in {"Wiring":"Wi", "Signal":"Si", "Hands":"Ha", "Privacy":"Pr",
                                     "Memory":"Me", "Voice":"Vo"}.items():
                    route = route.replace(label + " ", short)
                cells.append(r"\shortstack[l]{\rule{0pt}{2.8ex}" + tex(route).replace("<br>", r"\\") + "}")
            rows.append(" & ".join(cells) + r" \\ \hline")
        prose = []
        for line in lines:
            if line.startswith("|"):
                if rows and line.startswith("| Position"):
                    heads = [tex(h.strip()) for h in line.strip("|").split("|")]
                    prose.append(r"\begin{tabularx}{\linewidth}{lXXX} " + " & ".join(heads) + r" \\ \hline "
                                 + "\n".join(rows) + r"\end{tabularx}")
                continue
            line = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", line)
            line = re.sub(r"\*(.+?)\*", r"\\textit{\1}", line)
            prose.append(tex(line))
        assert len(rows) == (0 if title.startswith("O0") else 2), title
        cards.append(r"\fitcard{128mm}{183mm}{\large\textbf{" + tex(title) + r"}\par\smallskip\small "
                     + r"\par\smallskip ".join(prose)
                     + r"\par\smallskip\footnotesize Prelude card. Never tight, no Ratings, no points. "
                     r"Wi Wiring · Pr Privacy · Vo Voice · Ha Hands · Me Memory · Si Signal.}")
    assert len(cards) == 4
    return sheets(cards, 1, 2)


def build():
    with TemporaryDirectory() as work:
        out = Path(work)
        (out / "cards.tex").write_text(HEADER + "\n\\newpage\n".join([*deck_pages(), programme_pages(), opener_pages()]) + "\n\\end{document}")
        subprocess.run(["xelatex", "-halt-on-error", "-interaction=batchmode", "cards.tex"], cwd=out, check=True)
        log = (out / "cards.log").read_text()
        if "Overfull" in log or "Missing character:" in log:
            raise ValueError("\n".join(l for l in log.splitlines() if "Overfull" in l or "Missing character:" in l))
        (ROOT / "cards.pdf").write_bytes((out / "cards.pdf").read_bytes())
        build_references(out)


if __name__ == "__main__":
    build()
