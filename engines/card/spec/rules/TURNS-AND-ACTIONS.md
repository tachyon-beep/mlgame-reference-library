# Turns and actions

The defender (Corp) takes a draw phase, an action phase and a discard phase. The attacker (Runner) takes an action phase and a discard phase. Each player's discard phase hands play to the other player. The exact windows for each side appear in the [defender draw](OPENING-DRAW.md), [defender actions](DEFENDER-ACTIONS.md), [defender discard](DEFENDER-DISCARD.md) and [attacker turn](ATTACKER-TURN.md) procedures. [Publisher chapter 5, pp. 37–40](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=37)

## Whose turn is it? (§5.1.1–4)

From the start of play, one turn structure is always in progress. Its owner is the active player throughout. When the structure opens, the formal turn-begins step still lies ahead. At that step, meet turn-begin trigger conditions. At formal turn end, meet both turn-end and discard-phase-end conditions. The same player stays active through the ensuing resolution and until the structure closes. Effects applying during their turn can therefore matter on either side of its formal boundaries.

The active player normally receives first priority in a priority window. Use the rule for the specific window. At mid-access (§9.2.10a) only the attacker receives priority, even when an ability causes a breach during the defender's turn. For instance, a Gang Sign breach following a defender score leaves the defender active while the attacker chooses what to do about the accessed card. [Priority windows](ABILITIES.md) · [Access choices](BREACH-AND-ACCESS.md)

## What counts as an action? (§5.2.1–5)

An action is a paid ability whose trigger cost **begins with** the click symbol, `{click}`. Simply losing a click can be a cost without making the ability an action. For instance, Eli 1.0 lets the attacker lose a click to break a subroutine during an eligible paid ability window. Initiate an action by paying its click cost and all other applicable costs during an action window. Actions belong to the player's own action phase. An instruction to take an action outside that phase does nothing. [Costs and targets](CORE-PAYMENTS-AND-CHOICES.md)

1. After paying the trigger cost, resolve abilities triggered by taking the action before resolving the action's effects.
2. Finish the entire action before advancing the turn or opening another action window. If the action phase is forced to end during resolution, follow the forced-end procedure below. If the action starts a run or another timing structure, follow its priority windows. Only those windows can grant the ordinary voluntary opportunities to use paid abilities, rez cards or score during that resolution.
3. On returning from the nested structure, resolve the remaining action effects. In the publisher's Stimhack example, the run must end, the attacker must suffer the event's core damage, and the resolved event must be trashed before play treats the action as finished.
4. Resolve abilities triggered by an action ending, finishing or completing in the reaction window following the defender's §5.6.2b or the attacker's §5.7.1f. A forced phase ending has the procedure below.

For “same action”, compare the basic action used or the ability and its particular source card. Playing two different operations with the basic play action repeats the same action. Equivalent abilities on different copies of a card are different actions. An effect performed “with the basic action” can occur in any basic action that actually performs that effect. An added cost for doing so applies each time the effect would occur within a basic action.

## Basic actions (§5.2.6–7)

Each player has their side's basic actions in addition to actions supplied by cards. Pay the costs and satisfy the restrictions of the chosen action and any resulting play, install or other effect.

| Effect | Defender | Attacker |
|---|---|---|
| Gain one credit | One click | One click |
| Draw one card | One click | One click |
| Install one card | One click. Install an agenda, asset, upgrade or ice from HQ. | One click. Install a program, resource or hardware from the grip. |
| Play one card | One click. Play an operation from HQ. | One click. Play an event from the grip. |
| Advance | One click and one credit. Advance one eligible installed card. | — |
| Trash a resource | One click and two credits, while the attacker is tagged. Trash one installed resource. | — |
| Purge virus counters | Three clicks. | — |
| Run a server | — | One click. Choose any server. |
| Remove one tag | — | One click and two credits. |

[Installation](INSTALLATION.md) · [Play procedure](PLAY-SEARCH-AND-SWAP.md) · [Run procedure](RUNS.md)

## Draw and ordinary action phases (§§5.3.1–3, 5.4.1–2)

Only the defender has a draw phase. It includes the formal beginning of the turn and the mandatory draw from R&D into HQ. This draw costs no click and uses no action. The attacker's formal turn beginning occurs during their action phase.

