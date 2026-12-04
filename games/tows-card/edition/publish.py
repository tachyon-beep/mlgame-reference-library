# SPDX-License-Identifier: MIT
"""Publish the Bellweather art library, Card Game Setting Guide and print kits."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

import build_kit as kit

ART_LIBRARY = f"{kit.ID}-art-library.pdf"


def art_entries(work):
    bible = kit.GAME / "externalities/the-one-who-stayed-concept-bible-v2.1.pdf"
    subprocess.run(["pdfimages", "-j", str(bible), str(work / "plate")], check=True)
    plates = {kit.checksum(p): p for p in work.glob("plate-*.jpg")}
    register = (kit.HERE / "assets.md").read_text()
    for title, page, digest in re.findall(
        r"^\| (.*?) \| (\d+) / \d+ \| [^|]+ \| ([a-f0-9]{64}) \|", register, re.M
    ):
        if title == "Morrow Flat street":
            yield title, kit.MORROW_FLAT, "Adapted from concept bible v2.1, p. 18", "CC BY"
        else:
            yield title.replace("Cover, set", "Set"), plates[digest], f"Concept bible v2.1, p. {page}", "CC0"
    for book in sorted((kit.HERE / "art").glob("*/README.md")):
        for title, filename in re.findall(r"^\| \[(.*?)\]\(([^)]+\.png)\)", book.read_text(), re.M):
            yield title, book.parent / filename, "Bellweather study " + filename[:2], "CC BY"


def art_library(work):
    entries = list(art_entries(work))
    pages = []
    for number, (title, source, credit, licence) in enumerate(entries, 1):
        image_name = f"study-{number}.jpg"
        with Image.open(source) as painting:
            width, height = (842, 595) if painting.width > painting.height else (595, 842)
            if source.suffix == ".jpg":
                shutil.copyfile(source, work / image_name)
            else:
                painting.convert("RGB").save(work / image_name, quality=94, subsampling=0, optimize=True)
        if licence == "CC0":
            url, label = "https://creativecommons.org/publicdomain/zero/1.0/", "CC0 1.0"
        else:
            url, label = "https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0"
        pages.append(rf"\painting{{{width}}}{{{height}}}{{{image_name}}}{{{kit.cards.tex(title)}}}"
                     rf"{{{number}}}{{{len(entries)}}}{{{credit}}}{{{url}}}{{{label}}}")
    template = (kit.HERE / "art-library.tex").read_text()
    (work / "book.tex").write_text(template.replace("% PAINTINGS", "\n".join(pages)))
    for _ in range(2):
        subprocess.run(["pdflatex", "-interaction=batchmode", "-halt-on-error", "book.tex"], cwd=work, check=True)
    pdf = work / "book.pdf"
    text = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"]).decode().split("\f")[:-1]
    if len(text) != len(entries) or any(title not in page for (title, *_), page in zip(entries, text)):
        raise ValueError("Art library pages differ from the catalogue")
    shutil.copyfile(pdf, kit.OUT / ART_LIBRARY)


def previews(manual=None):
    for catalogue in sorted((kit.HERE / "art").glob("*/README.md")):
        entries = re.findall(r"^\| \[(.*?)\]\(([^)]+\.png)\)", catalogue.read_text(), re.M)
        sheet = Image.new("RGB", (1480, 1130), "#eee8da")
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.truetype("DejaVuSans.ttf", 19)
        draw.text((28, 16), "Bellweather Basin", font=ImageFont.truetype("DejaVuSans.ttf", 34), fill="#303633")
        for index, (title, filename) in enumerate(entries):
            x, y = 22 + index % 4 * 367, 78 + index // 4 * 350
            with Image.open(catalogue.parent / filename) as image:
                image.thumbnail((340, 268))
                sheet.paste(image, (x + (340 - image.width) // 2, y + (268 - image.height) // 2))
            draw.text((x, y + 279), title, font=font, fill="#303633")
        sheet.save(catalogue.parent / "preview.jpg", quality=89)

    manual = manual or kit.OUT / f"{kit.RULEBOOK}-A4.pdf"
    with TemporaryDirectory() as directory:
        prefix = Path(directory) / "page"
        sheet = Image.new("RGB", (1350, 640), "#eee8da")
        for index, page in enumerate((1, 58, 76)):
            subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile",
                            "-scale-to", "620", "-jpeg", str(manual), str(prefix)], check=True)
            with Image.open(prefix.with_suffix(".jpg")) as image:
                sheet.paste(image, (index * 450 + (450 - image.width) // 2, 10))
        sheet.save(kit.OUT / "illustrated-rules-preview.jpg", quality=89)


LORE_GUIDE = "TOWS-Card-Game-Setting-Guide.pdf"  # as bound in setting-companion/
SETTING_GUIDE = f"{kit.ID}-setting-guide.pdf"  # its published name
# Every book published before the document set was named carried this prefix.
RETIRED = "The-One-Who-Stayed-*"


def publish():
    kit.OUT.mkdir(parents=True, exist_ok=True)
    # The kit folder persists between builds: drop files stamped by an earlier build.
    for old in kit.OUT.glob("tows-card-*"):
        if old.is_file() and not old.name.startswith(kit.ID):
            old.unlink()
    with TemporaryDirectory() as directory:
        work = Path(directory)
        art_library(work)
    # The Card Game Setting Guide is the lead document beside the rulebook. Its PDF is typeset from
    # the Bellweather Basin setting bible and the card-game chapter outside this pipeline. A fresh
    # binding is dropped in setting-companion/ as LORE_GUIDE; otherwise the published copy is reused.
    fresh = kit.HERE / "setting-companion" / LORE_GUIDE
    published = sorted((kit.GAME / "print-and-play").glob("tows-card-*-setting-guide.pdf"))
    source = fresh if fresh.exists() else published[-1]
    for old in kit.OUT.glob("tows-card-*-setting-guide.pdf"):
        old.unlink()
    shutil.copyfile(source, kit.OUT / SETTING_GUIDE)
    (kit.OUT / LORE_GUIDE).unlink(missing_ok=True)
    # The kit folder persists between builds, and the release copies every PDF in
    # it, so remove books published under earlier names.
    (kit.OUT / "TOWS-Setting-Companion.pdf").unlink(missing_ok=True)
    for old in kit.OUT.glob(RETIRED):
        old.unlink()
    subprocess.run([sys.executable, "-B", str(kit.HERE / "build_kit.py")], check=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--inputs"]:
        publish()
    else:
        subprocess.run(["npm", "run", "release"], cwd=kit.HERE / "master-manual", check=True)
