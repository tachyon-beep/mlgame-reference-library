# Record of sentence-first PR #1 (open when the repository joined the library)

Copied on 4 December 2026, before the sentence-first repository was retired. The PR asked to merge `codex/docket-consumer-review` into `baseline/0001-20261130T1249Z`. Both branches are kept in this library as `sentence-first/codex/docket-consumer-review` and `sentence-first/baseline/0001-20261130T1249Z`. The links below point at the old repository and will stop working once it is deleted; the same files are on `sentence-first/codex/docket-consumer-review` under `games/sentence-first-card/upstream/docket-0001/`.

**Title:** Docket 0001: clarify full-slot Rerun and review consumer compatibility

**Opened:** 2026-11-30T21:50:42Z · no comments or reviews

---

## Four proposed wording corrections

The independent review found the setup, hold, attempt and private-choice proposals consistent with legal printed Alice and TOWS play. The attempt patch now also corrects the GD-02 operation summary to “at most one intervention and at most one Reply per attempt”. The frozen baseline is `353cad2`, with issued Docket `0001.20261128T1215Z`. [Attempt wording](https://github.com/tachyon-beep/sentence-first/blob/ffe175456b39bb3cc2a20e1a769b6d4de94d3b32/upstream/docket-0001/attempt/edits.json) · [Consumer review](https://github.com/tachyon-beep/sentence-first/blob/ffe175456b39bb3cc2a20e1a769b6d4de94d3b32/upstream/docket-0001/consumer-review.md)

The hold fixtures passed three acceptance rows and an additional capped-payment retry. The fourth acceptance row requires rejecting a Ratings mark with a zero award. The official TOWS builder accepted a deliberately invalid P01, and at Ratings III the referee paid one point. Both published game stocks satisfy the precondition. [Acceptance rows](https://github.com/tachyon-beep/sentence-first/blob/ffe175456b39bb3cc2a20e1a769b6d4de94d3b32/upstream/docket-0001/hold/proposal.md) · [Test receipt](https://github.com/tachyon-beep/sentence-first/blob/ffe175456b39bb3cc2a20e1a769b6d4de94d3b32/upstream/docket-0001/consumer-checks/receipt.json)

### Differences in the existing TOWS table

- **Setup.** The table can skip the prelude, deal hands before free specialist choices, and accept the residue after World sees its sixth card.
- **Attempts.** W12 Cut Off charged Devon’s Hands effort. The Archivist missed its compulsory Drive and remained at zero Strain.
- **Secret choices.** A first guided discard stays hidden in the ordinary sequence. Crew can nevertheless announce its job and party before World chooses, then replace its pending discard. Generic card movement can expose a discard early, and recovery can reveal the first Plan destination before joint disclosure.

The 68-command full match reproduced its original trace. The focused checks exercise choices the match never took. The Alice suite ran 94 tests with one edition-specific skip. All 26 existing TOWS rules tests passed. [Replay and boundary results](https://github.com/tachyon-beep/sentence-first/blob/ffe175456b39bb3cc2a20e1a769b6d4de94d3b32/upstream/docket-0001/consumer-checks/receipt.json)

## Separate decision under GD-04 — full-slot Rerun and TOWS W10

John endorsed resolving a hand-played Rerun and then discarding it when its owner already has three other prepared Plans, including unbound ones. Frozen AU-06 gives conflicting card text precedence. W10 *Dead Carrier* explicitly tells the player to return it. The separate Rerun commit pairs PK-07 with a proposed W10 stock patch for adoption together. [Decision and resolution cases](https://github.com/tachyon-beep/sentence-first/blob/ffe175456b39bb3cc2a20e1a769b6d4de94d3b32/upstream/docket-0001/rerun/proposal.md) · [W10 wording patch](https://github.com/tachyon-beep/sentence-first/blob/ffe175456b39bb3cc2a20e1a769b6d4de94d3b32/upstream/docket-0001/rerun/tows-w10.patch)

The W10 patch applied and reversed on the pinned product deck. A rebuild changed only W10’s rules text across its two copies, each still priced at 2. The current TOWS referee discards W10 with zero, two or three other prepared Plans. The return with room, physical proof and downstream edition cut remain open. Issued books and production stock retain their current pins.
