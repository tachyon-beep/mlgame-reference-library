# SPDX-License-Identifier: MIT
"""The identity every TOWS build prints: tows-card-<serial>-<UTC time> (John, 4 December 2026).

The product serial plus the build time stand in for a version. `npm run release` sets
TOWS_STAMP once so every book in a build carries the same identity. Only John cuts a serial.
"""
import os
from datetime import datetime, timezone

SERIAL = "0002"
# The exact parent versions this product is built on (John, 5 December 2026: every
# book cross-references the versions of its parents).
DOCKET_VERSION = "0002.20261205T0415Z"
LORE_VERSION = "0002.20261205T0126Z"
STAMP = os.environ.get("TOWS_STAMP") or datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")
ID = f"tows-card-{SERIAL}-{STAMP}"
_when = datetime.strptime(STAMP, "%Y%m%dT%H%MZ")
ISSUED = f"{_when.day} {_when:%B %Y}"