During the action phase the active player must keep taking actions while clicks remain, in any legal combination and order. An affordable basic gain-credit action can use a remaining click. Use the side's timing loop to determine when to check clicks. After the last ordinary action, return to the paid window before testing the balance again. Even if the player reaches the first loop window with zero clicks, that window still occurs. When the test finds no unspent clicks, proceed to formal action-phase end and then discard. [Turn charts](TIMING-REFERENCE.md)

## Forced end of an action phase (§5.4.3–4)

An ability such as the one on a terminal operation or event can end the current player's action phase directly. An attempt to end that player's action phase during their draw phase, discard phase or the other player's turn does nothing.

1. End the current step and skip the remaining action-phase steps.
2. Close open priority windows. Abilities associated with those windows lose pending status, and the priority holder loses priority.
3. Stop all currently resolving actions and abilities and count them as complete.
4. Meet action-phase-end conditions and resolve a checkpoint. Its reaction windows still occur in the action phase. Players cannot take actions in them.
5. After those reactions finish, enter the active player's discard phase. Its later click-loss step handles any unspent clicks.

Completion can matter even here. If playing a terminal operation completes MirrorMorph's third different action, its ability can grant the credit. Its option to take another action cannot be performed during the ending reaction window. [Publisher correction and supporting comparison](../coverage/TURN-STRUCTURE.md#cases-checked-against-the-recovered-model)

## Discard, negative hand limits and skipping (§5.5.1–4)

Both players start with a maximum hand size of five. Each point of core damage suffered permanently reduces the attacker's maximum by one. Other abilities can change either player's limit. The discard phase includes the discard step and formal turn end.

- If an effect skips the discard step, proceed directly to its following step. Skip the hand-size and discard-step flatline checks and every discard for excess size. The rest of the phase still occurs.
- At an actual attacker discard step (§5.7.2a), check for flatline first. A negative maximum immediately awards the defender the win, even with an empty grip. A maximum of zero permits play to continue.
- At an actual discard step (§5.6.3a or §5.7.2a), a hand at or below the maximum requires no discard. Otherwise the active player chooses cards equal to the excess and discards them simultaneously. For a defender with a negative limit, discard every available card under §1.2.4. The defender has no hand-limit flatline rule.
- Discards from HQ go to Archives facedown, even if the attacker previously accessed a discarded card. Discarding and trashing are distinct events. A card effect can also direct a discard outside this turn step, for example Utopia Shard's random HQ discard.
- The hand-size check occurs once at the designated step. A later effect that adds cards during this phase can leave the player above maximum at handoff.

[Victory conditions](VICTORY.md) · [Zones and visibility](ZONES.md) · [Defender discard timing](DEFENDER-DISCARD.md) · [Attacker discard timing](ATTACKER-TURN.md)

**Comparing a sequence of actions.** Suppose a defender gains a reward if the first three actions of the turn are all different. They use an ability on one installed card, use the identical ability on another physical copy, then take the basic gain-credit action. Those three actions qualify. Advancing two different objectives and then gaining a credit fails the same test because both advances use one basic action. If the reward offers another different action for one fewer click, apply that discount only to the chosen action. Its other costs still apply.

Suppose the attacker spends their last click to play an event that lends them credits for a run and deals one unpreventable core damage when that run ends. At run completion any unspent credits on the event stop counting toward the attacker's pool. If one card remains in hand, the attacker loses it and survives. The event finishes resolving, goes to discard, and its remaining counters return to the bank at the next checkpoint. The action loop still opens its paid window before testing whether the attacker can act again. If a steal wins the game during the breach, play stops there with the event in play.

**Ending a phase inside another action.** The defender spends one of three clicks to play an operation that lets them play up to two more operations. The first operation they choose ends the action phase after resolving. The parent counts as complete immediately, so the defender never chooses a second operation. Two clicks remain through the phase-end checkpoint. They are lost later in discard. [Worked example with both play orders](../formal/subcontract-terminal/README.md)

**An action-taking reaction can be visible before the first effect.** Suppose the attacker has a resource whose action gains a credit and draws a card. A second installed resource rewards the first action taken on an installed resource this turn. It removes one of its power counters and gives the attacker a click. Spend the action’s click. Resolve the reward while the attacker’s hand and credit total still have their old values. Then gain the credit and draw. Taking a basic credit action earlier in the turn leaves this reward available.
