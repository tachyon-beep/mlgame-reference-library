#!/usr/bin/env python3
"""Apply the 'obvious' fix batch to the revised manuals. Every replacement is asserted."""
import pathlib

def load(p): return pathlib.Path(p).read_text().replace('\r\n', '\n')
M1, M2 = load('manual.md'), load('manual2.md')
log = []

def rep(txt, old, new, label, count=1):
    n = txt.count(old)
    assert n == count, f"{label}: expected {count}, found {n}"
    log.append((label, f'OK ({count})'))
    return txt.replace(old, new)

def rep_all(txt, old, new, label):
    n = txt.count(old); assert n > 0, f"{label}: not found"
    log.append((label, f'OK ({n})'))
    return txt.replace(old, new)

def both(old, new, label, count=1):
    global M1, M2
    M1 = rep(M1, old, new, label+' [M1]', count)
    M2 = rep(M2, old, new, label+' [M2]', count)

# ---- Manual 1 only ----
M1 = rep(M1, "It can Steer only once each Day, and each Situation can be Steered only once in its life.",
             "It can Steer only once each Day, and the same Situation may be Steered again on a later Day.",
             "NEW-02 M1 lifetime Steer")
M1 = rep(M1, "A Prevent ending before allocation would not consume an unallocated Stranger.",
             "A Prevent ending before allocation would not consume an unallocated Stranger. If Prevent or Negate uses the last beat, however, the unfinished endeavour overruns: Fragile destroys the carried Stranger even if it was never allocated.",
             "NEW-04a M1 last-beat overrun")
M1 = rep(M1, "**A Drive is not use.** Reconnoitring *The Reed-Crowned Guest*'s Situation fires its Drive once this cycle, taking it from Strain 0 to 1 without consuming it. Its later paid intervention consumes it; cancellation does not save it. It stays live, with its ordinary Strain, Drive and break rules, until the attempt closes.",
             "**A compulsory Drive is not use or an intervention.** After Reconnoitre at *The Reed-Crowned Guest*'s Situation is paid and recorded, its Drive fires once this cycle and settles before the chosen Intel or reveal result: **Strain 0 → 1**. No response is spent, and the Drive does not consume the Guest. Its later paid intervention does consume it, even if cancelled. It remains live under the ordinary Strain, Drive and break rules until that attempt closes.",
             "NEW-04b M1 Drive ordering")
M1 = rep(M1, "instead of being overcome by this answer.",
             "instead of being overcome by this answer. On the last beat, that unfinished endeavour still overruns.",
             "NEW-04c M1 contingency overrun")

# ---- departure bullet: M1 has extra phrase, M2 corrected ----
M1 = rep(M1, "attached permanents on the Situation are discarded. Its seals and Steered marker go with it.",
             "attached permanents on the Situation are discarded. Its seals go with it. After a Secure, every World holding in the zone is destroyed instead (step 3).",
             "NEW-02/GAP-09 M1 departure")
M2 = rep(M2, "attached permanents on the Situation are discarded. Its seals go with it.",
             "attached permanents on the Situation are discarded. Its seals go with it. After a Secure, every World holding in the zone is destroyed instead (step 3).",
             "GAP-09 M2 departure")

# ---- shared edits ----
both("SITUATION card (track I-II-III-IV, current panel)", "SITUATION card (track I to printed final, current panel)", "GAP-23 diagram")
both("recovery or liquidation cannot select an invoked Plan", "recovery cannot select an invoked Plan", "GAP-10 liquidation")
both("resolving one-shots do not count towards that limit", "a Plan that is currently resolving does not count towards that limit", "GAP-11a")
both("without counting resolving one-shots", "without counting a Plan that is currently resolving", "GAP-11b")
both("A one-shot Supply gain or loss already resolved at step 4 also remains", "An instantaneous Supply gain or loss already resolved at step 4 also remains", "GAP-11c")
both("a one-shot Supply gain or loss already resolved at step 4 remains and is neither", "an instantaneous Supply gain or loss already resolved at step 4 remains and is neither", "GAP-11d")
both("an already-resolved one-shot Supply gain or loss", "an already-resolved instantaneous Supply gain or loss", "GAP-11e")
both("does not undo a one-shot Supply gain or loss already resolved", "does not undo an instantaneous Supply gain or loss already resolved", "GAP-11f")
both("identifies the card in deck lists, copy limits, references and errata", "identifies the card in deck lists, references and errata", "GAP-17 copy limits")
both("Printed requirements that a modifier must change an attempt still apply.",
     "Printed requirements that a modifier must change an attempt still apply. Owner means the player whose deck, setup or card effect provided the permanent; controller is the player who controls it. No rule changes either, and 'regardless of controller' changes neither.",
     "GAP-16 owner/controller")
both("Each attempt has exactly one allocation of sources, and its sources never change after step 5.",
     "Each attempt has exactly one allocation of sources, and its sources never change after step 5. For **Work an anchor**, read the anchor's printed requirements as the declared route wherever this chapter uses that term.",
     "GAP-08 anchor-as-route")
both("record 1 point as Situation income and mark the Hold used. A Situation with **Hold: none** records no Hold income and never marks a Hold paid.",
     "record 1 point as Situation income, provisionally; mark the Hold used only if it is paid at step 5. A Situation with **Hold: none** records no Hold income and never marks a Hold paid.",
     "NEW-06a provisional Hold")
