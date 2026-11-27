"""Founding and campaign exceptions. Items and roster members use distinct instance IDs.

Dice, choices and externally resolved game events are explicit. Callers supply eligibility
from other procedures where the same item or unit is subject to more than one rule.
"""

from copy import deepcopy
from .accessories import exclusion as attachment_eligibility
from .ambush import _count, _distance, _unit_ids
from .cachebattle import _flag
from .checks import characteristic, _records
from .founding_tables import RULES as founding_rules, ordinary_role, price_query, trainee_item_reasons
from .holdings import deputy_cap, line_ratio
from .n137 import founding_budget
from .n147 import duties
from .n232 import concurrent as contract_capacity
from .n413 import rolled_profile
from .personal_gear import carry_limit
from .rounds import d6
from .scenarios import _d3
from .skill_data import groups as skill_catalogue

RECORDS = {r["id"][2:]: r for r in _records()}
ORDINARY = tuple("abcdef")
COMMAND = ("commander", "deputy")
FAVOURS = ("wounding", "recovery", "activation", "accuracy")
RULES = {}


def register(*names):
    def add(fn):
        RULES.update({"m." + name: fn for name in names})
        return fn

    return add


def _role(value):
    """Accept the role labels used by founding profiles and campaign advancement."""
    aliases = {
        "ordinary deputy": "deputy",
        "special deputy": "special_deputy",
        "line member": "line",
        "regular line member": "line",
        "heavy line member": "heavy_line",
        "handling commander": "handling_commander",
        "ability commander": "ability_commander",
    }
    return aliases.get(value, value)


def _enum(value, choices):
    if value not in choices:
        raise ValueError(f"Choose from {choices}")
    return value


def _dice(faces, number):
    if not isinstance(faces, list) or len(faces) != number:
        raise ValueError(f"Supply {number} dice")
    return [d6(face) for face in faces]


def _params(name):
    return RECORDS[name]["parameters"]


_HOST_CLASSES = {"sidearm": "sidearm", "standard ranged": "basic", "specialist ranged": "special",
                 "heavy ranged": "heavy", "contact": "contact"}
_ATTACHMENT_ROWS = {
    "quiet_attachment": 48, "boosted_light_cell": 49, "cover_optic": 50, "short_band_attachment": 51,
    "aim_optic": 52, "action_cost_attachment": 53, "range_substitution_optic": 54,
}
_EXCLUSIVE_ATTACHMENTS = {"aim_optic", "cover_optic", "range_substitution_optic"}
_ATTACHMENT_ALIASES = {
    "muzzle_cover": "quiet_attachment", "m.attachment_quiet": "quiet_attachment",
    "m.attachment_pack": "boosted_light_cell",
    "thermal_optic": "cover_optic", "m.attachment_cover_optic": "cover_optic",
    "aiming_projector": "short_band_attachment", "m.attachment_short_bonus": "short_band_attachment",
    "stationary_optic": "aim_optic", "m.attachment_aim_bonus": "aim_optic",
    "heavy_support": "action_cost_attachment", "m.attachment_cost_reduction": "action_cost_attachment",
    "distance_optic": "range_substitution_optic", "m.attachment_range_substitute": "range_substitution_optic",
}


def _purchase_set(item, members):
    carrier = item.get("owner_id")
    officer = ordinary_role(members.get(carrier)) in COMMAND
    return carrier, item.get("loadout_id") if officer else None


def _founding_hosts(members, purchases):
    """Index all proposed weapons before validating their accessories, in either purchase order."""
    instances, types_by_set = {}, {}
    for position, item in enumerate(purchases, 1):
        if item.get("category") not in _HOST_CLASSES:
            continue
        key = _purchase_set(item, members)
        types_by_set.setdefault(key, set()).add(item.get("item_id"))
        quantity = _count(item.get("quantity", 1))
        if "instance_ids" in item:
            ids = _unit_ids(item["instance_ids"])
            if len(ids) != quantity or "instance_id" in item:
                raise ValueError("Supply one distinct weapon instance ID for each copy")
        elif quantity == 1:
            ids = _unit_ids([item.get("instance_id", f"{key[0]}.purchase.{position}")])
        elif "instance_id" in item:
            raise ValueError("Use instance_ids to identify individual copies in a bulk purchase")
        else:
            ids = []
        for instance in ids:
            if instance in instances:
                raise ValueError("Each named weapon instance must be unique")
            instances[instance] = key, item
    return instances, types_by_set


def _founding_attachment_fits(attachment, weapon, affiliation):
    category = weapon["category"]
    rapid, circular = weapon.get("rapid", False), weapon.get("circular", False)
    if attachment == "cover_optic" and weapon["list"] == affiliation and "item_id" in weapon:
        offers = _params(f"roster_{affiliation}_founding_prices")[category]
        offer = next((row for row in offers if row["item_id"] == weapon["item_id"]), None)
        if offer is not None:
            modes = _params(offer["rule"][2:])
            chosen = offer.get("included_modes", ["standard"] if "standard" in modes else list(modes))
            if chosen and all("m.shot_variable_hits" in modes[m]["properties"]
                              or "m.area_circle_declare" in modes[m]["properties"] for m in chosen):
                return False
    item_id = weapon.get("item_id", "")
    profile = item_id if item_id.startswith("m.") else f"m.profile_catalogue_{item_id}"
    return attachment_eligibility(None, _ATTACHMENT_ROWS[attachment], _HOST_CLASSES[category],
                                  host_profile=profile, rapid=rapid, circular=circular)["may_attach"]


