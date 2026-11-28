"""Alternative partner representatives. A party occupies one crew place; its units remain distinct."""
from copy import deepcopy

from .activation import flight_command
from .alternative_partners import contingent, FAMILIES
from .ambush import _count, _unit_ids
from .cachebattle import _flag, _distance
from .n243 import STATS

POWERS=("m.ability_template_profile","m.ability_displace_single","m.ability_radial_push",
        "m.ability_proximity_instability","m.single_move_limit","m.ability_share_ratings")
SKILLS=("mobility","contact","concealment","ranged")
VALUES={"importers":600,"dissidents":500,"sponsors":500,"distributors":None,"ability_network":300,"workshop":400}


def _member(stats,gear,skills=()):
    return {"attributes":dict(zip(STATS,stats,strict=True)),"equipment":gear.split(),"skills":list(skills)}


PROFILES={
    "sponsor":_member([5,3,3,3,3,3,4,2,7,5,6,6],
        "toxin_sidearm toxin_sword wearable_beam wearable_beam wearable_beam wearable_beam mesh_protection accuracy_field identity_mask",
        ["m.skill_open_target_penalty","m.skill_deferred_deployment","m.skill_contact_evade_hit"]),
    "importer_commander":_member([4,4,3,3,3,2,4,2,7,6,6,6],"imported_sling toxin_knife woven_armour recovery_booster",
        ["m.skill_contact_evade_hit","m.direct_actions"]),
    "importer_deputy":_member([4,5,4,2,3,1,4,1,8,7,6,6],"scattergun_kit fighting_blade mesh_protection",["m.skill_avoid_wound"]),
    "importer_worker":_member([4,3,4,5,5,3,4,2,8,7,7,7],"fighting_blade fragment_armour"),
    "workshop_commander":_member([4,4,3,3,3,2,4,2,8,7,6,6],"paired_auto_plasma electrical_baton mesh_protection",
        ["m.skill_group_capacity","m.direct_actions"]),
    "workshop_deputy":_member([4,5,4,2,3,1,4,1,7,6,6,6],"light_sidearm electrical_whip mesh_protection",["m.skill_side_morale_bonus"]),
    "workshop_worker":_member([4,5,5,3,5,1,4,1,8,8,8,8],""),
    "ability_user":_member([4,5,3,3,3,2,4,1,8,6,4,9],"mesh_protection",["m.skill_charge_gate","m.ability_user_profile_status"]),
    "dissident":_member([4,3,3,3,3,3,3,2,7,6,6,6],"wearable_beam wearable_beam wearable_beam wearable_beam light_rigid_armour"),
}
PARTIES={
    "importers":{"prefix":"importer","workers":2,"options":{"automatic":["automatic_sidearm"],"light":["light_sidearm"]}},
    "workshop":{"prefix":"workshop","workers":3,"options":{"long":["salvaged_automatic_rifle"],"short":["salvaged_auto_sidearm","fighting_blade"]}},
}
ENVOY_KITS={"precision":["master_light_sidearm","master_light_sidearm","toxin_sword"],"impact":["bolt_sidearm","impact_hammer"]}
FIELD_KITS={"displacement":"displacement_field","deflection":"deflection_field"}


def valuation(*, partner, enabled, fielded, contractor_equipment_costs=None):
    if partner not in FAMILIES:raise ValueError("Unknown partner")
    if not _flag(enabled) or not _flag(fielded):
        return {"added_crew_rating":0,"hiring_fee":0}
    value=VALUES[partner]
    if value is None:
        if contractor_equipment_costs is None:return {"request":"equipment_cost_per_contractor"}
        value=sum(30+_count(n) for n in contractor_equipment_costs)
    return {"added_crew_rating":value,"hiring_fee":0}


def sponsor():
    return deepcopy(PROFILES["sponsor"])


def _party(partner,picks):
    form=PARTIES[partner]
    if picks is None:
        return {"request":"choose_each_worker_kit","count":form["workers"],"choices":list(form["options"])}
    if not isinstance(picks,list) or len(picks)!=form["workers"] or any(x not in form["options"] for x in picks):
        raise ValueError("Supply one listed selection for each member of the worker rank")
    prefix=form["prefix"]
    party={r:deepcopy(PROFILES[prefix+"_"+r]) for r in ("commander","deputy")}
    for i,choice in enumerate(picks,1):
        member=deepcopy(PROFILES[prefix+"_worker"])
        member["equipment"]+=form["options"][choice]
        party[f"worker_{i}"]=member
    return {"members":party,"crew_slots":1}


