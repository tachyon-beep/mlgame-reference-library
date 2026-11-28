#!/usr/bin/env python3
"""RC1.0: apply approved design decisions, rulings and version rename."""
import pathlib
M1 = pathlib.Path('manual.md').read_text()
M2 = pathlib.Path('manual2.md').read_text()
log=[]
def rep(txt,old,new,label,count=1):
    n=txt.count(old); assert n==count, f"{label}: expected {count}, found {n}"
    log.append((label,f'OK ({count})')); return txt.replace(old,new)
def both(old,new,label,count=1):
    global M1,M2
    M1=rep(M1,old,new,label+' [M1]',count); M2=rep(M2,old,new,label+' [M2]',count)

# ---------- version rename ----------
M1=M1.replace('K3','RC1.0'); M2=M2.replace('K3','RC1.0'); log.append(('RC1.0 rename','OK'))

# ---------- D1 hidden entry ----------
both("Any World power, specialist or grog may **enter play face up or face down**, including opening placement, deployment, recruitment and Hire. This choice does not depend on another creature being present. Hiding changes no payment: pay only the cost required by the entry rule or effect; setup placements and escalation arrivals remain free.",
"Any World power, specialist or grog may **enter play face up or face down** when its identity is not already public. Opening placement, Recruit and a power Deployed from hand may be hidden, with the profile or card chosen privately. A **named public entry** — an escalation arrival naming a power or specialist, or Hire from a public holding whose grog profile is known — makes the creature enter face up. Hiding changes no payment: pay only the cost required by the entry rule or effect; setup placements and escalation arrivals remain free.",
"NEW-01/D1 entry rule")
both("**A public source that names the profile identifies it.** For example, an escalation arrival naming a power or specialist, or Hire from a public holding with a known grog profile, makes that creature enter face up. The seed power is also public. Choosing to enter face down cannot conceal an identity already known to both players.",
"**A named public entry identifies the profile.** Escalation arrivals name theirs, and Hire from a public holding with a known grog profile makes that creature enter face up. The seed power is also public. Choosing to enter face down cannot conceal an identity already known to both players.",
"NEW-01/D1 named public entry")
both("**Announce the public parts of entry:** the action or effect, any public source, the destination,",
     "**Announce the public parts of entry:** the action or effect, any public entry, the destination,",
     "NEW-01/D1 announce entry")
both("Then, before anyone draws a card, the World publicly places **up to three** specialists among the five starting Situations.",
     "Then, before anyone draws a card, the World places **up to three** specialists among the five starting Situations; the placements are public, and each token may be face up or face down.",
     "NEW-01/D1 setup placement")
both("  - *a specialist token*: that profile, unused, face up or face down under Hidden;",
     "  - *a specialist token*: that profile, unused, face up (its public entry names it);",
     "NEW-01/D1 specialist arrival")
both("  - *a power token*: that World power, at Strain 0, face up or face down under Hidden, in the World power slot;",
     "  - *a power token*: that World power, at Strain 0, face up (its public entry names it), in the World power slot;",
     "NEW-01/D1 power arrival")
both("  - The World's grog goes into that holding's zone, Bound to that Situation, if a support place is free.",
     "  - The World's grog goes into that holding's zone, Bound to that Situation, if a support place is free. Its grog profile is public, so the grog enters face up.",
     "NEW-01/D1 Hire face up")
both("| **Hidden** | Any World creature may enter face down; see chapter 9. This changes no price, capacity or ability. |",
     "| **Hidden** | A World creature may enter face down unless a public entry names its profile; see chapter 9. This changes no price, capacity or ability. |",
     "NEW-01/D1 Hidden tag")
both("| **Hidden** | Any World creature may enter face down, without a prerequisite or price change. Revealed creatures stay face up. | 9 |",
     "| **Hidden** | A World creature may enter face down unless a public entry names its profile; no prerequisite or price change. Revealed creatures stay face up. | 9 |",
     "NEW-01/D1 Hidden glossary")
both("A named public source identifies its creature, which enters face up.",
     "A named public entry identifies its creature, which enters face up.",
     "NEW-01/D1 face-down glossary")

# ---------- D2 unique card/token ----------
both("Every World power is Unique. Pay 1 response and choose:",
     "Every World power is Unique, and a card and a token copy with the same rules name are the same power (chapter 12). Pay 1 response and choose:",
     "EDGE-16/D2 unique identity")
