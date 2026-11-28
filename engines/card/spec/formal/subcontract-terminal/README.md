# Subcontract and terminal IPO

Both profiles admit two 45-card decks using the ordinary synthetic identities and filler from SetupProfiles. The defender's fixed deal includes Subcontract, IPO, and Hedge Fund. Setup and the mandatory draw give the defender five credits and three allotted clicks at §5.6.2a. The short profile adds three credits and an attacker tag at that boundary. The earned profile reaches the same resources through play on the admitted board.

1. On turn 1 the defender gains one credit with each of three basic actions, then discards physical card 3, keeping all three operations. The board carries the eight credits through the turn handoff.
2. On turn 2 the attacker installs the physical Activist Support drawn from the opening deck at a cost of one click and one credit, then gains one credit with each of the remaining three clicks. The resource enters the faceup rig through the recovered install procedure. It enters after the attacker's turn-begin event, so its bad publicity instruction has no trigger in this prefix.
3. At the formal beginning of turn 3, the installed card's mandatory reaction tags the untagged attacker. The defender's second mandatory draw then completes before it opens the paid action window with eight credits and three allotted clicks. [Pinned Activist Support](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/activist_support.json)

In each profile the defender and attacker pass the paid window before the recovered action decision latches the live click balance. The basic Play action spends one click and opens Subcontract's play frame. [Chapter 5 audit and pinned operations](../turns-audit/README.md)

| First choice | Child payments and completions in order | Defender credits at phase end | Child play IDs |
|---|---|---:|---|
| IPO | Pay eight, leaving zero. Gain thirteen and finish IPO. | 13 | IPO 1 |
| Hedge Fund | Pay five, leaving three. Gain nine and finish Hedge Fund with twelve. Choose IPO, pay eight and leave four. Gain thirteen and finish IPO. | 17 | Hedge Fund 1, IPO 2 |

The child choices read physical HQ and the live pool. Each begins a distinct §8 play frame with Subcontract's frame as caller and moves the physical card out of HQ. Payment debits the same pool, and a cost barrier precedes the child's effect. The second choice after Hedge Fund requires its returned §8 play frame. IPO completes its play before its after-resolution reaction, with the return to Subcontract still pending. Its reaction calls `ForceActionPhaseEnd5` with the live turn, resolving action, parent ability and active IPO reaction. The resulting frame records completion and closes the reaction window. `ActionPhaseEndCheckpoint5` and `ActionPhaseEndDrain5` consume that frame before §5.6.3a. The ordinary discard check and paid window then lead to `CorpLoseClicksAtStep5` at §5.6.3c. Two unspent clicks survive until that step. In the IPO-first branch Hedge Fund stays in HQ. [Forced action-phase end](../../rules/TURNS-AND-ACTIONS.md#forced-end-of-an-action-phase-5434) · [Sequential card play](../../rules/PLAY-SEARCH-AND-SWAP.md#play-an-event-or-operation-86)

The model fixes the order and mulligan decisions, the earlier-turn actions in the earned profile, and the two terminal choices. The selected cards use pinned metadata and fixture effect equations. The recovered payment and play relations check the supplied transaction and completion receipts. The active operation objects cover only the three selected physical cards. The finished children move to Archives in the board inventory, and the interrupted parent's final zone is outside the witness. The model supplies the outcome of each named checkpoint and reaction window for this board. Additional checkpoint reactions, arbitrary play-cost modifiers, independent deck construction using fully printed lists, and the optional stop after Hedge Fund remain outside the bound.

## TLC receipt

Copy the module and configurations from this directory, the four support modules `Equipment`, `SetupProfiles`, `SecretSet` and `SetupHandoffMC` from the setup directory, `OpeningDrawMC` and `DrawOracle` from the opening directory, and the three joined-turn modules `DefenderActionMC`, `DefenderDiscardMC` and `AttackerRoundMC` to an empty scratch directory. Add the recovered modules with the digests in the setup and opening receipts. Use the absolute path to the TLC jar in place of the example path. [Setup receipt](../setup/README.md#reproduce-the-checks) · [Opening receipt](../opening/README.md#bounds-and-reproduction)

~~~sh
for config in SubcontractTerminalMC EarnedStartingPosition ResumeAfterTerminal SkipEndCheckpoint; do
  java -XX:+UseParallelGC -Xmx768m -cp /path/to/tla2tools.jar tlc2.TLC \
    -workers 1 -seed 1 -fp 0 -config "$config.cfg" SubcontractTerminalMC
done
~~~

| Configuration | Generated | Distinct | Depth | Result |
|---|---:|---:|---:|---|
| SubcontractTerminalMC | 129 | 100 | 52 | Exit 0. Both initial states passed the four invariants and eventual click loss. The queue emptied. |
| EarnedStartingPosition | 403 | 374 | 189 | Exit 0. Both orders passed the same checks and `PriorTurnEarned`. The queue emptied. |
| ResumeAfterTerminal | 89 | 82 | 41 | Exit 12. `TerminalCutsContinuation` rejects Hedge Fund as child 2 after IPO, before paying any second cost. |
| SkipEndCheckpoint | 89 | 82 | 41 | Exit 12. `EndOrderAndClicks` rejects entry to discard before the phase-end checkpoint. |

Enabling each ordering control separately in a scratch copy of `EarnedStartingPosition.cfg` yields the same rejection at state 178. In a scratch copy of the module, suppress the tag assignment on the `SecondDefenderDrain` transition by assigning `!.tagged=FALSE`. TLC rejects that mutation at state 157 on `PriorTurnEarned`, at the end of the second defender turn's begin reactions.

| Checked input | SHA-256 |
|---|---|
| `SubcontractTerminalMC.tla` | `64b60bd45c929fa1589d5b0e27b4dbf046a3b4890223770bd282afd24c3d754b` |
| `SubcontractTerminalMC.cfg` | `6e411728182af5712eaa93934ffb675208c5b196afacbf3f1a30c8b064cbfdd3` |
| `EarnedStartingPosition.cfg` | `f72222dfb28565b06b1a19b32800b566e35879d45b467d099fa7d0b8e61009c9` |
| `ResumeAfterTerminal.cfg` | `99fd99a24e95162e861bc9750af11240313efd623cf9e32b7fa71dcb4160c9f6` |
| `SkipEndCheckpoint.cfg` | `6b5c22fc937ed7e2b0a0c927afb5dbfdc1d84c7bce99afa9463a5f945a56566c` |
| `tla2tools.jar` build `bc1b506` | `fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713` |
