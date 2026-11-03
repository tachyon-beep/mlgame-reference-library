#!/usr/bin/env python3
"""RC1.0 data extractor — Part Three card reference -> JSON datasets.

Reads:  manual.md (RC1.0, Part Three `# Part Three: Card Reference` .. `# Timing and edge cases`)
Writes: systems/data/cards.json
        systems/data/situations.json
        systems/rules/card-catalogue.md   (only when systems/data/tools/effects_map.py is present)

Run from the repository root:
    python3 systems/data/tools/extract.py

Design rules:
    * The manual is the single source of truth. This script parses it; it never hard-codes
      card rules text. Only the engine-effect mapping lives in effects_map.py (behaviour layer).
    * IDs are stable kebab-case rules names. If a rules name is shared by two families
      (the three Plan/holding pairs), both ids get the family suffix: `-plan` / `-holding`.
    * Countable items are the RC1.0 components: 6 crew + 40 Troupe deck copies (29 names) +
      40 World deck copies (31 names) + 1 seed power + 30 Situations + 16 specialists +
      28 holdings + 4 token-only power reference cards = 165.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]            # systems/data/tools/extract.py -> repo root
DATA_DIR = ROOT / "systems" / "data"
RULES_DIR = ROOT / "systems" / "rules"

sys.path.insert(0, str(HERE.parent))
try:
    from effects_map import CATALOGUE
except ImportError:  # first run, mapping written afterwards
    CATALOGUE: dict = {}

SECTION_HEADS = [
    "## The decks",
    "## Starting Troupe crew",
    "## Troupe tools",
    "## Troupe Plans",
    "## World powers",
    "## World Plans",
    "## Attached permanent cards",
    "## World specialists",
    "## Holdings",
    "## Situations",
    "## Situations of the factions",
]

CAPABILITIES = ["lockwork", "stealth", "influence", "force", "lore", "magic"]
CAP_NAMES = {
    "Lockwork": "lockwork", "Stealth": "stealth", "Influence": "influence",
    "Force": "force", "Lore": "lore", "Magic": "magic",
}
FACTIONS = [
    "the Lord's Writ", "the River", "Common Opinion", "the Unquiet Dead",
    "the New Mills", "the Fae Queen's Hunt", "the Failing Market", "the Commission",
]
FACTION_SLUG = {
    "the Lord's Writ": "lords-writ", "the River": "river",
    "Common Opinion": "common-opinion", "the Unquiet Dead": "unquiet-dead",
    "the New Mills": "new-mills", "the Fae Queen's Hunt": "fae-queens-hunt",
    "the Failing Market": "failing-market", "the Commission": "commission",
}
FACTION_SLUG_LOWER = {k.lower(): v for k, v in FACTION_SLUG.items()}

FACTION_CANON = {
    "the lord's writ": "The Lord's Writ", "the river": "The River",
    "common opinion": "Common Opinion", "the unquiet dead": "The Unquiet Dead",
    "the new mills": "The New Mills", "the fae queen's hunt": "The Fae Queen's Hunt",
    "the failing market": "The Failing Market", "the commission": "The Commission",
}


def canonical_faction(name: str | None) -> str | None:
    if not name:
        return None
    return FACTION_CANON.get(name.strip().lower(), name.strip())


def faction_slug(name: str | None) -> str | None:
    canon = canonical_faction(name)
    return FACTION_SLUG_LOWER.get(canon.lower()) if canon else None


DOMAINS = {
    "Magic": ["Place", "Beast", "Spirit", "Working"],
    "Faerie": ["Summer", "Winter", "Spring", "Autumn"],
    "Infernal": ["Temptation", "Wrath", "Falsehood"],
    "Divine": ["Sanctity", "Miracle"],
    "Mundane": ["Authority", "Faith", "Trade", "Craft", "Learning", "People", "Crime"],
}
KNOWN_PANEL_KEYWORDS = {"Arcane", "Engineering"}

# ---------------------------------------------------------------- helpers


def load_manual() -> list[str]:
    text = (ROOT / "manual.md").read_text(encoding="utf-8")
    return text.replace("\r\n", "\n").split("\n")


def kebab(name: str) -> str:
    s = name.lower().replace("’", "").replace("'", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def find_line(lines: list[str], startswith: str, start: int = 1) -> int:
    for i in range(start - 1, len(lines)):
        if lines[i].startswith(startswith):
            return i + 1
    raise ValueError(f"line not found: {startswith!r}")


def section_range(lines: list[str], head: str, next_heads: list[str]) -> tuple[int, int]:
    start = find_line(lines, head)
    end = len(lines)
    for h in next_heads:
        try:
            end = min(end, find_line(lines, h, start + 1))
        except ValueError:
            pass
    return start, end


def split_meta(meta: str) -> dict:
    """'Power, cost 2 · controller: World · Relocate 2 · faction: the River · keyword: none'"""
    parts = [p.strip() for p in meta.split(" · ")]
    out: dict = {"raw": meta, "tags": []}
    head = parts[0]
    m = re.match(r"^(Power token only, no card|Power|Plan|Tool|Permanent|Specialist), cost (\d+)$", head)
    if m:
        out["kindLabel"] = m.group(1)
        out["cost"] = int(m.group(2))
    else:
        out["kindLabel"] = head
    for p in parts[1:]:
        if p.startswith("controller:"):
            out["controller"] = p.split(":", 1)[1].strip()
        elif p.startswith("Relocate "):
            out["relocateCost"] = int(p.split()[1])
        elif p.startswith("faction:"):
            out["faction"] = p.split(":", 1)[1].strip()
        elif p.startswith(("keyword:", "keywords:")):
            val = p.split(":", 1)[1].strip()
            out["keywords"] = [] if val == "none" else [x.strip() for x in val.split(",")]
        elif p == "Unique":
            out["unique"] = True
        elif "seed power" in p:
            out["seed"] = True
        else:
            out["tags"].append(p)
    return out


def parse_anchor(text: str) -> list[dict]:
    """'Lockwork 2 AND Lore 1' -> [{capability,level}, ...]"""
    clauses = []
    for part in re.split(r"\s+AND\s+", text.strip()):
        m = re.match(r"([A-Z][a-z]+)\s+(\d)", part.strip())
        if m:
            clauses.append({"capability": CAP_NAMES[m.group(1)], "level": int(m.group(2))})
    return clauses


def parse_contribution(text: str) -> list[dict]:
    """'Stealth 2 OR Lockwork 2' -> options; also 'Lore 1 OR Lockwork 1; choose at final allocation.'"""
    body = text.split(";")[0].strip().rstrip(".")
    options = []
    for part in re.split(r"\s+OR\s+", body):
        m = re.match(r"([A-Z][a-z]+)\s+(\d)", part.strip())
        if m:
            options.append({"capability": CAP_NAMES[m.group(1)], "level": int(m.group(2))})
    return options


def parse_clauses(text: str) -> list[dict]:
    return parse_anchor(text)


def parse_cap_list(text: str) -> list[dict]:
    """'Magic 2, Lore 1' (crew table) or 'Lore 1 OR Lockwork 1' -> capability list."""
    out = []
    for part in re.split(r"\s*(?:,|\bOR\b)\s*", text.strip()):
        m = re.match(r"([A-Z][a-z]+)\s+(\d)", part.strip())
        if m:
            out.append({"capability": CAP_NAMES[m.group(1)], "level": int(m.group(2))})
    return out


def profile_starts(lines: list[str], start: int, end: int) -> list[int]:
    out = []
    for i in range(start - 1, end - 1):
        if re.match(r"^\*\*[^*]+\*\* · \*", lines[i]):
            out.append(i + 1)
    return out


def block_body(lines: list[str], start: int, next_start: int | None, end: int) -> list[str]:
    stop = (next_start - 1) if next_start else end
    body = [ln.rstrip() for ln in lines[start:stop - 1]]
    # strip leading/trailing blank lines and horizontal rules
    while body and (body[0].strip() == "" or body[0].strip() == "---"):
        body.pop(0)
    while body and (body[-1].strip() == "" or body[-1].strip() == "---"):
        body.pop()
    return body


def join_text(body: list[str]) -> str:
    """Join body lines into readable text, keeping paragraph breaks."""
    text = "\n".join(body)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def source(lines: list[str], a: int, b: int) -> dict:
    return {"file": "manual.md", "lines": [a, b], "text": "\n".join(lines[a - 1:b])}


# ---------------------------------------------------------------- parsing: decks / crew / tools


def parse_deck(lines: list[str], header_pat: str) -> list[dict]:
    start = find_line(lines, header_pat)
    rows = []
    for i in range(start + 2, start + 60):
        s = lines[i - 1]
        if not s.startswith("|"):
            break
        cells = [c.strip() for c in s.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0].startswith("---") or cells[0] == "**Total**":
            continue
        rows.append({
            "name": cells[0], "type": cells[1], "cost": int(cells[2]),
            "copies": int(cells[3]), "line": i,
        })
    return rows


def parse_crew(lines: list[str]) -> list[dict]:
    start = find_line(lines, "| Creature | Type |")
    crew = []
    for i in range(start + 2, start + 20):
        s = lines[i - 1]
        if not s.startswith("|"):
            break
        cells = [c.strip() for c in s.strip().strip("|").split("|")]
        if len(cells) != 6 or cells[0].startswith("---"):
            continue
        m = re.match(r"\*\*(.+?)\*\*(?:, (.+))?$", cells[0])
        name, subtitle = m.group(1), m.group(2)
        caps = parse_cap_list(cells[2])
        kw = [] if cells[3] == "none" else [cells[3]]
        crew.append({
            "name": name, "subtitle": subtitle, "creatureType": cells[1].lower(),
            "capabilities": caps, "keywords": kw, "effort": int(cells[4]),
            "anchor": None if cells[5] == "none" else parse_anchor(cells[5]), "line": i,
        })
    return crew


def parse_tools(lines: list[str]) -> list[dict]:
    start = find_line(lines, "| Tool | Cost | Contributes |")
    tools = []
    for i in range(start + 2, start + 20):
        s = lines[i - 1]
        if not s.startswith("|"):
            break
        cells = [c.strip() for c in s.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0].startswith("---"):
            continue
        name = re.sub(r"\*\*", "", cells[0]).strip()
        contribute_text = cells[2]
        m = re.match(r"^(.*?)(?:\.\s*(.*))?$", contribute_text, re.S)
        first = m.group(1)
        extra = (m.group(2) or "").strip()
        tools.append({
            "name": name, "cost": int(cells[1]),
            "contribution": parse_contribution(first),
            "contributionText": first,
            "extraText": extra,
            "line": i,
        })
    return tools


# ---------------------------------------------------------------- parsing: plans


def parse_plan_section(lines: list[str], head: str, next_heads: list[str], family: str) -> list[dict]:
    start, end = section_range(lines, head, next_heads)
    starts = profile_starts(lines, start, end)
    plans = []
    for idx, ps in enumerate(starts):
        m = re.match(r"^\*\*(.+?)\*\* · \*(Plan), cost (\d+)\*$", lines[ps - 1])
        if not m:
            raise ValueError(f"bad plan profile at {ps}: {lines[ps-1]!r}")
        name, cost = m.group(1), int(m.group(3))
        nxt = starts[idx + 1] if idx + 1 < len(starts) else None
        body = block_body(lines, ps, nxt, end)
        window_text = ""
        rest = body
        if body and body[0].startswith("Window: "):
            window_text = body[0][len("Window: "):].strip()
            rest = body[1:]
        body_text = join_text(rest)
        if not body_text and window_text:
            # Some profiles print the whole entry on the Window line (RC1.0: 2 World Plans)
            body_text = window_text
        day_only = window_text.startswith("Day action from hand only")
        if day_only:
            window_kind = "dayOnly"
        elif window_text.startswith("Reply"):
            window_kind = "reply"
        elif window_text.startswith("intervention"):
            window_kind = "intervention"
        else:
            window_kind = "unknown"
        spell = bool(re.search(r"(?:^|\n)Spell\.", body_text))
        plans.append({
            "name": name, "cost": cost, "family": family,
            "window": {"kind": window_kind, "text": window_text, "dayOnly": day_only},
            "bodyText": body_text,
            "spell": spell,
            "notSpell": bool(re.search(r"Not a spell", body_text)),
            "externalSlot": (
                "reserves" if re.search(r"reserves the external slot", body_text)
                else "uses" if re.search(r"[Uu]ses the one external slot", body_text)
                else "none"
            ),
            "line": ps,
            "body": rest,
        })
    return plans


# ---------------------------------------------------------------- parsing: powers


def parse_power_profiles(lines: list[str], start: int, end: int) -> list[dict]:
    starts = []
    for i in range(start - 1, end - 1):
        if re.match(r"^\*\*.+?\*\* · \*Power(?: token only, no card ·|, )", lines[i]):
            starts.append(i + 1)
    powers = []
    for idx, ps in enumerate(starts):
        m = re.match(r"^\*\*(.+?)\*\* · \*(.+)\*$", lines[ps - 1])
        name, meta_raw = m.group(1), m.group(2)
        meta = split_meta(meta_raw)
        token_only = meta["kindLabel"] == "Power token only, no card"
        nxt = starts[idx + 1] if idx + 1 < len(starts) else None
        body = block_body(lines, ps, nxt, end)
        fields: dict[str, str] = {}
        order = []
        current = None
        for ln in body:
            fm = re.match(r"^(Window|Intervention|Drive|Anchor):\s*(.*)$", ln)
            if fm:
                current = fm.group(1).lower()
                fields[current] = fm.group(2).strip()
                order.append(current)
            elif current:
                fields[current] += " " + ln.strip()
        arrival = ""
        for ln in body:
            am = re.match(r"^It arrives (?:only )?(?:through|by) .*\*([^*]+)\*\.?(.*)$", ln)
            if am:
                arrival = ln
        powers.append({
            "name": name, "meta": meta, "tokenOnly": token_only,
            "seed": bool(meta.get("seed")),
            "window": ({"kind": "intervention", "text": fields["window"]} if fields.get("window")
                       else {"kind": "intervention",
                             "text": "stage Challenge or Work an anchor (default window, chapter 4)",
                             "default": True}),
            "intervention": fields.get("intervention", ""),
            "drive": fields.get("drive", ""),
            "anchor": parse_anchor(fields.get("anchor", "")),
            "arrivalText": arrival,
            "bodyText": join_text(body),
            "line": ps,
        })
    return powers


# ---------------------------------------------------------------- parsing: attached permanents


def parse_permanents(lines: list[str], start: int, end: int) -> list[dict]:
    starts = profile_starts(lines, start, end)
    out = []
    for idx, ps in enumerate(starts):
        m = re.match(r"^\*\*(.+?)\*\* · \*Permanent, cost (\d+)(.*)\*$", lines[ps - 1])
        if not m:
            raise ValueError(f"bad permanent profile at {ps}")
        name, cost, tail = m.group(1), int(m.group(2)), m.group(3)
        meta = split_meta("Permanent, cost %d%s" % (cost, tail))
        nxt = starts[idx + 1] if idx + 1 < len(starts) else None
        body = block_body(lines, ps, nxt, end)
        attach_text = effect_text = ""
        current = None
        for ln in body:
            am = re.match(r"^Attach:\s*(.*)$", ln)
            em = re.match(r"^Effect:\s*(.*)$", ln)
            if am:
                current = "attach"
                attach_text = am.group(1)
            elif em:
                current = "effect"
                effect_text = em.group(1)
            elif current:
                if current == "attach":
                    attach_text += " " + ln.strip()
                else:
                    effect_text += " " + ln.strip()
        host = "any live Situation" if attach_text.startswith("a live Situation") else \
               "face-up creature in play" if attach_text.startswith("a face-up creature") else attach_text
        out.append({
            "name": name, "cost": cost, "meta": meta,
            "attachText": attach_text, "host": host, "effectText": effect_text,
            "bodyText": join_text(body), "line": ps,
        })
    return out


# ---------------------------------------------------------------- parsing: specialists


def parse_specialists(lines: list[str], start: int, end: int) -> list[dict]:
    starts = []
    for i in range(start - 1, end - 1):
        if re.match(r"^\*\*.+?\*\* · \*Specialist, ", lines[i]):
            starts.append(i + 1)
    out = []
    for idx, ps in enumerate(starts):
        m = re.match(r"^\*\*(.+?)\*\* · \*(.+)\*$", lines[ps - 1])
        name, meta_raw = m.group(1), m.group(2)
        meta = split_meta(meta_raw)
        nxt = starts[idx + 1] if idx + 1 < len(starts) else None
        body = block_body(lines, ps, nxt, end)
        text = join_text(body)
        flavour = ""
        if body and re.match(r"^\*[^*].*\*$", body[0]):
            flavour = body[0].strip("*").strip()
        anchor = []
        am = re.search(r"Anchor: ([^.\n]+?)(?:\.|\n)", text)
        if am:
            anchor = parse_anchor(am.group(1))
        window = ""
        wm = re.search(r"Window: (.*?)(?=\s+Pay(?::|\s)|$)", text, re.S)
        if wm:
            window = re.sub(r"\s+", " ", wm.group(1)).strip()
        pm = re.search(r"Pay(?::)? (?:at invocation: )?(\d+) response and (?:base )?(\d+) Suppl(?:y|ies)", text)
        payment = None
        if pm:
            payment = {"response": int(pm.group(1)), "supplies": int(pm.group(2))}
            if "ordinarily reduced to 0 Supplies" in text:
                payment["cheapSupplies"] = int(pm.group(2))
                payment["effectiveSupplies"] = 0
            if re.search(r"Pay(:)? (?:\d+) response and (2) Suppl", text):
                payment["supplies"] = 2
        once = "once per Night" in text
        used_until_dawn = "Mark it used until the next Dawn" in text
        eff = text
        if flavour:
            eff = eff.replace("*" + flavour + "*", "", 1)
        eff = re.sub(r"Anchor: [^.\n]+?\.\s*", "", eff, count=1)
        eff = re.sub(r"Window: .*?(?=\s+Pay|$)", "", eff, count=1, flags=re.S)
        eff = re.sub(r"Pay(?::|\s)[^.]*?\.\s*", "", eff, count=1)
        eff = re.sub(r"^Effect:\s*", "", eff.strip())
        eff = re.sub(r"\n{2,}", "\n", eff).strip()
        out.append({
            "name": name, "meta": meta, "anchor": anchor,
            "window": window, "payment": payment, "oncePerNight": once,
            "usedUntilDawn": used_until_dawn, "flavour": flavour,
            "effectText": eff.strip(), "bodyText": text, "line": ps,
        })
    return out


# ---------------------------------------------------------------- parsing: holdings


def parse_holdings(lines: list[str]) -> list[dict]:
    start = find_line(lines, "| Holding | Side | Faction | Hire | Creates |")
    out = []
    for i in range(start + 2, start + 40):
        s = lines[i - 1]
        if not s.startswith("|"):
            break
        cells = [c.strip() for c in s.strip().strip("|").split("|")]
        if len(cells) != 5 or cells[0].startswith("---"):
            continue
        name, side, faction, hire, creates = cells
        gm = re.match(r"^([^(]+?)\s*\((.*)\)\.?(.*)$", creates)
        grog_name = gm.group(1).strip() if gm else creates
        inner = gm.group(2).strip() if gm else ""
        notes = (gm.group(3).strip() if gm else "").strip()
        profile: dict = {"name": grog_name}
        if inner.startswith("keyword:"):
            left, kw = "", inner.split(":", 1)[1].strip()
        elif "; keyword: " in inner:
            left, kw = inner.rsplit("; keyword: ", 1)
        else:
            left, kw = inner, "none"
        left = left.strip()
        kw = kw.strip()
        profile["keywords"] = [] if kw == "none" else [kw]
        if re.match(r"^\d+ in one capability chosen at Hire$", left):
            profile["capabilityChoice"] = {"level": int(left.split()[0]), "at": "hire"}
        elif left.endswith(" only"):
            profile["interventionRestriction"] = left
        elif left:
            options = []
            for part in re.split(r"\s+OR\s+", left):
                om = re.match(r"([A-Z][a-z]+)\s+(\d)", part.strip())
                if om:
                    options.append({"capability": CAP_NAMES[om.group(1)], "level": int(om.group(2))})
            if options:
                profile["options"] = options
                profile["choiceAt"] = "allocation" if "OR" in left else None
        out.append({
            "name": name, "side": side.lower(), "faction": None if faction == "—" else faction,
            "hireCost": int(hire), "grogProfile": profile,
            "notes": notes, "line": i,
        })
    return out


ESTABLISH_NAMES = {"The Bailiff's Flying Office", "The Public Rehearsal",
                   "The Black Ledger", "The Unfinished Assembly"}


def enrich_holding_roles(holdings: list[dict], situations: list[dict]) -> None:
    """Roles are rules facts, so compute them from the parsed Situation data too."""
    muster_refs = {e["holdingName"] for s in situations for e in s["escalation"]
                   if e["type"] == "musterPoint"}
    reward_refs = {s["reward"]["holdingName"] for s in situations if s["reward"]}
    for idx, h in enumerate(holdings):
        roles = []
        if h["side"] == "world":
            if idx < 8:
                roles.append("musterPoint")
            if h["name"] in muster_refs:
                roles.append("temporaryArrival")
            if h["name"] in reward_refs:
                roles.append("rewardHolding")
            if h["name"] in ESTABLISH_NAMES:
                roles.append("establishable")
            if "Reward only" in h["notes"]:
                roles.append("rewardOnly")
        else:
            roles.append("troupeHolding")
            if h["name"] == "Greybank's Gatehouse":
                roles.append("startingHolding")
        h["roles"] = roles


# ---------------------------------------------------------------- parsing: situations


SITUATION_HEAD_RE = re.compile(
    r"^\*\*(?P<tier>Minor|Major)\.\*\* Final position \*\*(?P<final>IV|V|III)\*\* · "
    r"Hold(?:: \*\*none\*\*| at \*\*(?P<hold>II|III|IV)\*\*) · "
    r"tight from \*\*(?P<tight>II|III)\*\* · "
    r"Secured \*\*(?P<secured>\d+) points?\*\* · "
    r"World conclusion \*\*(?P<world>\d+) points?\*\* · "
    r"hard routes: Approach (?P<hrA>[AB]), Undertaking (?P<hrU>[AB]), Securing (?P<hrS>[AB])\."
)
DISTRICT_RE = re.compile(
    r"^\*\*District\.\*\* Faction: \*\*(?P<faction>.+?)\*\*\. "
    r"Domain/detail: \*\*(?P<domain>[^—]+?) — (?P<detail>.+?)\*\*\. "
    r"Escalation: (?P<esc>.*?)(?: Reward: (?P<reward>.*))?$"
)
POSITION_RE = re.compile(r"^\| (?P<pos>I|II|III|IV|V)\b")


def parse_route_cell(cell: str) -> dict:
    """'◆ A: Lore 2 AND Influence 1<br>~~B: Lockwork 2 AND Magic 1~~' -> {A:{...},B:{...}}"""
    routes = {}
    for chunk in cell.split("<br>"):
        chunk = chunk.strip()
        if not chunk:
            continue
        closed = chunk.startswith("~~")
        chunk = chunk.replace("~~", "").strip()
        hard = chunk.startswith("◆")
        chunk = chunk.replace("◆", "").strip()
        m = re.match(r"^([AB]):\s*(.+)$", chunk)
        if not m:
            raise ValueError(f"bad route chunk {chunk!r} in {cell!r}")
        routes[m.group(1)] = {
            "capabilities": parse_clauses(m.group(2)),
            "hard": hard,
            "closed": closed,
        }
    return routes


def parse_panel_effect(cell: str) -> dict | None:
    cell = cell.strip()
    if cell in ("—", "-", ""):
        return None
    if cell == "As at III.":
        return {"sameAs": "III"}
    if cell == "Funding as at II.":
        return {"sameAs": "II"}
    eff: dict = {"text": cell}
    km = re.search(r"has the keyword ([A-Za-z]+)", cell)
    if km:
        eff["grantsKeyword"] = km.group(1)
    elif re.match(r"^([A-Z][a-z]+)\. ", cell) and cell.split(".")[0] in KNOWN_PANEL_KEYWORDS:
        eff["grantsKeyword"] = cell.split(".")[0]
    if re.search(r"Arcane is absent", cell):
        eff["removesKeyword"] = "Arcane"
    nm = re.match(r"^([A-Z][A-Za-z' -]+?) \((global|local)\):", cell)
    if nm:
        eff["effectName"] = nm.group(1)
        eff["scope"] = nm.group(2)
    else:
        nm2 = re.match(r"^([A-Z][A-Za-z' -]+?) \(once per Situation\):", cell)
        if nm2:
            eff["effectName"] = nm2.group(1)
            eff["scope"] = "local"
            eff["oncePerSituation"] = True
    if "at Aftermath step 4" in cell:
        eff["timing"] = "aftermathStep4"
    if "at a Securing Challenge here" in cell:
        eff["timing"] = "securingChallenge"
    if "Barred (tools)" in cell:
        eff["barred"] = "tools"
    if "Plans are **Cheap 1**" in cell:
        eff["planPriceModifier"] = {"cheap": 1}
    if "Plans are **Costly 1**" in cell:
        eff["planPriceModifier"] = {"costly": 1}
    if "is **Costly 1**" in cell and "Day action" in cell:
        eff["dayActionPriceModifier"] = {"costly": 1}
    if "Gain Supplies action gives 3 instead of 2" in cell:
        eff["gainSupplies"] = {"amount": 3, "replaces": 2}
    if "Draw action draws 2 instead of 1" in cell:
        eff["drawAction"] = {"amount": 2, "replaces": 1}
    return eff


def parse_escalation(esc: str) -> tuple[list[dict], bool]:
    entries: list[dict] = []
    quiet = "Quiet" in esc
    if quiet:
        return [], True
    for chunk in esc.split(";"):
        chunk = chunk.strip().rstrip(".")
        if not chunk:
            continue
        m = re.match(r"^(I|II|III|IV|V): (.*)$", chunk)
        if not m:
            raise ValueError(f"bad escalation chunk {chunk!r}")
        pos, what = m.group(1), m.group(2).strip()
        mm = re.match(r"^its muster point, \*(.+?)\* \(temporary holding\)$", what)
        if mm:
            entries.append({"position": pos, "type": "musterPoint", "holdingName": mm.group(1)})
            continue
        mm = re.match(r"^a grog of (.+)$", what)
        if mm and mm.group(1).strip() in FACTIONS:
            entries.append({"position": pos, "type": "grog", "faction": mm.group(1).strip()})
            continue
        mm = re.match(r"^a specialist token, \*(.+?)\*$", what)
        if mm:
            entries.append({"position": pos, "type": "specialistToken", "name": mm.group(1)})
            continue
        mm = re.match(r"^a power token, \*(.+?)\*(, at its final position)?$", what)
        if mm:
            e = {"position": pos, "type": "powerToken", "name": mm.group(1)}
            if mm.group(2):
                e["atFinalPosition"] = True
            entries.append(e)
            continue
        raise ValueError(f"bad escalation entry {what!r}")
    return entries, False


def parse_reward(text: str) -> dict | None:
    if not text:
        return None
    m = re.match(r"^if (Secured), the (Troupe) gains \*(.+?)\*\.?$", text.strip())
    if m:
        return {"outcome": "secured", "winner": "troupe", "holdingName": m.group(3)}
    m = re.match(r"^if (World-concluded), the (World) gains \*(.+?)\*(?: as a permanent holding)?\.?$", text.strip())
    if m:
        return {"outcome": "worldConcluded", "winner": "world", "holdingName": m.group(3)}
    raise ValueError(f"bad reward {text!r}")


def parse_situations(lines: list[str], start: int, end: int) -> list[dict]:
    heads = []
    for i in range(start - 1, end - 1):
        if lines[i].startswith("### "):
            heads.append(i + 1)
    out = []
    for idx, hs in enumerate(heads):
        name = lines[hs - 1][4:].strip()
        he = heads[idx + 1] if idx + 1 < len(heads) else end
        block = [ln.rstrip() for ln in lines[hs:he - 1]]
        # purpose = first italic line after heading
        purpose = ""
        bi = 0
        while bi < len(block) and block[bi].strip() == "":
            bi += 1
        pm = re.match(r"^\*(.+)\*$", block[bi].strip()) if bi < len(block) else None
        if pm:
            purpose = pm.group(1).strip()
        tier_line = ""
        for ln in block:
            if SITUATION_HEAD_RE.match(ln):
                tier_line = ln
                break
        if not tier_line:
            raise ValueError(f"no tier line for {name}")
        tm = SITUATION_HEAD_RE.match(tier_line)
        hold = "none" if "Hold: **none**" in tier_line else tm.group("hold")
        final = tm.group("final")
        positions = []
        pos_rows: dict[str, list[str]] = {}
        cur = None
        for ln in block:
            if POSITION_RE.match(ln):
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                pos = cells[0].split()[0]
                cur = pos
                pos_rows[pos] = cells
                positions.append(pos)
        if positions != ["I", "II", "III", "IV", "V"][: len(positions)]:
            raise ValueError(f"positions out of order for {name}: {positions}")
        district_line = ""
        reward_line = None
        for ln in block:
            if ln.startswith("**District.**"):
                district_line = ln
        if not district_line:
            raise ValueError(f"no district line for {name}")
        dm = DISTRICT_RE.match(district_line)
        if not dm:
            raise ValueError(f"bad district line for {name}: {district_line!r}")
        notes = [re.sub(r"^\*Note:\*\s*", "", ln).strip() for ln in block
                 if ln.strip().startswith("*Note:*")]
        final_pos = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}[tm.group("final")]
        pos_objs = []
        for p in positions:
            cells = pos_rows[p]
            if len(cells) < 5:
                raise ValueError(f"short panel row for {name} {p}: {cells}")
            hard_routes = {"approach": tm.group("hrA"), "undertaking": tm.group("hrU"), "securing": tm.group("hrS")}
            routes = {
                "approach": parse_route_cell(cells[1]),
                "undertaking": parse_route_cell(cells[2]),
                "securing": parse_route_cell(cells[3]),
            }
            n = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}[p]
            pos_objs.append({
                "position": p,
                "index": n,
                "tight": n >= {"II": 2, "III": 3}[tm.group("tight")],
                "final": n == final_pos,
                "routes": routes,
                "panelEffect": parse_panel_effect(cells[4]),
            })
        esc, quiet = parse_escalation(dm.group("esc"))
        reward = parse_reward(dm.group("reward"))
        out.append({
            "name": name, "purpose": purpose,
            "tier": tm.group("tier").lower(),
            "finalPosition": tm.group("final"),
            "holdPosition": None if hold == "none" else hold,
            "tightFrom": tm.group("tight"),
            "securedAward": int(tm.group("secured")),
            "worldAward": int(tm.group("world")),
            "holdIncome": hold != "none",
            "hardRoutes": {"approach": tm.group("hrA"), "undertaking": tm.group("hrU"),
                           "securing": tm.group("hrS")},
            "positions": pos_objs,
            "district": {"faction": dm.group("faction"), "domain": dm.group("domain").strip(),
                         "detail": dm.group("detail").strip()},
            "escalation": esc, "quiet": quiet, "reward": reward, "notes": notes,
            "section": "base" if hs < find_line(lines, "## Situations of the factions") else "faction",
            "lineStart": hs, "lineEnd": he - 1,
        })
    return out


# ---------------------------------------------------------------- assembly


def build_models(lines: list[str]) -> tuple[dict, list[dict]]:
    part3 = find_line(lines, "# Part Three: Card Reference")
    part3_end = find_line(lines, "# Timing and edge cases", part3 + 1) - 1

    troupe_rows = parse_deck(lines, "| Troupe deck:")
    world_rows = parse_deck(lines, "| World deck:")
    crew = parse_crew(lines)
    tools = parse_tools(lines)

    tools_start, tools_end = section_range(lines, "## Troupe tools", ["## Troupe Plans"])
    tool_profiles = []
    for ps in profile_starts(lines, tools_start, tools_end):
        m = re.match(r"^\*\*(.+?)\*\* · \*Tool, cost (\d+)\*$", lines[ps - 1])
        if not m:
            continue
        body = block_body(lines, ps, None, tools_end)
        txt = join_text(body)
        cm = re.search(r"Contribute ([^.]+?)\.", txt)
        tool_profiles.append({
            "name": m.group(1), "cost": int(m.group(2)),
            "contribution": parse_contribution(cm.group(1)) if cm else [],
            "contributionText": cm.group(1) if cm else "",
            "extraText": txt,
            "line": ps,
        })
    tools_all = {t["name"]: t for t in tools}
    for t in tool_profiles:
        tools_all[t["name"]] = t

    troupe_plans = parse_plan_section(lines, "## Troupe Plans", ["## World powers"], "troupePlan")
    world_plans = parse_plan_section(lines, "## World Plans", ["## Attached permanent cards"], "worldPlan")

    wp_start, wp_end = section_range(lines, "## World powers", ["## World Plans"])
    powers = parse_power_profiles(lines, wp_start, wp_end)

    perm_start, perm_end = section_range(lines, "## Attached permanent cards", ["## World specialists"])
    permanents = parse_permanents(lines, perm_start, perm_end)

    spec_start, spec_end = section_range(lines, "## World specialists", ["## Holdings"])
    specialists = parse_specialists(lines, spec_start, spec_end)

    holdings = parse_holdings(lines)

    sit_start, sit_end = section_range(lines, "## Situations", [])
    situations = parse_situations(lines, sit_start, part3_end + 1)
    enrich_holding_roles(holdings, situations)

    # token-only powers are between the holdings table and ## Situations
    tok_start = find_line(lines, "### Token-only World powers")
    token_powers = parse_power_profiles(lines, tok_start, sit_start)

    # ---- build records with unique ids
    raw: list[dict] = []

    def add(name, family, kind, **kw):
        raw.append({"name": name, "family": family, "kind": kind, **kw})

    for c in crew:
        add(c["name"], "crew", "startingCrew", creatureType=c["creatureType"],
            cost=0, deck=None, copies=1, controller="troupe", faction=None,
            keywords=c["keywords"], capabilities=c["capabilities"], effort=c["effort"],
            anchor=c["anchor"], subtitle=c["subtitle"], line=c["line"])
    for r in troupe_rows:
        if r["type"] == "Tool":
            t = tools_all[r["name"]]
            add(r["name"], "tool", "tool", cost=r["cost"], deck="troupe", copies=r["copies"],
                controller="troupe", faction=None, keywords=[], contribution=t["contribution"],
                contributionText=t["contributionText"], extraText=t.get("extraText", ""), line=r["line"])
        else:
            p = next(x for x in troupe_plans if x["name"] == r["name"])
            add(r["name"], "troupePlan", "plan", cost=r["cost"], deck="troupe", copies=r["copies"],
                controller="troupe", faction=None, keywords=[], window=p["window"],
                bodyText=p["bodyText"], spell=p["spell"], notSpell=p["notSpell"],
                externalSlot=p["externalSlot"], line=p["line"])
    for r in world_rows:
        if r["type"] == "Power":
            p = next(x for x in powers if x["name"] == r["name"])
            add(r["name"], "worldPower", "deckPower", cost=r["cost"], deck="world",
                copies=r["copies"], controller="world",
                faction=canonical_faction(p["meta"].get("faction")),
                factionId=faction_slug(p["meta"].get("faction")),
                keywords=p["meta"].get("keywords", []), relocateCost=p["meta"].get("relocateCost"),
                window=p["window"], intervention=p["intervention"], drive=p["drive"],
                anchor=p["anchor"], bodyText=p["bodyText"], line=p["line"])
        elif r["type"] == "Permanent":
            p = next(x for x in permanents if x["name"] == r["name"])
            add(r["name"], "attachedPermanent", "permanent", cost=r["cost"], deck="world",
                copies=r["copies"], controller="world",
                faction=canonical_faction(p["meta"].get("faction")),
                factionId=faction_slug(p["meta"].get("faction")),
                keywords=["Unique"] if p["meta"].get("unique") else [],
                attachText=p["attachText"], host=p["host"], effectText=p["effectText"],
                bodyText=p["bodyText"], line=p["line"])
        else:
            p = next(x for x in world_plans if x["name"] == r["name"])
            add(r["name"], "worldPlan", "plan", cost=r["cost"], deck="world", copies=r["copies"],
                controller="world", faction=None, keywords=[], window=p["window"],
                bodyText=p["bodyText"], spell=p["spell"], notSpell=p["notSpell"],
                externalSlot=p["externalSlot"], line=p["line"])
    for p in powers:
        if p["name"] == "Custodian Under Water":
            add(p["name"], "worldPower", "seedPower", cost=p["meta"].get("cost"), deck="seed",
                copies=1, controller="world", faction=canonical_faction(p["meta"].get("faction")),
                factionId=faction_slug(p["meta"].get("faction")),
                keywords=p["meta"].get("keywords", []), relocateCost=p["meta"].get("relocateCost"),
                window=p["window"], intervention=p["intervention"], drive=p["drive"],
                anchor=p["anchor"], bodyText=p["bodyText"], seed=True, line=p["line"])
    for p in token_powers:
        add(p["name"], "worldPower", "tokenOnlyPower", cost=None, deck="reference", copies=1,
            controller="world", faction=canonical_faction(p["meta"].get("faction")),
            factionId=faction_slug(p["meta"].get("faction")),
            keywords=p["meta"].get("keywords", []), relocateCost=p["meta"].get("relocateCost"),
            window=p["window"], intervention=p["intervention"], drive=p["drive"],
            anchor=p["anchor"], arrivalText=p["arrivalText"], bodyText=p["bodyText"],
            tokenOnly=True, line=p["line"])
    for s in specialists:
        add(s["name"], "specialist", "specialistToken", cost=s["meta"].get("cost"),
            deck="reference", copies=1, controller="world",
            faction=canonical_faction(s["meta"].get("faction")),
            factionId=faction_slug(s["meta"].get("faction")),
            keywords=s["meta"].get("keywords", []), relocateCost=s["meta"].get("relocateCost"),
            anchor=s["anchor"], window=s["window"], payment=s["payment"],
            oncePerNight=s["oncePerNight"], usedUntilDawn=s["usedUntilDawn"],
            flavour=s["flavour"], effectText=s["effectText"], bodyText=s["bodyText"], line=s["line"])
    for h in holdings:
        add(h["name"], "holding", "holdingToken", cost=None, deck="reference", copies=1,
            controller=h["side"], side=h["side"],
            faction=canonical_faction(h["faction"]),
            factionId=faction_slug(h["faction"]),
            hireCost=h["hireCost"],
            keywords=h["grogProfile"]["keywords"], grogProfile=h["grogProfile"],
            notes=h["notes"], roles=h["roles"], line=h["line"])
    for s in situations:
        add(s["name"], "situation", "situation", cost=None, deck="situations", copies=1,
            controller="shared", faction=canonical_faction(s["district"]["faction"]),
            factionId=faction_slug(s["district"]["faction"]),
            keywords=sorted({p["panelEffect"]["grantsKeyword"] for p in s["positions"]
                             if p["panelEffect"] and p["panelEffect"].get("grantsKeyword")}),
            tier=s["tier"], domain=s["district"]["domain"], detail=s["district"]["detail"],
            finalPosition=s["finalPosition"], holdPosition=s["holdPosition"],
            tightFrom=s["tightFrom"], securedAward=s["securedAward"],
            worldAward=s["worldAward"], line=s["lineStart"], lineEnd=s["lineEnd"])

    # unique ids
    slugs: dict[str, list[int]] = {}
    for i, rec in enumerate(raw):
        slugs.setdefault(kebab(rec["name"]), []).append(i)
    fam_suffix = {"troupePlan": "plan", "worldPlan": "plan", "worldPower": "power",
                  "attachedPermanent": "permanent", "specialist": "specialist",
                  "holding": "holding", "crew": "crew", "tool": "tool", "situation": "situation"}
    for slug, idxs in slugs.items():
        if len(idxs) == 1:
            raw[idxs[0]]["id"] = slug
        else:
            for i in idxs:
                raw[i]["id"] = f"{slug}-{fam_suffix[raw[i]['family']]}"

    # countsToward classification
    for rec in raw:
        if rec["family"] == "situation":
            rec["countsToward"] = "situationCard"
        elif rec["family"] == "crew":
            rec["countsToward"] = "startingCrewCard"
        elif rec["family"] in ("specialist", "holding"):
            rec["countsToward"] = "referenceCard"
        elif rec["kind"] == "tokenOnlyPower":
            rec["countsToward"] = "referenceCard"
        elif rec["deck"] == "troupe":
            rec["countsToward"] = "troupeDeckCopy"
        elif rec["deck"] == "world":
            rec["countsToward"] = "worldDeckCopy"
        elif rec["deck"] == "seed":
            rec["countsToward"] = "seedPowerCard"
        else:
            rec["countsToward"] = "other"

    # effects mapping
    missing = []
    for rec in raw:
        if rec["family"] == "situation":
            rec["behaviour"] = situation_behaviour(rec, next(s for s in situations if s["name"] == rec["name"]))
            continue
        m = CATALOGUE.get(rec["id"])
        if m is None:
            missing.append(rec["id"])
            rec["behaviour"] = {
                "effect": "UNMAPPED", "trigger": "UNMAPPED", "targets": "", "costs": "",
                "duration": "", "stateFlags": [], "primitives": [],
                "custom": True, "bespoke": "catalogue mapping missing",
            }
        else:
            rec["behaviour"] = m

    # attach source + sort
    for rec in raw:
        line_end = rec.pop("lineEnd", None)
        rec["source"] = {"file": "manual.md", "partThree": [part3, part3_end],
                         "line": rec.pop("lineStart", None) or rec.pop("line", None)}
        if line_end:
            rec["source"]["lines"] = [rec["source"]["line"], line_end]
    order = {"crew": 0, "tool": 1, "troupePlan": 2, "worldPower": 3, "worldPlan": 4,
             "attachedPermanent": 5, "specialist": 6, "holding": 7, "situation": 8}
    raw.sort(key=lambda r: (order[r["family"]], r["name"]))

    # engine-facing aliases/flags aligned with the Lead's domain model & creature spec
    TOKEN_COPY_POWERS = {"The Watching Bell", "Custodian Under Water", "The Exacting Bailiff",
                         "The Council of Neighbours", "The Choir of Unsettled Dead"}
    for rec in raw:
        rec["rulesName"] = rec["name"]
        if rec["name"] in TOKEN_COPY_POWERS:
            rec["tokenCopy"] = True

    counts = compute_counts(raw, troupe_rows, world_rows)
    power_token_defs = []
    arrival_sources = {}
    for sit in situations:
        for entry in sit["escalation"]:
            if entry["type"] == "powerToken":
                arrival_sources.setdefault(entry["name"], []).append(sit["name"])
    for rec in raw:
        if rec["family"] != "worldPower":
            continue
        if rec["kind"] == "tokenOnlyPower":
            power_token_defs.append({
                "rulesName": rec["name"], "tokenOnly": True, "definitionId": rec["id"],
                "arrivalSources": arrival_sources.get(rec["name"], []),
            })
        elif rec["kind"] in ("deckPower", "seedPower") and rec["name"] in TOKEN_COPY_POWERS:
            power_token_defs.append({
                "rulesName": rec["name"], "tokenOnly": False, "cardDefinitionId": rec["id"],
                "tokenDefinitionId": rec["id"],
                "arrivalSources": arrival_sources.get(rec["name"], []),
            })
    power_token_defs.sort(key=lambda d: d["rulesName"])
    counts["powerTokenProfiles"] = len(power_token_defs)
    meta = {
        "specVersion": "RC1.0.0",
        "dataset": "cards",
        "source": {"manual": "manual.md", "partThree": [part3, part3_end]},
        "generatedBy": "systems/data/tools/extract.py",
        "idRule": "kebab-case rules name; Plan/holding name collisions get '-plan' and "
                  "'-holding' suffixes (3 pairs). Engine state should store these as definitionId.",
        "families": ["crew", "tool", "troupePlan", "worldPower", "worldPlan",
                     "attachedPermanent", "specialist", "holding", "situation"],
        "counts": counts,
        "powerTokenDefinitions": power_token_defs,
        "unmappedCards": missing,
    }
    return {"meta": meta, "cards": raw}, situations, situations


def situation_behaviour(card: dict, sit: dict) -> dict:
    effects = []
    notes = []
    for pos in sit["positions"]:
        pe = pos["panelEffect"]
        if not pe:
            continue
        if pe.get("sameAs"):
            notes.append(f"panel {pos['position']} repeats {pe['sameAs']}")
            effects.append({"type": "panelEffect", "position": pos["position"], **pe})
            continue
        effects.append({"type": "panelEffect", "position": pos["position"], **pe})
        label = pe.get("effectName") or (
            "keyword grant " + pe["grantsKeyword"] if pe.get("grantsKeyword") else
            "keyword removed " + pe["removesKeyword"] if pe.get("removesKeyword") else "panel effect")
        notes.append(f"panel {pos['position']}: {label}")
    notes.extend(sit["notes"])
    if sit["escalation"]:
        for e in sit["escalation"]:
            effects.append({"type": "escalationArrival", **e})
    if sit["reward"]:
        effects.append({"type": "rewardHolding", **sit["reward"]})
    custom = any(p["panelEffect"] and not p["panelEffect"].get("sameAs") for p in sit["positions"])
    return {
        "effect": "situationTrack",
        "trigger": "setup deal / dawn drift / Night target",
        "targets": "live Situation zone",
        "costs": "none (Situation card)",
        "duration": "until departure",
        "stateFlags": [sit["tier"], "holdNone" if sit["holdPosition"] is None else "holdAt" + sit["holdPosition"]],
        "primitives": [{
            "type": "situationDefinition",
            "tier": sit["tier"], "finalPosition": sit["finalPosition"],
            "holdPosition": sit["holdPosition"], "tightFrom": sit["tightFrom"],
            "securedAward": sit["securedAward"], "worldAward": sit["worldAward"],
            "hardRoutes": sit["hardRoutes"],
        }] + effects,
        "custom": custom,
        "bespoke": "; ".join(notes),
    }


def compute_counts(raw: list[dict], troupe_rows: list[dict], world_rows: list[dict]) -> dict:
    by_family: dict[str, int] = {}
    for r in raw:
        by_family[r["family"]] = by_family.get(r["family"], 0) + 1
    troupe_names = [r for r in troupe_rows]
    world_names = [r for r in world_rows]
    tool_names = [r for r in troupe_names if r["type"] == "Tool"]
    troupe_plan_names = [r for r in troupe_names if r["type"] == "Plan"]
    world_power_names = [r for r in world_names if r["type"] == "Power"]
    world_plan_names = [r for r in world_names if r["type"] == "Plan"]
    permanent_names = [r for r in world_names if r["type"] == "Permanent"]
    holdings = [r for r in raw if r["family"] == "holding"]
    countable = (len([r for r in raw if r["family"] == "crew"])
                 + sum(r["copies"] for r in troupe_names)
                 + sum(r["copies"] for r in world_names)
                 + len([r for r in raw if r["kind"] == "seedPower"])
                 + len([r for r in raw if r["family"] == "situation"])
                 + len([r for r in raw if r["family"] == "specialist"])
                 + len([r for r in raw if r["family"] == "holding"])
                 + len([r for r in raw if r["kind"] == "tokenOnlyPower"]))
    return {
        "entries": len(raw),
        "countableCards": countable,
        "countableBreakdown": {
            "startingCrew": 6,
            "troupeDeckCopies": 40,
            "worldDeckCopies": 40,
            "seedPowers": 1,
            "situations": 30,
            "specialists": 16,
            "holdings": 28,
            "tokenOnlyPowerReferenceCards": 4,
        },
        "referenceCards": 48,
        "referenceBreakdown": {"specialists": 16, "holdings": 28, "tokenOnlyPowers": 4},
        "decks": {
            "troupe": {"names": len(troupe_names), "copies": sum(r["copies"] for r in troupe_names),
                       "tools": len(tool_names), "toolCopies": sum(r["copies"] for r in tool_names),
                       "plans": len(troupe_plan_names),
                       "planCopies": sum(r["copies"] for r in troupe_plan_names)},
            "world": {"names": len(world_names), "copies": sum(r["copies"] for r in world_names),
                      "powers": len(world_power_names),
                      "plans": len(world_plan_names),
                      "planCopies": sum(r["copies"] for r in world_plan_names),
                      "permanents": len(permanent_names)},
        },
        "byFamily": by_family,
        "holdings": {"world": len([h for h in holdings if h["side"] == "world"]),
                     "troupe": len([h for h in holdings if h["side"] == "troupe"])},
    }


# ---------------------------------------------------------------- situations.json


def _resolved_hold_effects(sit: dict) -> list[dict]:
    """Panel effects resolved at Aftermath step 4 (Hold step), with sameAs resolved."""
    out = []
    for p in sit["positions"]:
        pe = p["panelEffect"]
        if not pe:
            continue
        if pe.get("sameAs"):
            ref = next((q for q in sit["positions"] if q["position"] == pe["sameAs"]), None)
            pe = ref["panelEffect"] if ref else None
        if pe and pe.get("timing") == "aftermathStep4":
            out.append({"position": p["position"], **{k: v for k, v in pe.items() if k != "text"},
                        **({"text": pe["text"]} if "text" in pe else {})})
    return out


def build_situations(situations: list[dict], cards: list[dict]) -> dict:
    name_to_id = {c["name"]: c["id"] for c in cards}
    out = []
    for s in situations:
        rec = {
            "id": name_to_id[s["name"]],
            "name": s["name"],
            "purpose": s["purpose"],
            "tier": s["tier"],
            "finalPosition": s["finalPosition"],
            "holdPosition": s["holdPosition"],
            "holdIncome": s["holdIncome"],
            "tightFrom": s["tightFrom"],
            "securedAward": s["securedAward"],
            "worldAward": s["worldAward"],
            "hardRoutes": s["hardRoutes"],
            "positions": s["positions"],
            "district": {"faction": canonical_faction(s["district"]["faction"]),
                         "factionId": faction_slug(s["district"]["faction"]),
                         "domain": s["district"]["domain"], "detail": s["district"]["detail"]},
            "escalation": [
                {**e,
                 **({"holdingId": name_to_id.get(e.get("holdingName"))} if e["type"] == "musterPoint" else {}),
                 **({"specialistId": name_to_id.get(e.get("name"))} if e["type"] == "specialistToken" else {}),
                 **({"powerId": name_to_id.get(e.get("name"))} if e["type"] == "powerToken" else {}),
                 **({"faction": canonical_faction(e.get("faction")),
                     "factionId": faction_slug(e.get("faction"))}
                    if e["type"] == "grog" else {}),
                } for e in s["escalation"]
            ],
            "quiet": s["quiet"],
            "reward": ({**s["reward"], "holdingId": name_to_id.get(s["reward"]["holdingName"])}
                       if s["reward"] else None),
            "section": s["section"],
            "securedReward": ({"holdingId": name_to_id.get(s["reward"]["holdingName"]),
                               "holdingName": s["reward"]["holdingName"]}
                              if s["reward"] and s["reward"]["outcome"] == "secured" else None),
            "worldConcludedReward": ({"holdingId": name_to_id.get(s["reward"]["holdingName"]),
                                      "holdingName": s["reward"]["holdingName"]}
                                     if s["reward"] and s["reward"]["outcome"] == "worldConcluded" else None),
            "holdEffects": _resolved_hold_effects(s),
            "panelEffects": [
                {"position": p["position"],
                 **({"sameAs": p["panelEffect"]["sameAs"]} if p["panelEffect"].get("sameAs")
                    else {k: v for k, v in p["panelEffect"].items() if k != "text"}),
                 **({"text": p["panelEffect"]["text"]} if "text" in p["panelEffect"] else {})}
                for p in s["positions"] if p["panelEffect"]
            ],
            "notes": s["notes"],
            "source": {"file": "manual.md", "lines": [s["lineStart"], s["lineEnd"]]},
        }
        rec["keywords"] = sorted({p["panelEffect"]["grantsKeyword"]
                                  for p in s["positions"]
                                  if p["panelEffect"] and p["panelEffect"].get("grantsKeyword")})
        out.append(rec)
    counts = {
        "situations": len(out),
        "minor": len([s for s in out if s["tier"] == "minor"]),
        "major": len([s for s in out if s["tier"] == "major"]),
        "holdNone": len([s for s in out if s["holdPosition"] is None]),
        "rewards": len([s for s in out if s["reward"]]),
        "securedRewards": len([s for s in out if s["reward"] and s["reward"]["outcome"] == "secured"]),
        "worldConcludedRewards": len([s for s in out if s["reward"] and s["reward"]["outcome"] == "worldConcluded"]),
        "escalationEntries": sum(len(s["escalation"]) for s in out),
        "musterPointEntries": sum(1 for s in out for e in s["escalation"] if e["type"] == "musterPoint"),
        "quiet": len([s for s in out if s["quiet"]]),
        "panelRows": sum(len(s["positions"]) for s in out),
        "routeEntries": sum(len(s["positions"]) * 3 * 2 for s in out),
    }
    meta = {
        "specVersion": "RC1.0.0",
        "dataset": "situations",
        "source": {"manual": "manual.md", "partThree": [1334, 2334]},
        "generatedBy": "systems/data/tools/extract.py",
        "counts": counts,
        "parseRules": "Panel rows are printed I..final; routes A/B per stage; ◆ = hard route; "
                      "~~struck~~ = closed from tight threshold on; 'As at III.'/'Funding as at II.' "
                      "are resolved by sameAs references (see validation.md).",
    }
    return {"meta": meta, "situations": out}


# ---------------------------------------------------------------- catalogue


def write_catalogue(cards: list[dict]) -> str:
    lines = [
        "# RC1.0 card behaviour catalogue",
        "",
        "Generated by `systems/data/tools/extract.py` from `manual.md` Part Three and the "
        "curated primitive mapping in `systems/data/tools/effects_map.py`. One row per card "
        "definition (165 countable items compress to 145 distinct definitions; deck copies are "
        "carried by `cards.json.meta.counts`).",
        "",
        "**Primitive contract.** Each `primitives[]` entry is an engine effect primitive "
        "(`type` + params). The catalogue lists the semantic effect; `systems/effect-dsl.md` "
        "is the Lead-owned contract that binds primitive names to command/event payloads. "
        "`custom = true` marks a card whose behaviour needs bespoke engine code beyond the "
        "generic primitives.",
        "",
        "## Countable-item reconciliation (RC1.0 components)",
        "",
        "| Component | Count |",
        "|---|---:|",
        "| Starting Troupe crew | 6 |",
        "| Troupe deck copies (29 names) | 40 |",
        "| World deck copies (31 names) | 40 |",
        "| Seed power | 1 |",
        "| Situations (19 minor / 11 major) | 30 |",
        "| Specialist reference cards | 16 |",
        "| Holding reference cards (13 World / 15 Troupe) | 28 |",
        "| Token-only power reference cards | 4 |",
        "| **Total countable cards** | **165** |",
        "| Reference cards subtotal (16+28+4) | 48 |",
        "| Named power-token profiles (4 token-only + 5 token copies) | 9 |",
        "",
        "## Family summary",
        "",
        "| Family | Definitions | Copies/count | Engine notes |",
        "|---|---:|---:|---|",
    ]
    fam_counts: dict[str, int] = {}
    for c in cards:
        fam_counts[c["family"]] = fam_counts.get(c["family"], 0) + 1
    notes = {
        "crew": "starting creatures; effort/capabilities; cannot be removed/redeployed",
        "tool": "deployed equipment; carry ≤2; external slot; Day passives",
        "troupePlan": "Day-only play or Night Reply; prepared Plans are data-level same object",
        "worldPower": "deployed card or token; Strain/Drive/anchor; Unique; interventions",
        "worldPlan": "Day-only play or Night intervention; prevent/negate/counter-magic",
        "attachedPermanent": "Attach keyword; host-following; deployment Day action",
        "specialist": "World specialist token; local intervention; anchor; used markers",
        "holding": "token producer; Hire; grog profile upgrades; temporary/permanent roles",
        "situation": "Situation definition; track/panel/escalation/reward data",
    }
    for fam in ["crew", "tool", "troupePlan", "worldPower", "worldPlan",
                "attachedPermanent", "specialist", "holding", "situation"]:
        lines.append(f"| {fam} | {fam_counts.get(fam, 0)} | {count_for_family(cards, fam)} | {notes[fam]} |")
    lines += [
        "",
        "## Card rows",
        "",
        "| ID | Name | Family | Effect | Trigger / window | Targets | Costs | Duration | State flags | Custom | Bespoke / engine notes |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for c in cards:
        b = c.get("behaviour") or {}
        eff = b.get("effect", "")
        trig = b.get("trigger", "")
        targ = b.get("targets", "")
        costs = b.get("costs", "")
        dur = b.get("duration", "")
        flags = ", ".join(b.get("stateFlags", []))
        custom = "yes" if b.get("custom") else ""
        notes_txt = b.get("bespoke", "")
        row = [c["id"], c["name"], c["family"], eff, trig, targ, costs, dur, flags, custom, notes_txt]
        lines.append("| " + " | ".join(str(x).replace("|", "/") for x in row) + " |")
    lines += [
        "",
        "## Bespoke (needs custom code) cards",
        "",
    ]
    bespoke = [c for c in cards if (c.get("behaviour") or {}).get("custom")]
    if not bespoke:
        lines.append("_None._")
    else:
        for c in bespoke:
            notes_txt = (c.get("behaviour") or {}).get("bespoke") or ""
            lines.append(f"- **{c['id']}** ({c['name']}): {notes_txt}")
    lines.append("")
    return "\n".join(lines)


def count_for_family(cards: list[dict], fam: str) -> str:
    items = [c for c in cards if c["family"] == fam]
    if fam in ("tool", "troupePlan", "worldPlan", "worldPower", "attachedPermanent"):
        copies = sum(c.get("copies") or 0 for c in items)
        return f"{copies} copies"
    if fam == "situation":
        return f"{len([c for c in items if c.get('tier') == 'minor'])} minor / {len([c for c in items if c.get('tier') == 'major'])} major"
    return str(len(items))


# ---------------------------------------------------------------- main


def main() -> int:
    lines = load_manual()
    cards, situations_raw, _ = build_models(lines)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "cards.schema.json")  # noqa: B018 - schema lives beside data
    cards_doc = cards
    situations_doc = build_situations(situations_raw, cards["cards"])
    (DATA_DIR / "cards.json").write_text(json.dumps(cards_doc, indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
    (DATA_DIR / "situations.json").write_text(json.dumps(situations_doc, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8")
    if CATALOGUE:
        catalogue = write_catalogue(cards["cards"])
        RULES_DIR.mkdir(parents=True, exist_ok=True)
        (RULES_DIR / "card-catalogue.md").write_text(catalogue, encoding="utf-8")
    c = cards_doc["meta"]["counts"]
    print("extracted:", json.dumps({
        "entries": c["entries"], "countableCards": c["countableCards"],
        "cards.json": str(DATA_DIR / "cards.json"),
        "situations.json": str(DATA_DIR / "situations.json"),
    }, indent=2))
    print("counts:", json.dumps(c, indent=2))
    print("situations:", json.dumps(situations_doc["meta"]["counts"], indent=2))
    if cards_doc["meta"]["unmappedCards"]:
        print("WARNING unmapped cards:", cards_doc["meta"]["unmappedCards"])
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
