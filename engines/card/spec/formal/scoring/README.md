# Defender advancement and scoring on the admitted board

[Expected trace](EXPECTATIONS.md) · [TLA+ model](DefenderScoreMC.tla) · [Configuration](DefenderScoreMC.cfg) · [Receipt](receipt.json)

The ordinary worked deal carries the real admitted decks through opening draw, then reuses the remote model’s first basic install. Physical agenda 1 enters the unprotected remote as object 101. The fixture gives it a two-advancement requirement and retains its two-point value. The defender spends the remaining two actions on that same installed object.

| Boundary | Checked observation |
|---|---|
| Basic advance | The live click and pool checks gate payment. Actions 2 and 3 each debit one click and one credit. After each cost checkpoint the action moves a distinct marker, 501 or 502, from the fixture’s bank to the live agenda’s hosted advancement ledger, then completes. |
| Defender Action paid window | With zero or one marker, the score offer is empty. The paid window after the last action at §5.6.2a still offers scoring with two markers and zero clicks. The fixture lets the defender select it or pass. |
| Transfer and event | Scoring consumes neither a click nor a credit. Object 101 retires and physical agenda 1 appears faceup as Corp score object 301. The two markers return to the bank and the score event carries the old object, new object, physical card and advancement count of two. |
| Checkpoint and return | The checkpoint derives two Corp points from the score area. The result remains `Playing`. Step h removes the empty remote. The completed checkpoint binds the score’s original window, and the priority option returns to that window’s next Corp reception at §5.6.2a. The following live checkpoint makes that reception ready. |
| Defer | The unscored agenda remains installed with both markers. The defender’s final Discard paid window at §5.6.3b does not permit score. The next attacker paid window at §5.7.1b still does not permit score when the defender actually holds priority. |

Both traces reach the attacker paid window. The defender has three credits and zero clicks after three completed actions. The score path earns two Corp points and the defer path earns zero. Neither reaches victory. The view binds the score to the real turn cursor, priority and paid permission, and the transfer to the live agenda and its two distinct hosted counters. The retained bank and hosted sets partition those counters throughout. The parent model’s card inventory covers the board sequences and object table.

**Bounds.** The fixture uses one ordinary admitted deal and one unprotected remote, with one synthetic agenda requirement and no agenda text, modifiers or alternate counter sources. Its two advancement markers live in a bounded ledger separate from the physical-card table. The surrounding action and priority modules summarize empty cost and priority checkpoints. The score option uses a typed paid-window projection from the live cursor and flow. The return supplies empty reaction work after the completed checkpoint. The score checkpoint checks actual score-area points, empty-remote cleanup, empty ice positions and absence of discard-counter or conversion work. Its other steps use the no-effects fixture premises. It does not exercise a card-triggered reaction, a general checkpoint registry, hosting another card on the agenda, or a winning score.

## Reproduction

Copy the project and recovered module basenames listed under `input_sha256` in the [receipt](receipt.json), plus `DefenderScoreMC.cfg`, into a fresh scratch directory. Use the verified [recovery snapshot](../../coverage/RECOVERY-ASSESSMENT.md) for the Section modules. Check the listed hashes and use TLC v1.8.0 build `bc1b506`.

~~~sh
java -XX:+UseParallelGC -Xmx768m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump DefenderScoreMC-states \
  -config DefenderScoreMC.cfg DefenderScoreMC
~~~

The baseline completed across 123 distinct states with an empty queue and depth 95. A separate scratch configuration with only `IgnoreAdvancement = TRUE` returned exit 12. `ScoreEligibility` fails in state 41 because the newly installed agenda receives a score offer at §5.6.2a with no hosted advancement markers. Both runs emit the inherited lint diagnostics about matching record-label and definition names.

[Pinned rules v26.03, §§1.12, 1.17, 1.18, 4.6, 5.2, 5.6.2a/c, 5.6.3b, 5.7.1b, 8.2.9, 9.2.7 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)
