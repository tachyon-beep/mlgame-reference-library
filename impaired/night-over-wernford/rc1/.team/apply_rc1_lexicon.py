#!/usr/bin/env python3
"""RC1.0: apply the approved canonical lexicon and structure fixes."""
import pathlib
M1=pathlib.Path('manual.md').read_text(); M2=pathlib.Path('manual2.md').read_text()
log=[]
def rep(txt,old,new,label,count=1):
    n=txt.count(old); assert n==count, f"{label}: expected {count}, found {n}"; log.append((label,f'OK ({count})')); return txt.replace(old,new)
def allrep(txt,old,new,label):
    n=txt.count(old); assert n>0, f"{label}: not found"; log.append((label,f'OK ({n})')); return txt.replace(old,new)
def both(old,new,label,count=1):
    global M1,M2
    M1=rep(M1,old,new,label+' [M1]',count); M2=rep(M2,old,new,label+' [M2]',count)

# ---------- DUP-05 keyword canonical ----------
both("A **tag** is a word printed on a card or a reference card that gives it a rule, or that other cards can name. Every component uses the same tags: crew, tools, Plans, creatures, holdings, Situations and their panels. A component either has a tag or it does not. Duplicate tags do not add together.",
"A **keyword** (also called a tag) is a word printed on a card or a reference card that gives it a rule, or that other cards can name. Every component uses the same keywords: crew, tools, Plans, creatures, holdings, Situations and their panels. A component either has a keyword or it does not. Duplicate keywords do not add together.",
"DUP-05 keyword definition")
both("### Tags at the table","### Keywords at the table","DUP-05 heading")
M1=allrep(M1,"#tags-at-the-table","#keywords-at-the-table","DUP-05 anchor M1")
M2=allrep(M2,"#tags-at-the-table","#keywords-at-the-table","DUP-05 anchor M2")
both("| Tag or printed word | Rule |","| Keyword or printed word | Rule |","DUP-05 table header")
both("| **Tag** | A printed word with a stated rule or a name another card can refer to. | 12 |",
     "| **Tag** | Alias for keyword; see Keyword. | 12 |","DUP-05 Tag glossary")
both("| **Keyword** | A printed ability word or label. Each grog profile has zero or one keyword; Bound/Fragile are ordinary side rules. | 12 |",
     "| **Keyword** | A printed word that gives a rule or can be named by another card (also called a tag). Each grog profile has zero or one keyword; Bound/Fragile are ordinary side rules. | 12 |",
     "DUP-05 Keyword glossary")
both("This Situation has the trait Arcane.","This Situation has the keyword Arcane.","DUP-05 trait Arcane")
both("Printed traits determine permissions; the name or the player's description does not add them.",
     "Printed keywords determine permissions; the name or the player's description does not add them.","DUP-05 printed traits")
both("Apply the printed capabilities, traits, costs and permissions",
     "Apply the printed capabilities, keywords, costs and permissions","DUP-05 capabilities traits")

# ---------- DUP-06 Bound / Plan placement ----------
both("Plans may be in hand, **prepared** (bound at a live Situation or unbound), resolving beside the current action, or discarded. Each player may have at most **three prepared Plans at once**, counting bound and unbound ones",
     "Plans may be in hand, **prepared** (placed at a live Situation or unbound), resolving beside the current action, or discarded. Each player may have at most **three prepared Plans at once**, counting Plans placed at a Situation and unbound ones",
     "DUP-06 plan placement")
both("Pay the printed cost of a Plan in hand whose window is an intervention or a Reply, and **bind** it face down to a live Situation",
     "Pay the printed cost of a Plan in hand whose window is an intervention or a Reply, and **place it** face down at a live Situation","DUP-06 prepare row")
both("You may have at most **three prepared Plans** at once, counting bound and unbound ones, without counting a Plan that is currently resolving.",
     "You may have at most **three prepared Plans** at once, counting Plans placed at a Situation and unbound ones, without counting a Plan that is currently resolving.",
     "DUP-06 prepared limit")
both("**Invoke a prepared Plan** bound at the active Situation.","**Invoke a prepared Plan** placed at the active Situation.","DUP-06 invoke")
both("Plans prepared there; 0\u20132 Troupe Intel","Plans placed there; 0\u20132 Troupe Intel","DUP-06 zone list") if False else None
both("Plans prepared there;", "Plans placed there;", "DUP-06 zone wording", count=M1.count("Plans prepared there;")) if False else None
both("Its prepared Plans become **unbound** and stay prepaid","Its prepared Plans become **unbound** (prepared but no longer placed at a Situation) and stay prepaid","DUP-06 unbound")
both("4. Bound Plans cannot move through recovery. Recovery is no longer due.",
     "4. Plans placed at a Situation cannot move through recovery. Recovery is no longer due.","DUP-06 recovery bound")
