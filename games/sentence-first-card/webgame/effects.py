"""Printed Alice effects used during an attempt (illustrated rules pp. 26–33)."""

from itertools import combinations
import unicodedata


CAPABILITIES = ("Small", "Curiosity", "Lessons", "Tall", "Nerve", "Manners")


def name_key(name):
    """Ignore variant quotation, apostrophe and ligature spellings in display names."""
    return "".join(
        c for c in unicodedata.normalize("NFKC", name).casefold() if c.isalnum()
    )


def keyed(pairs):
    return {name_key(name): value for name, value in pairs.items()}


GEAR = keyed(
    {
        "A Cake Marked EAT ME": {"Tall": 2},
        "A Bottle Marked DRINK ME": {"Small": 2},
        "A Piece of the Mushroom": {"Tall": 1, "Small": 1},
        "The Rabbit's Fan": {"Small": 2},
        "The Little Golden Key": {"Curiosity": 2},
        "A Book Without Pictures": {"Lessons": 2},
        "The Thimble": {"Manners": 1, "Lessons": 1},
        "A Box of Comfits": {"Manners": 2},
        "A Clean Pocket": {"Small": 1, "Manners": 1},
        "A Slate and Pencil": {"Lessons": 1},
        "Dinah": {"Nerve": 1},
        "The Dodo": {"Manners": 1, "Lessons": 1},
        "Both Sides of It": {"Tall": 2, "Small": 2},
        "The Cheshire Cat": {"Curiosity": 3},
        "The Hatter at Alice's Elbow": {"Curiosity": 2},
        "A Moral": {"Lessons": 1, "Manners": 1},
        "The Gryphon": {"Nerve": 2},
        "The Puppy": {"Tall": 1},
        "Bill": {"Small": 1},
        "A Pardon": {"Manners": 2},
    }
)
FLEETING = set(
    map(
        name_key,
        (
            "A Cake Marked EAT ME",
            "A Bottle Marked DRINK ME",
            "The Cheshire Cat",
            "A Clean Pocket",
            "Guest",
        ),
    )
)
SOFT_SPOTS = keyed(
    {
        "The Queen of Hearts": {"Manners": 2, "Nerve": 2},
        "The Duchess": {"Tall": 2, "Lessons": 1},
        "The Caterpillar": {"Small": 2, "Curiosity": 1},
        "The Pigeon": {"Small": 2, "Lessons": 1},
        "The Hatter": {"Curiosity": 2, "Lessons": 1},
        "The King of Hearts": {"Tall": 2, "Curiosity": 1},
        "The Mock Turtle": {"Lessons": 2, "Manners": 1},
        "The White Rabbit": {"Small": 2, "Manners": 1},
        "The Mouse": {"Manners": 2, "Curiosity": 1},
        "Time Himself": {"Manners": 3, "Curiosity": 3},
        "The March Hare": {"Nerve": 2},
        "The Dormouse": {"Curiosity": 1, "Manners": 1},
        "The Cook": {"Nerve": 1, "Small": 1},
        "The Frog-Footman": {"Nerve": 2},
        "Bill the Lizard": {"Tall": 2},
        "The Lory": {"Lessons": 1, "Nerve": 1},
        "The Executioner": {"Lessons": 2},
        "Two, Five and Seven": {"Manners": 1, "Nerve": 1},
        "The Knave of Hearts": {"Curiosity": 2},
        "The Officers of the Court": {"Manners": 1, "Tall": 1},
    }
)
PEEVES = keyed(
    {
        "The Queen of Hearts": "visit",
        "The Duchess": "wonderland_voice",
        "The Caterpillar": "commit_Lessons",
        "The Pigeon": "commit_Tall",
        "The Hatter": "wonderland_verse",
        "The King of Hearts": "commit_item",
        "The Mock Turtle": "commit_Curiosity",
        "The White Rabbit": "peek",
        "The Mouse": "alice_speaking",
        "Time Himself": "commit_Manners",
    }
)
FIGURE_COST = keyed(
    {
        name: price
        for price, names in (
            (
                1,
                (
                    "The March Hare",
                    "The Dormouse",
                    "The Cook",
                    "The Frog-Footman",
                    "Bill the Lizard",
                    "The Lory",
                ),
            ),
            (
                2,
                (
                    "The Executioner",
                    "Two, Five and Seven",
                    "The Knave of Hearts",
                    "The Officers of the Court",
                ),
            ),
        )
        for name in names
    }
)
BOUND = set(
    map(
        name_key,
        ("Dripping Creature", "Footman", "Guest", "Card Soldier", "Lobster", "Juror"),
    )
)
VERSES = set(
    map(
        name_key,
        (
            "How Doth the Little Crocodile",
            "You Are Old, Father William",
            "Twinkle, Twinkle, Little Bat",
            "Speak Roughly to Your Little Boy",
        ),
    )
)
STATIC_RAISES = keyed(
    {
        "The Queen of Hearts": ("insist", "Nerve", 1),
        "The Duchess": ("insist", "Lessons", 1),
        "The Hatter": ("insist", "Curiosity", 1),
        "The King of Hearts": ("raise", "Nerve", 1),
        "The Mock Turtle": ("raise", "Lessons", 1),
        "The White Rabbit": ("insist", "Small", 1),
        "The Mouse": ("insist", "Lessons", 1),
        "Time Himself": ("insist", "Curiosity", 1),
        "The March Hare": ("insist", "Manners", 1),
        "Bill the Lizard": ("raise", "Small", 1),
        "The Frog-Footman": ("insist", "Nerve", 1),
        "The Executioner": ("insist", "Lessons", 1),
        "You Are Old, Father William": ("insist", "Lessons", 1),
        "Twinkle, Twinkle, Little Bat": ("insist", "Curiosity", 1),
        "The Witness Must Sit Down": ("raise", "Manners", 1),
        "Another Cup": ("insist", "Curiosity", 1),
        "A Question of Size": ("raise", "Tall", 1),
        "The White Gloves": ("raise", "Small", 1),
    }
)
FIRST_STAGE = set(
    map(name_key, ("The Frog-Footman", "The Knave of Hearts", "No Room! No Room!"))
)
LAST_STAGE = set(
    map(name_key, ("The Executioner", "Twinkle, Twinkle, Little Bat", "Overruled!"))
)
TRY_ONLY = set(
    map(
        name_key,
        (
            "The Witness Must Sit Down",
            "Another Cup",
            "A Question of Size",
            "The White Gloves",
            "Pass the Pepper",
            "Take Some More Tea",
            "Rule Forty-Two",
        ),
    )
)


