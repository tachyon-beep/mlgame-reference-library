"""Project only reviewed reader-facing prose and item labels. Never edit the canonical rule."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
# The registry uses explicit page references, short pNNN pointers, indexed hire
# profiles and commercial offering/party numbers. Mechanical numeric values stay in place.
LOCATOR = re.compile(
    r"\bpages?\b|\bpp?\.?\s*\d|\b[1-4]\d{2}/\d{2}\b|"
    r"\brosters?[, ]+\d{2,3}\b|\bdelegation \d{3}\b|"
    r"\b(?:offerings?|party|groups?)\s+(?:28[3-8]|29[0-4])\b", re.I)
PROSE = ("label", "timing", "conditions", "choice", "check", "effect", "exceptions")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ReaderProjection:
    def __init__(self):
        self.phrases = [line.split("\t") for line in (HERE / "reader-phrases.tsv").read_text(encoding="utf-8").splitlines()]
        self.labels = json.loads((HERE / "reader-item-labels.json").read_text(encoding="utf-8"))
        self.edits = []
        self.label_hits = Counter()

    def prose(self, key, field, text):
        if not isinstance(text, str) or not LOCATOR.search(text):
            return text
        rendered = text
        for original, replacement in self.phrases:
            rendered = rendered.replace(original, replacement)
        if LOCATOR.search(rendered):
            raise ValueError(f"Unreviewed reader locator in {key}.{field}")
        self.edits.append([key, field, digest(text), digest(rendered)])
        return rendered

    def apply(self, entry):
        for field in PROSE:
            value = entry[field]
            if isinstance(value, list):
                entry[field] = [self.prose(entry["id"], f"{field}[{i}]", text) for i, text in enumerate(value)]
            else:
                entry[field] = self.prose(entry["id"], field, value)
        for offer in entry.get("table", {}).get("offers", []):
            if isinstance(offer, dict) and isinstance(offer.get("item"), str):
                fingerprint = digest(offer["item"])
                if fingerprint in self.labels:
                    self.label_hits[fingerprint] += 1
                    offer["item"] = self.labels[fingerprint]
        return entry

    def wording_digest(self):
        return digest(json.dumps(sorted(self.edits), ensure_ascii=False, separators=(",", ":")))

    def validate(self):
        if self.label_hits != Counter({key: 1 for key in self.labels}):
            raise ValueError("The reviewed item labels no longer match their expected cells")
        if self.wording_digest() != (HERE / "approved-reader-wording.sha256").read_text().strip():
            raise ValueError("Reader wording has changed. Review the affected source and projected fields.")
