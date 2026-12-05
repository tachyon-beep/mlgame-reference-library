"""Generate the design system's screen-size plates from the print edition's art register."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image

MANUAL = Path(__file__).resolve().parent
sys.path.insert(0, str(MANUAL.parents[1]))
from publish import art_entries


def main():
    build = MANUAL.parent / "build"
    folio, = (build / "kit").glob("*-art-library.pdf")
    subprocess.run(["pdftotext", "-layout", str(folio), str(build / "art.txt")], check=True)
    target = MANUAL / "plates"
    target.mkdir(exist_ok=True)
    with TemporaryDirectory() as directory:
        entries = list(art_entries(Path(directory)))
        for number, (title, source, credit, licence) in enumerate(entries, 1):
            with Image.open(source) as master:
                artwork = master.convert("RGB")
                artwork.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
                artwork.save(target / f"plate-{number:02}.jpg", quality=86, optimize=True)


if __name__ == "__main__":
    main()