def gear_caps(name, quarter):
    key = name_key(name)
    if key == "apieceofthemushroom" and quarter == "Wood":
        return {"Tall": 2, "Small": 2}
    return GEAR.get(key, {})


def retort_effect(name, *, stage, soft, lead_caps, solo, heart, pending, verse):
    key = name_key(name)
    if pending and (key == "stuffandnonsense" or key == "verygoodadvice" and verse):
        return {"op": "cancel"}
    if key == "ifyoupleasesir" and (soft or stage == 1):
        return {"op": "contribute", "caps": {"Manners": 2}}
    if soft:
        return None
    if key == "beginatthebeginning":
        return {"op": "satisfy"}
    if key == "nothingbutapackofcards" and stage == 3:
        return {
            "op": "contribute",
            "caps": {"Nerve": 3 if heart else 2, "Tall": 3 if heart else 2},
        }
    if key == "thelongwayround" and stage == 1:
        return {"op": "contribute", "caps": {"Small": 2, "Curiosity": 1}}
    caps = {
        "curiouserandcuriouser": {"Curiosity": 2, "Tall": 2},
        "pretendingtobetwopeople": lead_caps,
        "alittlecourage": {"Nerve": 2},
        "herowntwofeet": {"Tall": 2 if solo else 1, "Nerve": 2 if solo else 1},
    }.get(key)
    if caps:
        return {"op": "contribute", "caps": caps}
    return None


def can_raise(requirements, cap, insist):
    return requirements.get(cap, 0) < 3 and (
        cap in requirements or insist and len(requirements) < 3
    )


