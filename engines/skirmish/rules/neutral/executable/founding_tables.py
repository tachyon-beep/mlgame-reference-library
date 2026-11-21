"""Query role and founding-list records without performing a roster mutation."""
from copy import deepcopy
from .ambush import _count
from .cachebattle import _flag
from .checks import _records


def role_profile(parameters):
    def lookup(role):
        return deepcopy(parameters[role])
    return lookup


def skill_access(key,parameters):
    def lookup(role,group,command_reading=None):
        access=parameters[role][group]
        if key=="m.patrol_skill_matrix" and (role,group)==("commander","command"):
            choices={"roster_matrix":access,"general_command_rule":"primary"}
            if command_reading is None:
                return {"unresolved":"conflicting_command_access","choices":choices}
            access=choices[command_reading]
        return {"access":access}
    return lookup


def price_query(parameters):
    def check(category, item_id, funds, owned_hosts=(), owner_role=None, already_owned=0,
              conflicting_attachment=False):
        matches=[r for r in parameters[category] if r["item_id"]==item_id]
        if len(matches)!=1:
            raise ValueError("Choose one of the offers in the specified category")
        row=matches[0]
        reasons=[]
        price=_count(row["credits"])
        if price>_count(funds):
            reasons.append("insufficient_funds")
        if "requires_host" in row and row["requires_host"] not in owned_hosts:
            reasons.append("missing_host")
        if "eligible_owner_roles" in row and owner_role not in row["eligible_owner_roles"]:
            reasons.append("owner_ineligible")
        limit=row.get("max_per_roster",row.get("max_per_side"))
        if limit is not None and _count(already_owned)>=limit:
            reasons.append("limit_reached")
        if row.get("exclusive_attachment") and _flag(conflicting_attachment):
            reasons.append("incompatible_attachment")
        return {"offer":deepcopy(row),"permitted_by_listing":not reasons,"reasons":reasons,
                "remaining_funds":funds if reasons else funds-price}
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
for record in _records():
    key=record['id']
    params=record.get('parameters',{})
    if key.startswith("m.roster_standard_") and key.endswith("_profiles") or key in (
            "m.ranked_roster_profiles","m.contact_roster_profiles","m.ritual_roster_role_profiles","m.patrol_role_profiles"):
        RULES[key]=role_profile(params)
    elif key.startswith("m.roster_standard_") and key.endswith("_skills") or key in (
            "m.contact_roster_skill_groups","m.ranked_roster_skill_groups","m.ritual_roster_skills","m.patrol_skill_matrix"):
        RULES[key]=skill_access(key,params)
    elif key.endswith("_founding_prices") or key=="m.ritual_roster_prices":
        RULES[key]=price_query(params)
    elif key=="m.flexible_roster_profiles":
        RULES[key]=flexible(params)
