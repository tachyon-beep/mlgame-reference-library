"""Build the local screenshot gallery from the replay renderer's receipts."""

from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECTIONS = (
    (
        "d23-",
        "Sol and Terra",
        "Seat-swapped D23 pilot games, captured from their completed model-played replays.",
    ),
    (
        "ordinary-",
        "Ordinary deals",
        "Four unfiltered deals played by independently authored Alice and Wonderland policies.",
    ),
    (
        "combined-",
        "Directed card experiments",
        "Two selected deals exercise Overruled!, the Ribbon and the D09 Kitchen reward.",
    ),
)
CAPTIONS = {
    (
        "d23-03",
        278,
    ): "Terra can choose The Lobster Quadrille at row I. She visits D10 instead and finishes clean.",
    (
        "combined-967",
        39,
    ): "Polite Alice can spend 1 Comfit to cancel Overruled! with Stuff and Nonsense!",
    ("combined-967", 40): "The Record after Alice played the discounted cancellation.",
    ("combined-708", 41): "The Record after uncancelled Overruled! ended the Try.",
    (
        "combined-708",
        73,
    ): "Wonderland chooses where to put the Kitchen earned from D09.",
    (
        "ordinary-2",
        28,
    ): "Alice’s first Door choice, with The Fish-Footman’s Letter available.",
    ("ordinary-4", 111): "Alice can set out the Ribbon on Curious Alice.",
    ("ordinary-4", 134): "The Ribbon discounts A Little Courage on the final stage.",
}


def build():
    parts = [
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sentence First · Game screenshots</title><style>
*{box-sizing:border-box}body{max-width:78rem;margin:auto;padding:2rem clamp(1rem,4vw,4rem);background:#fff;color:#282228;font:1rem/1.5 system-ui,sans-serif}h1,h2,h3{font-family:Georgia,serif;color:#542636}h1{font-size:clamp(2.3rem,5vw,4rem);border-block-end:4px double;padding-bottom:.25em;margin:0}h2{margin-top:2em}a{color:#782d49}article{border-top:1px solid #b9acae;margin-top:1.4rem}h3{margin-bottom:.15rem}article>p{margin-top:0}.frames{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,17rem),1fr));gap:1rem}figure{margin:0}figure img{display:block;width:100%;height:auto;border:1px solid #c9bdc1}figcaption{padding:.4em 0 1em;line-height:1.35}a:focus-visible{outline:3px solid #234b73}</style>
<main><h1>Sentence First</h1><p>Game screenshots reconstructed in Chromium from verified replays. Open a frame for its full-size seat view. The revision identifies the decision in the match record.</p>"""
    ]
    for prefix, title, description in SECTIONS:
        receipts = sorted(HERE.glob(prefix + "*/screenshots.json"))
        if not receipts:
            continue
        parts.append(f"<section><h2>{title}</h2><p>{description}</p>")
        for path in receipts:
            run = json.loads(path.read_text())
            slug = path.parent.name
            number = slug.split("-")[-1]
            label = (
                "Pilot game "
                if prefix == "d23-"
                else "Deal "
                if prefix == "ordinary-"
                else "Seed "
            ) + number
            if "players" in run:
                label += " · " + " / ".join(
                    run["players"][seat].split("-")[-1].title() + " as " + seat.title()
                    for seat in ("alice", "wonderland")
                )
                label += f" · Deal {run['block']}, " + (
                    "Lessons 1 candidate"
                    if run["alice"].endswith("1258Z")
                    else "control"
                )
            parts.append(
                f'<article><h3>{label}</h3><p>Alice {run["scores"]["alice"]} · Wonderland {run["scores"]["wonderland"]} · <a href="{slug}/screenshots.json">Frame record</a></p><div class="frames">'
            )
            for frame in run["frames"]:
                image = f"{slug}/{frame['file']}"
                note = CAPTIONS.get((slug, frame["revision"]))
                if not note:
                    if frame["revision"] == run.get("d23_offer_revision"):
                        note = "The Lobster Quadrille is open at row I. Alice chooses another Door."
                    else:
                        note = {
                            "commit": "Alice chooses a Door and a visiting party.",
                            "visit_objection": "Wonderland can object to the announced route.",
                            "ended": "The game has ended. The table shows the final score.",
                        }.get(
                            frame["phase"],
                            frame["phase"].replace("_", " ").capitalize(),
                        )
                text = (
                    f"{frame['seat'].title()} · Revision {frame['revision']} · {note}"
                )
                parts.append(
                    f'<figure><a href="{image}"><img loading="lazy" width="1440" height="1000" src="{image}" alt="{escape(text)}"></a><figcaption>{escape(text)}</figcaption></figure>'
                )
            parts.append("</div></article>")
        parts.append("</section>")
    (HERE / "index.html").write_text("\n".join(parts + ["</main></html>\n"]))


if __name__ == "__main__":
    build()
