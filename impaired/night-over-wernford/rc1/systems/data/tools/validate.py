#!/usr/bin/env python3
"""RC1.0 data validator.

Validates systems/data/cards.json + situations.json against their JSON Schemas and
against the RC1.0 component counts and cross-file references. Exits non-zero on failure.

Run from the repository root:
    python3 systems/data/tools/validate.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
DATA = ROOT / "systems" / "data"
SCHEMA = DATA / "schema"
CATALOGUE = ROOT / "systems" / "rules" / "card-catalogue.md"
MANUAL = ROOT / "manual.md"

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:  # pragma: no cover
    print("FATAL: jsonschema is required (pip install jsonschema)")
    raise SystemExit(2)

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    RESULTS.append((name, ok, detail))
    return ok


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_schema(doc, schema_path: Path, label: str) -> None:
    schema = load(schema_path)
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(doc),
                    key=lambda e: list(e.path))
    ok = not errors
    detail = "" if ok else "; ".join(f"{'/'.join(map(str, e.path))}: {e.message}" for e in errors[:5])
    check(f"schema: {label} validates against {schema_path.name}", ok, detail)


def main() -> int:
    cards_doc = load(DATA / "cards.json")
    sits_doc = load(DATA / "situations.json")
    cards = cards_doc["cards"]
    cm = cards_doc["meta"]
    cc = cm["counts"]
    sits = sits_doc["situations"]
    sm = sits_doc["meta"]
    sc = sm["counts"]
    manual_lines = MANUAL.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    by_id = {c["id"]: c for c in cards}

    # ---- 1. schemas
    validate_schema(cards_doc, SCHEMA / "card.schema.json", "cards.json")
    validate_schema(sits_doc, SCHEMA / "situation.schema.json", "situations.json")

    # ---- 2. component counts (RC1.0 165 cards / 48 reference cards)
    check("counts: countable cards = 165", cc["countableCards"] == 165, str(cc["countableCards"]))
    expected_breakdown = {
        "startingCrew": 6, "troupeDeckCopies": 40, "worldDeckCopies": 40,
        "seedPowers": 1, "situations": 30, "specialists": 16, "holdings": 28,
        "tokenOnlyPowerReferenceCards": 4,
    }
    check("counts: 165 breakdown 6+40+40+1+30+16+28+4", cc["countableBreakdown"] == expected_breakdown,
          json.dumps(cc["countableBreakdown"], sort_keys=True))
    check("counts: reference cards = 48", cc["referenceCards"] == 48 and
          cc["referenceBreakdown"] == {"specialists": 16, "holdings": 28, "tokenOnlyPowers": 4},
          json.dumps(cc["referenceBreakdown"], sort_keys=True))
    check("counts: definitions = 145", len(cards) == 145 and cc["entries"] == 145, str(len(cards)))

    troupe = [c for c in cards if c["countsToward"] == "troupeDeckCopy"]
    world = [c for c in cards if c["countsToward"] == "worldDeckCopy"]
    check("decks: Troupe 29 names / 40 copies", len(troupe) == 29 and sum(c["copies"] for c in troupe) == 40,
          f"{len(troupe)} names, {sum(c['copies'] for c in troupe)} copies")
    check("decks: World 31 names / 40 copies", len(world) == 31 and sum(c["copies"] for c in world) == 40,
          f"{len(world)} names, {sum(c['copies'] for c in world)} copies")
    check("decks: Troupe tools+Plans 10+30 copies",
          cc["decks"]["troupe"]["toolCopies"] == 10 and cc["decks"]["troupe"]["planCopies"] == 30,
          json.dumps(cc["decks"]["troupe"]))
    check("decks: World powers+Plans+permanents 8+28+4 copies",
          cc["decks"]["world"]["powers"] == 8 and cc["decks"]["world"]["planCopies"] == 28 and
          cc["decks"]["world"]["permanents"] == 4, json.dumps(cc["decks"]["world"]))

    check("counts: 6 crew", len([c for c in cards if c["family"] == "crew"]) == 6)
    check("counts: 1 seed power", len([c for c in cards if c["kind"] == "seedPower"]) == 1)
    check("counts: 30 Situations", len(sits) == 30 and len([c for c in cards if c["family"] == "situation"]) == 30)
    check("counts: 16 specialists", len([c for c in cards if c["family"] == "specialist"]) == 16)
    hold = [c for c in cards if c["family"] == "holding"]
    check("counts: 28 holdings = 13 World + 15 Troupe",
          len(hold) == 28 and len([h for h in hold if h["side"] == "world"]) == 13 and
          len([h for h in hold if h["side"] == "troupe"]) == 15,
          f"{len([h for h in hold if h['side']=='world'])}W+{len([h for h in hold if h['side']=='troupe'])}T")
    check("counts: 4 attached permanents", len([c for c in cards if c["family"] == "attachedPermanent"]) == 4)
    check("counts: 4 token-only power reference cards",
          len([c for c in cards if c["kind"] == "tokenOnlyPower"]) == 4)

    # ---- 3. situation counts + rewards + escalation
    check("situations: 30 = 19 minor + 11 major",
          sc["situations"] == 30 and sc["minor"] == 19 and sc["major"] == 11, json.dumps(sc))
    check("situations: 2 Hold: none", sc["holdNone"] == 2, str(sc["holdNone"]))
    check("situations: 13 rewards = 8 Secured + 5 World-concluded",
          sc["rewards"] == 13 and sc["securedRewards"] == 8 and sc["worldConcludedRewards"] == 5,
          json.dumps({k: sc[k] for k in ("rewards", "securedRewards", "worldConcludedRewards")}))
    check("escalation: 59 entries", sc["escalationEntries"] == 59, str(sc["escalationEntries"]))
    check("escalation: 10 muster-point entries", sc["musterPointEntries"] == 10, str(sc["musterPointEntries"]))
    check("escalation: 1 Quiet Situation", sc["quiet"] == 1)
    check("panels: 120 position rows", sc["panelRows"] == 120, str(sc["panelRows"]))
    check("panels: 720 printed routes (120x3x2)", sc["routeEntries"] == 720, str(sc["routeEntries"]))

    # ---- 4. ids / cross-file identity
    ids = [c["id"] for c in cards]
    check("ids: unique card definition ids", len(ids) == len(set(ids)), f"{len(ids)} ids")
    check("ids: situation cards match situations.json ids",
          {c["id"] for c in cards if c["family"] == "situation"} == {s["id"] for s in sits})

    # ---- 5. keywords / factions
    allowed_keywords = {"Magus", "Ethereal", "Crime", "Potent 2", "Cheap 1",
                        "Cheap (its own intervention) 1", "Unique", "Arcane"}
    bad_kw = [(c["id"], k) for c in cards for k in c["keywords"] if k not in allowed_keywords]
    check("keywords: all card keywords in RC1.0 vocabulary", not bad_kw, str(bad_kw[:5]))
    faction_pairs = []
    for c in cards:
        if c.get("faction"):
            ok = c.get("factionId") and c["factionId"] in (
                "lords-writ", "river", "common-opinion", "unquiet-dead", "new-mills",
                "fae-queens-hunt", "failing-market", "commission")
            if not ok:
                faction_pairs.append(c["id"])
    check("factions: every factioned card has a valid factionId", not faction_pairs, str(faction_pairs[:5]))
    check("factions: 8 Situation factions present",
          len({s["district"]["faction"] for s in sits}) == 8)
    check("factions: 8 Situation factionIds present",
          len({s["district"]["factionId"] for s in sits}) == 8)

    # ---- 6. rewards resolve
    bad_rewards = []
    for s in sits:
        r = s["reward"]
        if not r:
            continue
        h = by_id.get(r["holdingId"])
        if not h or h["family"] != "holding":
            bad_rewards.append((s["id"], "missing holding", r["holdingId"]))
        elif r["outcome"] == "secured" and (r["winner"] != "troupe" or h["side"] != "troupe"):
            bad_rewards.append((s["id"], "secured side", h["side"]))
        elif r["outcome"] == "worldConcluded" and (r["winner"] != "world" or h["side"] != "world"):
            bad_rewards.append((s["id"], "world side", h["side"]))
    check("rewards: 13 rewards resolve to correct-side holdings", not bad_rewards, str(bad_rewards[:5]))

    # ---- 7. escalation resolves
    bad_esc = []
    muster_holdings = set()
    specialist_refs = set()
    power_refs = set()
    for s in sits:
        for e in s["escalation"]:
            if e["type"] == "musterPoint":
                h = by_id.get(e.get("holdingId") or "")
                muster_holdings.add(e["holdingName"])
                if not h or h["family"] != "holding" or "musterPoint" not in h["roles"]:
                    bad_esc.append((s["id"], "muster", e.get("holdingName")))
            elif e["type"] == "specialistToken":
                c = by_id.get(e.get("specialistId") or "")
                specialist_refs.add(e["name"])
                if not c or c["family"] != "specialist":
                    bad_esc.append((s["id"], "specialist", e.get("name")))
            elif e["type"] == "powerToken":
                c = by_id.get(e.get("powerId") or "")
                power_refs.add(e["name"])
                if not c or c["family"] != "worldPower":
                    bad_esc.append((s["id"], "power", e.get("name")))
            elif e["type"] == "grog":
                if not e.get("faction") or not e.get("factionId"):
                    bad_esc.append((s["id"], "grog faction", e.get("faction")))
    check("escalation: 59 entries resolve to existing definitions", not bad_esc, str(bad_esc[:5]))
    check("escalation: 8 distinct faction muster-point holdings", len(muster_holdings) == 8,
          str(sorted(muster_holdings)))
    check("escalation: 9 named power-token profiles (4 token-only + 5 copies)",
          len(power_refs | {c["name"] for c in cards if c["kind"] == "tokenOnlyPower"}) == 9,
          str(sorted(power_refs)))
    check("escalation: 6 specialist profiles referenced", len(specialist_refs) == 6,
          str(sorted(specialist_refs)))

    # escalation print budget (RC1.0 1029): minor <=2 entries & no power; major <=3 & <=1 power
    budget_errors = []
    for s in sits:
        power_entries = [e for e in s["escalation"] if e["type"] == "powerToken"]
        if s["tier"] == "minor" and (len(s["escalation"]) > 2 or power_entries):
            budget_errors.append((s["id"], "minor", len(s["escalation"])))
        if s["tier"] == "major" and (len(s["escalation"]) > 3 or len(power_entries) > 1):
            budget_errors.append((s["id"], "major", len(s["escalation"])))
    check("escalation: printed-entry budgets hold (minor<=2/no power, major<=3/<=1 power)",
          not budget_errors, str(budget_errors[:5]))

    # every faction has exactly one muster row and its muster appears in a Situation
    world_holds = [h for h in hold if h["side"] == "world"]
    muster_rows = [h for h in world_holds if "musterPoint" in h["roles"]]
    check("escalation: exactly 8 World muster-point rows", len(muster_rows) == 8,
          str([h["id"] for h in muster_rows]))
    by_faction: dict[str, list[str]] = {}
    for h in muster_rows:
        by_faction.setdefault(h.get("factionId") or "", []).append(h["name"])
    check("escalation: one muster row per faction",
          len(by_faction) == 8 and all(len(v) == 1 for v in by_faction.values()), json.dumps(by_faction))
    referenced = {e["holdingName"] for s in sits for e in s["escalation"] if e["type"] == "musterPoint"}
    check("escalation: every faction's muster point appears on a Situation",
          referenced == {h["name"] for h in muster_rows},
          f"unreferenced: {sorted({h['name'] for h in muster_rows} - referenced)}")

    # ---- 8. reachability closure
    world_reachable = ({h["name"] for h in muster_rows}
                       | {s["reward"]["holdingName"] for s in sits
                          if s["reward"] and s["reward"]["outcome"] == "worldConcluded"}
                       | {h["name"] for h in world_holds if "establishable" in h["roles"]}
                       | {h["name"] for h in world_holds if "rewardOnly" in h["roles"]})
    check("reachability: 13/13 World holdings reachable (was 11/13 pre-RC1.0)",
          world_reachable == {h["name"] for h in world_holds},
          f"unreachable: {sorted({h['name'] for h in world_holds} - world_reachable)}")
    troupe_hold = [h for h in hold if h["side"] == "troupe"]
    invitations = set()
    for c in cards:
        for p in (c.get("behaviour") or {}).get("primitives", []):
            if p.get("type") == "gainHolding" and p.get("choice"):
                invitations |= set(p["choice"])
    troupe_reachable = ({"Greybank's Gatehouse"}
                        | {s["reward"]["holdingName"] for s in sits
                           if s["reward"] and s["reward"]["outcome"] == "secured"}
                        | invitations)
    check("reachability: 15/15 Troupe holdings reachable (start + rewards + Invitations)",
          troupe_reachable == {h["name"] for h in troupe_hold},
          f"unreachable: {sorted({h['name'] for h in troupe_hold} - troupe_reachable)}")

    # ---- 9. track invariants
    track_errors = []
    for s in sits:
        n = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}
        final = n[s["finalPosition"]]
        if len(s["positions"]) != final:
            track_errors.append((s["id"], "row count", len(s["positions"]), final))
            continue
        if [p["position"] for p in s["positions"]] != ["I", "II", "III", "IV", "V"][:final]:
            track_errors.append((s["id"], "position sequence"))
        if s["tier"] == "minor" and (s["finalPosition"] != "IV" or s["tightFrom"] != "III"):
            track_errors.append((s["id"], "minor tier rule"))
        if s["tier"] == "major" and s["tightFrom"] != "II":
            track_errors.append((s["id"], "major tight rule"))
        if s["holdPosition"] is None:
            if s["holdIncome"]:
                track_errors.append((s["id"], "hold none income"))
        elif n[s["holdPosition"]] != final - 1:
            track_errors.append((s["id"], "hold = final-1"))
        if not (0 <= s["securedAward"] <= 3 and 0 <= s["worldAward"] <= 3):
            track_errors.append((s["id"], "award range"))
        for p in s["positions"]:
            if p["index"] != n[p["position"]]:
                track_errors.append((s["id"], p["position"], "index"))
            if p["tight"] != (p["index"] >= n[s["tightFrom"]]):
                track_errors.append((s["id"], p["position"], "tight flag"))
            if p["final"] != (p["index"] == final):
                track_errors.append((s["id"], p["position"], "final flag"))
            for stage in ("approach", "undertaking", "securing"):
                routes = p["routes"][stage]
                hard = [k for k, r in routes.items() if r["hard"]]
                if len(hard) != 1 or hard[0] != s["hardRoutes"][stage]:
                    track_errors.append((s["id"], p["position"], stage, "hard route"))
                for k, r in routes.items():
                    if not 1 <= len(r["capabilities"]) <= 3:
                        track_errors.append((s["id"], p["position"], stage, k, "clause count"))
                    caps = [c["capability"] for c in r["capabilities"]]
                    if len(caps) != len(set(caps)):
                        track_errors.append((s["id"], p["position"], stage, k, "duplicate capability"))
                    for c in r["capabilities"]:
                        if c["capability"] not in ("lockwork", "stealth", "influence", "force", "lore", "magic") \
                                or not 1 <= c["level"] <= 3:
                            track_errors.append((s["id"], p["position"], stage, k, "clause"))
                    if p["index"] < n[s["tightFrom"]]:
                        if r["closed"]:
                            track_errors.append((s["id"], p["position"], stage, k, "closed before tight"))
                    else:
                        expect_closed = (k != s["hardRoutes"][stage])
                        if r["closed"] != expect_closed:
                            track_errors.append((s["id"], p["position"], stage, k, "closed set"))
        # panel effect sameAs resolution
        for p in s["positions"]:
            pe = p["panelEffect"]
            if pe and pe.get("sameAs"):
                ref = next((q for q in s["positions"] if q["position"] == pe["sameAs"]), None)
                if not ref or not ref["panelEffect"] or ref["panelEffect"].get("sameAs"):
                    track_errors.append((s["id"], p["position"], "sameAs unresolved"))
    check("tracks: 120 panels valid (counts, tier/tight/Hold, awards, hard/closed routes, clauses)",
          not track_errors, str(track_errors[:6]))

    # ---- 10. panel keyword effects
    working = next(s for s in sits if s["id"] == "the-working-at-the-unfinished-tower")
    kw = {p["position"]: (p["panelEffect"] or {}) for p in working["positions"]}
    check("panels: Arcane keyword active at Working II-III and absent IV",
          kw["II"].get("grantsKeyword") == "Arcane" and kw["III"].get("grantsKeyword") == "Arcane"
          and kw["IV"].get("removesKeyword") == "Arcane",
          json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ("grantsKeyword", "removesKeyword")}
                      for k, v in kw.items()}))

    # ---- 11. per-family field completeness
    fam_errors = []
    for c in cards:
        f = c["family"]
        if f == "crew" and not (c.get("capabilities") and c.get("effort") is not None):
            fam_errors.append((c["id"], "crew"))
        if f == "tool" and not c.get("contribution"):
            fam_errors.append((c["id"], "tool contribution"))
        if f in ("troupePlan", "worldPlan") and not (c.get("window") and c.get("bodyText")):
            fam_errors.append((c["id"], "plan window/body"))
        if f == "worldPower" and not (c.get("intervention") and c.get("drive") and c.get("anchor")):
            fam_errors.append((c["id"], "power profile"))
        if f == "attachedPermanent" and not (c.get("attachText") and c.get("effectText")):
            fam_errors.append((c["id"], "attach"))
        if f == "specialist" and not (c.get("window") and c.get("payment") and c.get("anchor")):
            fam_errors.append((c["id"], "specialist"))
        if f == "holding" and not c.get("grogProfile"):
            fam_errors.append((c["id"], "holding profile"))
        if f == "situation" and not (c.get("tier") and c.get("finalPosition") and c.get("detail")):
            fam_errors.append((c["id"], "situation summary"))
    check("cards: every family has its required rules payload fields", not fam_errors, str(fam_errors[:6]))

    # ---- 12. source-line traceability
    src_errors = []
    p3_start, p3_end = cm["source"]["partThree"]
    for c in cards:
        line = c["source"].get("line")
        if not line or not (p3_start <= line <= p3_end):
            src_errors.append((c["id"], "range", line))
        elif c["name"].replace("**", "") not in manual_lines[line - 1]:
            src_errors.append((c["id"], "name not at source line", line))
    for s in sits:
        a = s["source"]["lines"][0]
        if s["name"] not in manual_lines[a - 1]:
            src_errors.append((s["id"], "situation heading not at source line", a))
    check("source: every definition traces to its manual.md Part Three line", not src_errors,
          str(src_errors[:6]))

    # ---- 12b. engine-facing aliases & token-copy model
    check("cards: rulesName alias present on every definition",
          all(c.get("rulesName") == c["name"] for c in cards))
    token_defs = cards_doc["meta"].get("powerTokenDefinitions", [])
    check("tokens: 9 named power-token profiles (4 token-only + 5 token copies)",
          len(token_defs) == 9 and
          len([t for t in token_defs if t["tokenOnly"]]) == 4 and
          len([t for t in token_defs if not t["tokenOnly"]]) == 5,
          json.dumps([t["rulesName"] for t in token_defs]))
    check("tokens: every power-token profile names an arrival Situation",
          all(t.get("arrivalSources") for t in token_defs))
    flagged = {c["name"] for c in cards if c.get("tokenCopy")}
    check("tokens: tokenCopy flag on the five copy powers",
          flagged == {t["rulesName"] for t in token_defs if not t["tokenOnly"]}, str(sorted(flagged)))
    power_entries = [e for s in sits for e in s["escalation"] if e["type"] == "powerToken"]
    check("tokens: every escalation power entry covered by a token definition",
          {e["name"] for e in power_entries} == {t["rulesName"] for t in token_defs},
          f"uncovered: {sorted({e['name'] for e in power_entries} - {t['rulesName'] for t in token_defs})}")
    check("situations: securedReward 8 / worldConcludedReward 5 convenience fields",
          len([s for s in sits if s.get("securedReward")]) == 8 and
          len([s for s in sits if s.get("worldConcludedReward")]) == 5)
    bailiff = next(s for s in sits if s["id"] == "the-bailiff-calls-the-households")
    check("situations: Funding holdEffects expose Aftermath-step-4 effects (II, III)",
          [e["position"] for e in bailiff.get("holdEffects", [])] == ["II", "III"],
          json.dumps([e["position"] for e in bailiff.get("holdEffects", [])]))

    # ---- 13. behaviour mapping + catalogue
    unmapped = [c["id"] for c in cards if c["behaviour"]["effect"] == "UNMAPPED"]
    check("behaviour: all 145 definitions mapped to effect primitives", not unmapped, str(unmapped[:5]))
    check("behaviour: all primitives are typed", all(
        isinstance(p, dict) and p.get("type") for c in cards for p in c["behaviour"]["primitives"]))
    custom = [c["id"] for c in cards if c["behaviour"]["custom"]]
    check("behaviour: custom-code cards flagged", isinstance(custom, list) and len(custom) > 0,
          f"{len(custom)} cards")
    if CATALOGUE.exists():
        cat = CATALOGUE.read_text(encoding="utf-8")
        missing_cat = [c["id"] for c in cards if f"| {c['id']} |" not in cat]
        check("catalogue: card-catalogue.md covers every definition", not missing_cat, str(missing_cat[:5]))
        check("catalogue: countable-item reconciliation section present (165 total)",
              "**Total countable cards** | **165**" in cat)
    else:
        check("catalogue: card-catalogue.md exists", False, "run extract.py")

    # ---- 14. manual-pair identity + source range
    def block(lines, start_pat, end_pat):
        a = next(i for i, x in enumerate(lines) if x.strip() == start_pat)
        b = next(i for i, x in enumerate(lines) if x.strip() == end_pat)
        return a + 1, b + 1, lines[a:b]

    m1_lines = MANUAL.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    m2_lines = (ROOT / "manual2.md").read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    p1a, p1b, pt1 = block(m1_lines, "# Part Three: Card Reference", "# Timing and edge cases")
    p2a, p2b, pt2 = block(m2_lines, "# Part Three: Card Reference", "# Timing and edge cases")
    check("manuals: Part Three identical in manual.md and manual2.md", pt1 == pt2,
          f"manual.md:{p1a}-{p1b - 1} vs manual2.md:{p2a}-{p2b - 1}")
    check("manuals: dataset source range matches the RC1.0 Part Three headings",
          cm["source"]["partThree"] == [p1a, p1b - 1],
          f"meta {cm['source']['partThree']} vs found [{p1a},{p1b - 1}]")

    # ---- report
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    print(f"RC1.0 data validation — {passed}/{len(RESULTS)} checks passed\n")
    for name, ok, detail in RESULTS:
        if ok:
            print(f"PASS  {name}")
        else:
            print(f"FAIL  {name}  [{detail}]")
    print()
    if passed != len(RESULTS):
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS — 165 countable cards, 40/40 deck copies, 30 Situations "
          "(19/11), 16 specialists, 28 holdings, 4 attached permanents, 13 rewards, "
          "59 escalation entries, 8 faction musters, 9 power-token profiles all reconcile.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