def importers(*, worker_kits=None):
    return _party("importers",worker_kits)


def workshop(*, worker_kits=None):
    return _party("workshop",worker_kits)


def ability(*, selected=None):
    if selected is None:return {"request":"choose_three_abilities","options":list(POWERS)}
    choices=_unit_ids(selected)
    if len(choices)!=3 or not set(choices)<=set(POWERS):return {"permitted":False}
    return {**deepcopy(PROFILES["ability_user"]),"status":"unlicensed","powers":choices}


def dissident(*, equipment_set, field, chosen_skills=None):
    if equipment_set not in ENVOY_KITS or field not in FIELD_KITS:raise ValueError("Unknown envoy equipment set or field")
    if chosen_skills is None:return {"request":"choose_two_skills","groups":list(SKILLS)}
    picks=_unit_ids(chosen_skills)
    allowed={f"skill.{g}.{n}" for g in SKILLS for n in range(1,7)}
    if len(picks)!=2 or not set(picks)<=allowed:return {"permitted":False}
    member=deepcopy(PROFILES["dissident"])
    member["equipment"]+=[*ENVOY_KITS[equipment_set],FIELD_KITS[field]]
    member["skills"]=picks
    return member


def group_slot(*, partner, encounter, elected, imposed_by_partner=False, roster_has_substitute=False):
    if partner not in PARTIES:raise ValueError("Choose either grouped alternative partner")
    return contingent(partner,encounter,elected,imposed_by_partner=imposed_by_partner,roster_has_substitute=roster_has_substitute)


def command(*, event, initiator_rank, initiator_in_party, target_in_party, target_rank="line",
            distance=None, command_source_passed=False, partner="workshop"):
    if partner not in PARTIES:raise ValueError("Choose a grouped partner")
    inside, target=_flag(initiator_in_party),_flag(target_in_party)
    if event=="group":
        if not inside and not target:return {"use_ordinary_rule":True}
        limit={"commander":3 if partner=="workshop" else 2,"deputy":1}.get(initiator_rank,0)
        return {"allowed_by_group_rule":bool(inside and target and limit),"nominee_limit":limit if inside else 0,
                "require_ordinary_readiness_and_range":True}
    if event=="order":
        if not inside:return {"use_ordinary_rule":True}
        return {"may_order":initiator_rank=="commander" and target}
    if event=="morale_command":
        if inside and not target:return {"automatic":False}
        return flight_command(rank=initiator_rank,passed=command_source_passed,recipient_rank=target_rank,distance=distance)
    raise ValueError("Unknown command event")


def transfer(*, ranged_hit, intended_role, target_id, worker_distances, selected=None):
    if not _flag(ranged_hit) or intended_role!="commander" or selected is None:
        return {"recipient":target_id,"transfer_all_effects":False}
    if selected not in worker_distances or _distance(worker_distances[selected])>2:return {"permitted":False}
    return {"recipient":selected,"transfer_all_effects":True}


def morale(*, commander_removed, deputy_removed, remaining_workers, side_failed=False):
    workers=_unit_ids(remaining_workers)
    applies=_flag(commander_removed) and _flag(deputy_removed)
    return {"workers_treated_as_failed":workers if applies or _flag(side_failed) else [],
            "change_whole_side_morale":False}


def casualty(*, party_member, removed_as_casualty):
    if _flag(party_member) and _flag(removed_as_casualty):
        return {"roll_lasting":False,"assumed_range":[12,26],"persistent_penalty":False}
    return {"use_ordinary_rule":True}


RULES={
    "m.delegate_optional_valuation":valuation,"m.delegate_sponsor_envoy":sponsor,"m.delegate_importer_party":importers,
    "m.delegate_workshop_party":workshop,"m.delegate_ability_envoy":ability,"m.delegate_dissident_envoy":dissident,
    "m.partnership_group_slot":group_slot,"m.partnership_group_command":command,"m.partnership_group_transfer":transfer,
    "m.partnership_group_morale":morale,"m.delegate_group_injury":casualty,
}
