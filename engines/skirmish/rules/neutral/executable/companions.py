"""Rules for linked units. Distances and checks use observations supplied by the caller."""
from .ambush import _count, _unit_ids
from .cachebattle import _distance, _flag
from .checks import _records, characteristic
from .rounds import d6
from .scenarios import _d3

PREFIX="m.companion_profile_"
PROFILES={r["id"][len(PREFIX):]:r["parameters"] for r in _records() if r["id"].startswith(PREFIX)}
SKILLS={"mobility":[1,3,6],"physical":[1,3,6],"contact":[2,3,5],"concealment":[1,3,5],"resolve":[1,3,4]}


def profile(key):
    def get():
        return PROFILES[key]
    return get


def include(owner_in_crew, elect):
    taken=_flag(owner_in_crew) and _flag(elect)
    return {"deploy":taken,"may_exceed_crew_limit":taken,"activate_with_owner":taken}


def distance(key, inches, broken, nerve_passed=None, extended_rally=None):
    radius=PROFILES[key]["owner_radius"]
    inches = _distance(inches)
    broken = _flag(broken)
    if broken and 3 < inches <= radius:
        if extended_rally is None:
            return {"request": "choose_rally_reading", "literal_radius": 3, "profile_radius": radius}
        if not _flag(extended_rally):
            return {"broken": True, "panic_destination": "owner"}
    if inches<=radius:
        return {"broken":False,"automatic_rally":_flag(broken)}
    if nerve_passed is None and not broken:
        return {"request":"nerve_check","radius":radius}
    panic=_flag(broken) or not _flag(nerve_passed)
    return {"broken":panic,"panic_destination":"owner" if panic else None}


def exit_owner(owner_removed, companion_removed):
    return {"remove_companion":_flag(owner_removed) or _flag(companion_removed),"companion_counts_for_morale":False}


def skill(key,group,die):
    spec=PROFILES[key]
    if group not in (spec["primary"],spec["secondary"]):
        return {"eligible":False}
    return {"eligible":True,"skill":f"skill.{group}.{SKILLS[group][_d3(die)-1]}"}


def owner_dodge(inches, already_avoided, hit, elect, resolve=None, faces=None):
    check=_distance(inches)<=3 and not _flag(already_avoided) and _flag(hit) and _flag(elect)
    avoided=check and characteristic("t.resolve",resolve,faces)["passed"]
    return {"ignore_hit_on_owner":avoided,"other_area_targets_unchanged":True,"avoidance_used":already_avoided or avoided}


def prestige(event, rarity_score=0, standing=0, faces=(), lost=0, immune_to_abandonment=False):
    if event=="attach":
        if _count(rarity_score)<15:
            return {"attach":False}
        if len(faces)!=2:
            raise ValueError("Supply two dice for attachment")
        return {"attach":sum(map(d6,faces))+_count(standing)>=20}
    if event=="standing_loss":
        if _flag(immune_to_abandonment) or _count(lost)==0:
            return {"abandon":False}
        if len(faces)!=1:
            raise ValueError("Supply one die")
        face=d6(faces[0])
        return {"abandon":face!=6 and face-lost<=1}
    if event not in ("accompany","death_or_departure"):
        raise ValueError("Unknown standing event")
    return {"standing_change":1 if event=="accompany" else -2}


def sensor(inches,faces,discard_index):
    if _distance(inches)>3:
        return {"extra_die":False}
    if len(faces)!=3 or discard_index not in (0,1,2):
        raise ValueError("Supply three dice and choose one to discard")
    checked=list(map(d6,faces))
    del checked[discard_index]
    return {"extra_die":True,"reasoning_faces":checked}


def power_retry(owner_uses_powers, failed, used_this_round):
    return {"may_reroll":_flag(owner_uses_powers) and _flag(failed) and not _flag(used_this_round)}


