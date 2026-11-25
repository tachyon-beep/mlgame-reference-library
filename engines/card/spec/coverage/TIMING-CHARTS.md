# Timing chart crosswalk for v26.03

The [neutral timing reference](../rules/TIMING-REFERENCE.md) links the player-facing versions. The appendix summarises five procedures on pp. 96–98. Each comparison below uses the same edition’s detailed procedure. A chart label identifies a printed step, including its yes/no branches where present. It is a locator within the appendix. The clause inventory retains the publisher’s numbered rules. [Pinned publisher PDF](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## 11.1 Overview

| Clause | Finding |
|---|---|
| 11.1.1 | Enter at the first numbered step and follow the sequence, including explicit jumps, loops and exits. A jump can skip intervening steps. |
| 11.1.2 | Use the cited comprehensive procedure to decide legal actions, event recognition and exceptions. An omitted checkpoint still occurs wherever §10.3 requires one. |

**Window key.** P permits ordinary paid abilities. R adds the Corp’s ordinary permission to rez eligible non-ice cards. S adds permission to score a legal agenda. The active player has priority first. At approach there is a separate permission for the specific approached ice (§9.2.7a–e). All 11 printed paid-window symbol combinations agree with their corresponding clauses.

## 11.2 Corp turn

| Chart step | Governing clause | Check |
|---|---|---|
| 1(a) | 5.6.1a | Gain the click allotment. |
| 1(b) | 5.6.1b | P/R/S before recurring credits refill. |
| 1(c) | 5.6.1c | Refill recurring credits. |
| 1(d) | 5.6.1d | Recognise turn-begin triggers here. |
| 1(e) | 5.6.1e | Perform the mandatory draw. One is the default, subject to draw modifiers (§8.4). |
| 2(a) | 5.6.2a | P/R/S before testing clicks. |
| 2(b) | 5.6.2b | Both branches agree. With clicks take an action, otherwise jump to (d). |
| 2(c) | 5.6.2c | Loop to (a), including after spending the last click. |
| 2(d) | 5.6.2d | Recognise the action-phase end. |
| 3(a) | 5.6.3a | Discard down to maximum if required. Apply the discard-step exceptions in §5.5.4. |
| 3(b) | 5.6.3b | P/R, with no scoring permission. |
| 3(c) | 5.6.3c | Lose remaining clicks. |
| 3(d) | 5.6.3d | Recognise turn-end and discard-phase-end conditions. |
| 3(e) | 5.6.3e | Complete both structures, then hand off to the Runner. |

The transitions drawn between phases stand for §§5.6.1f and 5.6.2e. Retain the distinction between a formal end trigger and completion. The one-card shorthand for a mandatory draw does not supersede a modifier such as Daily Business Show. See the [draw derivation](README.md#ruling-triage).

## 11.3 Runner turn

| Chart step | Governing clause | Check |
|---|---|---|
| 1(a) | 5.7.1a | Gain the click allotment. |
| 1(b) | 5.7.1b | P/R before refill. |
| 1(c) | 5.7.1c | Refill recurring credits. |
| 1(d) | 5.7.1d | Recognise turn-begin triggers. |
| 1(e) | 5.7.1e | P/R before testing clicks. |
| 1(f) | 5.7.1f | Both branches agree. With clicks take an action, otherwise jump to (h). |
| 1(g) | 5.7.1g | Return to (e), preserving the paid window after the last action. |
| 1(h) | 5.7.1h | Recognise the action-phase end. |
| 2(a) | 5.7.2a | Discard down to maximum if required under §5.5.4. |
| 2(b) | 5.7.2b | P/R after the discard step. |
| 2(c) | 5.7.2c | Lose remaining clicks. |
| 2(d) | 5.7.2d | Recognise turn-end and discard-phase-end conditions. |
| 2(e) | 5.7.2e | Complete both structures, then hand off to the Corp. |

The transition into phase 2 compresses §5.7.1i. Neither turn chart grants a general paid window between adjacent steps. Reactions and interrupts follow their own triggers.

## 11.4 Run

| Chart step | Governing clause | Check |
|---|---|---|
| 1(a) | 6.9.1a | Announce the attacked server, subject to declaration costs and restrictions. |
| 1(b) | 6.9.1b | Fund the run using the current bad publicity count. |
| 1(c) | 6.9.1c | Recognise the start only now. |
| 1(d) | 6.9.1d | Establish the outer position if present. |
| 1(e) | 6.9.1e | P/R before testing the occupied position. |
| 1(f) | 6.9.1f | Both branches agree. Approach the ice in the current position or enter Movement if it is vacant or absent. This supports the detailed sequence in F-001. |
| 2(a) | 6.9.2a | Begin approach and recognise approach triggers. |
| 2(b) | 6.9.2b | P/R matches. The extra ice-rez permission needs an object qualifier. See F-009. |
| 2(c) | 6.9.2c | Approach ends. Encounter the approached ice if rezzed, otherwise enter Movement. Both arrows agree. |
| 3(a) | 6.9.3a | Begin the encounter and recognise its triggers. |
| 3(b) | 6.9.3b | P only. Legal break abilities apply to the encountered ice. |
| 3(c) | 6.9.3c | Resolve the next outstanding unbroken subroutine in order, otherwise go to (e). Both branches agree. See F-006 for prevention in the underlying loop. |
| 3(d) | 6.9.3d | Return to (c). |
| 3(e) | 6.9.3e | Proceed to Movement on the ordinary run path. For a forced encounter return to its originating effect under §6.5.9a. |
| 4(a) | 6.9.4a | Chart uses the preceding phase to identify a pass. The clause requires ice in the current position. See F-010. |
| 4(b) | 6.9.4b | P only before the jack-out choice. |
| 4(c) | 6.9.4c | A legal jack-out goes to Run Ends. Continuing leads to (d). |
| 4(d) | 6.9.4d | Advance to the next inward position if present. Leaving the innermost position clears the Runner’s position (§6.2.5c). |
| 4(e) | 6.9.4e | P/R after movement. |
| 4(f) | 6.9.4f | A new position returns to approach, otherwise go to (g). Both arrows agree. |
| 4(g) | 6.9.4g | Recognise approach to the attacked server. |
| 4(h) | 6.9.4h | Enter Success on the ordinary path. |
| 5(a) | 6.9.5a | Declare success and recognise related conditions, subject to effects modifying success. |
| 5(b) | 6.9.5b | Breach the attacked server, subject to any applicable replacement. |
| 5(c) | 6.9.5c | Continue to Run Ends. |
| 6(a) | 6.9.6a | Apply §6.8.2 to each outstanding window on entry. The window type and cause determine closure or completion. |
| 6(b) | 6.9.6b | Return leftover bad publicity credits. |
| 6(c) | 6.9.6c | Declare failure only if Success was never reached and the attacked server still exists. |
| 6(d) | 6.9.6d | Complete both the phase and run. The following checkpoint is outside the run. |

The branch into Movement from initiation describes an ordinary unprotected server correctly. A transition from Encounter can also arrive at a vacant position, as the Hippo witness shows. [Feedback register](UPSTREAM-FEEDBACK.md)

## 11.5 Breach

| Chart step | Governing clause | Check |
|---|---|---|
| 1 | 7.5.1 | Recognise the breach-begin event. |
| 2 | 7.5.2 | For Archives, turning the facedown discards up leaves the whole pile faceup at this step. Later arrivals follow §7.3.2a. |
| 3 | 7.5.3 | For HQ and R&D set the central candidate-selection limit. The chart’s wording can suggest an exact count of accesses. See F-011. |
| 4 | 7.5.4 | Both branches agree. Choose one current candidate if possible. With none, jump to (7). Use §7.3.4 for selection from HQ. |
| 5 | 7.5.5 | Perform the access subject to costs, prohibitions and replacements. |
| 6 | 7.5.6 | Loop back to candidate selection using current eligibility. |
| 7 | 7.5.7 | Recognise breach completion. |

## 11.6 Access

| Chart step | Governing clause | Check |
|---|---|---|
| 1 | 7.2.1 | Begin the access and recognise its associated triggers. Apply the viewing permissions in §7.1.2. |
| 2 | 7.2.2 | One optional mid-access use at this window. Trashing by the basic ability requires eligibility and payment (§7.1.5). |
| 3 | 7.2.3 | Steal an accessible agenda if still applicable. Apply additional steal costs and prohibitions (§7.1). |
| 4 | 7.2.4 | Recognise access completion. A card changing location can end its access early (§7.1). |

For example, accessing an agenda through Pinhole Threading preserves its explicit prohibition on stealing it. This is a card override of the ordinary steal step. The chart and §7.2.3 express the same default.
