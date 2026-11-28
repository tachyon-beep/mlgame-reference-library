# Run outcome declarations and return

All five paths suspend the same Runner basic run action. They start with an initiated run against an unprotected remote at the Movement paid window. The fixture supplies the paid click, Corp priority, prior installation and rez, and one unspent bad-publicity credit. [CR §§4.6.8e, 6.7–6.9 and 8.5.8](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| At the attacked server | Reaches Success | Breach instruction | Run label |
|---|---|---|---|
| Rezzed Crisium Grid, Runner continues | Yes | Completes | Neither |
| Unrezzed Crisium Grid, Runner continues | Yes | Completes | Successful |
| Spin Doctor remains installed, Runner continues, and rezzed Crisium Grid is at another remote | Yes | Completes | Successful |
| Corp removes the sole installed Spin Doctor during paid priority | No | Skipped | Neither |
| Corp leaves the sole installed Spin Doctor in place and Runner jacks out | No | Skipped | Unsuccessful |

The declaration gate consults current root and rez facts for Crisium Grid. A suppressed declaration emits no successful-run condition, and the run still reaches the rules breach. For the disappearing remote, the Corp pays Spin Doctor's cost by removing that object from the game. The next checkpoint's remote-cleanup stage removes the empty server while the paid window remains open. Spin Doctor's instruction moves one card from Archives into an otherwise empty R&D. Once the paid window closes, the pending server loss starts Run Ends before the jack-out decision. The end-of-run classifier reads the resulting server registry. [Crisium Grid rule change](https://nullsignal.games/players/major-changes/) · [Spin Doctor card data](https://api.netrunnerdb.com/api/docs/printings%2Ffilter_-_distinct_cards) · [CR §§4.6.8e, 6.8.4 and 10.3.1h](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

Every path returns the bad-publicity fund before step 6.9.6c processes the unsuccessful declaration. The RunEnds condition and expiration occur at step 6.9.6d, and the basic action resumes after the post-completion drain. The model uses recovered Section 4 zone and server relations, the Section 10 checkpoint stage, Section 6 run relations, and Section 5 nested-action return and completion. It supplies quiet checkpoint and reaction drains, the Section 7 breach completion receipt, and the local printed-card adapters. Its boundaries are after initiation, with the paid-ability scheduler and access details supplied. [Run state machine](RunOutcomesMC.tla)

## Replay

```sh
python spec/formal/run-outcomes/check_run_outcomes.py /path/to/recovered/spec /path/to/tla2tools.jar
```

TLC build bc1b506 explores 64 generated states and 59 distinct states to depth 13. The model checks both invariants and eventual return under weak fairness. Six scratch mutations check that the model detects using the successful label in place of Success Phase entry, ignoring server loss, dropping Crisium Grid's server scope or rez gate, ending before the window closes, and resuming the parent action before the post-completion drain. The manifest records the recovered sources and tool used for this run. [Replay script](check_run_outcomes.py) · [Input hashes](inputs.sha256)

The normalized card facts come from the English v2 JSON corpus at revision 92d6c9a4194844c77efdc3e1080ca7c76c23592b.

| Card record | Raw SHA-256 |
|---|---|
| [Crisium Grid](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/crisium_grid.json) | `897f91a116017e8f4496e20c0839c37dea1915e1d1fae54eca999b3df364c5ba` |
| [Spin Doctor](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/spin_doctor.json) | `a5690584864f0346b578b0817ef991d2a3d48de0b9501f5e8305723a93f98c3c` |
| [Hedge Fund](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/hedge_fund.json) | `34dbd6013ba498eaa4917792e48ab4400981d2846426f687764935d92ec9b8ce` |
