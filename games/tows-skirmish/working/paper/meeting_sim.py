"""Paper-game aid for Main Street: The Meeting About Saturday.

Plays the Commander meeting encounter (Skirmish text edition, Source p. 392)
with three starter Circles and seeded dice, and logs every roll. It is a
bookkeeping aid for a paper game, not an engine. It implements only the rules
listed in paper-game-meeting.md under "What was played", with the
simplifications listed there. Rule IDs in comments are the engine's.

Usage:
  python3 meeting_sim.py log SEED POLICY_A POLICY_B POLICY_C
  python3 meeting_sim.py sweep N
Policies for a Lead: wait | loud | quiet
"""
import itertools
import math
import random
import sys

# M, Close, Carry, Pull, Backbone, Room, Footing, Say, Clout, Nerve, Will, Sense
AF1 = dict(name="You Don't Have To", short=8, long=24, ms=1, ml=0, S=3, supply=5, burst=True, auto=False)
AF2 = dict(name="We Saved You a Seat", short=8, long=24, ms=1, ml=0, S=3, supply=4, burst=True, auto=False)
SIDE = dict(name="Got a Second?", short=6, long=12, ms=2, ml=0, S=3, supply=4, burst=False, auto=True)

SHEET1 = [  # Sample Faction 1, list A
    ("Lead", (5, 3, 4, 3, 3, 2, 4, 2, 4, 6, 5, 6), [AF1, SIDE], 6),
    ("Second", (5, 4, 3, 3, 3, 2, 4, 2, 5, 6, 7, 7), [AF1, SIDE], 6),
    ("Regular 1", (5, 4, 4, 3, 3, 1, 4, 1, 7, 7, 7, 7), [AF1, SIDE], 6),
    ("Regular 2", (5, 4, 4, 3, 3, 1, 4, 1, 7, 7, 7, 7), [AF1], 6),
    ("Regular 3", (5, 4, 4, 3, 3, 1, 4, 1, 7, 7, 7, 7), [AF1], 6),
    ("Tagalong", (6, 5, 5, 3, 3, 1, 3, 1, 8, 8, 8, 9), [SIDE], 7),
]
SHEET2 = [  # Sample Faction 2, list B
    ("Lead", (5, 3, 3, 3, 3, 2, 3, 2, 6, 6, 5, 6), [AF2], 6),
    ("Second", (5, 3, 3, 3, 3, 2, 4, 2, 7, 6, 6, 6), [AF2], 6),
    ("Regular 1", (5, 4, 4, 3, 3, 1, 4, 1, 7, 6, 7, 7), [AF2], 6),
    ("Regular 2", (5, 4, 4, 3, 3, 1, 4, 1, 7, 6, 7, 7), [AF2], 6),
    ("Regular 3", (5, 4, 4, 3, 3, 1, 4, 1, 7, 6, 7, 7), [AF2], 6),
    ("Tagalong", (6, 5, 5, 3, 3, 1, 3, 1, 9, 7, 8, 8), [SIDE], 7),
]
CIRCLES = [("Crew", SHEET1), ("Library", SHEET2), ("Supper", SHEET2)]
MAX_ROUNDS = 12


class U:
    def __init__(s, side, role, st, items, save):
        s.side, s.role = side, role
        (s.M, s.WS, s.BS, s.S, s.T, s.W, s.I, s.A, s.Ld, s.Cl, s.Wil, s.Int) = st
        s.items = [dict(i, out=False) for i in items]
        s.save = save
        s.pos = (0.0, 0.0)
        s.state = "up"  # up | pinned | incap | gone
        s.gone_how = None  # window | home
        s.ready = False
        s.aware = role == "Lead"
        s.panic = False
        s.engaged = None

    @property
    def name(s):
        return f"{CIRCLES[s.side][0]} {s.role}"

    def on(s):
        return s.state != "gone"


def dist(a, b):
    return math.hypot(a.pos[0] - b.pos[0], a.pos[1] - b.pos[1])


