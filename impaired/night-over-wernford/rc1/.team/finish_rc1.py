#!/usr/bin/env python3
"""Finish RC1.0: remaining lexicon/duplication fixes + glossary rows."""
import pathlib
M1=pathlib.Path('manual.md').read_text(); M2=pathlib.Path('manual2.md').read_text()
log=[]
def rep(txt,old,new,label,count=1):
    n=txt.count(old); assert n==count, f"{label}: expected {count}, found {n}"; log.append((label,f'OK ({count})')); return txt.replace(old,new)
def both(old,new,label,count=1):
    global M1,M2
    M1=rep(M1,old,new,label+' [M1]',count); M2=rep(M2,old,new,label+' [M2]',count)
def m2(old,new,label,count=1):
    global M2; M2=rep(M2,old,new,label+' [M2]',count)
def m1(old,new,label,count=1):
    global M1; M1=rep(M1,old,new,label+' [M1]',count)

# leftovers
both("- any Plans prepared there;","- any Plans placed there;","leftover prepared-there")
both("These Plans cannot be prepared or invoked at Night, use no response or Reply","These Plans cannot be prepared or used at Night, use no response or Reply","leftover day-only")
both("Magic alone does not confer the Magus trait.","Magic alone does not confer the Magus keyword.","leftover Magus trait")
m2("World creatures may enter face down unless a public source names their profile","World creatures may enter face down unless a public entry names their profile","leftover M2 public source")
m2("scores **2 / 0**, no pending points and no prepared Plans.","scores **2 / 0**, no recorded points and no prepared Plans.","leftover M2 pending points A")
m2("Before awarding any pending points, the Troupe has **4 points**","Before awarding any recorded points, the Troupe has **4 points**","leftover M2 pending points B")
both("**Learning RC1.0.** Read chapters 1–10 before you play: they are the heist. Chapters 11–13 add the district around it, and most of their rules only matter once the card that uses them is on the table, so skim them and come back when you need them.",
     "**Learning RC1.0.** Read chapters 1–10 before you play: they are the heist. Read chapters 11–13 for the district's additional rules before playing; most of their rules matter once the card that uses them is on the table, so keep them to hand during play.",
     "DUP-20 reading path")

# DUP-01 canonical Reconnoitre
both("| **Reconnoitre** | Spend 1 available effort from any of your creatures with printed effort. At a named live Situation, either gain 1 Intel there (maximum 2), **or** reveal one face-down item there of your choice: a creature or a prepared Plan. |",
     "| **Reconnoitre** | Spend 1 available effort; at a named live Situation, gain 1 Intel (maximum 2) or reveal one face-down item there. Chapter 9 gives the full procedure and the Night version. |",
     "DUP-01 day row")
both("| **Reconnoitre** | Name one committed **or home** person with available effort, and choose: gain 1 Intel at the active Situation (maximum 2), or reveal one face-down item there. Spend 1 effort. |",
     "| **Reconnoitre** | Name one committed **or home** person with available effort and spend 1 effort; chapter 9 gives the target and result. |",
     "DUP-01 night row")
both("**Reveal channels.**",
"**Reconnoitre.** Spend 1 available effort: from one of your creatures with printed effort as a Day action, or from a committed or home person as a Night action. Choose a Situation — any live Situation during Day, the active Situation at Night — and either gain 1 Intel there (maximum 2) or reveal one face-down item there of your choice: a creature or a prepared Plan. This is the only reveal that costs no Intel.\n\n**Reveal channels.**",
"DUP-01 canonical reconnoitre")

# DUP-02 effort recovery box
both("Fatigue is tiredness, nothing more. Injury and death are not part of this game.",
"**Recovering effort.** Dawn raises available effort on a creature with printed effort to 2, or to 1 while fatigued, if lower, and never reduces it. *Rest* (Troupe Day action, 1 Supply) removes any Fatigue from a creature with printed effort and restores 1 effort, up to 2. *Regroup* (Night beat) restores 1 effort, up to 2, but only up to 1 while fatigued. Rest can therefore bring a fatigued creature back to 2; Regroup cannot.\n\nFatigue is tiredness, nothing more. Injury and death are not part of this game.",
"DUP-02 effort recovery box")

# DUP-04 intervention price table
both("**Invoking** a Plan means using its Night effect, whether it was prepared or is played from hand.",
"**Intervention prices.** Every intervention costs one response. Power activation: safe 2 Supplies, or Overdrive 1 Supply + 1 Strain. Specialist: its printed Supply price. Local World grog: 1 Supply. Complicate: 2 Supplies. Prepared Plan: free. Hand Plan: printed price + Costly 1, once per Night. These are the only price variants; a source's own printed limits still apply.\n\n**Invoking** a Plan means using its Night effect, whether it was prepared or is played from hand.",
"DUP-04 price table")

# DUP-15 repeated invariants: cross-reference the duplicate world-never-forward rule
both("> **The World never pushes a Situation forward.** No World effect moves a Situation forward. A Situation advances only through Dawn drift or through the Troupe *choosing* to accept the bargain on *Shelter on Their Terms*.",
     "> **The World never pushes a Situation forward** (restated once here as the controlling rule). No World effect moves a Situation forward. A Situation advances only through Dawn drift or through the Troupe *choosing* to accept the bargain on *Shelter on Their Terms*.",
     "DUP-15 world-forward")
both("Because the World never moves a Situation forward, a Situation becomes due only through Dawn drift or through the Troupe accepting *Shelter on Their Terms*.",
     "For the same reason, a Situation becomes due only through Dawn drift or through the Troupe accepting *Shelter on Their Terms*.",
     "DUP-15 due restatement")

# DUP-18 more template normalisation

# glossary repair and inserts
def gloss_fix(path):
    t=pathlib.Path(path).read_text().split('\n')
    g0=next(i for i,l in enumerate(t) if l.strip()=='# Glossary'); g1=next(i for i,l in enumerate(t) if l.strip()=='# Setup + Quick Reference')
    block=t[g0:g1]
    # remove old Recover row, rename transferred rows already done
    block=[l for l in block if not l.startswith('| **Recover** |')]
    def add(anchor,row):
        i=next(i for i,l in enumerate(block) if l.startswith(anchor)); block.insert(i,row)
    add('| **Available effort**','| **Attempt** | One Challenge or Work an anchor transaction, ending in clear, fail, Prevent or Negate. | 5 |')
    add('| **Committed**','| **Clear** | A stage Challenge in which every clause is met at step 7; the next stage follows, or Securing ends the endeavour. | 5 |')
    add('| **Fatigue**','| **Fail** | A stage Challenge or anchor attempt that does not meet every clause; the beat is spent and the stage is not cleared. | 5 |')
    add('| **Reconnoitre**','| **Reclaim a Plan** | Troupe Day action: return one prepared Plan, placed at a Situation or unbound, to your hand; its prepayment ends and a known identity stays known. | 3 (Day), 10 |')
    add('| **Recovery**','| **Recorded points** | Points recorded but not yet awarded; all are awarded together at Aftermath step 7. | 1 |')
    t=t[:g0]+block+t[g1:]
    pathlib.Path(path).write_text('\n'.join(t))
    log.append((f'glossary {path}',f'OK rows={len(block)}'))
gloss_fix('manual.md'); gloss_fix('manual2.md')
pathlib.Path('manual.md').write_text(M1) if False else None
pathlib.Path('manual.md').write_text(M1); pathlib.Path('manual2.md').write_text(M2)
print(len(log),'edits'); [print(' ',k,v) for k,v in log[-8:]]
