#!/usr/bin/env python3
"""Remove misplaced glossary rows and re-insert all new entries correctly inside the Glossary."""
import pathlib

GLOSS = {
 'Action': ("A Day action (four each Dawn) or a Night action (one beat); see chapters 3 and 4.", "3, 4"),
 'Deck': ("A player's private draw pile. Drawing from an empty deck does nothing.", "Components, 3 (Dawn)"),
 'Demobilise': ("World Day action, 1 Supply: remove a power in play that has Strain at 0, even in reserve.", "3 (Day), 7"),
 'Deploy': ("Day action: pay the printed cost of a tool, deployable power or permanent with Attach from hand; it enters shared equipment, an empty power slot, or a legal host.", "3 (Day), 12"),
 'Discard pile': ("A player's public pile of discarded cards. A token that leaves play stops existing instead.", "Components, 2"),
 'Disperse': ("Troupe Day action, 3 Supplies and 1 effort: remove a named specialist, grog or attached permanent from play.", "3 (Day)"),
 'Distil': ("Troupe Day action: spend 1 effort from a creature with Magic and 2 Supplies to gain 1 Vis (maximum 3).", "3 (Day)"),
 'Hand': ("The private cards a player holds; opening hand five, draw at Dawn, hand limit 7 checked at Dusk.", "Components"),
 'Introduce': ("World Day action, 1 Supply: bring one of the next two queue Situations into play at position I in a new empty zone.", "3 (Day)"),
 'Person': ("A creature with printed effort (the six starting Troupe creatures). Only a person takes Fatigue, pushes, or is named by person-targeting effects.", "3, 5, 6"),
 'Recover': ("Troupe Day action: return one prepared Plan, bound or unbound, to your hand; its prepayment ends and a known identity stays known.", "3 (Day), 10"),
 'Reconnoitre': ("Spend 1 available effort to gain 1 Intel at a named live Situation (maximum 2) or reveal one face-down item there. A Day action; also a Night action at the active Situation.", "3 (Day), 4"),
 'Refill': ("The Dawn step that brings queue Situations into play until five are live or the queue is empty.", "3 (Dawn)"),
 'Relocate': ("World Day action: move a power or specialist to a different live zone with room, paying its printed Relocate price.", "3 (Day)"),
 'Resolved pile': ("The public area for departed Situations, with the reason for departure.", "10"),
 'Rest': ("Troupe Day action, 1 Supply: remove any Fatigue from a creature with printed effort and restore 1 effort, up to 2.", "3 (Day), 6"),
 'Zone capacity': ("Each zone holds at most one World power, four World support places shared by specialists and grogs, and one World holding.", "2, 11"),
}
def row(term):
    d, see = GLOSS[term]
    return f"| **{term}** | {d} | {see} |"

for p in ['manual.md','manual2.md']:
    lines = pathlib.Path(p).read_text().split('\n')
    # 1. remove any line exactly equal to one of our rows (misplaced or previously inserted)
    wanted = {row(t) for t in GLOSS}
    lines = [l for l in lines if l not in wanted]
    # 2. fix the remaining one-shot wording in the example
    for i,l in enumerate(lines):
        if 'a one-shot Supply loss already resolved before a power breaks' in l:
            lines[i] = l.replace('a one-shot Supply loss already resolved before a power breaks',
                                 'an instantaneous Supply loss already resolved before a power breaks')
    # 3. locate glossary table
    g0 = next(i for i,l in enumerate(lines) if l.strip() == '# Glossary')
    g1 = next(i for i in range(g0+1, len(lines)) if lines[i].strip() == '# Setup + Quick Reference')
    # find end of glossary table (first blank line after header)
    hdr = next(i for i in range(g0,g1) if lines[i].startswith('| Term | Meaning | See |'))
    t0 = hdr
    t1 = t0
    while t1 < g1 and lines[t1].startswith('|'):
        t1 += 1
    table = lines[t0:t1]
    def insert_before(anchor, term):
        a = anchor
        idx = next((i for i,l in enumerate(table) if l.startswith(a)), None)
        assert idx is not None, f'{p}: anchor missing {anchor}'
        table.insert(idx, row(term))
    # order matters so each anchor exists
    insert_before('| **Active Situation**', 'Action')
    insert_before('| **Depart**', 'Demobilise')
    insert_before('| **Demobilise**', 'Deck')
    insert_before('| **Detail**', 'Deploy')
    insert_before('| **Domain**', 'Distil')
    insert_before('| **Distil**', 'Disperse')
    insert_before('| **Disperse**', 'Discard pile')
    insert_before('| **Hard route (◆)**', 'Hand')
    insert_before('| **Invoke**', 'Introduce')
    insert_before('| **Plan**', 'Person')
    insert_before('| **Recovery**', 'Recover')
    insert_before('| **Recover**', 'Reconnoitre')
    insert_before('| **Reply**', 'Relocate')
    insert_before('| **Relocate**', 'Refill')
    insert_before('| **Response**', 'Resolved pile')
    insert_before('| **Reveal**', 'Rest')
    zi = next(i for i,l in enumerate(table) if l.startswith('| **Zone** |'))
    table.insert(zi+1, row('Zone capacity'))
    lines = lines[:t0] + table + lines[t1:]
    pathlib.Path(p).write_text('\n'.join(lines))
    print(p, 'repaired; glossary rows now', sum(1 for l in table if l.startswith('| **')))
