"""Paper-game aid for Main Street: a recruitment contest ("Who's Coming Saturday").

Plays the Recruitment contest (Skirmish text edition, Source pp. 380-381) with
the two issued starter Circles and seeded dice. Same standing as meeting_sim.py:
a bookkeeping aid, with the simplifications listed in paper-game-recruitment.md.

Usage:
  python3 recruit_sim.py log SEED POLICY_CREW POLICY_LIBRARY
  python3 recruit_sim.py sweep N
Policies: loud | ask | turn
"""
import itertools
import sys

import meeting_sim as M

NAMES = ["Crew", "Library"]
RECRUIT = (5, 4, 4, 3, 3, 1, 4, 1, 8, 7, 7, 8)  # m.recruit_setup suggested profile


class R(M.U):
    label = None

    @property
    def name(s):
        if s.label:
            return s.label + ("" if s.side is None else f" ({NAMES[s.side]})")
        return f"{NAMES[s.side]} {s.role}"


class Contest(M.Game):
    def __init__(g, seed, policies, verbose=False):
        g.r = M.random.Random(seed)
        g.pol = list(policies)
        g.v, g.log = verbose, []
        g.failed = [False, False]
        g.shots = 1  # nobody waits in this encounter
        g.woken = g.round = 0
        g.asked = g.turned = g.refused = 0
        g.prio = 0
        g.units = []
        for i, sheet in enumerate((M.SHEET1, M.SHEET2)):
            for k, (role, st, it, sv) in enumerate(sheet[:4]):
                u = R(i, role, st, it, sv)
                u.aware = True
                u.pos = (9 + 10 * k, 5 if i == 0 else 43)
                g.units.append(u)
        g.recruits = []
        for n in range(12):  # m.recruit_placement, stricter reading
            u = R(None, "Neighbor", RECRUIT, [M.SIDE], 7)
            u.label = f"Neighbor {n + 1}"
            u.aware = False
            while True:
                u.pos = (g.r.uniform(13, 35), g.r.uniform(13, 35))
                if all(M.dist(u, o) > 3 for o in g.units + g.recruits):
                    break
            g.recruits.append(u)
        g.units += g.recruits
        g.say("Four from each Circle at opposite ends of the street; twelve neighbors out for the evening.")

    def side(g, i, alive=True):
        return [u for u in g.units if u.side == i and (u.on() or not alive)]

    def enemies(g, u):
        return [e for e in g.units if e.side is not None and e.side != u.side and e.on()]

    def alert(g, shooter):
        pass

    def wake(g, t):
        pass

    def ask(g, u, t):  # m.scenario_convert_bystander
        g.asked += 1
        roll = g.d2()
        if roll < u.Ld:
            g.say(f"  {u.name} Asks {t.name}: Clout {roll} against {u.Ld}+. Not tonight.")
            return
        if t.side is None:
            t.side, t.aware = u.side, True
            g.say(f"  {u.name} Asks {t.name}: Clout {roll} against {u.Ld}+. They'll come along.")
            return
        bonus = sum(1 for o in g.side(t.side) if o is not t and M.dist(o, t) <= 3)
        w = g.d2()
        if w + bonus >= t.Wil:
            g.refused += 1
            g.say(f"  {u.name} Asks {t.name} (Clout {roll}). They hold: Will {w}+{bonus} against {t.Wil}+, and say so.")
            if t.state == "up":
                g.shoot(t, u, False)
        else:
            g.turned += 1
            g.say(f"  {u.name} Asks {t.name} (Clout {roll}). Will {w}+{bonus} against {t.Wil}+: they change their mind and cross the street.")
            t.side, t.ready = u.side, False

    def activate(g, u):
        pol = g.pol[u.side] if u.role != "Neighbor" else "loud"
        if pol == "loud" or u.state != "up" or u.engaged or u.panic:
            g.pol_backup = g.pol
            g.pol = ["loud", "loud", "loud"]
            M.Game.activate(g, u)
            g.pol = g.pol_backup
            return
        free = [t for t in g.recruits if t.on() and t.side is None]
        theirs = [t for t in g.recruits if t.on() and t.side == 1 - u.side and t.state == "up"] if pol == "turn" else []
        pool = free or theirs
        if not pool:
            g.pol_backup = g.pol
            g.pol = ["loud", "loud", "loud"]
            M.Game.activate(g, u)
            g.pol = g.pol_backup
            return
        u.ready = False
        t = min(pool, key=lambda x: M.dist(u, x))
        slots = 2
        while slots and M.dist(u, t) > 3:
            g.move_toward(u, t, u.M, stop=2.5)
            slots -= 1
        if slots and M.dist(u, t) <= 3:
            g.ask(u, t)
        else:
            g.say(f"  {u.name} walks toward {t.name}.")

    def run(g):
        while g.round < M.MAX_ROUNDS:
            g.round += 1
            a, b = g.d6(), g.d6()  # m.priority_duel
            while a == b and g.round == 1:
                a, b = g.d6(), g.d6()
            first = (0 if a > b else 1) if a != b else 1 - g.prio
            g.prio = first
            order = [first, 1 - first]
            g.say(f"\nRound {g.round}. Priority: {NAMES[order[0]]}.")
            for u in g.units:
                u.ready = u.on() and u.side is not None
            for i in order:
                if g.failed[i]:
                    safe = set()
                    for u in sorted(g.side(i), key=lambda x: x.role not in ("Lead", "Second")):
                        if u in safe:
                            continue
                        roll = g.d2()
                        if roll >= u.Cl:
                            rng = 12 if u.role == "Lead" else 6 if u.role == "Second" else 0
                            safe.update(f for f in g.side(i) if f is not u and M.dist(f, u) <= rng)
                        else:
                            g.say(f"  {u.name} Calls It a Night (Nerve {roll} against {u.Cl}+) and goes home.")
                            g.remove(u, "home")
            while any(u.ready for u in g.units) and g.side(0) and g.side(1):
                for i in order:
                    cand = [u for u in g.side(i) if u.ready]
                    if cand and g.side(0) and g.side(1):
                        g.activate(sorted(cand, key=lambda x: x.role != "Lead")[0])
            if not g.side(0) or not g.side(1):  # m.recruit_result: play stops once one side is alone
                break
            for i in (0, 1):
                n = sum(1 for u in g.side(i, alive=False) if u.state == "incap" or u.gone_how == "window")
                if n and not g.failed[i] and g.side(i):
                    roll = g.d6()
                    g.failed[i] = roll + n > 4
                    g.say(f"  {NAMES[i]}: Calling It a Night test {roll}+{n} against a starting four. " + ("People start going home." if g.failed[i] else "They stay."))
            used = set()
            for u in g.units:
                if u.state != "incap":
                    continue
                helper = g.helper(u, used)
                dice = sorted(g.d6() for _ in range(2 if helper else 1))
                x = g.pick_recovery(u, dice)
                if x <= 2 and u.T > 1:
                    u.T -= 1
                    u.state = "pinned"
                    g.say(f"  {u.name} Thinks Better of It ({dice}).")
                elif x <= 5 and x > 2:
                    g.say(f"  {u.name} is still nodding ({dice}).")
                else:
                    g.say(f"  {u.name} drifts to the Window ({dice}).")
                    g.remove(u, "window")
                    if u.side is not None:
                        g.nearby(u)
            for u in g.units:
                if u.on() and u.panic and u.side is not None:
                    bonus = sum(1 for o in g.side(u.side) if o is not u and M.dist(o, u) <= 3 and o.state != "incap" and not o.panic)
                    if g.d2() + bonus >= u.Cl:
                        u.panic = False
            if not g.side(0) or not g.side(1):
                break
        left = [len(g.side(0)), len(g.side(1))]
        win = None if (left[0] > 0) == (left[1] > 0) else (0 if left[0] else 1)
        held = [sum(1 for t in g.recruits if t.on() and t.side == i) for i in (0, 1)]
        res = dict(win=win, rounds=g.round, held=held, turned=g.turned, refused=g.refused, asked=g.asked,
                   window=sum(1 for u in g.units if u.gone_how == "window"), home=sum(1 for u in g.units if u.gone_how == "home"),
                   never=sum(1 for t in g.recruits if t.side is None), decided=not (left[0] and left[1]))
        g.say("\nResult: " + (f"{NAMES[win]} are the ones still out." if win is not None else ("Nobody is left on the street." if res["decided"] else "Still going when the paper game stopped.")))
        g.say(f"  Neighbors with the Crew {held[0]}, with the library {held[1]}, never asked {res['never']}. Changed sides {g.turned} times. At the Window {res['window']}, went home {res['home']}.")
        return res