both("- A Hold that isn't paid leaves its marker unused.",
     "- Mark a Hold used once its point is paid; a Hold that isn't paid leaves its marker unused.",
     "NEW-06b Hold mark on payment")
both("A power break removes its remaining obstruction or requirement modifiers on an unresolved attempt; an instantaneous Supply gain or loss already resolved at step 4 remains and is neither reversed nor replayed by a later break or requirement reread.",
     "A power break removes its ongoing modifiers, restrictions and suppression on an unresolved attempt, including effects already applied at step 4; an instantaneous Supply gain or loss already resolved at step 4 remains and is neither reversed nor replayed by a later break or requirement reread.",
     "NEW-03 ch.13 break summary")
both("World award: printed minus 1 if Held, minimum 0.", "World award: printed minus 1 if its Hold was paid, minimum 0.", "NEW-07a QR Hold")
both("keep seals/Strain.", "keep seals/Strain/broken state.", "NEW-07b QR Dawn")
both("take four Day actions. World acts first.",
     "take four Day actions. World acts first.\n\nFull seven-step procedure: [Setup](#setup).",
     "NEW-07c QR setup pointer")
both("Use this appendix when a panel changes during an attempt or several pieces leave together.",
     "Use this appendix for the order of compulsory events inside actions, for a panel that changes during an attempt, and for several pieces that leave together.",
     "NEW-08 appendix intro")
both("Drives that fire at the same moment resolve in Situation creation order, then by power.",
     "Drives that fire at the same moment resolve in Situation creation order.", "GAP-21a")
both("Simultaneous Drives use Situation creation order, then power order.",
     "Simultaneous Drives use Situation creation order.", "GAP-21b")
both("Placements you don't use are lost. No later Situation grants new ones.",
     "Placements you don't use are lost. No later Situation grants opening placements.", "GAP-22")
both("Replacing a holding loses its improvements.",
     "Discarding a holding to make room for another loses its improvements.", "GAP-19")
both("faction: the New Mills · keywords: Infernal, Potent 2",
     "faction: the New Mills · keyword: Potent 2", "GAP-15a")
both("The **District** line gives its faction, its keyword, its escalation line and any reward.",
     "The **District** line gives its faction, its domain and detail, its escalation line and any reward.", "GAP-15b")
both("A reward may still create another holding of the same name under the ordinary gain rule; the instances remain separate.",
     "A reward may still create another holding of the same name under the ordinary gain rule; the instances remain separate. In this paragraph, 'the named card' means the Plan and 'the named holding' means the token it creates or enhances.",
     "GAP-24")
both("**The Reed-Crowned Guest** · *Power token only, no card",
     "### Token-only World powers\n\n**The Reed-Crowned Guest** · *Power token only, no card", "GAP-18")

# ---- NEW-05 profile vocabulary ----
both("### Live grog profiles", "### Grog profiles", "NEW-05a heading")
M1 = rep_all(M1, "[Live grog profiles](#live-grog-profiles)", "[Grog profiles](#grog-profiles)", "NEW-05b link text M1")
M2 = rep_all(M2, "[Live grog profiles](#live-grog-profiles)", "[Grog profiles](#grog-profiles)", "NEW-05b link text M2")
M1 = rep_all(M1, "(#live-grog-profiles)", "(#grog-profiles)", "NEW-05c anchor M1")
M2 = rep_all(M2, "(#live-grog-profiles)", "(#grog-profiles)", "NEW-05c anchor M2")
both("if its live grog profile does not already offer", "if its current grog profile does not already offer", "NEW-05d card term", count=3)
both("current live grog contribution profile", "current grog profile", "NEW-05e card term")
both("**base grog profile**", "**printed grog profile**", "NEW-05f holdings intro")

# ---- GAP-06/GAP-12 glossary entries ----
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
def insert_before(text, anchor, term, label):
    a = f"| **{anchor}"
    assert a in text, label + ': anchor missing'
    log.append((label, 'OK'))
    return text.replace(a, row(term) + "\n" + a, 1)
def add_glossary(txt, tag):
    # order matters so each anchor exists
    order = [
        ('Active Situation','Action'),
        ('Depart','Demobilise'),
        ('Demobilise','Deck'),
        ('Detail','Deploy'),
        ('Domain','Distil'),
        ('Distil','Disperse'),
        ('Disperse','Discard pile'),
        ('Hard route','Hand'),
        ('Invoke','Introduce'),
        ('Plan','Person'),
        ('Recovery','Recover'),
        ('Recover','Reconnoitre'),
        ('Reply','Relocate'),
        ('Relocate','Refill'),
        ('Response','Resolved pile'),
        ('Reveal','Rest'),
    ]
    for anchor, term in order:
        txt = insert_before(txt, anchor, term, f'GAP-06 {tag} {term}')
    # Zone capacity after Zone row
    zone_row = "| **Zone** | Everything at one Situation: its power, specialists, grogs, holding, attached permanents, prepared Plans, Intel and seals. | 2 |"
    assert zone_row in txt, 'Zone row missing'
    txt = txt.replace(zone_row, zone_row + "\n" + row('Zone capacity'), 1)
    log.append((f'GAP-06 {tag} Zone capacity','OK'))
    return txt
M1 = add_glossary(M1, 'M1')
M2 = add_glossary(M2, 'M2')

pathlib.Path('manual.md').write_text(M1)
pathlib.Path('manual2.md').write_text(M2)
print(f"{len(log)} edits applied")
for r in log: print(' ', r[0], r[1])