@register("roster_select_founders")
def founders(*, affiliation, mode, funds, purchases, exchanged_starting_gear=None, recruit_roles=None,
             complete_roster=False, starting_gear_ids=None):
    """Settle a founding budget, with optional recruitment costs from the selected roster.

    Exchanges can be assigned to a purchase through its replaces list. The separate
    exchanged_starting_gear input supports an already grouped single-recruit exchange.
    For per-carrier checks, recruit_roles maps member IDs to roles and each
    purchase supplies owner_id. loadout_id distinguishes officer equipment sets.
    The default ID for issued protection is '<member>.starting_protection'.
    starting_gear_ids can identify that item per member. A weapon purchase can
    name its instance_id (or instance_ids for a batch) for host_instance references.
    """
    _enum(affiliation, ORDINARY)
    _enum(mode, ("campaign", "standalone"))
    profiles = _params(f"roster_standard_{affiliation}_profiles")
    members = recruit_roles if isinstance(recruit_roles, dict) else None
    roles = [ordinary_role(role) for role in (members.values() if members is not None else recruit_roles or [])]
    if any(role not in profiles for role in roles):
        return {"permitted": False, "funds": funds}
    denied = {"permitted": False, "funds": funds}
    issued_to, list_buyers = {}, set()
    if members is not None:
        overrides = {} if starting_gear_ids is None else starting_gear_ids
        for carrier, rank in members.items():
            if profiles[ordinary_role(rank)]["starting_protection"] != "none":
                instance = overrides.get(carrier, f"{carrier}.starting_protection")
                _unit_ids([instance])
                if instance in issued_to:
                    raise ValueError("Each member's initial protection needs a distinct ID")
                issued_to[instance] = carrier
        if set(overrides) - set(issued_to.values()):
            return denied
        hosts, types_by_set = _founding_hosts(members, purchases)
        if set(hosts) & set(issued_to):
            raise ValueError("Purchased and issued items must have distinct instance IDs")
    elif starting_gear_ids is not None:
        raise ValueError("Identify the roster members to name their starting gear")
    member_costs = [profiles[role]["cost"] for role in roles]
    if _flag(complete_roster):
        deputies = roles.count("deputy")
        ratio = line_ratio("ordinary", roles.count("commander"), deputies, roles.count("trainee"),
                           roles.count("line member"), 0)
        if not ratio["permitted"] or (mode == "campaign" and not deputy_cap("ordinary", True, deputies)["permitted"]):
            return {"permitted": False, "funds": funds}
    item_costs = []
    auxiliary_counts = {}
    carried_slots = {}
    carrying_harness_sets = set()
    exclusive_hosts = set()
    line_special_issued = False
    returned = _unit_ids(exchanged_starting_gear or [])[:]
    has_list_purchase = False
    for item in purchases:
        quantity = _count(item.get("quantity", 1))
        if quantity == 0:
            raise ValueError("A purchase must include at least one copy")
        owner = ordinary_role(item.get("owner_role"))
        carrier = item.get("owner_id")
        if members is not None:
            if carrier not in members:
                return {"permitted": False, "funds": funds}
            rank = ordinary_role(members[carrier])
            if owner is not None and owner != rank:
                return {"permitted": False, "funds": funds}
            owner = rank
        elif carrier is not None:
            raise ValueError("Supply recruit_roles keyed by member ID for named equipment assignments")
        if complete_roster and owner is not None and owner not in roles:
            return {"permitted": False, "funds": funds}
        on_list = item["list"] == affiliation
        eligible_market = mode == "standalone" and item["list"] == "market" and item["market_permitted"]
        replacements = _unit_ids(item.get("replaces", []))
        if not (on_list or eligible_market) or not _flag(item["role_permits"]) or (replacements and not on_list):
            return {"permitted": False, "funds": funds}
        if owner in ("line member", "specialist"):
            category = item.get("category")
            if category == "heavy ranged" or (category == "specialist ranged" and (line_special_issued or quantity > 1)):
                return {"permitted": False, "funds": funds}
            if category == "specialist ranged":
                line_special_issued = True
        has_list_purchase |= on_list
        if members is not None and on_list:
            list_buyers.add(carrier)
            if any(issued_to.get(instance) != carrier for instance in replacements):
                return denied
        returned.extend(replacements)
        host = item.get("host_instance")
        owned_hosts = item.get("owned_hosts", [])
        item_id = item.get("item_id")
        attachment = _ATTACHMENT_ALIASES.get(item_id, item_id)
        if members is not None:
            key = _purchase_set(item, members)
            owned_hosts = types_by_set.get(key, set())
            if host is not None:
                if host not in hosts or hosts[host][0] != key:
                    return denied
                owned_hosts = {hosts[host][1].get("item_id")}
            if attachment in _ATTACHMENT_ROWS:
                if host is None:
                    return {"request": "identify_attachment_host", "member": carrier}
                if attachment in _EXCLUSIVE_ATTACHMENTS and (quantity != 1 or host in exclusive_hosts):
                    return denied
                if not _founding_attachment_fits(attachment, hosts[host][1], affiliation):
                    return denied
        if on_list and item_id is not None:
            listing = founding_rules[f"m.roster_{affiliation}_founding_prices"](
                category=item["category"], item_id=item["item_id"], funds=funds, quantity=quantity,
                owner_role=owner, owned_hosts=owned_hosts,
                already_owned=item.get("already_owned", 0),
                conflicting_attachment=item.get("conflicting_attachment", False) or host in exclusive_hosts,
            )
            if not listing["permitted_by_listing"]:
                return {"permitted": False, "funds": funds}
            if host is not None and listing["offer"].get("exclusive_attachment"):
                if quantity > 1:
                    return {"permitted": False, "funds": funds}
                exclusive_hosts.add(host)
            item_costs.append(funds - listing["remaining_funds"])
            slots = listing["offer"].get("weapon_slots", 0)
            equipment_rule = listing["offer"].get("rule")
        else:
            price = _count(item["price"])
            if owner == "trainee" and trainee_item_reasons(
                    profiles["trainee"]["equipment_restrictions"], item.get("category"), price, 0):
                return {"permitted": False, "funds": funds}
            item_costs.append(quantity * price)
            slots = item.get("weapon_slots")
            equipment_rule = item.get("item_id")
            if members is not None and attachment in _EXCLUSIVE_ATTACHMENTS:
                exclusive_hosts.add(host)
            if members is not None and slots is None and item.get("category") in (
                    "standard ranged", "contact", "sidearm", "heavy ranged", "specialist ranged"):
                raise ValueError("Supply weapon_slots for an unlisted weapon assigned to a carrier")
        if members is not None:
            loadout = item.get("loadout_id") if owner in COMMAND else None
            key = (carrier, loadout)
            if equipment_rule == "m.profile_catalogue_auxiliary_three_inch_reach":
                slots = 0
                auxiliary_counts[key] = auxiliary_counts.get(key, 0) + quantity
                if auxiliary_counts[key] > 10:
                    return denied
            carried_slots[key] = carried_slots.get(key, 0) + quantity * _count(0 if slots is None else slots)
            if equipment_rule == "m.equipment_increase_carry_capacity":
                carrying_harness_sets.add(key)
    if any(slots > carry_limit(False, key in carrying_harness_sets) for key, slots in carried_slots.items()):
        return {"permitted": False, "funds": funds}
    budget = founding_budget(mode="independent" if mode == "standalone" else "other_campaign",
                            eligible_member_costs=member_costs, eligible_equipment_costs=item_costs, limit=funds)
    if not budget["permitted"] or (returned and not has_list_purchase):
        return {"permitted": False, "funds": funds}
    if members is not None and (len(set(returned)) != len(returned)
                                or any(issued_to.get(instance) not in list_buyers for instance in returned)):
        return denied
    return {
        "permitted": True,
        "funds": budget["reserve"],
        "returned_to_stock": _unit_ids(returned),
    }


@register("roster_record_members")
def record_member(*, member, ratings, equipment, roster_members, mode):
    _enum(mode, ("campaign", "standalone"))
    roster = _unit_ids([*_unit_ids(roster_members), member])
    return {
        "members": roster,
        "card": {"member": member, "ratings": deepcopy(ratings), "equipment": _unit_ids(equipment)},
        "roster_mode": mode,
    }


@register("roster_attachment_cap")
def attachment(*, existing_marked_on_same_host, new_marked):
    return {"allowed": not (_count(existing_marked_on_same_host) and _flag(new_marked))}