both("5. Note which Plans were rebound through recovery. A rebound Plan has not been prepared at its new Situation, for any card that rewards preparation there (such as *Preparations at the Ford*).",
     "5. Note which Plans were moved through recovery. A moved Plan counts as prepared at its new Situation for invocation, but it has not been prepared there for cards that reward preparation there (such as *Preparations at the Ford*).",
     "EDGE-12 rebound")
both("Return one of your prepared Plans, bound or unbound, to your hand.","Return one of your prepared Plans, placed at a Situation or unbound, to your hand.","DUP-06 reclaim row")
both("**Why prepare?** The World pays during Day","**Why prepare?** The World pays during Day","DUP-06 noop")
both("recovering it to hand ends that prepayment.","reclaiming it to hand ends that prepayment.","DUP-08 reclaim wording")
both("**Recover a Plan** | Return one of your prepared Plans","**Reclaim a Plan** | Return one of your prepared Plans","DUP-08 row name")
both("prepare/recover Plan; play Day Plan","prepare/reclaim Plan; play Day Plan","DUP-08 QR")
both("| **Prepare, prepared, unbound** | Pay for a Plan during Day and bind it face down to a Situation. If that Situation departs, the Plan becomes unbound. | 3 (Day), 10 |",
     "| **Prepare, prepared, unbound** | Pay for a Plan during Day and place it face down at a Situation. If that Situation departs, the Plan becomes unbound (prepared but no longer placed at a Situation). | 3 (Day), 10 |",
     "DUP-06 prepare glossary")
both("| **Bound** | A piece whose lifetime is tied to its Situation. | [Tags](#keywords-at-the-table); [World grogs](#world-grogs) |",
     "| **Bound** | A piece whose lifetime is tied to its Situation. This is the lifetime sense only; a Plan is placed at a Situation, not Bound. | [Keywords](#keywords-at-the-table); [World grogs](#world-grogs) |",
     "DUP-06 Bound glossary")
both("| **Bound** | Leaves play when its bound Situation departs. World grogs are Bound by their ordinary rules; temporary holdings and attachments on Situations also use this rule. |",
     "| **Bound** | Leaves play when its bound Situation departs. World grogs are Bound by their ordinary rules; temporary holdings and attachments on Situations also use this rule. This is the lifetime sense; a Plan is placed, not Bound. |",
     "DUP-06 Bound tag")

# ---------- DUP-07 source ----------
M1=allrep(M1,"Ethereal source","Ethereal piece","DUP-07 Ethereal M1")
M2=allrep(M2,"Ethereal source","Ethereal piece","DUP-07 Ethereal M2")
both("| **Ethereal** | A source consumed by its first use and removed at attempt close. | [Tags](#keywords-at-the-table); [Ethereal cleanup](#ethereal-at-attempt-close) |",
     "| **Ethereal** | A piece consumed by its first use and removed at attempt close. | [Keywords](#keywords-at-the-table); [Ethereal cleanup](#ethereal-at-attempt-close) |",
     "DUP-07 Ethereal glossary")
both("The first **paid intervention** or **committed contribution** consumes an Ethereal piece.","The first **paid intervention** or **committed contribution** consumes an Ethereal piece.","DUP-07 ethereal wording")

# ---------- DUP-09 scoring ----------
both("Scores, pending points and Intel are 0.","Scores, recorded points and Intel are 0.","DUP-09 recorded points")
both("Clear the record of pending points and check whether the game ends","Clear the recorded points and check whether the game ends","DUP-09 clear recorded")
both("Points are **recorded** the moment they arise, but they are **awarded together** at Aftermath step 7.",
     "Points are **recorded** the moment they arise, but they are **awarded together** at Aftermath step 7. A point recorded but not yet awarded is a **recorded point**.",
     "DUP-09 definition")

# ---------- DUP-03 containment ----------
both("- During Day, the World may **Contain**.\n- At Aftermath step 1, the World may spend each unused response plus 1 Supply to reduce one power's Strain by 1.\n- A power below 3 is unbroken again. Markers are reset only at Dawn.",
"- During Day, the World may **Contain**: pay 1 Supply to reduce one power's Strain by 2.\n- At Aftermath step 1, the World may **discharge** unused responses: each unused response plus 1 Supply reduces one power's Strain by 1.\n- A power below 3 is unbroken again. Markers are reset only at Dawn.",
"DUP-03 contain rates")
both("**1. Containment.** The endeavour has ended. The World may spend each unused response plus 1 Supply to reduce one power's Strain by 1, repeating while it can afford to. Then any remaining responses are lost.",
     "**1. Containment.** The endeavour has ended. The World may *discharge* unused responses: each unused response plus 1 Supply reduces one power's Strain by 1, repeating while it can afford to. Then any remaining responses are lost.",
     "DUP-03 aftermath step 1")
