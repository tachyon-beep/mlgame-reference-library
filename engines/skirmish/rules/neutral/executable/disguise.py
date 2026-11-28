"""State updates for an active disguise and targeting permissions after that update."""


def disguise(active, event):
    if type(active) is not bool:
        raise ValueError("Give the device's active state before the event")
    expiry = {"contact_attack", "ranged_attack", "ability_on_opponent", "round_two_final_phase"}
    if event not in expiry | {"none", "friendly_ability", "detected", "incidental_hit"}:
        raise ValueError("Unknown event")
    remains = active and event not in expiry
    return {"active": remains,
            "blocked_targeting": ["ranged_attack", "contact_attack", "opposing_ability"] if remains else [],
            "suppress_detection_alarm": remains and event == "detected"}


RULES = {"m.disguise_device": disguise}