def _inventory(
    *,
    rank,
    stage,
    stock,
    issued,
    carried,
    returned_gear=None,
    new_is_gear=False,
    class_permitted=True,
    proposed_set_slots=0,
    alternate_set=False,
    extra_set_roles=COMMAND,
    max_slots=3,
    heavy_armour_only=False,
    category=None,
):
    rank = _role(rank)
    _enum(stage, ("recruit", "post_battle"))
    reserve = _unit_ids(stock)
    items = _unit_ids(carried)
    returns = _unit_ids(returned_gear or [])
    if not set(returns) <= set(items) or set(items) & set(reserve):
        raise ValueError("Identify distinct issued and stashed instances and carried gear to return")
    legal = (
        issued in reserve
        and _flag(class_permitted)
        and _count(proposed_set_slots) <= max_slots
        and (not _flag(alternate_set) or rank in extra_set_roles)
        and (not returns or _flag(new_is_gear))
        and (not heavy_armour_only or category == ("protection" if new_is_gear else "contact"))
    )
    if not legal:
        return {"permitted": False, "stock": reserve, "carried": items}
    return {
        "permitted": True,
        "stock": [v for v in reserve if v != issued] + returns,
        "carried": [v for v in items if v not in returns] + [issued],
    }


def _issue_proc(name, extra_set_roles, contact=False):
    def apply(
        *,
        rank,
        stage,
        stock,
        issued,
        carried,
        returned_gear=None,
        new_is_gear=False,
        class_permitted=True,
        proposed_set_slots=0,
        alternate_set=False,
        category=None,
        early_form=False,
        fourth_weapon_ruling=None,
    ):
        rank = _role(rank)
        cap = 3
        if contact and rank == "line" and early_form and proposed_set_slots == 4:
            if stage == "post_battle" and fourth_weapon_ruling is None:
                return {"request": "resolve_fourth_issued_weapon", "unchanged_stock": _unit_ids(stock)}
            if stage == "recruit" or _flag(fourth_weapon_ruling):
                cap = 4
        return _inventory(
            rank=rank,
            stage=stage,
            stock=stock,
            issued=issued,
            carried=carried,
            returned_gear=returned_gear,
            new_is_gear=new_is_gear,
            class_permitted=class_permitted,
            proposed_set_slots=proposed_set_slots,
            alternate_set=alternate_set,
            category=category,
            extra_set_roles=extra_set_roles,
            max_slots=cap,
            heavy_armour_only=contact and rank == "heavy_line",
        )

    RULES["m." + name] = apply


_issue_proc("roster_assign_stock", COMMAND)
_issue_proc("ranked_roster_inventory", COMMAND)
_issue_proc("ritual_roster_issue", (*COMMAND, "special_deputy"))
_issue_proc(
    "contact_roster_inventory", (*COMMAND, "handling_commander", "ability_commander"), contact=True
)


def _composition(
    family,
    commanders,
    deputies,
    line,
    trainees=0,
    special_deputies=0,
    heavy_line=0,
    campaign_founding=False,
    founding=False,
    matching_branch_line=None,
):
    c, d, l, t, s, h = map(_count, (commanders, deputies, line, trainees, special_deputies, heavy_line))
    if family == "ranked":
        valid = c == 1 and t >= l and d <= 3
    else:
        valid = c == 1 and l >= c + d + s + h
        if family == "ritual":
            valid &= s <= 1
        if family == "patrol":
            valid &= d <= 2 and (not founding or 2 <= _count(matching_branch_line) <= l)
        elif campaign_founding:
            valid &= d <= 2
    return {"legal": valid}


@register("flexible_roster_stock")
def flexible_stock(*, stage, commanders=0, deputies=0, line=0, campaign_founding=False, issue=None):
    if stage == "composition":
        return _composition("flexible", commanders, deputies, line, campaign_founding=campaign_founding)
    return _inventory(stage=stage, **issue)


@register("patrol_composition")
def patrol(
    *, stage, commanders=0, deputies=0, line=0, founding=False, matching_branch_line=None, issue=None
):
    if stage == "composition":
        return _composition(
            "patrol",
            commanders,
            deputies,
            line,
            founding=founding,
            matching_branch_line=matching_branch_line,
        )
    return _inventory(stage=stage, extra_set_roles=(*COMMAND, "line", "trainee"), **issue)


@register("ranked_roster_composition")
def ranked(*, commanders, deputies, line, trainees):
    return _composition("ranked", commanders, deputies, line, trainees=trainees)


@register("ritual_roster_roles")
def ritual(*, commanders, deputies, special_deputies, line, campaign_founding=False):
    return _composition(
        "ritual",
        commanders,
        deputies,
        line,
        special_deputies=special_deputies,
        campaign_founding=campaign_founding,
    )


@register("contact_roster_composition")
def contact(*, commander_forms, deputies, line, heavy_line, campaign_founding=False):
    for mode in commander_forms:
        _enum(_role(mode), ("handling_commander", "ability_commander"))
    return _composition(
        "contact",
        len(commander_forms),
        deputies,
        line,
        heavy_line=heavy_line,
        campaign_founding=campaign_founding,
    )


@register("flexible_roster_captives")
def captive(*, held_after_rescue_opportunity, value):
    sell = _flag(held_after_rescue_opportunity)
    return {"sell": sell, "currency": _count(value) if sell else 0}