both("- **World powers are Unique.**",
     "- **World powers are Unique, and a card and a token copy with the same rules name are the same power** (see *Unique*, chapter 12).",
     "EDGE-16/D2 unique ref")
both("  - A named power cannot be deployed, Relocated or sent to a zone by recovery while **another** power with the same name is in play, in a zone or in the reserve, face up or face down.",
     "  - A named power cannot be deployed, Relocated or sent to a zone by recovery while **another** power with the same name is in play, in a zone or in the reserve, face up or face down. A card and a token copy with the same rules name are the same power: if the named card is in hand while its token copy is in play, the card may be Deployed onto that copy. Replace the copy with the card in the same slot, keeping its Strain, broken state, used and Drive markers, attachments and face.",
     "EDGE-16/D2 unique interchange")
both("When an arrival names a power that is already in play, it **summons** that power instead of creating a token.",
     "When an arrival names a power that is already in play or in the reserve, it **summons** that power instead of creating a token.",
     "EDGE-17/D2 summon from reserve")
both("a deployable power enters an empty power slot at a live Situation at Strain 0 and unused.",
     "a deployable power enters an empty power slot at a live Situation at Strain 0 and unused, or replaces its own token copy in that slot (see *Unique*, chapter 12).",
     "EDGE-16/D2 deploy replacement")
both("| **Unique** | Only one with this rules name may be in play, counting the reserve. Every World power is Unique. An escalation naming an existing Unique World power summons it instead of making a copy. |",
     "| **Unique** | Only one with this rules name may be in play, counting the reserve; a card and a token copy are the same power. Every World power is Unique. An escalation naming an existing Unique World power summons it instead of making a copy. |",
     "EDGE-16/D2 Unique tag")
both("| **Unique** | Only one with its name in play, including reserve. Only escalation arrivals naming powers summon an existing piece. | 11, 12 |",
     "| **Unique** | Only one with its rules name in play, including the reserve; a card and a token copy are the same power. Only escalation arrivals naming powers summon an existing piece. | 11, 12 |",
     "EDGE-16/D2 Unique glossary")
both("| **Summon** | An arrival naming a power already in play moves that power to the arriving Situation's free power slot (revealing it), instead of creating a token. | 11 |",
     "| **Summon** | An arrival naming a power already in play or in the reserve moves that power to the arriving Situation's free power slot (revealing it), instead of creating a token. | 11 |",
     "EDGE-17/D2 Summon glossary")

# ---------- D3 module ----------
M1=rep(M1,"use the card reference here or in the [illustrated manual](manual-2.html) for full card text, panels and table aids.",
       "use the card reference here or in the illustrated Manual 2 for full card text, panels and table aids.",
       "GAP-05 illustrated-manual link")
both("The optional [Advanced Situations module](additional-material/advanced-situations.md) is separate from these components and outside the base game.",
     "The optional Advanced Situations module (not included in this release) is separate from these components and outside the base game.",
     "GAP-05 module link")
both("With the optional Advanced Situations module, if this Situation currently has Engineering,",
     "With the optional Advanced Situations module (not included in this release), if this Situation currently has Engineering,",
     "GAP-05 Practical Deputy")
both("| **Arcane, Engineering** | Traits a panel gives its Situation while current. *Bound Savant* reads Arcane; *Practical Deputy* reads Engineering, supplied by the optional Advanced Situations module. | 12 |",
     "| **Arcane, Engineering** | Keywords a panel gives its Situation while current. *Bound Savant* reads Arcane, which is in the base pool; *Practical Deputy* reads Engineering, supplied only by the optional Advanced Situations module (not included in this release). | 12 |",
     "GAP-05 Arcane/Engineering glossary")
both("| **Magus** | A printed keyword: Aelia, Bound Savant and the Obliged Magus. The optional Advanced Situations module uses this keyword; it grants no ability by itself. | 12 |",
     "| **Magus** | A printed keyword: Aelia, Bound Savant and the Obliged Magus. The optional Advanced Situations module (not included in this release) uses this keyword; it grants no ability by itself. | 12 |",
     "GAP-05 Magus glossary")
both("Engineering appears in the optional Advanced Situations module, not the base pool.",
     "Engineering appears only in the optional Advanced Situations module (not included in this release), not the base pool.",
     "GAP-05 tag table")

# ---------- D4 Transfer Preparations ----------
both("Reveal that Plan, make it unbound, then bind that same physical card face up at the named destination with its existing numbered marker.",
     "Reveal that Plan, make it unbound, then place that same physical card face down at the named destination with its existing numbered marker; its identity stays known.",
     "GAP-07 transfer face down")