class Game:
    def __init__(g, seed, policies, verbose=False):
        g.r = random.Random(seed)
        g.pol = policies
        g.v = verbose
        g.log = []
        g.units = [U(i, role, st, it, sv) for i, (_, sh) in enumerate(CIRCLES) for role, st, it, sv in sh]
        g.failed = [False] * 3
        g.shots = 0
        g.woken = 0
        g.round = 0
        g.deploy()

    def say(g, t):
        if g.v:
            g.log.append(t)

    def d6(g, why=""):
        x = g.r.randint(1, 6)
        return x

    def d2(g):
        return g.r.randint(1, 6) + g.r.randint(1, 6)

    def side(g, i, alive=True):
        return [u for u in g.units if u.side == i and (u.on() or not alive)]

    def enemies(g, u):
        return [e for e in g.units if e.side != u.side and e.on()]

    def lead(g, i):
        return g.units[i * 6]

    # m.conference_setup, m.conference_deploy
    def deploy(g):
        for i in range(3):
            a = math.radians(90 + 120 * i)
            g.lead(i).pos = (24 + 5 * math.cos(a), 24 + 5 * math.sin(a))
        placed = [g.lead(i) for i in range(3)]
        order = [u for k in range(1, 6) for u in (g.units[i * 6 + k] for i in range(3))]
        for u in order:
            a0 = 90 + 120 * u.side
            for _ in range(5000):
                a = math.radians(a0 + g.r.uniform(-75, 75))
                rad = g.r.uniform(12, 23)
                p = (24 + rad * math.cos(a), 24 + rad * math.sin(a))
                u.pos = p
                if not (1 <= p[0] <= 47 and 1 <= p[1] <= 47):
                    continue
                if all(dist(u, c) >= 12 for c in placed[:3]) and all(dist(u, o) >= 6 for o in placed):
                    break
            placed.append(u)
        g.say("Setup: each Lead plus D3+5 others. A starter Circle has only five others, so all five come.")
        for u in g.units:
            g.say(f"  {u.name} at ({u.pos[0]:.0f},{u.pos[1]:.0f})")

    def move_toward(g, u, target, inches, stop=1.0):
        d = dist(u, target)
        step = max(0.0, min(inches, d - stop))
        if d > 0:
            u.pos = (u.pos[0] + (target.pos[0] - u.pos[0]) * step / d, u.pos[1] + (target.pos[1] - u.pos[1]) * step / d)
        return step

    def remove(g, u, how):
        u.state, u.gone_how, u.ready = "gone", how, False
        for o in g.units:
            if o.engaged is u:
                o.engaged = g.still(o, u)
        u.engaged = None

    def contacts(g, x):
        """Everyone upright and in contact with x, whichever of the two holds the pointer."""
        return [y for y in g.units if y is not x and y.on() and y.state == "up" and (y.engaged is x or x.engaged is y)]

    def still(g, o, gone):
        """Someone else still in contact with o once `gone` has left it (several may be, m.contact_dice)."""
        return next((x for x in g.units if x is not gone and x.on() and x.state == "up" and x.engaged is o), None)

    # m.panic_nearby
    def nearby(g, u):
        for f in g.side(u.side):
            if f is u or f.panic or dist(f, u) > 3:  # every posture is eligible
                continue
            bonus = sum(1 for o in g.side(u.side) if o is not f and o is not u and dist(o, f) <= 3 and o.state != "incap" and not o.panic)
            roll = g.d2()
            if roll + bonus < f.Cl:
                f.panic, f.ready = True, False
                g.say(f"    {f.name} saw it: Nerve {roll}+{bonus} against {f.Cl}+. Rattled, and heads for somewhere private.")
                g.panic_move(f)

    def panic_move(g, f):  # m.panic_move; escape from contact is not modelled
        near = min(g.enemies(f), key=lambda e: dist(e, f), default=None)
        if not near or f.engaged or f.state == "incap":
            return
        d, run = max(dist(f, near), 0.01), (g.d2() if f.state == "up" else f.M / 2)
        f.pos = (min(47, max(1, f.pos[0] + (f.pos[0] - near.pos[0]) * run / d)),
                 min(47, max(1, f.pos[1] + (f.pos[1] - near.pos[1]) * run / d)))
        g.say(f"  {f.name}, Rattled, keeps away from {near.name}.")

    def injury(g, u, by):
        x = g.d6()
        if x <= 2:
            u.T -= 1
            if u.T <= 0:
                g.say(f"    Injury die {x}: a Small Yes too many. {u.name} is at the Window.")
                g.remove(u, "window")
                g.nearby(u)
            else:
                g.say(f"    Injury die {x}: a Small Yes. {u.name} Backbone now {u.T}.")
        elif x <= 5:
            was = u.state
            u.state, u.engaged = "incap", None
            for o in g.units:
                if o.engaged is u:
                    o.engaged = g.still(o, u)
            g.say(f"    Injury die {x}: {u.name} is Talked Around.")
            if was != "incap":  # m.panic_nearby fires on becoming incapacitated, not on staying so
                g.nearby(u)
        else:
            g.say(f"    Injury die {x}: {u.name} goes to the Window.")
            g.remove(u, "window")
            g.nearby(u)

    # m.impact_wound, m.impact_save, m.impact_damage
    def resolve_hit(g, a, t, S):
        need = 4 if S == t.T else (3 if S > t.T else 5)
        if S >= 2 * t.T:
            need = 2
        if 2 * S <= t.T:
            need = 6
        w = g.d6()
        if w < need:
            g.say(f"    Pull {S} against Backbone {t.T}: needs {need}+, rolls {w}. It doesn't take.")
            return
        sv = g.d6()
        if t.save <= 6 and sv >= t.save:
            g.say(f"    Pull through on {w}. A Reason on {sv}: \"I've got work in the morning.\"")
            return
        g.say(f"    Pull through on {w}; no Reason ({sv}).")
        if t.W > 0:
            t.W -= 1
            if t.W > 0:
                g.say(f"    {t.name} has Room {t.W} left.")
                return
        g.injury(t, a)

    def alert(g, shooter):  # m.parley_alert
        for o in g.units:
            if o is shooter or not o.on() or o.aware or dist(o, shooter) > 12:
                continue
            roll = g.d2()
            if roll >= o.Int:
                o.aware, o.ready = True, o.state != "gone"
                g.woken += 1
                g.say(f"    {o.name} heard that (Sense {roll} against {o.Int}+) and looks up.")

    def wake(g, t):
        if t.on() and not t.aware:
            t.aware, t.ready = True, True
            g.woken += 1
            g.say(f"    {t.name} was spoken to, and is in it now.")

    def shoot(g, a, t, aim):
        it = next((i for i in a.items if not i["out"] and dist(a, t) <= i["long"]), None)
        if not it:
            return False
        g.shots += 1
        d = dist(a, t)
        mod = (it["ms"] if d <= it["short"] else it["ml"]) + (1 if aim else 0)
        if a.state == "pinned":
            mod -= 2
        if t.state != "up" and d > it["short"]:
            mod -= 1
        if t.state == "up" and t.engaged:
            mod -= 1
        sup = g.d6()
        h = g.d6()
        g.say(f"  {a.name} Speaks Up to {t.name} at {d:.0f} in with \"{it['name']}\": {h}{mod:+d} against Carry {a.BS}+.")
        if sup == 1:
            chk = g.d6()
            if chk < it["supply"]:
                it["out"] = True
                g.say(f"    Wears Thin: supply check {chk} against {it['supply']}+. They've heard that one.")
        g.alert(a)
        hits = 1
        if it["burst"]:  # m.shot_variable_hits: And Another Thing
            hits = 1 if sup <= 3 else 2 if sup <= 5 else 3
        if h == 1 or h + mod < a.BS:
            g.say("    It doesn't land.")
            other = t.engaged if t.engaged and t.engaged.on() and t.engaged is not a else None
            if other:  # m.shot_stray: the person they were talking to hears it instead
                for _ in range(hits):
                    s = g.d6()
                    if s <= 3 and other.on():
                        g.say(f"    {other.name} was standing right there and takes it instead (stray {s}).")
                        g.resolve_hit(a, other, it["S"])
                        g.wake(other)
            return True
        if t.state == "up" and not t.engaged:
            t.state = "pinned"
            g.say(f"    It lands. {t.name} is On the Spot.")
        if hits > 1:
            g.say(f"    And Another Thing: {hits} hits (supply die {sup}).")
        for _ in range(hits):
            if t.on():
                g.resolve_hit(a, t, it["S"])
        g.wake(t)
        return True

    def fight(g, a, t, dice):  # m.contact_dice, m.contact_hit, m.contact_reaction
        if t.state == "pinned":  # m.suppressed_contact
            t.state = "up"
        for who, tgt, n in ((a, t, dice), (t, a, t.A)):
            if who.state != "up" or not tgt.on():
                continue
            need = who.WS + (2 if who is t and who.panic else 0)  # m.panic_move: -2 to a panicked unit's reactions
            # m.contact_hit: -1 per other enemy on the attacker alone, +1 per friend on the target alone
            crowd = sum(1 for e in g.contacts(who) if e is not tgt and e.side != who.side
                        and not any(o.side == who.side for o in g.contacts(e) if o is not who))
            help_ = sum(1 for h in g.contacts(tgt) if h is not who and h.side == who.side
                        and not any(o.side == tgt.side for o in g.contacts(h) if o is not tgt))
            need += crowd - help_
            for _ in range(n):
                h = g.d6()
                if h >= need:
                    g.say(f"  {who.name} Has a Word with {tgt.name}: {h} against Close {need}+, it lands.")
                    g.resolve_hit(who, tgt, who.S)
                    if not tgt.on():
                        break
                else:
                    g.say(f"  {who.name} Has a Word with {tgt.name}: {h} against Close {need}+, nothing.")
        g.wake(t)
        if a.on() and t.on() and a.state == "up" and t.state == "up":
            a.engaged = t
            if not (t.engaged and t.engaged.on() and t.engaged.state == "up" and t.engaged.engaged is t):
                t.engaged = a  # otherwise keep the first opponent; a still points at t
        else:
            a.engaged = None
            if t.on() and (t.engaged is a or t.engaged is None):
                t.engaged = g.still(t, a) if t.state == "up" else None

    def helper(g, u, used):
        """One upright free friend within 1 inch, each helping once per end phase."""
        if u.side is None:
            return None
        for f in g.side(u.side):
            if f is not u and f not in used and f.state == "up" and not f.engaged and dist(f, u) <= 1.01:
                used.add(f)
                return f
        return None

    @staticmethod
    def pick_recovery(u, dice):
        """Best face for the patient: a minor result only if Backbone survives it."""
        def rank(v):
            if v <= 2:
                return 0 if u.T > 1 else 2
            return 1 if v <= 5 else 3
        return min(dice, key=rank)

    def nearest(g, u, pool):
        pool = [p for p in pool if p.on()]
        return min(pool, key=lambda p: dist(u, p)) if pool else None

    def activate(g, u):
        u.ready = False
        slots = 2
        if u.state == "incap":
            return
        if u.panic:
            g.panic_move(u)
            return
        pol = g.pol[u.side]
        provoked = g.shots > 0 or any(x.state != "up" or x.W < (2 if x.role in ("Lead", "Second") else 1) for x in g.units if x.on()) or any(not x.on() for x in g.units)
        if u.engaged and u.engaged.on():
            g.fight(u, u.engaged, u.A)
            return
        if u.state == "pinned":
            u.state = "up"
            slots -= 1
            g.say(f"  {u.name} Collects themselves.")
        if u.role == "Lead" and pol == "wait" and not provoked:
            g.say(f"  {u.name} says nothing yet.")
            return
        mode = pol if u.role == "Lead" and pol != "wait" else "loud"
        # Put Their Name Down: only Circles other than the Crew do it in this test
        down = [e for e in g.enemies(u) if e.state == "incap" and dist(u, e) <= 1.01]
        if down and u.side != 0:
            g.say(f"  {u.name} Puts {down[0].name}'s Name Down. {down[0].name} is at the Window.")
            g.remove(down[0], "window")
            g.nearby(down[0])
            slots -= 1
            if slots <= 0:
                return
        # the Crew's way: go and stand at a friend's elbow
        if u.side == 0:
            hurt = [f for f in g.side(0) if f.state == "incap" and dist(u, f) > 1.01 and dist(u, f) <= u.M * slots + 1]
            if hurt:
                g.move_toward(u, hurt[0], u.M * slots, stop=1.0)
                g.say(f"  {u.name} goes and stands at {hurt[0].name}'s elbow.")
                return
        t = g.nearest(u, [e for e in g.enemies(u) if e.state != "incap"])
        if not t:
            return
        if mode == "quiet":
            reach = u.M + 3
            if dist(u, t) - 1 <= reach and slots == 2:
                d3 = (g.d6() + 1) // 2
                if dist(u, t) - 1 <= u.M + d3:
                    u.pos = t.pos[0] + (u.pos[0] - t.pos[0]) / max(dist(u, t), 0.01), t.pos[1] + (u.pos[1] - t.pos[1]) / max(dist(u, t), 0.01)
                    g.say(f"  {u.name} Walks Right Up to {t.name} (D3 {d3}).")
                    g.fight(u, t, u.A + 1)
                else:
                    g.move_toward(u, t, u.M + d3)
                    g.say(f"  {u.name} Walks Right Up toward {t.name} and falls short (D3 {d3}).")
                return
            g.move_toward(u, t, u.M)
            slots -= 1
            if slots:
                g.move_toward(u, t, u.M)
            g.say(f"  {u.name} walks over toward {t.name}.")
            return
        # loud
        best = max((i["long"] for i in u.items if not i["out"]), default=0)
        if best == 0:
            it = u.items[0]
            if it["auto"]:  # m.automatic_reload
                it["out"] = False
                g.say(f"  {u.name} Rephrases, and has it again.")
                return
            chk = g.d6()
            it["out"] = chk < it["supply"]
            g.say(f"  {u.name} Rephrases ({chk} against {it['supply']}+): {'still nothing new to say' if it['out'] else 'has it again'}.")
            return
        short = max(i["short"] for i in u.items if not i["out"])
        if dist(u, t) > short and slots == 2:
            g.move_toward(u, t, u.M, stop=max(1.0, short - 0.5))
            slots -= 1
            g.say(f"  {u.name} steps closer to {t.name} ({dist(u, t):.0f} in).")
            if dist(u, t) <= best:
                g.shoot(u, t, False)
            return
        if dist(u, t) > best:
            g.move_toward(u, t, u.M * slots, stop=short - 0.5)
            g.say(f"  {u.name} walks toward {t.name} ({dist(u, t):.0f} in).")
            return
        aim = slots == 2
        if aim:
            g.say(f"  {u.name} Catches {t.name}'s Eye.")
        g.shoot(u, t, aim)

    def run(g):
        while g.round < MAX_ROUNDS:
            g.round += 1
            rolls = [(g.d6() + g.r.random() / 10, i) for i in range(3)]
            order = [i for _, i in sorted(rolls, reverse=True)]
            g.say(f"\nRound {g.round}. Priority: " + ", ".join(CIRCLES[i][0] for i in order) + ".")
            for u in g.units:
                u.ready = u.on() and u.aware
            for i in order:  # m.flight_checks, m.flight_command
                if not g.failed[i]:
                    continue
                safe = set()
                for u in sorted(g.side(i), key=lambda x: x.role not in ("Lead", "Second")):
                    if u in safe:
                        continue
                    roll = g.d2()
                    if roll >= u.Cl:
                        rng = 12 if u.role == "Lead" else 6 if u.role == "Second" else 0
                        for f in g.side(i):
                            if f is not u and dist(f, u) <= rng and not (u.role == "Second" and f.role in ("Lead", "Second")):
                                safe.add(f)
                    else:
                        g.say(f"  {u.name} Calls It a Night (Nerve {roll} against {u.Cl}+) and goes home.")
                        g.remove(u, "home")
            while any(u.ready for u in g.units):
                for i in order:
                    cand = [u for u in g.side(i) if u.ready]
                    if cand:
                        g.activate(sorted(cand, key=lambda x: x.role != "Lead")[0])
            # end phase
            for i in range(3):  # m.side_morale_test
                n = sum(1 for u in g.side(i, alive=False) if u.state == "incap" or u.gone_how == "window")
                if n and not g.failed[i] and g.side(i):
                    roll = g.d6()
                    if roll + n > 6:
                        g.failed[i] = True
                        g.say(f"  {CIRCLES[i][0]}: Calling It a Night test {roll}+{n} against 6. They have had enough; people start going home.")
                    else:
                        g.say(f"  {CIRCLES[i][0]}: Calling It a Night test {roll}+{n} against 6. They stay.")
            used = set()
            for u in g.units:  # m.recovery_roll, m.recovery_assist, m.recovery_outcome
                if u.state != "incap":
                    continue
                helper = g.helper(u, used)
                dice = sorted(g.d6() for _ in range(2 if helper else 1))
                x = g.pick_recovery(u, dice)
                tag = " with a friend at their elbow" if helper else ""
                if x <= 2:
                    u.T -= 1
                    if u.T <= 0:
                        g.say(f"  {u.name} Thinks Better of It{tag} ({dice}) but has no Backbone left: the Window.")
                        g.remove(u, "window")
                        g.nearby(u)
                    else:
                        u.state = "pinned"
                        g.say(f"  {u.name} Thinks Better of It{tag} ({dice}). Backbone {u.T}.")
                elif x <= 5:
                    g.say(f"  {u.name} is still nodding{tag} ({dice}).")
                else:
                    g.say(f"  {u.name} drifts to the Window{tag} ({dice}).")
                    g.remove(u, "window")
                    g.nearby(u)
            for u in g.units:  # m.panic_rally
                if u.on() and u.panic:
                    bonus = sum(1 for o in g.side(u.side) if o is not u and dist(o, u) <= 3 and o.state != "incap" and not o.panic)
                    roll = g.d2()
                    if roll + bonus >= u.Cl:
                        u.panic = False
                        g.say(f"  {u.name} is Steadied ({roll}+{bonus}).")
            for i in order:  # m.parley_reposition: drift toward own Lead
                un = [u for u in g.side(i) if not u.aware]
                L = g.lead(i)
                if un and L.on():
                    u = max(un, key=lambda x: dist(x, L))
                    g.move_toward(u, L, 6, stop=2)
            present = [i for i in range(3) if g.side(i)]
            if len(present) <= 1:
                break
        present = [i for i in range(3) if g.side(i)]
        win = None
        if len(present) == 1 and g.lead(present[0]).on() and g.lead(present[0]).state != "incap":
            win = present[0]
        res = dict(win=win, rounds=g.round, shots=g.shots, woken=g.woken,
                   window=[sum(1 for u in g.side(i, False) if u.gone_how == "window") for i in range(3)],
                   home=[sum(1 for u in g.side(i, False) if u.gone_how == "home") for i in range(3)],
                   left=[len(g.side(i)) for i in range(3)], decided=len(present) <= 1)
        g.say(f"\nResult after round {g.round}: " + (f"{CIRCLES[win][0]} has Saturday." if win is not None else ("Nobody has Saturday." if len(present) <= 1 else "Still going when the paper game stopped.")))
        for i in range(3):
            g.say(f"  {CIRCLES[i][0]}: {res['left'][i]} on the street, {res['window'][i]} at the Window, {res['home'][i]} went home.")
        return res