both("| **Containment, Contain** | Reducing a power's Strain, during Day or at Aftermath step 1. | 7 |",
     "| **Containment, Contain** | Reducing a power's Strain. Day: pay 1 Supply for −2. Aftermath step 1: discharge one response plus 1 Supply for −1. | 7 |",
     "DUP-03 glossary")

# ---------- DUP-10 holding roles ----------
both("**Gaining a Troupe holding.** A printed reward or card effect may grant the named holding as a token at the covenant.",
"**Holding roles.** These are roles, not separate types. A World holding from an escalation line is **temporary**; one gained as a reward or created by a printed card is **permanent**. A **reward holding** is one a Situation prints for an outcome; a **muster point** is one of the eight faction holdings used for default arrival grogs (see *Escalation lines*).\n\n**Gaining a Troupe holding.** A printed reward or card effect may grant the named holding as a token at the covenant.",
"DUP-10 holding roles")

# ---------- DUP-11 removal matrix ----------
both("Apart from Relocate, summoning, recovery and explicit printed card effects, powers and specialists do not move. No rule lets you remove a tool, return a discarded Plan to hand, or take an extra action.",
"Apart from Relocate, summoning, recovery and explicit printed card effects, powers and specialists do not move. No rule lets you remove a tool, return a discarded Plan to hand, or take an extra action.\n\n**Removing a piece at a glance.** *Disperse* (Troupe Day action) removes a World specialist, grog or attached permanent. *Demobilise* (World Day action) removes the World's own power at Strain 0. *Work an anchor* (Night action) breaks a power or removes a specialist or grog. *Contain* and *containment* reduce Strain instead of removing. *Sacrifice* removes excess Situations at Aftermath. Each procedure has its own price and target; this list does not create a removal action.",
"DUP-11 removal matrix")

# ---------- DUP-12 reveal channels ----------
both("- Unbound Plans cannot be newly revealed.",
"- Unbound Plans cannot be newly revealed.\n\n**Reveal channels.** 1 Intel at a Situation (free, in the three spend windows), a Day Reconnoitre or Night Reconnoitre (each a 1-effort action), or a printed card effect such as *Word from Both Banks* or *Names Written Before Nightfall*. Only the Intel spends Intel; the others use their own action or card window.",
"DUP-12 reveal channels")

# ---------- DUP-13 disable vocabulary ----------
both("### Stun\n","### Stun\n\n**Disable vocabulary.** Four words stop a source in different ways: *suppression* sets a paid contribution to 0 for the attempt; a *restriction* stops a named person filling a role; *Barred* stops a capability, tool or helper at that Situation; *Stun* shuts a crew member or tool down until Dawn. Card text uses the exact term; they do not combine into one rule.\n",
"DUP-13 disable note")

# ---------- DUP-14 ending hierarchy + glossary ----------
both("A new endeavour never inherits stages cleared in an earlier one.",
"A new endeavour never inherits stages cleared in an earlier one.\n\n**Ending hierarchy.** An attempt ends: clear, fail, Prevent or Negate. The stage or endeavour then resolves: Secured, Salvaged, Withdraw or overrun. A Situation then departs: Secured, Salvaged, World-concluded or Sacrificed. Each level is a separate question.",
"DUP-14 ending hierarchy")

# ---------- DUP-16 fragile ----------
both("| **Fragile** | Leaves play if the endeavour it is carried on overruns. Every Troupe grog is Fragile by its ordinary rules. |",
     "| **Fragile** | Reminder of the overrun rule (chapter 4): a carried Troupe grog leaves play if its endeavour overruns. Every Troupe grog has this lifecycle rule. |",
     "DUP-16 fragile tag")

# ---------- DUP-18 template wording ----------
M1=allrep(M1,"Uses the one external contribution slot","Uses the one external slot","DUP-18 template M1")
M2=allrep(M2,"Uses the one external contribution slot","Uses the one external slot","DUP-18 template M2")
both("Window: Day action from hand only; cannot be prepared or invoked at Night.","Window: Day action from hand only; cannot be prepared or used at Night.","DUP-18 day-only wording")

# ---------- DUP-19/20/24 Manual 2 notes ----------
M2=rep(M2,"### Table diagram\n\nThe five Situation zones form the shared district.",
        "### Table diagram\n\nThis is a simplified teaching layout. The canonical table at a glance is in chapter 2. The five Situation zones form the shared district.",
        "DUP-19 M2 diagram note")
