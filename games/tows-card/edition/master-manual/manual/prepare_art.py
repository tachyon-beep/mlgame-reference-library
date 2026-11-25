"""Generate the design system's screen-size plates from the print edition's art register."""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory

from PIL import Image

MANUAL = Path(__file__).resolve().parent
sys.path.insert(0, str(MANUAL.parents[1]))
from publish import art_entries


def main():
    catalogue = json.loads((MANUAL / "book.json").read_text())["plates"]
    target = MANUAL / "plates"
    target.mkdir(exist_ok=True)
    with TemporaryDirectory() as directory:
        entries = list(art_entries(Path(directory)))
        if len(entries) != len(catalogue):
            raise ValueError("Update the master manual plate register for the current art library")
        for number, (title, source, credit, licence) in enumerate(entries, 1):
            record = catalogue[str(number)]
            expected = (title, credit, licence + (" 1.0" if licence == "CC0" else " 4.0"))
            if (record["title"], record["source"], record["licence"]) != expected:
                raise ValueError(f"Art credit or title differs for plate {number}: {expected}")
            with Image.open(source) as master:
                artwork = master.convert("RGB")
                artwork.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
                artwork.save(target / f"plate-{number:02}.jpg", quality=86, optimize=True)


if __name__ == "__main__":
    main()