def sweep(n):
    pols = ["wait", "loud", "quiet"]
    print("policies (Crew, Library, Supper) | wins C/L/S | nobody | undecided | mean rounds | Window C/L/S | home C/L/S | woken")
    for trio in itertools.product(pols, repeat=3):
        w = [0, 0, 0]
        nob = und = rounds = woken = 0
        win = [0, 0, 0]
        home = [0, 0, 0]
        for s in range(n):
            r = Game(1000 + s, trio).run()
            if not r["decided"]:
                und += 1
            elif r["win"] is None:
                nob += 1
            else:
                w[r["win"]] += 1
            rounds += r["rounds"]
            woken += r["woken"]
            for i in range(3):
                win[i] += r["window"][i]
                home[i] += r["home"][i]
        f = lambda xs: "/".join(f"{x / n:.1f}" for x in xs)
        print(f"{','.join(trio):18} | {w[0]:3}/{w[1]:3}/{w[2]:3} | {nob:3} | {und:3} | {rounds / n:4.1f} | {f(win)} | {f(home)} | {woken / n:.1f}")


if __name__ == "__main__":
    if sys.argv[1] == "sweep":
        sweep(int(sys.argv[2]))
    else:
        g = Game(int(sys.argv[2]), sys.argv[3:6], verbose=True)
        g.run()
        print("\n".join(g.log))