def requirements_after(original, effect, *, heart=False):
    """Re-evaluate just the surviving modifier on the printed row. Never replay instant effects."""
    result = dict(original)
    op = effect.get("op")
    cap = effect.get("cap")
    if op in ("raise", "insist", "heart_insist") and can_raise(
        result, cap, op != "raise"
    ):
        value = (2 if heart else 1) if op == "heart_insist" else effect["value"]
        result[cap] = min(3, result.get(cap, 0) + value)
    elif (
        op == "pigeon"
        and result.get("Tall", 0) >= 2
        and can_raise(result, "Manners", True)
    ):
        result["Tall"] -= 1
        result["Manners"] = min(3, result.get("Manners", 0) + effect.get("value", 1))
    elif op == "exchange":
        other = effect["other"]
        if cap in result and other in result and result[cap] != result[other]:
            result[cap], result[other] = result[other], result[cap]
    elif op == "replace" and result.get(cap) == 1 and effect["other"] not in result:
        del result[cap]
        result[effect["other"]] = 2
    elif op == "pepper" and "Manners" in result and "Nerve" not in result:
        result["Nerve"] = result.pop("Manners")
    elif op == "tea" and result.get("Manners") == 2 and "choice" in effect:
        result["Manners"] += 1 if effect["choice"] == "raise" else -1
    return result


def objections(
    name,
    req,
    *,
    stage,
    soft,
    quarter,
    lead_caps,
    visitors,
    eligible_visitors,
    second_caps,
    gear,
    shush,
    other_doors,
    heated_persons,
    alice_coins,
    heart=False,
    potent=1,
):
    """Yield only choices with a positive matching target in this response window.

    visitors maps eligible aspect IDs to capabilities, gear maps eligible item IDs
    to capabilities, and shush contains the non-leading visitors and items eligible now.
    """
    k = name_key(name)
    if soft and (k in BOUND or k in FIGURE_COST or k in TRY_ONLY):
        return
    if (
        k in FIRST_STAGE
        and (soft or stage != 1)
        or k in LAST_STAGE
        and (soft or stage != 3)
    ):
        return
    if k in STATIC_RAISES:
        op, cap, value = STATIC_RAISES[k]
        if can_raise(req, cap, op == "insist"):
            yield {"op": op, "cap": cap, "value": potent if value == 1 else value}
    elif k == "offwithherhead" and can_raise(req, "Nerve", True):
        yield {"op": "heart_insist", "cap": "Nerve"}
    elif k in BOUND or k == "thelory":
        for cap in req:
            if (
                k == "thelory"
                and cap not in ("Manners", "Lessons")
                and not (quarter == "Hall" and cap == "Curiosity")
            ):
                continue
            if can_raise(req, cap, False):
                yield {"op": "raise", "cap": cap, "value": potent}
    elif k == "thedormouse":
        for left, right in combinations(req, 2):
            if req[left] != req[right]:
                yield {"op": "exchange", "cap": left, "other": right}
    elif k == "thepigeon":
        if requirements_after(req, {"op": "pigeon"}) != req:
            yield {"op": "pigeon", **({"value": potent} if potent > 1 else {})}
    elif k == "twofiveandseven":
        for cap, level in req.items():
            if level == 1:
                for other in CAPABILITIES:
                    if other not in req:
                        yield {"op": "replace", "cap": cap, "other": other}
    elif k == "thecook" and alice_coins:
        yield {"op": "lose_coin"}
    elif k in ("thecaterpillar", "howdoththelittlecrocodile") and "Lessons" in req:
        for member, caps in (
            eligible_visitors if k == "thecaterpillar" else visitors
        ).items():
            if "Lessons" in caps:
                yield {"op": "ignore_lessons", "target": member}
    elif k == "theknaveofhearts":
        for item, caps in gear.items():
            if req.keys() & caps.keys():
                yield {"op": "ignore_item", "target": item}
    elif k == "theofficersofthecourt" and stage == 2:
        for cap in req:
            if cap in second_caps:
                yield {"op": "block_second", "cap": cap}
    elif k == "speakroughlytoyourlittleboy":
        for target, caps in shush.items():
            if req.keys() & caps.keys():
                yield {"op": "shush", "target": target}
    elif k == "noroomnoroom" and "Manners" in req:
        yield {"op": "turned_away", "condition": "manners"}
    elif k == "overruled" and heart:
        yield {"op": "overruled", "condition": "active_heart"}
    elif k == "passthepepper" and "Manners" in req and "Nerve" not in req:
        yield {"op": "pepper"}
    elif k == "takesomemoretea" and req.get("Manners") == 2 and other_doors:
        yield {"op": "tea"}
    elif k == "considermydear":
        for person in heated_persons:
            yield {"op": "soothe", "target": person}
    elif k == "rulefortytwo" and "Tall" in lead_caps and can_raise(req, "Tall", True):
        yield {"op": "rule42"}
