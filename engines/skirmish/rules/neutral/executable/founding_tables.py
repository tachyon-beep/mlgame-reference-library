"""Query role and founding-list records without performing a roster mutation."""
from copy import deepcopy
from .ambush import _count
from .cachebattle import _flag
from .checks import _records


STANDARD_TRAINEE_PROFILES = {
    f"m.roster_{roster}_founding_prices": f"m.roster_standard_{roster}_profiles"
    for roster in "abcdef"
}


def ordinary_role(role):
    return {"t.commander": "commander", "t.deputy": "deputy", "t.trainee": "trainee",
            "t.specialist": "specialist", "t.line_member": "line member",
            "line_member": "line member", "line": "line member"}.get(role, role)


def role_profile(parameters):
    def lookup(role):
        return deepcopy(parameters[role if role in parameters else ordinary_role(role)])
    return lookup


def skill_access(key,parameters):
    def lookup(role,group,command_reading=None):
        role = role if role in parameters else ordinary_role(role)
        access=parameters[role][group]
        general = {"commander": "primary", "deputy": "secondary",
                   "special deputy": "secondary"}.get(role)
        if group == "command" and general is not None and access != general:
            choices={"roster_matrix":access,"general_command_rule":general}
            if command_reading is None:
                return {"unresolved":"conflicting_command_access","choices":choices}
            access=choices[command_reading]
        return {"access":access}
    return lookup


def trainee_item_reasons(access, category, price, advancements):
    reasons = []
    if category is not None and category not in access["weapon_categories"] + access["equipment_categories"]:
        reasons.append("trainee_category_restricted")
    if _count(advancements) == 0 and price > access["item_cost_cap_before_first_campaign_advancement"]:
        reasons.append("unadvanced_trainee_item_cost_cap")
    return reasons


def price_query(parameters, trainee_restrictions=None):
    def check(category, item_id, funds, owned_hosts=(), owner_role=None, already_owned=0,
              conflicting_attachment=False, campaign_advancements=0, quantity=1):
        matches=[r for r in parameters[category] if r["item_id"]==item_id]
        if len(matches)!=1:
            raise ValueError("Choose one of the offers in the specified category")
        row=matches[0]
        reasons=[]
        price=_count(row["credits"])
        if _count(quantity) == 0:
            raise ValueError("A purchase must include at least one copy")
        total_price = quantity * price
        if total_price>_count(funds):
            reasons.append("insufficient_funds")
        if trainee_restrictions is not None:
            owner_role = ordinary_role(owner_role)
            if owner_role in ("line member", "specialist") and category == "heavy ranged":
                reasons.append("line_category_restricted")
        if trainee_restrictions is not None and owner_role == "trainee":
            reasons.extend(trainee_item_reasons(trainee_restrictions, category, price, campaign_advancements))
        if "requires_host" in row and row["requires_host"] not in owned_hosts:
            reasons.append("missing_host")
        if "eligible_owner_roles" in row and owner_role not in row["eligible_owner_roles"]:
            reasons.append("owner_ineligible")
        limit=row.get("max_per_roster",row.get("max_per_side"))
        if limit is not None and _count(already_owned) + quantity > limit:
            reasons.append("limit_reached")
        if row.get("exclusive_attachment") and _flag(conflicting_attachment):
            reasons.append("incompatible_attachment")
        return {"offer":deepcopy(row),"permitted_by_listing":not reasons,"reasons":reasons,
                "remaining_funds":funds if reasons else funds-total_price}
    return check


def flexible(parameters):
    def select(role, option):
        record=deepcopy(parameters["roles"][role])
        options=record.pop("profiles")
        if type(option) is not int or not 1<=option<=len(options):
            raise ValueError("Invalid profile choice")
        return {**record,"ratings":dict(zip(parameters["profile_columns"],options[option-1],strict=True))}
    return select


RULES={}
records_by_id = {record['id']: record for record in _records()}
for record in records_by_id.values():
    key=record['id']
    params=record.get('parameters',{})
    if key.startswith("m.roster_standard_") and key.endswith("_profiles") or key in (
            "m.ranked_roster_profiles","m.contact_roster_profiles","m.ritual_roster_role_profiles","m.patrol_role_profiles"):
        RULES[key]=role_profile(params)
    elif key.startswith("m.roster_standard_") and key.endswith("_skills") or key in (
            "m.contact_roster_skill_groups","m.ranked_roster_skill_groups","m.ritual_roster_skills","m.patrol_skill_matrix"):
        RULES[key]=skill_access(key,params)
    elif key.endswith("_founding_prices") or key=="m.ritual_roster_prices":
        profile_id = STANDARD_TRAINEE_PROFILES.get(key)
        restrictions = (records_by_id[profile_id]["parameters"]["trainee"]["equipment_restrictions"]
                        if profile_id is not None else None)
        RULES[key] = price_query(params, restrictions)
    elif key=="m.flexible_roster_profiles":
        RULES[key]=flexible(params)
