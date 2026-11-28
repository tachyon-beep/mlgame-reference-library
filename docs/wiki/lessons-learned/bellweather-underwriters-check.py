"""Night 9 at P25 II in the 3–3 Desk fork. SPDX-License-Identifier: MIT.

Search clean Challenges and Regroups for Devon, Tessa and Mara against an
active X02 and up to two Collectors. Starting Strain 0 means one Drive and
one Overdrive cannot break X02. S08 cannot drain a crew at zero Supplies.
See the companion replay for Day play, draw order and the match result.
"""
from functools import lru_cache
from itertools import product
from pathlib import Path
import re

PACK = Path(__file__).resolve().parents[2] / "themes/the-one-who-stayed/playtest"


def requirements(text):
    return dict((name, int(level)) for name, level in
                re.findall(r"(Hands|Memory|Wiring|Voice|Privacy|Signal) ([1-3])", text))


def position():
    panel = (PACK / "programmes.md").read_text().split("## P25 —")[1].split("## P26")[0]
    row = next(line for line in panel.splitlines() if line.startswith("| II |"))
    routes = [[requirements(route) for route in cell.split("<br>")] for cell in row.split("|")[2:5]]
    directory = (PACK / "directory.md").read_text().splitlines()
    party = [requirements(next(line.split("|")[2] for line in directory if line.startswith(f"| {name} |")))
             for name in ("Devon", "Tessa", "Mara")]
    return routes, party


def clean_within(cue_limit, collectors, push_limit):
    routes, party = position()

    def payments(needs, leader, effort, tired, reserve, kit):
        for assistant in [None, *(i for i in range(3) if i != leader and effort[i])]:
            people = [leader] if assistant is None else [leader, assistant]
            choices = [[skill for skill in party[i] if skill in needs] for i in people]
            choices[0].append(None)
            paid = tuple(value - (i in people) for i, value in enumerate(effort))
            for allocation in product(*choices):
                for item, skill, value in ((0, None, 0), (1, "Wiring", 2), (2, "Memory", 1)):
                    if item and (not kit & item or skill not in needs):
                        continue
                    supply = dict.fromkeys(needs, 0)
                    if item:
                        supply[skill] = value
                    for i, cap in zip(people, allocation):
                        if cap:
                            supply[cap] += party[i][cap]
                    missing = [cap for cap in needs if needs[cap] > supply[cap]]
                    if not missing:
                        yield paid, tired, reserve, kit ^ item
                    elif len(missing) == 1 and needs[missing[0]] - supply[missing[0]] == 1:
                        for i, cap in zip(people, allocation):
                            if cap != missing[0]:
                                continue
                            if tired.bit_count() < push_limit and not tired & (1 << i):
                                yield paid, tired | (1 << i), reserve, kit ^ item
                            if cap == "Signal" and reserve:
                                yield paid, tired, reserve - 1, kit ^ item

    @lru_cache(None)
    def win(stage, cues, effort, tired, reserve, kit, power, helpers):
        if stage == 3:
            return True
        if cues < 3 - stage:
            return False
        for i in range(3):
            if effort[i] < 2 - bool(tired & (1 << i)):
                restored = tuple(value + (i == j) for j, value in enumerate(effort))
                if win(stage, cues - 1, restored, tired, reserve, kit, power, helpers):
                    return True

        for route in routes[stage]:
            options = [(route, power, helpers)]
            if power and route.get("Memory", 0) < 3 and ("Memory" in route or len(route) < 3):
                options.append((dict(route, Memory=route.get("Memory", 0) + 1), False, helpers))
            if helpers:
                options.extend((dict(route, **{k: v + 1}), power, helpers - 1)
                               for k, v in route.items() if v < 3)
            for leader in range(3):
                if not effort[leader]:
                    continue

                def answer(needs, remaining_power, remaining_helpers):
                    if (power, helpers) != (remaining_power, remaining_helpers):
                        # Pay only the leader, let the intervention expire, retry.
                        paid = tuple(value - (i == leader) for i, value in enumerate(effort))
                        if win(stage, cues - 1, paid, tired, reserve, kit, remaining_power, remaining_helpers):
                            return True
                    return any(win(stage + 1, cues - 1, *state, remaining_power, remaining_helpers)
                               for state in payments(needs, leader, effort, tired, reserve, kit))

                if all(answer(*option) for option in options):
                    return True
        return False

    return win(0, cue_limit, (2, 2, 2), 0, 2, 3, True, collectors)


if __name__ == "__main__":
    for count in range(3):
        for max_push in (0, 1):
            minimum = next((cues for cues in range(3, 7) if clean_within(cues, count, max_push)), None)
            print(f"{count} Collector(s), at most {max_push} new Fatigue: {minimum} cues")