M2=rep(M2,"## Read the table before you deal\n\n| Term | What it means at the table |",
        "## Read the table before you deal\n\nThis table is a teaching summary. The Glossary is the index and the rules chapters are normative; where they differ, the chapters control.\n\n| Term | What it means at the table |",
        "DUP-24 M2 term note")
M2=rep(M2,"For your first game, read the table vocabulary below,",
        "This front matter is a teaching derivative of the rules chapters and creates no rules. For your first game, read the table vocabulary below,",
        "DUP-20 M2 derivative note")

# ---------- DUP-21 boilerplate ----------
both("A tool's printed **Day passive** works while it is deployed, without being carried. Its contribution still requires carrying and ordinary unused-tool allocation at Night. A discount never refunds the tool's own deployment or any other payment already made.",
     "A tool's Day passive and contribution follow the tool rules in chapter 5. A discount never refunds the tool's own deployment or any other payment already made.",
     "DUP-21 tool passive dedupe")
both("- **Powers, specialists and grogs** are the three **creature** types. Both players have access to all three. A player's **crew** is their whole team of creatures, including grogs. Crew is a collective noun, not a fourth type.",
     "- **Powers, specialists and grogs** are the three **creature** types. Both players have access to all three. **Crew** (Components) is the collective noun for a player's creatures, not a fourth type.",
     "DUP-21 crew dedupe")

# ---------- DUP-22 creature matrix ----------
both("**Crew** (Components) is the collective noun for a player's creatures, not a fourth type.",
     "**Crew** (Components) is the collective noun for a player's creatures, not a fourth type.\n\n| Type | Troupe variant | World variant | Tracks |\n|---|---|---|---|\n| **Power** | Aelia: effort and capabilities | card or token in a power slot; Strain, Drive, intervention, anchor | effort / Strain |\n| **Specialist** | starting five: effort and capabilities | token with assignment; intervention and anchor | effort / used marker |\n| **Grog** | hired: carried external source, Fragile | hired or arrived: Bound, local intervention | profile and source state |",
     "DUP-22 creature matrix")

# ---------- DUP-23 Hold/holding ----------
both("| **Hold, Hold position** | Normally the position before the final one.","| **Hold, Hold position** | Normally the position before the final one. Hold position and Hold income are unrelated to a holding (chapter 11).","DUP-23 hold note")

# ---------- glossary rows (insert/new/replace) ----------
def gloss_add(lines, anchor, row):
    idx=next(i for i,l in enumerate(lines) if l.startswith(anchor))
    return lines[:idx]+[row]+lines[idx:]
for p in ['manual.md','manual2.md']:
    t=pathlib.Path(p).read_text().split('\n')
    g0=next(i for i,l in enumerate(t) if l.strip()=='# Glossary'); g1=next(i for i,l in enumerate(t) if l.strip()=='# Setup + Quick Reference')
    block=t[g0:g1]
    # remove old Recover row
    block=[l for l in block if not l.startswith('| **Recover** |')]
    # update Tag/Keyword already replaced via replacements; insert new rows
    def add(anchor,row):
        i=next(i for i,l in enumerate(block) if l.startswith(anchor)); block.insert(i,row)
    add('| **Available effort**','| **Attempt** | One Challenge or Work an anchor transaction, ending in clear, fail, Prevent or Negate. | 5 |')
    add('| **Committed**','| **Clear** | A stage Challenge in which every clause is met at step 7; the next stage follows, or Securing ends the endeavour. | 5 |')
    add('| **Fatigue**','| **Fail** | A stage Challenge or anchor attempt that does not meet every clause; the beat is spent and the stage is not cleared. | 5 |')
    add('| **Reconnoitre**','| **Reclaim a Plan** | Troupe Day action: return one prepared Plan, placed at a Situation or unbound, to your hand; its prepayment ends and a known identity stays known. | 3 (Day), 10 |')
    add('| **Recovery**','| **Recorded points** | Points recorded but not yet awarded; all are awarded together at Aftermath step 7. | 1 |')
    t=t[:g0]+block+t[g1:]
    pathlib.Path(p).write_text('\n'.join(t))
    log.append((f'glossary rows {p}','OK'))

pathlib.Path('manual.md').write_text(M1) if False else None
# M1/M2 already written above via replacements; re-read/write with glossary changes:
pathlib.Path('manual.md').write_text(M1); pathlib.Path('manual2.md').write_text(M2)
print(len(log),'edits')
for k,v in log[-12:]: print(' ',k,v)