@register("flexible_roster_death_bounty")
def death(*, deleted_opponent_values):
    fees = [5 * ((_count(v) + 9) // 10) for v in deleted_opponent_values]
    return {"fees": fees, "currency": sum(fees)}


@register("flexible_roster_contracts")
def contracts(*, hire_kind, named=False, otherwise_eligible=True, proposed_hires=None):
    _enum(hire_kind, ("contract_specialist", "temporary_hand", "named_individual"))
    permitted = _flag(otherwise_eligible) and (hire_kind != "contract_specialist" or _flag(named))
    if proposed_hires is not None:
        permitted &= contract_capacity(**proposed_hires)["allowed"]
    return {
        "permitted": permitted,
        "hunter_procedures": list(_HUNTER) if hire_kind == "contract_specialist" and permitted else [],
    }


_HUNTER = ("m.hire_contract_death_fee", "m.hire_contract_capture_fee", "m.hire_contract_renew")


@register("flexible_roster_duties")
def flexible_duty(*, rank, in_recovery, captive, duties_taken, duty):
    rank = _role(rank)
    return duties(
        rank=rank, in_recovery=in_recovery, captive=captive, duties_taken=duties_taken, duty=duty
    )


def _advancement(rank, experience, advancement_total=None):
    if rank == "transformed":
        return {"experience": 0, "method": None, "may_specialize": False}
    line = rank in ("line", "heavy_line")
    if advancement_total is not None and not 2 <= _count(advancement_total) <= 12:
        raise ValueError("Expected a two-dice total")
    method = (
        "line_table"
        if line
        else (
            "commander"
            if rank in ("commander", "handling_commander", "ability_commander")
            else "deputy"
            if rank in ("special_deputy", "deputy")
            else "specialist"
        )
    )
    return {
        "experience": _count(experience),
        "method": method,
        "may_specialize": line and advancement_total in (2, 12),
    }


for _key, _roles in {
    "flexible_roster_experience": ("commander", "deputy", "line", "specialist"),
    "ritual_roster_advance": (
        "commander",
        "special_deputy",
        "deputy",
        "line",
        "specialist",
        "transformed",
    ),
    "contact_roster_advancement": (
        "handling_commander",
        "ability_commander",
        "deputy",
        "line",
        "heavy_line",
        "specialist",
    ),
}.items():

    def _advance_rule(roles):
        def apply(*, rank, experience, advancement_total=None):
            rank = _role(rank)
            return _advancement(_enum(rank, roles), experience, advancement_total)

        return apply

    RULES["m." + _key] = _advance_rule(_roles)


@register("flexible_roster_ranks")
def hierarchy(*, rank):
    rank = _role(rank)
    standard = "deputy" if rank == "special_deputy" else rank
    extra = {"commander": 2, "deputy": 1}.get(standard, 0)
    return {"ordinary_rank": standard, "additional_group_members": extra}


@register("ritual_roster_hierarchy")
def ritual_hierarchy(*, rank, promoted_to_commander=False):
    rank = _role(rank)
    return {
        **hierarchy(rank=rank),
        "can_succeed_commander": rank in ("deputy", "line", "specialist"),
        "grant_command_skill": _flag(promoted_to_commander) and rank in ("deputy", "line", "specialist"),
    }


@register("flexible_roster_skills")
def skill_groups(*, groups, rank):
    rank = _role(rank)
    ordered = _unit_ids(groups)
    if len(ordered) != 4 or "command" in ordered:
        raise ValueError("Choose four distinct non-command skill groups")
    unknown = [group for group in ordered if group not in skill_catalogue()]
    if unknown:
        return {"permitted": False, "unknown_groups": unknown}
    if rank == "line":
        return {"no_printed_access_row": True}
    _enum(rank, ("commander", "deputy", "specialist"))
    return {
        "primary": ordered[:2] + (["command"] if rank == "commander" else []),
        "secondary": ordered[2:] + (["command"] if rank == "deputy" else []),
    }


def _succession(rows, rank_mapping, *, advancement_order, chosen, kind):
    _unit_ids([x["id"] for x in rows])
    pool = []
    for row in rows:
        if _role(row["role"]) in rank_mapping:
            pool.append(
                (
                    rank_mapping[_role(row["role"])],
                    _count(row["command_target"]),
                    _count(row["advancements"]),
                    row,
                )
            )
    if not pool:
        return {"successor": None}
    best = min(x[:2] for x in pool)
    selected = [x for x in pool if x[:2] == best]
    if len({x[2] for x in selected}) > 1:
        if advancement_order is None:
            return {
                "request": "choose_advancement_comparison",
                "candidates": [x[3]["id"] for x in selected],
            }
        op = {"most": max, "fewest": min}[_enum(advancement_order, ("most", "fewest"))]
        threshold = op(x[2] for x in selected)
        selected = [x for x in selected if x[2] == threshold]
    if len(selected) > 1 and chosen is None:
        return {"request": "choose_successor", "candidates": [x[3]["id"] for x in selected]}
    finalist = next((x[3] for x in selected if chosen is None or x[3]["id"] == chosen), None)
    if not finalist:
        raise ValueError("Selected member is not in the final tie")
    role = "commander"
    if kind == "contact":
        form = _enum(finalist["form"], ("early", "later"))
        role = "handling_commander" if form == "early" else "ability_commander"
    return {
        "successor": finalist["id"],
        "new_role": role,
        "keep_ratings": True,
        "future_access": "commander",
        "grant_command_skill": kind == "ritual",
    }


@register("flexible_roster_succession")
def flexible_succession(*, candidates, rank_tier_mapping=None, advancement_order=None, chosen=None,
                        commander_status="killed"):
    _enum(commander_status, ("present", "recovering", "captive", "retired", "killed", "dead"))
    if commander_status == "retired":
        # Only death invokes the special page 126 referral. In other respects
        # this commander follows the ordinary campaign commander rules.
        return _succession(candidates, {"deputy": 0, "specialist": 1, "line": 2},
                           advancement_order=advancement_order, chosen=chosen, kind="flexible")
    if commander_status not in ("dead", "killed"):
        return {"succession_triggered": False}
    if rank_tier_mapping is None:
        return {"request": "map_referenced_roster_roles"}
    if not set(rank_tier_mapping.values()) <= {0, 1}:
        raise ValueError("Map the deputy tier to zero and the line tier to one")
    return _succession(
        candidates,
        {_role(role): tier for role, tier in rank_tier_mapping.items()},
        advancement_order=advancement_order,
        chosen=chosen,
        kind="flexible",
    )


def _native_succession(name, kind):
    def select(*, candidates, advancement_order=None, chosen=None, commander_status="killed"):
        _enum(commander_status, ("present", "recovering", "captive", "retired", "killed", "dead"))
        if commander_status not in ("retired", "killed", "dead"):
            return {"succession_triggered": False}
        return _succession(
            candidates,
            {"deputy": 0, "line": 1, "specialist": 1},
            advancement_order=advancement_order,
            chosen=chosen,
            kind=kind,
        )

    RULES["m." + name] = select


_native_succession("ritual_roster_succession", "ritual")
_native_succession("contact_roster_succession", "contact")


@register("flexible_roster_support")
def flexible_support(*, standing, ruling_at_nine=None):
    score = _count(standing)
    if score == 9 and ruling_at_nine is None:
        return {"request": "capacity_at_nine"}
    return {"capacity": _count(ruling_at_nine) if score == 9 else max(1, score // 5)}


def _territory(affiliation, phase, held_by, enhancement):
    _enum(phase, ("setup", "occupation", "takeover", "benefits"))
    return {
        "permanent_home_settlement": True,
        "claim_permitted": (phase == "occupation" and held_by == "none")
        or (phase == "takeover" and held_by == "rival"),
        "ordinary_benefits": True,
        "enhanced_as": affiliation if enhancement else None,
    }


@register("flexible_roster_territory")
def flexible_territory(*, phase, held_by, commander_origin=None):
    if commander_origin is not None:
        _enum(commander_origin, ORDINARY)
    return _territory(commander_origin, phase, held_by, True)


@register("flexible_roster_auxiliaries")
def flexible_auxiliary(*, reserved_for_one_roster, ordinary_requirements_met):
    return {"permitted": not _flag(reserved_for_one_roster) and _flag(ordinary_requirements_met)}


@register("flexible_roster_origin")
def origin(
    *, stage, rank, origin=None, funds=0, requested_origin=None, item_affiliation=None, category=None
):
    rank = _role(rank)
    if stage == "assign":
        _enum(requested_origin, ORDINARY)
        permitted = origin is None and _count(funds) >= 30
        return {
            "permitted": permitted,
            "origin": requested_origin if permitted else origin,
            "funds": funds - 30 if permitted else funds,
        }
    _enum(stage, ("purchase",))
    allowed = (
        origin in ORDINARY
        and origin == item_affiliation
        and (category == "listed" or category in ("status", "companion") and rank in COMMAND)
    )
    return {
        "origin_purchase": allowed,
        "price_source": f"m.roster_{origin}_founding_prices"
        if allowed and category == "listed"
        else None,
    }


@register("patrol_base_assault")
def base_assault(*, doors, chosen_locked, patrol_side):
    ids = _unit_ids(doors)
    locked = _unit_ids(chosen_locked)
    if not set(locked) <= set(ids):
        raise ValueError("Lock only placed doors")
    return {
        "format": "walled",
        "terrain_placed_by": patrol_side,
        "locked_for_opponents": locked,
        "treated_unlocked_by_patrol": ids,
        "patrol_can_relock": ids,
        "home_advantage_side": patrol_side,
    }


@register("patrol_base_returns")
def base_returns(*, stage, die=None, challenger_won=False):
    _enum(stage, ("income", "assault_end"))
    return {
        "patrol_income": 10 * d6(die) if stage == "income" else 0,
        "challenger_standing": 5 if stage == "assault_end" and challenger_won else 0,
        "patrol_retains_base": True,
    }


@register("patrol_holding_stakes")
def patrol_stakes(*, phase, patrol_is_challenger=False, nominated_holder=None):
    if phase == "setup":
        return {"initial_holdings": ["permanent_base"]}
    _enum(phase, ("occupation", "takeover"))
    if phase == "takeover" and not patrol_is_challenger:
        return {"stake": "permanent_base", "transfer_allowed": False}
    allowed = nominated_holder == ("none" if phase == "occupation" else "rival")
    return {"permitted": allowed, "on_patrol_win": "m.patrol_holding_disposition" if allowed else None}


@register("patrol_holding_disposition")
def disposition(*, action, patrol_id, linked_enterprises=None, recipient=None, die=None):
    if action == "assign":
        if not recipient or recipient == patrol_id:
            raise ValueError("Select another participating side")
        return {
            "holder": recipient,
            "linked_enterprises_transferred": _unit_ids(linked_enterprises or []),
            "standing": 0,
        }
    _enum(action, ("retain", "successful_defence"))
    return {"holder": patrol_id, "ordinary_benefit": False, "standing": _d3(die) + 1}


@register("patrol_replacement_trainee")
def replacement_trainee(*, deleted_dead_or_retired, already_claimed, accept):
    ok = _count(deleted_dead_or_retired) > 0 and not _flag(already_claimed) and _flag(accept)
    return {
        "add_standard_trainee": ok,
        "cost": 0,
        "starting_profile": "m.patrol_role_profiles" if ok else None,
    }


@register("patrol_purchase_list")
def patrol_price(
    *, branch, list_name, category, item_id, funds, owned_hosts=None, conflicting_attachment=False
):
    types = ("standard branch", "upgraded branch")
    _enum(branch, types)
    _enum(list_name, (*types, "general gear"))
    result = price_query(_params("patrol_purchase_list")[list_name])(
        category,
        item_id,
        funds,
        owned_hosts=owned_hosts or [],
        conflicting_attachment=conflicting_attachment,
    )
    if (
        list_name in types
        and list_name != branch
        or result["offer"].get("required_branch", branch) != branch
    ):
        result["reasons"].append("branch_restricted")
        result.update(permitted_by_listing=False, remaining_funds=funds)
    result["recipient_scope"] = "side" if category == "side equipment" else "member"
    return result


@register("classification_module_entry")
def classification(
    *,
    organizer_enabled,
    unanimous,
    stage,
    requested,
    prior=None,
    mandatory=None,
    starting_template=None,
    between_battles=False,
    prior_voluntary_switch=False,
    authorized_override=False,
    hired_support=None,
    auxiliaries=None,
):
    if not (_flag(organizer_enabled) and _flag(unanimous)):
        return {"active": False}
    _enum(requested, (1, 2))
    _enum(stage, ("found", "change"))
    if stage == "found":
        if starting_template in ("ranked", "ritual", "reward_converted"):
            mandatory = 2
        return {
            "active": True,
            "classification": _enum(mandatory, (1, 2)) if mandatory is not None else requested,
        }
    _enum(prior, (1, 2))
    ok = prior != requested and (
        _flag(authorized_override) or (_flag(between_battles) and not _flag(prior_voluntary_switch))
    )
    return {
        "active": True,
        "classification": requested if ok else prior,
        "voluntary_switch_used": prior_voluntary_switch or (ok and not authorized_override),
        "lose_support": _unit_ids(hired_support or []) if ok else [],
        "retain_auxiliaries": _unit_ids(auxiliaries or []),
    }


@register("classification_custody_permissions")
def custody(
    *, holder_class, captive_class, action, rescue_opportunity=False, sacrifice_authorized=False,
    counterparty_class=None, return_to_owner=True, reciprocal=False
):
    _enum(holder_class, (1, 2))
    _enum(captive_class, (1, 2))
    if action == "has_bounty":
        return {"has_bounty": captive_class == 2}
    if action == "trade":
        owner_return = _flag(return_to_owner)
        other = captive_class if owner_return else counterparty_class
        if other is None:
            return {"request": "counterparty_class"}
        _enum(other, (1, 2))
        if owner_return and counterparty_class is not None and counterparty_class != other:
            raise ValueError("A return must go to the captive's owning class")
        if holder_class == 1 and other == 2 and owner_return:
            return {"permitted": False}
        if holder_class != other and (_flag(reciprocal) or holder_class == 1):
            return {"permitted": None, "mixed_trade_restriction": True}
        return {"permitted": True}
    _enum(action, ("sale", "claim", "remove", "sacrifice"))
    allowed = (
        holder_class == 1
        and (action == "sale" or (action == "claim" and captive_class == 2))
        or holder_class == 2
        and (action == "remove" or action == "sacrifice" and sacrifice_authorized)
    )
    return {"permitted": bool(allowed and rescue_opportunity)}


@register("classification_founder_privileges")
def privileges(*, kind, already_owned=False):
    _enum(
        kind,
        (
            "founding_favour",
            "private_assignment",
            "founding_auxiliary",
            "companion_purchase",
            "named_hire",
        ),
    )
    return {"permitted": kind == "founding_auxiliary" and _flag(already_owned), "replace_if_lost": False}


@register("classification_hire_permissions")
def hire_alignment(*, side_class, kind, hire_has_second_class_marker):
    _enum(side_class, (1, 2))
    _enum(kind, ("support", "auxiliary", "contracted", "named"))
    marked = _flag(hire_has_second_class_marker)
    if side_class == 1:
        return {"permitted": not marked, "add_marker": False}
    return {
        "permitted": marked or kind == "contracted",
        "add_marker": kind == "contracted" and not marked,
    }


@register("classification_partner_permissions")
def partner(*, side_class, market):
    return {
        "permitted": _enum(market, ("regular", "restricted"))
        == ("regular" if _enum(side_class, (1, 2)) == 1 else "restricted")
    }


@register("classification_organizer_guidance")
def guidance(
    *,
    usual_affiliation,
    template_override=None,
    require_identification=False,
    agreed_optional_effects=None,
):
    return {
        "use_affiliation": template_override if template_override is not None else usual_affiliation,
        "visual_identification_required": _flag(require_identification),
        "optional_effects": _unit_ids(agreed_optional_effects or []),
    }


@register("conversion_reward_check")
def reward_check(
    *,
    requested,
    dice,
    previous=None,
    battle_result="draw",
    standing_change=0,
    focus=None,
    focus_pool=None,
    roster_cards=None,
    draw_position=None,
    special_deputy_cards=None,
    captive=None,
    captive_eligible=False,
    already_performed=False,
    experience_die=None,
):
    _enum(requested, FAVOURS)
    _enum(battle_result, ("win", "loss", "draw"))
    if previous is not None:
        _enum(previous, FAVOURS)
    if already_performed or (captive is not None and (focus is not None or roster_cards is not None or not captive_eligible)):
        return {"permitted": False}
    if roster_cards is not None:
        if focus is not None or focus_pool is not None:
            raise ValueError("Supply either the raw roster cards or a resolved focus draw")
        deck = []
        roles = {}
        for card in roster_cards:
            unit = card["unit"]
            role = _role(ordinary_role(card["role"]))
            if roles.setdefault(unit, role) != role:
                raise ValueError("Cards for one member must agree on its rank")
            if role == "commander" or (role == "deputy" and unit in deck):
                continue
            if role == "special_deputy" and unit in deck:
                if special_deputy_cards is None:
                    return {"request": "special_deputy_card_ruling"}
                if _enum(special_deputy_cards, ("one_per_member", "all_cards")) == "one_per_member":
                    continue
            deck.append(unit)
        if draw_position is None:
            return {"request": "random_card_position", "eligible_cards": deck}
        if type(draw_position) is not int or not 1 <= draw_position <= len(deck):
            raise ValueError("Select a one-based card position in the eligible deck")
        focus = deck[draw_position - 1]
    elif focus is not None and focus not in _unit_ids(focus_pool or []):
        raise ValueError("Supply the result of a random draw from the eligible cards")
    faces = _dice(dice, 2)
    mod = (
        {"win": 1, "loss": -1, "draw": 0}[battle_result]
        + int(standing_change > 0)
        - int(standing_change < 0)
    )
    mod += (2 if previous == requested else -2 if previous is not None else 0) + 2 * (
        captive is not None
    )
    total = sum(faces) + mod
    failed = faces == [1, 1] or total <= 2
    won = not failed and total >= 9
    result = {
        "permitted": True,
        "total": total,
        "outcome": "reward" if won else "severe_failure" if failed else "no_change",
        "affiliation": requested if won else None if failed else previous,
        "benefit_next_battle": won,
        "focus_experience": d6(experience_die) if won and focus is not None else 0,
        "transform": focus if failed else None,
        "expend_captive": captive,
    }
    if roster_cards is not None and won:
        result["experience_recipient"] = focus
    return result


@register("conversion_reward_route")
def reward_route(
    *,
    founding,
    earned_reward=False,
    focus_transformed=False,
    existing_affiliation=None,
    requested=None,
    already_converted=False,
    two_market_campaign=False,
):
    if requested is not None:
        _enum(requested, FAVOURS)
    valid = not (
        already_converted
        and existing_affiliation is not None
        and requested not in (None, existing_affiliation)
    )
    converted = already_converted or valid and (founding or earned_reward or focus_transformed)
    return {
        "request_permitted": valid,
        "converted": bool(converted),
        "classification": 2 if converted else None,
        "classification_fixed": bool(converted and two_market_campaign),
    }


@register("conversion_template_benefits")
def conversion_benefits(*, converted, existing_affiliation=None, require_visible_conversion=None):
    yes = _flag(converted)
    return {
        **({"visible_identification_required": yes and _flag(require_visible_conversion)}
           if require_visible_conversion is not None else {}),
        "immune_to_instability": yes,
        "may_roll_injury_replacements": yes,
        "may_lead_ritual": yes,
        "may_retain_transformed": yes,
        "may_earn_favour": yes,
        "allowed_favours": [existing_affiliation]
        if yes and existing_affiliation
        else list(FAVOURS)
        if yes
        else [],
    }


@register("conversion_favour_wound")
def favour_wound(*, used_this_round, failed_wound, transformed_in_crew, commander_attacks):
    return {
        "reroll_allowed": not used_this_round and bool(failed_wound),
        "transformed_strength_adjustment": int(_flag(transformed_in_crew)),
        "commander_attacks": _count(commander_attacks) + 1,
    }


@register("conversion_favour_recovery")
def favour_recovery(*, used_this_end_phase, in_end_phase, transformed_in_crew, commander_reserve):
    return {
        "reroll_allowed": bool(in_end_phase and not used_this_end_phase),
        "transformed_resistance_adjustment": int(_flag(transformed_in_crew)),
        "commander_reserve": _count(commander_reserve) + 1,
    }


@register("conversion_favour_activation")
def favour_activation(
    *,
    used_this_round,
    in_activation_phase,
    ready_ids,
    selected,
    commander_movement,
    transformed_movement_faces=None,
):
    ready = _unit_ids(ready_ids)
    ids = _unit_ids(selected)
    return {
        "consecutive_activations": ids
        if len(ids) == 2 and set(ids) <= set(ready) and not used_this_round and in_activation_phase
        else [],
        "commander_movement": _count(commander_movement) + 2,
        "transformed_move": max(_dice(transformed_movement_faces, 2))
        if transformed_movement_faces is not None
        else None,
    }


@register("conversion_favour_accuracy")
def favour_accuracy(
    *, used_this_round, shoot_action, apply, modifiers, transformed_in_crew, random_ability=None
):
    ok = apply and not used_this_round and shoot_action in ("basic", "double")
    return {
        "applied": bool(ok),
        "hit_modifier": sum(max(0, v) if ok else v for v in modifiers),
        "transformed_save": 4 if transformed_in_crew else None,
        "commander_random_ability": random_ability,
        "needs_ability_pool": random_ability is None,
    }


@register("conversion_injury_substitute")
def substitute(
    *,
    code,
    eligible_roster,
    prior_replacements=None,
    die=None,
    eligible_attacker=False,
    special_recipient=False,
    alternative=None,
):
    table = _params("conversion_injury_substitute")["replacement_by_injury_code"]
    prior = _unit_ids(prior_replacements or [])
    if not eligible_roster or str(code) not in table:
        return {"apply_original_injury": True}
    total = d6(die) + int(_flag(eligible_attacker)) + int(_flag(special_recipient)) + bool(prior)
    if total < 6:
        return {"apply_original_injury": True, "total": total}
    replacement = table[str(code)]
    if replacement in prior:
        options = [v for v in table.values() if v not in prior]
        if alternative is None:
            return {"apply_original_injury": False, "choose_alternative": options, "total": total}
        replacement = _enum(alternative, options)
    return {"apply_original_injury": False, "replacement": replacement, "total": total}


@register("conversion_replacement_limit")
def replacement_limit(*, number_after_gain, resistance, retaining_template):
    trigger = _count(number_after_gain) == _count(resistance)
    return {"remove_original": trigger, "add_transformed": trigger and _flag(retaining_template)}


@register("injury_variant_first_activation")
def first_activation(*, ready_ids, ready_with_variant, removed_enemy_role=None):
    all_ids = _unit_ids(ready_ids)
    early = _unit_ids(ready_with_variant)
    if not set(early) <= set(all_ids):
        raise ValueError("First-activation candidates must be ready")
    return {
        "may_activate": early or all_ids,
        "additional_experience": int(removed_enemy_role in COMMAND),
    }


@register("injury_variant_random_first_action")
def first_action(*, reasoning, faces, die=None):
    passed = characteristic("t.reasoning", reasoning, faces)["passed"]
    if passed:
        return {"first_action": "unrestricted"}
    return {"first_action": ("move", "shoot_or_fight", "none")[(d6(die) - 1) // 2]}


@register("injury_variant_fixed_contact_item")
def fixed_item(*, cumbersome, attack_kind):
    _enum(attack_kind, ("contact", "ranged"))
    return {
        "permanent_item": "m.profile_catalogue_rear_contact_penetration",
        "can_disarm_or_destroy": False,
        "attack_modifier": -int(_flag(cumbersome)),
    }


@register("injury_variant_group_exclusion")
def group_exclusion(*, rank):
    rank = _role(rank)
    return {
        "can_join_group": False,
        "can_initiate_group": False,
        "scanner": "m.patrol_detect",
        "normally_leads_group": rank in COMMAND,
    }


@register("injury_variant_charge_distance")
def changed_move(*, movement, charge_faces=None):
    adjusted = _count(movement) - 1
    return {
        "movement": adjusted,
        "charge_allowance": adjusted + max(_d3(x) for x in _three(charge_faces))
        if charge_faces is not None
        else None,
    }


def _three(values):
    if len(values) != 3:
        raise ValueError("Supply three D3 faces")
    return values


@register("injury_variant_long_range_defence")
def long_defence(*, within_long, within_short=False, include_short=None, return_armour=False):
    unresolved = bool(within_long and within_short and include_short is None)
    return {
        "hit_modifier": None
        if unresolved
        else -int(bool(within_long and (not within_short or include_short))),
        "needs_short_band_ruling": unresolved,
        "may_wear_armour": False,
        "return_current_armour": _flag(return_armour),
    }


@register("injury_variant_minor_injury_removal")
def minor_removal(*, minor_injuries, activation, choose_remove, recovery):
    n = _count(minor_injuries)
    return {
        "minor_injuries": max(0, n - int(bool(activation and choose_remove))),
        "recovery_exclusions": ["first_injury_buffer", "recovery_kit", "friendly_assistance"]
        if recovery
        else [],
    }


@register("ranked_roster_alignment")
def ranked_alignment(*, two_market_campaign):
    return {"classification": 2, "may_change": False if _flag(two_market_campaign) else None}


def _settlement(name, family):
    def resolve(*, phase, held_by="none", holding=None, settlement_dice=None):
        affiliates = {
            "ritual": "a",
            "contact": "e",
            "ranked": {"deletion_income": "a", "contest_pit": "d"}.get(holding),
        }
        result = _territory(affiliates[family], phase, held_by, True)
        if settlement_dice is not None:
            count = _dice(settlement_dice, 2).count(6)
            recruits = {
                "ritual": ["line"] * count,
                "contact": [[], ["later_line"], ["early_line"]][count],
                "ranked": [[], ["trainee"], ["line"]][count],
            }
            result["free_recruits"] = recruits[family]
        return result

    RULES["m." + name] = resolve


_settlement("ranked_roster_territory", "ranked")
_settlement("ritual_roster_territory", "ritual")
_settlement("contact_roster_territory", "contact")


@register("ranked_roster_role_abilities")
def ranked_ability(
    *,
    rank,
    charge=False,
    replace_charge_bonus=False,
    charge_die=None,
    basic_contact=False,
    extended_item=False,
    ordinary_setup=True,
    visible=False,
    nearest_enemy_gap=None,
    both_sides_deploy=False,
    rolloff_winner=None,
):
    rank = _role(rank)
    if rank == "commander":
        return {
            "charge_bonus": (d6(charge_die) if replace_charge_bonus else _d3(charge_die))
            if charge
            else None
        }
    if rank == "deputy":
        return {"contact_arc_override": 360 if basic_contact and extended_item else None}
    if rank == "line":
        return {"extra_contact_dice": int(_flag(charge)), "advancement_method": "specialist"}
    _enum(rank, ("trainee",))
    return {
        "may_withhold": bool(ordinary_setup),
        "placement_permitted": bool(
            ordinary_setup
            and not visible
            and (nearest_enemy_gap is None or _distance(nearest_enemy_gap) > 6)
        ),
        "timing": "before_round_one",
        "alternate_placement": _flag(both_sides_deploy),
        "places_first": rolloff_winner if both_sides_deploy else None,
    }


@register("ritual_roster_aftermath")
def ritual_aftermath(*, rank, duty, in_recovery=False, captive=False, duties_taken=0):
    rank = _role(rank)
    result = duties(
        rank="deputy" if rank == "special_deputy" else rank,
        in_recovery=in_recovery,
        captive=captive,
        duties_taken=duties_taken,
        duty=duty,
        available_specials=["ritual"] if rank == "commander" else [],
        template_permits_sale=False,
    )
    return {**result, "classification": 2}


def _native_contract(name, ritual_template):
    def hire(*, kind, standing=0, existing_support=0, otherwise_eligible=True, proposed_hires=None):
        _enum(kind, ("support", "named_individual", "temporary_hand", "named_hunter"))
        cap = 1 + _count(standing) // 5 if ritual_template else max(1, _count(standing) // 5)
        permitted = _flag(otherwise_eligible) and (kind != "support" or _count(existing_support) < cap)
        if kind != "support" and proposed_hires is not None:
            permitted &= contract_capacity(**proposed_hires)["allowed"]
        return {
            "permitted": bool(permitted),
            "support_cap": cap,
            "named_hunter_rules": list(_HUNTER) if kind == "named_hunter" and permitted else [],
            "hunter_attribution_uncertain": not ritual_template and kind == "named_hunter",
        }

    RULES["m." + name] = hire


_native_contract("ritual_roster_contract", True)
_native_contract("contact_roster_hiring", False)


@register("ritual_roster_rating_aura")
def aura(
    *,
    rating,
    member_value,
    commander_value,
    commander_standing,
    same_side,
    other_member,
    distance,
    has_sight,
):
    substitute = (
        rating in ("t.composure", "t.resolve")
        and commander_standing
        and same_side
        and other_member
        and _distance(distance) <= 9
        and has_sight
    )
    return {
        "effective_rating": _count(commander_value if substitute else member_value),
        "commander_substituted": bool(substitute),
    }


@register("ritual_roster_reward_list")
def ritual_rewards(*, affiliation):
    refs = {
        "wounding": "m.conversion_favour_wound",
        "recovery": "m.conversion_favour_recovery",
        "activation": "m.conversion_favour_activation",
        "accuracy": "m.conversion_favour_accuracy",
    }
    return {"next_battle_procedure": refs[_enum(affiliation, FAVOURS)]}


@register("ritual_roster_replacement")
def ritual_replace(*, unit, carried, rating_dice):
    return {
        "remove_unit": unit,
        "lost_gear": _unit_ids(carried),
        "original_slot_released": True,
        "new_roster_value": 130,
        "new_profile": rolled_profile(rating_dice=rating_dice),
    }


@register("ritual_roster_standalone")
def standalone(*, funds, existing, purchased_profile_dice):
    funds = _count(funds)
    n = len(purchased_profile_dice)
    if _count(existing) + n > 2 or funds < 130 * n:
        return {"permitted": False, "funds": funds}
    return {
        "permitted": True,
        "funds": funds - 130 * n,
        "profiles": [rolled_profile(rating_dice=faces) for faces in purchased_profile_dice],
    }


@register("ritual_roster_immunity")
def immune(*, rank, would_gain_marker):
    rank = _role(rank)
    return {"add_instability": bool(would_gain_marker and rank not in (*COMMAND, "special_deputy"))}


def _ability(name, role, param_key):
    def select(*, position, acting_role):
        acting_role = _role(acting_role)
        if acting_role != role:
            return {"permitted": False}
        table = _params(name)[param_key]
        return {
            "permitted": True,
            "ability": table[d6(position) - 1],
            "selection_access": "primary",
            "additional_purchase_access": "secondary" if role == "special_deputy" else "primary",
        }

    RULES["m." + name] = select


_ability("ritual_roster_ability_list", "special_deputy", "ability_by_face")
_ability("contact_roster_abilities", "ability_commander", "abilities_by_printed_position")


@register("conversion_search_route")
def search(
    *,
    founding=False,
    submitted_after_battle=False,
    consenting_eligible_other_side=False,
    retried_since_last_battle=False,
    reasoning=None,
    faces=None,
):
    attempting = not founding and submitted_after_battle and not retried_since_last_battle
    success = (
        founding
        or attempting
        and (consenting_eligible_other_side or characteristic("t.reasoning", reasoning, faces)["passed"])
    )
    return {
        "classification": 2 if founding or submitted_after_battle else None,
        "converted": bool(success),
        "may_retry_after_next_battle": bool(submitted_after_battle and not success),
        "original_skill_and_item_lists_retained": bool(success),
        "primary_market_restricted": bool(success),
        "secondary_market_open": bool(success),
        "original_exclusive_auxiliaries_and_companions_purchasable": False if success else None,
    }


@register("contact_conversion_emblem")
def emblem(*, rank, already_owned, funds):
    rank = _role(rank)
    ok = rank in COMMAND and _count(already_owned) == 0 and _count(funds) >= 40
    return {"permitted": ok, "funds": funds - 40 if ok else funds}


@register("contact_conversion_specialist")
def specialist(*, already_owned, commanders, deputies, trainees, line_members, funds=None):
    count = sum(_count(v) for v in (commanders, deputies, trainees, already_owned)) + 1
    result = {
        "permitted": _count(already_owned) == 0 and _count(line_members) >= count,
        "limited_group_after_hire": count,
    }
    if funds is not None:
        role = "heavy line member"
        profile = founding_rules["m.contact_roster_profiles"](role=role)
        result["permitted"] &= _count(funds) >= profile["cost"]
        result.update(funds=funds - profile["cost"] if result["permitted"] else funds,
                      cost=profile["cost"], profile_rule="m.contact_roster_profiles",
                      role=role, issue_rule="m.contact_roster_inventory")
    return result


@register("conversion_commander_upgrade")
def commander_upgrade(
    *, funds, commander_in_recovery, duties_already_taken, already_upgraded, ability_position=None
):
    ok = (
        _count(funds) >= 40
        and not commander_in_recovery
        and _count(duties_already_taken) == 0
        and not already_upgraded
    )
    if not ok:
        return {"permitted": False, "funds": funds}
    if ability_position is None:
        return {"request": "choose_one_primary_ability"}
    power = _params("contact_roster_abilities")["abilities_by_printed_position"][
        d6(ability_position) - 1
    ]
    return {
        "permitted": True,
        "funds": funds - 40,
        "ability": power,
        "unlicensed": True,
        "primary_group": True,
        "remaining_duties": 0,
        "eligible_for_linked_companion": True,
    }


@register("conversion_trainee_substitution")
def trainee_substitution(*, ordinary_recruit_cost, free_recruit, choose_substitution):
    return {
        "cost": 0
        if _flag(free_recruit)
        else _count(ordinary_recruit_cost) + 30 * int(_flag(choose_substitution)),
        "extra_handling": bool(choose_substitution),
        "keep_profile_and_item_permissions": True,
    }


@register("contact_roster_generation")
def generation(*, role, base_cost, select_early, free_double_six_settlement=False):
    role = _role(role)
    _enum(role, ("deputy", "line"))
    if free_double_six_settlement and role != "line":
        raise ValueError("The award gives a line member")
    early = bool(select_early or free_double_six_settlement)
    return {
        "form": "early" if early else "later",
        "cost": 0 if free_double_six_settlement else _count(base_cost) + 45 * int(early),
        "extra_handling": early,
    }


@register("contact_roster_older_income")
def older(
    *, stage, ordinary_income=None, worker_role=None, property_die=None, stolen_market_contact=False
):
    if stage == "income":
        return {"income": _count(ordinary_income)}
    if stage == "work":
        return {"can_fill_line_worker_slot": worker_role == "line"}
    if stage == "settlement":
        return {"free_recruit": "line", "form_specified": False}
    _enum(stage, ("property",))
    return {
        "reroll": False if stolen_market_contact else d6(property_die) == 1,
        "remove_from_rival": bool(stolen_market_contact),
        "add_contact_to_own": False,
    }


@register("roster_custody_price_override")
def custody_override(
    *,
    stage,
    unit_value=None,
    faces=None,
    rank=None,
    in_recovery=False,
    captive=False,
    duties_taken=0,
    duty=None,
):
    rank = _role(rank)
    if stage == "sale_of_native_captive":
        return {"currency": _count(unit_value)}
    if stage == "medical_escort":
        return {"cost": 10 * sum(_dice(faces, 3))}
    _enum(stage, ("duty",))
    mapped = "commander" if rank in ("ability_commander", "handling_commander") else rank
    return duties(
        rank=mapped,
        in_recovery=in_recovery,
        captive=captive,
        duties_taken=duties_taken,
        duty=duty,
        template_permits_sale=False,
    )


@register("conversion_extra_carriage")
def carriage(*, has_cumbersome_ranged, base_attacks):
    bulky = _flag(has_cumbersome_ranged)
    return {
        "carried_weapon_limit": 4,
        "usable_contact_or_sidearm_limit": 3,
        "cumbersome_shoot_action": "basic" if bulky else None,
        "attacks": _count(base_attacks) + int(not bulky),
        "additional_unarmed_attack_property": None if bulky else "m.profile_six_wound_damage",
    }
