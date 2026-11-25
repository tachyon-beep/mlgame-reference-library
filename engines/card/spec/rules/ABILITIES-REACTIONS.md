# Reactions, play abilities and subroutines

## When a conditional ability becomes pending (§§9.6.1–7)

Read the whole ability to identify its principal condition, even if it follows the instructions. An event condition responds to a change; a state condition responds to an ongoing situation. At a checkpoint, before continuing the interrupted procedure, check active abilities at step 10.3.1a. An event can create several instances between checkpoints or while an earlier instance of the same ability is pending, imminent or resolving. Exposing two cards together can trigger a reaction to exposing a card twice.

Use the time specified by the wording:

- A qualifier **in the trigger** must have held at the moment of the occurrence. Gaining a tag in the reaction window is too late for an access trigger requiring the attacker to be tagged when access begins.
- A qualifier **in an instruction** is tested when resolving its effects. Another reaction might supply what is needed in time. The ability itself must have been active when the checkpoint recognised its trigger. Rezzing a turn-begin ability partway through that reaction window cannot make it pending for the turn that already began.
- A condition using “had” refers to the state at recognition step 10.3.1a of the checkpoint preceding the one that marked the ability pending. A run's “if successful” refers to the success of the run created by that effect, with its target restrictions. For a trace, “if successful” and “if unsuccessful” refer to that trace’s own result. [Run success](RUNS.md)

At each checkpoint, test continuing conditions alongside event conditions. If the condition still holds at checkpoint entry, mark a fresh instance pending whenever these rules allow it. Carry out a mandatory effect again if possible. An instance of this ability from this source cannot already be pending, imminent or resolving. If **none** of its instructions had any expected effects at the opening of their interrupt windows, wait until a timing-structure step completes before allowing another instance. If a trash was initially possible but later prevented, that delay does not apply. A static prohibition against trashing the target can impose the delay. This distinction prevents endless immediate attempts to do something forbidden while preserving a fresh attempt after actual prevention.

## Trigger, use or lose a pending ability (§§9.6.8–15)

When you have priority in a reaction window, name one of your pending instances associated with it. That instance loses pending status and its siblings remain pending. Conditional interrupts instead become pending in their own interrupt window. Announce the first instruction's targets, make it imminent, handle interrupts, execute it and process its checkpoint. Repeat for each instruction. An instance whose first instruction became imminent is independent of its source. If the ability becomes inactive **before** it was triggered, cancel all its pending instances. Closing a window removes the instances still pending in it.

An ability is optional when the controller may decline all its effects, including through a usage restriction. Otherwise it is mandatory. Mandatory abilities can contain optional parts. Before passing in a reaction window, trigger all your mandatory pending instances for that window. In an interrupt window, a mandatory pending instance bars your pass only while its interrupt remains relevant. You may decline an optional part of a mandatory ability during resolution. When its controller first carries out an optional effect during this resolution, the ability and its source count as used. Further optional effects in the same resolution do not meet “when used” triggers again (§9.6.15d). For example, at turn beginning a player could trigger an ability that trashes the source of another ability still waiting for the same window. That second instance disappears. Trashing its source *after* its first instruction became imminent would leave its resolution underway. [Priority windows](ABILITIES.md)

A delayed conditional is maintained by a lingering effect. A breach trigger created by an “if successful” run ability applies to the ordinary breach of that particular run and expires at run completion. If a duration is given, the delayed ability can trigger as often as it qualifies within it. In other cases it expires after its next resolution. Whenever an effect would create a delayed ability for the end of this run while no run is underway, it creates nothing. This also applies during an encounter outside a run.

When an effect invokes a class of abilities, ask whether the condition could occur when its source is encountered at §6.9.3a, installed at §8.5.16f, or scored through the defender's scoring option, as applicable. A when-scored ability must be on an agenda and able to meet its condition when the defender scores that same agenda in a paid window. Mark the qualifying ability pending as though the named event had occurred (§9.6.14d). Trigger and resolve it through its window. Other trigger requirements still have to hold. Thus an effect can resolve a scored agenda's scoring ability without scoring that agenda again; a qualifier requiring a tagged attacker still matters.

## Play abilities (§9.7)

At §8.6.7f of playing an event or operation, resolve its play abilities in printed order. Use each ability's own instruction sequence. Declare targets for the first instruction, open its interrupt window, apply its modified effects and process the checkpoint; repeat for subsequent instructions. Finish this ability after the final instruction and checkpoint. Paid, conditional and static text on the card follow their own rules. [Playing a card](PLAY-SEARCH-AND-SWAP.md)

## Order the subroutines on ice (§§9.8.1–3)

Only ice can have subroutines. Each begins with its own subroutine symbol, {sub}. Maintain a distinct entry for each, even if several have the same effect. Use these groups from first to last:

1. Grants explicitly preceding the other subroutines, except those from the ice's own static ability. Place the most recently added first.
2. Identical preceding grants from the ice's own static ability. Add and remove copies at the end of this group.
3. Printed subroutines in printed order.
4. Identical grants from the ice's own static ability that follow other subroutines or specify no place. Add and remove copies at the end of this group.
5. Remaining grants that follow other subroutines or specify no place. Put the oldest grants first.

If the granting ability lets the defender choose the position, choose its place relative to all current entries when the grant resolves. For simultaneous additions of the same category with no specified relative order, the defender orders them when gained. A copy created by an effect that duplicates each subroutine immediately follows its original; removal of the original preserves the copy's position relative to surviving entries. When Hive loses printed subroutines through its own static ability, remove them from the bottom up.

## Break and resolve subroutines (§§9.8.4–10)

At the beginning of each encounter every current subroutine starts unbroken. Newly gained ones also start unbroken. Preserve the break history for effects referring to the completed encounter. A break changes the status in this encounter; a broken entry cannot be targeted for breaking again. An ability breaking all needs at least one unbroken entry and chooses no targets. An ability breaking all *except one* can target an already broken entry to spare and break every other unbroken entry. Apply the full-break rules when all have been broken. [Encounters and bypass](RUNS.md)

At encounter step 6.9.3c the defender resolves remaining unbroken entries one at a time in order. This is compulsory resolution, with no priority for unrelated abilities. Stop starting subroutines if the encounter ends. If an effect gives the attacker control over the order of resolution (Street Magic), declare the order of all unbroken entries on first reaching c before starting the first. A gained entry after that declaration gives rise to F-008.

First make the **whole subroutine** imminent and open its interrupt window. If its resolution is prevented, skip all of that subroutine's resolution steps, including naming targets. If an effect such as Bankhar replaces the subroutine with another, the substitute resolves from the original piece of ice. Otherwise announce targets for its first instruction; it becomes imminent, and the subroutine becomes independent of its source. Open the instruction's interrupt window, resolve its modified effects and process the checkpoint. Repeat for each later instruction, then finish the subroutine. Preventing damage from one instruction leaves later instructions available. Preventing the whole subroutine skips them all. Whether encounter step c retries a still-unbroken, wholly prevented subroutine remains the F-006 question. [Subroutine prevention and ordering questions](../coverage/UPSTREAM-FEEDBACK.md)