def spider(state, inches, *, event="share", target="owner", resolve_rating=None, faces=None):
    if event == "targeted_charge":
        from .checks import characteristic
        if target not in {"owner", "companion"}:
            raise ValueError("Specify the targeted member")
        protected = target == "companion" or (state == "t.upright_free" and _distance(inches) <= 3)
        if not protected:
            return {"check_required": False}
        if faces is None:
            return {"check_required": True, "request": "resolve_check_before_movement"}
        failed = not characteristic("t.resolve", resolve_rating, faces)["passed"]
        return {"check_required": True, "charge_action_ends": failed, "move_permitted": not failed}
    if event != "share":
        raise ValueError("Unknown climbing guard event")
    return {"owner_has_charge_gate":state=="t.upright_free" and _distance(inches)<=3,"may_be_captured":False}


def grapple(prior_hit_same_target, later_activation_or_reaction):
    applies=_flag(prior_hit_same_target) and _flag(later_activation_or_reaction)
    return {"automatic_hit":applies,"disarm_and_entangle_face":6 if applies else None}


def feline_target(kind, closest=False, other_engaged=False):
    if kind=="ranged":
        return {"permitted":_flag(closest),"hit_modifier":-1}
    if kind=="contact":
        return {"permitted":not _flag(other_engaged)}
    raise ValueError("Choose ranged or contact")


def feline_power(face):
    return PROFILES["power_linked_feline"]["extra"]["powers"][d6(face)-1]


def altered_guard(event,face=None,already_activated=None):
    if event=="activation":
        return {"impaired":d6(face)==1}
    if event=="removed":
        return {"defer_until_activation_complete":not _flag(already_activated)}
    raise ValueError("Unknown guard event")


def hazard_guard(event, companions, die=None, sacrificed=None):
    owned=_unit_ids(companions)
    if event=="stray":
        return {"eligible":False}
    if event=="self_save":
        return {"saved":d6(die)>=4}
    if event!="owner_environment_damage":
        raise ValueError("Unknown defensive event")
    if not owned:
        return {"ignore_damage":False}
    if sacrificed is not None:
        if sacrificed not in owned:
            raise ValueError("Select an owned companion")
        return {"ignore_damage":True,"delete_from_roster":sacrificed}
    return {"ignore_damage":d6(die)>=5,"before_other_saves":True}


def bird(event, owner_state, resolve, faces, engaged=False, elect=True):
    if event=="owner_activation":
        return {"charge_closest_enemy":not characteristic("t.resolve",resolve,faces)["passed"]}
    if event!="companion_activation_end":
        raise ValueError("Unknown bird timing")
    allowed=owner_state in ("t.upright_free","t.suppressed") and _flag(elect)
    action=None
    if allowed and characteristic("t.resolve",resolve,faces)["passed"]:
        action="retreat_toward_owner" if _flag(engaged) else "move_toward_owner"
    return {"free_action":action}


def interrupt(owner_engaged_by_charge, state, used, choose, reaches):
    active=_flag(owner_engaged_by_charge) and state=="t.upright_free" and not _flag(used) and _flag(choose)
    return {"interrupt_after_move_before_attacks":active,"charge_attacker":active,"attack":active and _flag(reaches)}


RULES={PREFIX+k:profile(k) for k in PROFILES}
RULES.update({"m.campaign_link_deploy":include,"m.campaign_link_distance":distance,"m.campaign_link_exit":exit_owner,
              "m.companion_skill_access":skill,"m.companion_owner_dodge":owner_dodge,"m.companion_prestige":prestige,
              "m.companion_sensor":sensor,"m.companion_power_retry":power_retry,"m.companion_share_fear":spider,
              "m.companion_repeat_grapple":grapple,"m.companion_feline_target":feline_target,
              "m.companion_feline_power":feline_power,"m.companion_guard_glitch":altered_guard,
              "m.companion_environment_guard":hazard_guard,"m.companion_bird_orders":bird,
              "m.companion_interrupt_charge":interrupt})