def sweep(n):
    pols = ["loud", "ask", "turn"]
    print("Crew,Library | wins C/L | nobody | undecided | rounds | neighbors held C/L | never asked | turned | Window | home")
    for duo in itertools.product(pols, repeat=2):
        w = [0, 0]
        nob = und = 0
        tot = dict(rounds=0, h0=0, h1=0, never=0, turned=0, window=0, home=0)
        for s in range(n):
            r = Contest(2000 + s, duo).run()
            if not r["decided"]:
                und += 1
            elif r["win"] is None:
                nob += 1
            else:
                w[r["win"]] += 1
            tot["rounds"] += r["rounds"]; tot["h0"] += r["held"][0]; tot["h1"] += r["held"][1]
            for k in ("never", "turned", "window", "home"):
                tot[k] += r[k]
        a = {k: v / n for k, v in tot.items()}
        print(f"{','.join(duo):10} | {w[0]:3}/{w[1]:3} | {nob:3} | {und:3} | {a['rounds']:4.1f} | {a['h0']:.1f}/{a['h1']:.1f} | {a['never']:.1f} | {a['turned']:.1f} | {a['window']:.1f} | {a['home']:.1f}")


if __name__ == "__main__":
    if sys.argv[1] == "sweep":
        sweep(int(sys.argv[2]))
    else:
        g = Contest(int(sys.argv[2]), sys.argv[3:5], verbose=True)
        g.run()
        print("\n".join(g.log))
