# Timing reference

Start each procedure at its entry step. Follow a loop or jump as soon as its condition is met. An enclosing action or ability waits until its child procedure returns. The detailed procedure governs exceptions, event recognition and permissions. Checkpoints, interrupts and reactions still apply between the printed steps. [Checkpoints](CHECKPOINTS.md) · [Abilities and priority](ABILITIES.md)

## The two turns

| Phase | Defender | Attacker |
|---|---|---|
| Start | Gain clicks. Open the paid window with non-ice rez and scoring. Refill recurring credits. Recognise the beginning of the turn. Perform the mandatory draw and complete the draw phase. | Gain clicks. Open the paid window with non-ice rez. Refill recurring credits. Recognise the beginning of the turn. Continue in the action phase. |
| Action loop | Open a paid window with non-ice rez and scoring. If clicks remain, take one action, finish it and return to the window. With zero clicks at the decision, recognise the action-phase end and enter discard. | Open a fresh paid window with non-ice rez. If clicks remain, take one action, finish it and return to the window. With zero clicks at the decision, recognise the action-phase end and enter discard. |
| Discard and handoff | Apply the discard step. Open the paid window with non-ice rez. Lose remaining clicks. Recognise turn-end and discard-phase-end conditions. Complete both structures and hand off. | Apply the discard step, including the negative-hand-limit win condition. Open the paid window with non-ice rez. Lose remaining clicks. Recognise turn-end and discard-phase-end conditions. Complete both structures and hand off. |

In both action loops the players get the paid window after the last action. It is the later click check that sends play on to discard. [Defender opening](OPENING-DRAW.md) · [Defender actions](DEFENDER-ACTIONS.md) · [Defender discard](DEFENDER-DISCARD.md) · [Attacker turn](ATTACKER-TURN.md)

## Run

Follow the [six-phase run table](RUNS.md). Initiate, approach the current ice if present, encounter it if rezzed, then move. During Movement the attacker can withdraw or continue inward. After approaching the server, reach Success, handle the breach, then end the run. A forced encounter returns to its own caller. Before resolving a pass, check which ice occupies the current position. During approach, only the particular approached ice can use the ordinary ice-rez permission.

## Breach

1. Recognise the beginning of the breach.
2. If breaching the defender discard, turn its current facedown cards faceup.
3. For a hand or deck breach, establish the limit on selections from that zone.
4. Choose an eligible card if possible. When there are none, go to step 7.
5. Resolve the selected access instruction, including any cost or replacement.
6. Return to step 4 on the resulting board.
7. Complete the breach and recognise its ending conditions.

## Access

1. Begin access to the individual object. Resolve applicable opening reactions.
2. If access continues, give the attacker one mid-access opportunity.
3. If the attacker is still accessing an agenda, apply the steal rule and any additional costs or prohibitions.
4. On ordinary completion, recognise the end of access and resume the enclosing instruction. Movement of the accessed object can cut the access short.

A selected card can spend a breach allowance even when its access never begins. [Selection and access exceptions](BREACH-AND-ACCESS.md)
