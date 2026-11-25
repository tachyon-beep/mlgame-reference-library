# Abilities in v26.03

This review covers the 12 sections of chapter 9, including their lettered clauses. The consequences below are text interpretations for a future referee. [Publisher PDF, pp. 62–88](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Cases that distinguish implementations

- **Payment can change the target menu.** With Reconstruction Contract hosting advancement counters, paying its trash cost sets the counters aside. Resolve the cost-paid checkpoint and reactions before asking the Corp to choose an advanceable card. Transfer counters on execution. A referee which asks for a target at activation can show stale choices (§§9.1.2a, 9.5.5, 9.5.7b–e).
- **Pending and triggered are different states.** At turn start, Aesop’s Pawnshop and Drug Dealer both have pending abilities. If the Runner resolves Aesop’s first and trashes Drug Dealer, the latter loses its pending instance and the Runner keeps the credit. Compare a source leaving after its triggered ability’s first instruction becomes imminent. That ability is already independent and continues, subject to its own requirements (§§9.1.4, 9.6.10, 9.6.12).
- **Preventing a subroutine differs from preventing its instruction.** Whole-subroutine prevention skips target selection and the instruction window. If only a damage instruction is prevented, the subroutine can finish and later instructions can still matter (§9.8.10). Whether the encounter revisits a wholly prevented subroutine is the Tracker question in the [feedback register](UPSTREAM-FEEDBACK.md#f-006--does-the-encounter-retry-a-prevented-subroutine).

## 9.1 General

| Clause | Consequence for the referee |
|---|---|
| 9.1.1 | Count separate units of rules text and the rule-supplied abilities. |
| 9.1.1a | Attribute every part of card and counter rules text to an ability. |
| 9.1.1b | Obtain each side’s basic actions from §5.2. |
| 9.1.1c | Include the Runner’s access trash option from §7.1.5. |
| 9.1.1d | Preserve embedded abilities separately when their parent grants or creates them. |
| 9.1.1e | Assign one of five types to each ability. |
| 9.1.1f | Check both the interrupt flag and prospective “would” wording for interrupt timing. |
| 9.1.1g | Track whether each non-static instruction is imminent or resolving. |
| 9.1.2 | Execute instructions in order with a checkpoint between adjacent instructions. |
| 9.1.2a | Complete the current instruction, then settle nested reactions, newest group first, before resuming the suspended sequence. |
| 9.1.2b | Track resolution from first imminence through last execution. An event or operation spans the whole play-ability step. |
| 9.1.3 | Record which object or rule supplied the ability. |
| 9.1.3a | Attribute printed text to its own card. |
| 9.1.3b | Attribute a granted ability to its recipient. |
| 9.1.3c | For a maintained ability use the object that created the lingering effect. |
| 9.1.4 | Once detached at its type-specific boundary, an ability survives a zone change but cannot act on its relocated source. |
| 9.1.5 | Distinguish the instruction or declaration from the change it actually produces. |
| 9.1.5a | Track effects that outlast a non-static ability independently until expiry. |
| 9.1.6 | Record use of the ability and source when the player opts in. Entirely mandatory resolution produces no use event. |
| 9.1.6a | Mark a paid ability used at payment. |
| 9.1.6b | For a conditional, mark use on resolving the controller’s optional component (§9.6.15d). |
| 9.1.6c | Spending or moving counters for a cost also uses the card authorising that payment, even if another card held them. |
| 9.1.7 | Default ability activity follows the card’s activity or the counter’s existence. |
| 9.1.8 | Apply the enumerated exceptions when evaluating an inactive source. |
| 9.1.8a | Its own access trigger can qualify. |
| 9.1.8b | Recognise explicit or necessarily zone-specific activity using the underlying rules, disregarding effects that change movement. |
| 9.1.8c | Apply its own play, install and rez eligibility modifiers. |
| 9.1.8d | Apply its own cost modifiers for those three operations. |
| 9.1.8e | Apply its advancement requirement and additional steal-cost text. |
| 9.1.8f | Read advancement permission while unrezzed. |
| 9.1.8g | Preserve an active card’s own departure trigger in its new inactive zone until the resulting instances resolve. |
| 9.1.8h | Enable subroutines on uninstalled ice while encountered. |
| 9.1.8i | Consult persistence when a trashed source would lose activity. |
| 9.1.9 | Recompute gained and lost abilities from static and lingering effects. |
| 9.1.9a | Omit a lost ability even from subroutine counts. |
| 9.1.9b | Use §9.12.1d–e to determine current characteristics and abilities. |
| 9.1.9c | Preserve printed, immutable play-ability order and computed subroutine order. Other abilities have no intrinsic order. |

## 9.2 Priority windows

All 47 clause findings and their distinguishing traces remain in the [timing and checkpoint review](TIMING-CHECKPOINTS.md). Each corresponding CSV row retains its TIMING reference.

## 9.3 Components of ability text

| Clause | Consequence for the referee |
|---|---|
| 9.3.1 | Parse conditions, restrictions, instructions, declarations and flags. A single ability cannot mix instructions with declarations. |
| 9.3.2 | A condition gates the effects within its scope. |
| 9.3.2a | Test payment for trigger and nested costs. |
| 9.3.2b | Detect a qualifying change of state for an event trigger, including ordinal triggers. |
| 9.3.2c | Evaluate a static condition against the present state. |
| 9.3.3 | Apply a restriction to the whole ability wherever the restriction appears. |
| 9.3.3a | Classify the card’s own cost modifiers for play, install, rez and steal as restrictions. |
| 9.3.3b | Include timing and location limits on installing, rezzing, playing and scoring. |
| 9.3.3c | Include limits on ability use by time, place or frequency. |
| 9.3.3d | Include limitations on payment methods. |
| 9.3.3e | Include limits imposed by the potential host on what it can host. |
| 9.3.3f | Include a variable’s definition or bounds. |
| 9.3.3g | Include protection against prevention for the specified effects. |
| 9.3.3h | Use this list as exhaustive when deciding which text is a restriction. |
| 9.3.4 | Execute instructions at discrete times, including instructions creating ongoing effects. |
| 9.3.4a | Resolve rule instructions at their specified steps and ability instructions within their ability. Use §9.11 to split instructions. |
| 9.3.4b | Declare targets before the instruction is imminent. |
| 9.3.4c | Allow interrupts before execution. Apply §9.11 for checkpoints inside specially defined procedures. |
| 9.3.4d | After target selection follow written order within the instruction. |
| 9.3.4e | Register any resulting ongoing effect for its own lifetime. |
| 9.3.5 | Apply a declaration continuously while active. |
| 9.3.6 | Interpret a leading flag as modifying the operation of its ability. |
| 9.3.6a | Recognise access, interface, interrupt, persistent, threat N and once per turn. |
| 9.3.6b | Offer an access-flagged Runner paid ability only at §7.2.2. |
| 9.3.6c | Require an encounter and sufficient icebreaker strength for interface. |
| 9.3.6d | Require an interrupt window and relevance to its imminent instruction. |
| 9.3.6e | Apply the Corp persistence rules after trashing during a run. |
| 9.3.6f | Require threat at least N, including for abilities otherwise active on inactive cards. |
| 9.3.6g | For flagged paid or conditional abilities, track the first use each turn under §9.1.6. |
| 9.3.7 | Classify the ability by the structure of its text. |
| 9.3.7a | Static text can declare, condition or restrict and has no instructions. |
| 9.3.7b | Identify the bold trigger cost before the separator in a paid ability. |
| 9.3.7c | Identify a conditional by its principal trigger or state test and an instruction. Legacy wording can put the condition last. |
| 9.3.7d | On an event or operation classify remaining abilities as play abilities after checking paid, conditional and static forms. |
| 9.3.7e | Identify each subroutine by its leading subroutine symbol. |

## 9.4 Static abilities

| Clause | Consequence for the referee |
|---|---|
| 9.4.1 | Apply active static abilities continuously without scheduling a resolution window. |
| 9.4.2 | Gate the constrained portion on its state test. |
| 9.4.3 | Evaluate static source-card restrictions even in inactive zones when §9.1.8 permits. |
| 9.4.4 | A static effect has no separate duration or directly created lingering instance. |
| 9.4.5 | Carry the original qualifications of a value through static modifications. |

## 9.5 Paid abilities

| Clause | Consequence for the referee |
|---|---|
| 9.5.1 | Offer a paid ability at the controller’s discretion in its permitted window and require its stated trigger cost. |
| 9.5.2 | Require control and priority, then check the type of window. |
| 9.5.2a | A leading click in the trigger cost makes this an action. Allow one action per action window on the player’s turn. |
| 9.5.2b | Admit flagged interrupts while they can affect the imminent instruction, subject to payment and restrictions. |
| 9.5.2c | Allow the Runner at most one mid-access use at §7.2.2. |
| 9.5.2d | Apply the icebreaker interface tests in the existing window. |
| 9.5.2e | Check §9.5.6 for further limits imposed by the effect. |
| 9.5.2f | Ordinary paid-window abilities can repeat while each payment and restriction is satisfied. |
| 9.5.3 | Classify paid abilities as optional and mark both source and ability used at payment. |
| 9.5.3a | A forced mid-access use still counts as optional for prohibitions. |
| 9.5.4 | Detach the ability from its source as soon as the trigger cost is paid. |
| 9.5.5 | If payment uninstalls or forfeits the source and the ability refers to its hosted objects, reserve them for that ability, isolate them from others and clean up leftovers at the next post-resolution checkpoint. See F-005 for the agenda checkpoint. |
| 9.5.6 | Filter paid abilities whose effects require a particular situation. |
| 9.5.6a | Require an encounter for an instruction that could break a subroutine. |
| 9.5.6b | An approach reference requires the Approach Ice Phase and matching approached ice. |
| 9.5.6c | An encounter reference requires a matching currently encountered piece of ice. |
| 9.5.7 | Resolve a paid activation using the following sequence. |
| 9.5.7a | Declare the activation. |
| 9.5.7b | Pay and record use, recognise use triggers, then process the cost-paid checkpoint. |
| 9.5.7c | Name first-instruction targets, then mark that instruction imminent. |
| 9.5.7d | Open its interrupt window. |
| 9.5.7e | Apply the resulting instruction with any interrupt modifications. |
| 9.5.7f | Process the checkpoint following execution. |
| 9.5.7g | If another instruction remains, declare its targets, mark it imminent and resume at the interrupt window. |
| 9.5.7h | Finish the activation. |

## 9.6 Conditional abilities

| Clause | Consequence for the referee |
|---|---|
| 9.6.1 | Identify the primary condition and the instructions it enables before deciding when the controller can or must act. |
| 9.6.1a | Determine whether the primary condition tests an occurrence or a continuing state. |
| 9.6.1b | Read the whole ability to locate the primary condition, which can follow the instructions. |
| 9.6.2 | Place each qualifying instance in the next reaction window and resolve it independently when triggered. |
| 9.6.3 | Keep at most one instance of an ability with a static condition at a time. |
| 9.6.4 | Track distinct instances of the same event-triggered ability. |
| 9.6.4a | A fresh occurrence can create another instance while an earlier instance is pending, imminent or resolving. |
| 9.6.4b | Count every qualifying occurrence between checkpoints, even when several result from one instruction. |
| 9.6.5 | Use the ordinary trigger-recognition rules for static conditions subject to the additional tests in §9.6.7. |
| 9.6.5a | At the checkpoint, open and finish the reaction window for recognized triggers before advancing the interrupted sequence. |
| 9.6.5b | Check activity when §10.3.1a processes the occurrence. Activation later in the same reaction window cannot recover that trigger. |
| 9.6.5c | Test each qualifier within the trigger condition against the state at the occurrence. |
| 9.6.5d | Test a qualifier within the instructions when its governed effects resolve. Earlier reactions can supply a missing prerequisite. |
| 9.6.5e | Interpret “if successful” by context. Apply §6.7.4 to runs and §10.8 to trace outcomes. |
| 9.6.6 | At the next checkpoint, count transitions matching the trigger and create one pending instance per match. |
| 9.6.6a | For a condition using “had”, read the state at §10.3.1a of the checkpoint preceding the one that marked the instance pending. |
| 9.6.7 | While a static condition persists, repeat its effect whenever the checkpoint tests permit. Uninstalling its source often ends repetition. |
| 9.6.7a | Evaluate static-condition candidates alongside event-triggered candidates at every checkpoint, applying the static-condition eligibility tests. |
| 9.6.7b | A static condition must already hold at checkpoint entry to qualify there. |
| 9.6.7c | Suppress a second instance while the same source’s ability has a pending, imminent or resolving instance. |
| 9.6.7d | If every instruction opened its interrupt window with zero expected effects, suppress repetition until a timing-structure step completes. Later prevention alone does not impose this delay. |
| 9.6.8 | Let the controller trigger the pending instance when they have priority in its associated reaction window. |
| 9.6.8a | Remove pending status only from the selected instance. Preserve its siblings even in other windows. |
| 9.6.8b | Place a conditional ability bearing the interrupt symbol in the appropriate interrupt window and follow the usual conditional resolution procedure. |
| 9.6.9 | Classify an ability as optional when its controller may decline all effects, including through a usage restriction. Otherwise classify it as mandatory. |
| 9.6.9a | Permit a pass with optional instances still pending for that player. |
| 9.6.9b | Require the player to trigger every mandatory instance they control in this window before passing. |
| 9.6.9c | Let the controller decline optional components even during a mandatory resolution. |
| 9.6.9d | Count the ability and source as used when an optional component is carried out. |
| 9.6.10 | Cancel every still-pending instance of an ability when that ability becomes inactive. |
| 9.6.11 | On window closure, discard all remaining pending instances associated with it. |
| 9.6.12 | Once triggered instructions become imminent, apply §9.1.4 even if the source subsequently leaves play. |
| 9.6.13 | Maintain a delayed conditional through its lingering effect and determine its expiry even when the creating instruction omits a duration. |
| 9.6.13a | Bind a breach trigger nested inside an “if successful” ability to §6.9.5b of that specific run and expire it at run end. |
| 9.6.13b | Keep a delayed conditional active throughout its stated duration, allowing repeated triggers where applicable. |
| 9.6.13c | For a delayed conditional outside the preceding cases, remove it after its next resolution. |
| 9.6.13d | During an encounter outside a run, omit any delayed ability that would trigger when this run ends. |
| 9.6.14 | When an effect names a class of conditional abilities, classify candidates by the event that could meet their trigger. |
| 9.6.14a | Include a source’s encounter trigger if it could be satisfied at its own §6.9.3a. |
| 9.6.14b | Include a source’s install trigger if it could be satisfied at its own §8.5.16f. |
| 9.6.14c | Qualify an agenda’s scoring trigger if scoring that agenda through the paid-window option could satisfy it. |
| 9.6.14d | An effect invoking a class supplies its class event. Mark the instance pending only if the actual state satisfies the remaining trigger requirements. |
| 9.6.15 | Resolve the selected conditional one instruction at a time using the sequence below. |
| 9.6.15a | Name one pending instance associated with the reaction window granting priority. |
| 9.6.15b | Declare the first instruction’s targets, if any, and make that instruction imminent. |
| 9.6.15c | Open an interrupt window for the imminent instruction before applying its effects. |
| 9.6.15d | Apply the instruction as modified. The first optional effect the controller chooses to resolve satisfies “when used” triggers. |
| 9.6.15e | Process a checkpoint after the instruction. |
| 9.6.15f | For each remaining instruction, declare its targets, make it imminent and return to the interrupt step. |
| 9.6.15g | Finish the conditional once its last instruction and checkpoint are complete. |

## 9.7 Play abilities

| Clause | Consequence for the referee |
|---|---|
| 9.7.1 | At §8.6.7f resolve the event or operation’s play abilities in sequence, excluding its paid, static and conditional text. |
| 9.7.2 | Process each play ability through its own sequence of instructions. |
| 9.7.2a | Declare the first instruction’s targets before opening its interrupt window. |
| 9.7.2b | Give players an interrupt window for the imminent play instruction. |
| 9.7.2c | Apply the instruction with all modifications from resolved interrupts. |
| 9.7.2d | Run the checkpoint following that instruction. |
| 9.7.2e | If another instruction remains, select its targets and open a fresh interrupt window when it becomes imminent. |
| 9.7.2f | Finish this play ability after its last instruction and checkpoint. |

## 9.8 Subroutines

| Clause | Consequence for the referee |
|---|---|
| 9.8.1 | Recognize a subroutine by its leading subroutine symbol and require its source to be ice. |
| 9.8.2 | Build the ice’s ordered list from each subroutine’s origin, applying the category order and the ordering rules within each category. |
| 9.8.2a | Insert each TL;DR copy immediately after its original and preserve its position relative to surviving entries if originals disappear. |
| 9.8.2b | When Hive loses printed subroutines to its own ability, remove them from the bottom upward. |
| 9.8.2c | For a Corp-chosen order, have the Corp place each grant relative to all existing entries when the granting ability resolves. |
| 9.8.2d | Have the Corp order simultaneous additions in the same category when their relative order is unspecified. |
| 9.8.3 | Apply the following five categories in sequence when establishing the ordinary subroutine order. |
| 9.8.3a | Put explicitly prepended grants first unless they come from the ice’s own static ability. Order these grants newest first. |
| 9.8.3b | Next group the identical prepended grants from the ice’s own static ability. Add and remove copies at the end of that group. |
| 9.8.3c | Place printed subroutines next, preserving their printed order. |
| 9.8.3d | Next group identical grants from the ice’s own static ability that append or omit an order. Add and remove copies at that group’s end. |
| 9.8.3e | Place remaining appended or unspecified grants last, with the earliest-applying grant first. |
| 9.8.4 | Track broken status separately for each encounter and each subroutine. |
| 9.8.4a | Start each encounter with all subroutines on that ice unbroken for that encounter. |
| 9.8.4b | Give each newly gained subroutine unbroken status in the current encounter. |
| 9.8.4c | Preserve the encounter’s break history for abilities that inspect it after the encounter ends. |
| 9.8.5 | Breaking changes an unbroken subroutine to broken for the active encounter. Apply §6.5.7 when the Runner breaks all of them. |
| 9.8.6 | Reject a broken subroutine as a target for an ability that would break that target. |
| 9.8.6a | A break-all ability chooses no targets and requires at least one unbroken subroutine on the encountered ice. |
| 9.8.6b | Grappling Hook targets the one subroutine to spare, which may already be broken. On resolution break every other unbroken subroutine. |
| 9.8.7 | At encounter step §6.9.3c the Corp resolves subroutines still unbroken for this encounter. |
| 9.8.7a | Start mandatory subroutine resolution without granting priority to use unrelated abilities. |
| 9.8.7b | Have the Corp resolve eligible subroutines individually in their established order. |
| 9.8.7c | If the encounter ends, stop before starting another subroutine. |
| 9.8.7d | If Street Magic is active on first reaching §6.9.3c, have the Runner declare the full order for unbroken subroutines before the Corp resolves the first. See F-008 for a subroutine gained after declaration. |
| 9.8.8 | Apply source independence to a subroutine once its first instruction becomes imminent. |
| 9.8.9 | When Bankhar replaces an imminent subroutine, attribute the substitute’s resolution to the original ice. |
| 9.8.10 | Distinguish the interrupt opportunity for the whole subroutine from those for its individual instructions. |
| 9.8.10a | Mark the whole subroutine imminent before announcing first-instruction targets. |
| 9.8.10b | Open the subroutine interrupt window and skip all remaining resolution steps if its resolution is prevented. |
| 9.8.10c | Declare any first-instruction targets and make that instruction imminent. |
| 9.8.10d | Open the interrupt window for that instruction’s expected effects. |
| 9.8.10e | Apply the instruction with the changes made by resolved interrupts. |
| 9.8.10f | Run a checkpoint after the instruction. |
| 9.8.10g | For each further instruction, announce targets and return to the instruction-level interrupt window. |
| 9.8.10h | Complete the subroutine after the last instruction and its checkpoint. |

## 9.9 Interrupts and replacement effects

| Clause | Consequence for the referee |
|---|---|
| 9.9.1 | Handle a paid or conditional interrupt while the affected instruction is imminent. It can change the outcome or the circumstances of resolution. |
| 9.9.1a | Recognise an interrupt from its leading symbol or qualifying text. |
| 9.9.1b | Classify a paid or conditional ability using “prevent”, “avoid” or “would” as an interrupt even without the symbol. |
| 9.9.2 | Start from the instruction text and continually revise the expected outcome for applicable static abilities, replacements and interrupts. |
| 9.9.2a | Deliver the final expected effects, subject to the positive-value test in §9.9.7d. |
| 9.9.3 | Require the interrupt to pass at least one relevance test against the current expected outcome. |
| 9.9.3a | An interrupt qualifies if it could stop even part of the expected effect. |
| 9.9.3b | An interrupt qualifies if it could change an associated value. |
| 9.9.3c | An interrupt qualifies if it could introduce an applicable replacement. |
| 9.9.3d | A matching “would” condition suffices even when the interrupt has no direct effect on the original instruction. |
| 9.9.4 | Open an interrupt window each time an instruction becomes imminent and use §9.2.9 for priority. |
| 9.9.4a | Determine the initial expected outcome and apply eligible existing replacements in §9.9.11 order before offering either player priority. |
| 9.9.4b | After those replacements, mark the currently active, relevant conditional interrupts pending for this window. A conditional interrupt activated later misses this window. |
| 9.9.4c | A player with priority may trigger their pending conditional interrupt only while it remains relevant. Preventing a trash can make an already pending trash interrupt unusable. |
| 9.9.4d | A player with priority can use a relevant paid interrupt that became active during the window, even outside a paid ability window. |
| 9.9.5 | Treat prevention and avoidance identically when deciding whether the affected event occurred. |
| 9.9.5a | Count an ordinal “would” trigger when the effect becomes imminent. Preventing or replacing the first instance still consumes that first occurrence for the specified period. |
| 9.9.5b | Exclude a prevented event when matching ordinary occurrence triggers. |
| 9.9.6 | Allow interrupts and replacements to change the value attached to an effect where the rule identifies such a value. |
| 9.9.6a | Subtract avoided tags from the expected count. The Runner takes tags only for a positive final count. |
| 9.9.6b | Subtract prevented damage from its expected amount. Damage occurs only for a positive final amount. |
| 9.9.6c | Treat a cost inside an effect as modifiable. At payment, apply the cost calculation in §1.16.2a, including its floor of zero. |
| 9.9.6d | A change to base trace strength can leave it at zero or below and the trace still proceeds. |
| 9.9.7 | Recalculate associated values throughout the window so each priority decision uses the latest amount. |
| 9.9.7a | Keep a numerically reduced value even if negative. A later increase can bring it back above zero. |
| 9.9.7b | Prevention of all or any amount of damage, or avoidance of all or any number of tags, removes that component entirely. Later interrupts have no value to increase. |
| 9.9.7c | Bio-Modeled Network requires at least two expected net damage. Set the amount to one, discard prior modifiers and allow subsequent modifiers. |
| 9.9.7d | At resolution omit a component requiring a positive value if its final value is zero or less. Carry out the rest as far as possible. |
| 9.9.7e | Preserve the effect’s restrictions on the whole revised amount, including any increase to unpreventable damage. |
| 9.9.7f | Trigger Guru Davinder’s follow-up only if an interrupt from that same object reduced or removed damage that was positive immediately beforehand. Removing a zero-damage component incurs no follow-up. |
| 9.9.8 | Apply an established “instead” effect automatically to the portion of the original behavior it replaces. |
| 9.9.8a | An interrupt may supply a replacement for the instruction already awaiting resolution. |
| 9.9.8b | Apply a static replacement whenever its conditions hold while its source ability is active. |
| 9.9.8c | Record a replacement established for a future event as a lingering effect. |
| 9.9.9 | Identify what the replacement changes. Its subject can be an instruction’s effect, a static ability’s effect or a lingering duration. |
| 9.9.9a | Continuously modify a static effect or lingering duration only while both effects remain active. If a duration reverts and has already elapsed, remove the expired effect at the checkpoint. |
| 9.9.9b | Apply already active replacements before testing which conditional interrupts become pending. Handle replacements created later by interrupts when those interrupts resolve. |
| 9.9.9c | Track each replacement already applied to the same effect. Even if its own output or a later replacement recreates a matching component, it cannot apply again. |
| 9.9.10 | When an interrupt creates an applicable replacement, update the expected effects immediately. The next player evaluates interrupts against the revised outcome. |
| 9.9.11 | For competing replacements on an effect acting on a targeted card, ask that card’s controller for the order. Otherwise ask the controller of the base effect. |
| 9.9.11a | After each replacement, recheck the others. Replacing a breach can exhaust the event, while changing the way it happens can leave a breach for the next effect to replace. |

## 9.10 Lingering effects

| Clause | Consequence for the referee |
|---|---|
| 9.10.1 | Track a created lingering effect independently of its source. Remove it at checkpoint step 10.3.1b when its specified duration has expired. |
| 9.10.2 | Retain a delayed conditional ability through the lingering effect that maintains it, using §9.6.13 when the duration is implicit. |
| 9.10.3 | Associate a remembered choice with its source object so other effects or abilities of that object can retrieve it. |
| 9.10.3a | If only another lingering effect uses the choice, expire the choice with that other effect. |
| 9.10.3b | For a turn-beginning trigger whose sole effect is a choice, forget the choice when the turn ends or the source becomes inactive, whichever comes first. |
| 9.10.3c | In the remaining cases remember the choice until the source object becomes inactive. |
| 9.10.4 | If the named timing structure is absent when the lingering effect is created, its duration expires at once. Remove it at the next checkpoint. |
| 9.10.4a | Give an icebreaker’s own strength-modifying ability the implicit duration of the current encounter where applicable (§3.9.5b). |
| 9.10.5 | Apply duration extensions to the corresponding lingering effect. Recalculate a static strength bonus normally even while a paid strength boost on the same card is extended. |

## 9.11 Identifying instructions

| Clause | Consequence for the referee |
|---|---|
| 9.11.1 | Resolve an instruction continuously except at a checkpoint inside its resolution as provided below. |
| 9.11.1a | Process the checkpoint immediately after paying a cost. |
| 9.11.1b | If an instruction opens a timing structure, perform that structure’s checkpoints before resuming the instruction. |
| 9.11.1c | During a draw process the checkpoint at §8.4.5b. |
| 9.11.1d | During play of an event or operation process the checkpoint at §8.6.7e. |
| 9.11.1e | When initiating a trace process the checkpoint at §10.8.6b. |
| 9.11.2 | Treat each timing-structure step as an instruction with an interrupt window before it and a checkpoint after it. |
| 9.11.2a | In other procedures use only the checkpoints called for. Numbered installation or checkpoint substeps do not each open another window. |
| 9.11.3 | Normally finish one sentence, process its checkpoint and resulting reactions, announce targets for the next sentence, then open its interrupt window. |
| 9.11.4 | Determine the actual instruction boundaries using the exceptions below before scheduling windows from punctuation. |
| 9.11.4a | Treat explanatory text and trigger restrictions that give no resolution directions as constraints outside the instruction sequence. |
| 9.11.4b | When one sentence plays, installs or accesses several cards, start a fresh instruction immediately before each such operation after the first. |
| 9.11.4c | Join a sentence that solely selects targets to the following sentence. Announce the targets before their joint instruction becomes imminent. |
| 9.11.4d | For older combined search wording, finish the search and required shuffle, then hold a checkpoint with found cards set aside before acting on them. |
| 9.11.4e | For older wording combining inspection or revelation with a subsequent action, hold the checkpoint once the cards become visible, before acting on them. |
| 9.11.4f | End the instruction at the decision on a nested cost. Resolve whatever the payment or refusal enables as the next instruction. |
| 9.11.4g | Separate selecting an effect from performing it. The chosen branch becomes imminent after the choice and its checkpoint. |
| 9.11.5 | Treat linked text that operates during a newly opened timing structure as a separate ability even when printed beside the opening instruction. |

## 9.12 Other rules and terminology

| Clause | Consequence for the referee |
|---|---|
| 9.12.1 | When effects coincide, determine whether the conflict concerns a value, subtype, shared decision or dependency before resolving it. |
| 9.12.1a | Starting with the default, apply effects setting a value first, increases second and decreases last. |
| 9.12.1b | Count the printed subtype and each grant against each removal. The subtype is present only when grants outnumber removals. |
| 9.12.1c | If both players are entitled to the same indivisible choice, the active player chooses. Carry out the other parts of both effects. |
| 9.12.1d | Start from printed characteristics. An effect depends on another static or lingering effect if the latter changes its activity, recipients or result. Skip a static effect whose ability an earlier effect suppressed. |
| 9.12.1e | Apply an effect with no outstanding dependency first, breaking ties freely. When none qualifies, disregard a hosted source’s dependency on its own host’s effects to break the loop. |
| 9.12.2 | Establish whether the instruction acts on a set, scales a quantity or tests a condition before counting resulting events. |
| 9.12.2a | Act simultaneously on a set used for one purpose. Trashing two cards together can meet a per-card condition twice and an “at least one” condition once. |
| 9.12.2b | For effects tied to one calculated quantity, aggregate them once only if all are listed in §9.12.2c. Omit a component with a nonpositive aggregate. If any component is unlisted, keep the repetitions separate. |
| 9.12.2c | The eligible operations are credit or click gain, loss or spend, taking/removing/preventing tags or bad publicity, looking at or revealing cards from a specified location, drawing, trashing from specified locations (including damage), and shuffling cards from discard into deck. |
| 9.12.2d | An “all” condition for an empty set is true at the first time the corresponding nonempty condition could be satisfied. |
| 9.12.2e | Use zero for X when its definition is inactive or cannot be evaluated. |
| 9.12.3 | Read a “must” instruction for the required outcome, any specified means and whether the player chooses between effects. |
| 9.12.3a | If only the outcome is specified, require decisions needed to reach it, including use of other available abilities where necessary. |
| 9.12.3b | If the means are specified, only that route is compulsory. An unaffordable mandated trash by payment does not compel spending an Imp counter. |
| 9.12.3c | Offer only fully resolvable alternatives under a mandatory choice. If none can resolve fully, the ability does nothing. |
| 9.12.3d | Test feasibility when choosing. Then open the normal interrupt opportunity for the chosen effect, which can still be prevented or replaced without reopening the choice. |
| 9.12.3e | A player may decline an additional cost on a single mandatory effect. In a mandatory choice they cannot select an option, decline its additional cost and thereby escape a fully resolvable option. |
| 9.12.4 | Determine whether “repeat this process” gives a count before deciding which instructions recur. |
| 9.12.4a | For an uncounted repetition resolve the ability again, including its repeat direction whenever still applicable. |
| 9.12.4b | For a counted repetition fix the count after the initial full resolution and before the first repeat. Perform that many further resolutions, omitting the repeat direction itself. |
| 9.12.4c | Complete a checkpoint after each full resolution, including before the next repetition begins. |
| 9.12.4d | Take choices anew on each repetition. A prior target or option does not commit the next iteration. |
| 9.12.5 | Track a qualifying Corp card’s flagged persistent ability through trashing and the originating run’s end. |
| 9.12.5a | When the Runner trashes the rezzed Corp card they are accessing, create a lingering effect maintaining its abilities marked persistent. |
| 9.12.5b | Continue the same ability across the trash event without interruption or a new activation. |
| 9.12.5c | End persistence once the reaction window immediately following §6.9.6d of the originating run closes. |
| 9.12.5d | Finish creating instances at the checkpoint following §6.9.6d. Existing instances can resolve afterward, but a run started in that reaction window cannot produce fresh instances from the first run’s persisting ability. |
| 9.12.6 | Resolve a modal ability by selecting and completing its permitted branches. |
| 9.12.6a | Treat each bullet in the modal list as one selectable mode. |
| 9.12.6b | Choose the next mode now, in any order, then make its first instruction imminent. With “up to” the player may stop selecting modes, including at zero. |
| 9.12.6c | Return to the selection instruction after completing each mode until the permitted count is reached or selection lawfully ends, then continue past the list. |
| 9.12.6d | In one resolution, remove each chosen mode from further consideration unless repeat selection is expressly permitted. |

The §9.4.5 example preserves the damage's unpreventability. Its description of the modifying ability conflicts with the interrupt example in §9.9.7a. [Editorial finding F-024](UPSTREAM-FEEDBACK.md#f-024--the-cleaners-in-the-static-value-example)