# ---------- EDGE-20 + EDGE-05 card wording ----------
both("while World will have fewer than 12 Supplies after paying for this invocation. Name that Influence clause. The Troupe chooses before its Reply:",
     "while the World has fewer than 12 Supplies before paying for this invocation. Name that Influence clause. After the intervention's Drives and breaks, the Troupe chooses before its Reply:",
     "EDGE-20/EDGE-05 card wording")

# ---------- D6 rulings ----------
both("If the Troupe declines, Night is skipped: no cost, no Fatigue and no overrun point. Otherwise set the **beat budget** of **6** and begin the Night at Approach.",
     "If the Troupe declines, Night is skipped: no cost, no Fatigue and no overrun point. Decline skips only the Night: the World still receives its three responses and may spend them at Aftermath step 1. Otherwise set the **beat budget** of **6** and begin the Night at Approach.",
     "EDGE-06 decline containment")
both("All named choices stay fixed throughout the attempt. These rules do not broaden a card's window, targets or permissions.",
     "An action is legal if its printed conditions are met; an action whose effect would change nothing still resolves. Reconnoitre additionally needs at least one available mode (Intel below 2, or a face-down item to reveal). All named choices stay fixed throughout the attempt. These rules do not broaden a card's window, targets or permissions.",
     "EDGE-07 no-op legality")
both("They stay in the party and keep their place; nobody substitutes for them.",
     "They stay in the party and keep their place; no one substitutes for them, but another party member may still take an unassigned role such as assistant at allocation.",
     "EDGE-08 stun assistant")
both("2. Each player then secretly chooses a destination Situation for each of their unbound Plans, or leaves them unbound.",
     "2. Each player then secretly chooses a live destination Situation for each of their unbound Plans, or leaves them unbound; if no Situation is live, every Plan stays unbound.",
     "EDGE-11 recovery destination")
both("- **Overrun target:** stays on the table, with no points, unless it was also World-concluded above. Its overrun point is already recorded.",
     "- **Overrun target:** stays on the table, with no points, unless it was also World-concluded above. Its overrun point is already recorded. A due overrun or withdrawn target is still World-concluded and pays its conclusion award subject to the cap; the overrun/withdraw point is recorded separately and is uncapped.",
     "EDGE-13 due overrun")
both("- A surviving nonfinal overrun target may be chosen. Sacrifice does not undo captured outcomes, recorded points, Fatigue, carried-grog destruction or a Hold already paid.",
     "- A surviving nonfinal overrun target may be chosen. Sacrifice does not undo captured outcomes, recorded points, Fatigue, carried-grog destruction or a Hold already paid. A permanent World holding gained as a reward this Aftermath goes to the reserve if its Situation is sacrificed.",
     "EDGE-14 reward sacrifice")
both("It enters at position I in a new, empty zone. Nothing is sacrificed immediately. Because it enters during Day, it drifts at the next Dawn.",
     "It enters at position I in a new, empty zone. Nothing is sacrificed immediately. Because it enters during Day, it drifts at the next Dawn. If it is later sacrificed, its surviving arrivals follow the ordinary departure rules (powers and specialists to reserve, grogs stop existing).",
     "EDGE-15 introduce sacrifice")
both("  - at Dawn, choose **all** refills after drift, then resolve the arrivals of every Situation that advanced or entered, in creation order, **before** recovery; new refill Situations wait for this shared arrival step;",
     "  - at Dawn, choose **all** refills after drift, then resolve the arrivals of every Situation that advanced or entered, in creation order, **before** recovery; new refill Situations wait for this shared arrival step; if more than one arrival in the same step names the same Unique power, the first in creation order summons it and later arrivals naming it do nothing;",
     "EDGE-19 double summon")

# ---------- D7 step 2b ----------
both("| **2** | The World may **intervene**. |",
     "| **2** | The World may **intervene**. |\n| **2b** | Resolve any forced public choice the intervention requires. |",
     "EDGE-05 step 2b row")
both("- The intervention's effect is held **pending**.",
     "- The intervention's effect is held **pending**.\n\n**Step 2b. Forced choices.** After the intervention's Drives and breaks resolve, the Troupe resolves any forced public choice it prints (for example *The River Keeps Its Price*), before the Reply.",
     "EDGE-05 step 2b detail")

pathlib.Path('manual.md').write_text(M1); pathlib.Path('manual2.md').write_text(M2)
print(len(log),'edits')
for k,v in log: print(' ',k,v)
