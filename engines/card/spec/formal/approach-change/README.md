# Changing the ice during Approach

The same prepared position supports both branches of §§6.2.7a–b. Rezzed Pop-up Window protects R&D. The Corp has Eli 1.0 in HQ, three credits, and a scored Project Yagi-Uda with one agenda counter. A separate unrezzed Wraparound protects HQ. The Runner has an installed Clone Chip, a Parasite in the heap, and two credits. The model begins at the Runner's basic run action and emits one approach event for Pop-up Window. Prior admission, installation, rez and scoring are supplied. [v26.03 §§6.1, 6.2 and 6.9](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Paid choice in §6.9.2b | Board and current phase | First following choice or condition |
|---|---|---|
| The Corp spends the Yagi-Uda counter | Pop-up goes to HQ and unrezzed Eli takes the same protecting position. Both zone changes use fresh object IDs. Approach retains its phase ID, position and paid window. | The Runner may jack out immediately as directed by the ability. If the Runner continues, the Corp can pay three to rez only the incoming ice when it has priority. |
| The Runner trashes Clone Chip and installs Parasite | The Runner pays Parasite's two-credit install cost. The rezzed strength-zero host is trashed faceup. Hosted cleanup trashes Parasite and retains the vacant position while the Runner occupies it. | The old paid window finishes with an empty ice rez menu. The approach-end checkpoint completes before Movement. No piece of ice is passed or encountered, and leaving the vacancy removes it. |
| Both players pass on the original board | The approach completes with rezzed Pop-up still in place. | The encounter begins and its printed reaction gains the Corp a credit. |

The swap meets the incoming install and outgoing uninstall conditions at the next checkpoint. It emits no second `ApproachIce` event. It uses the exact occupied slot and no normal install procedure or install cost. The Runner sees the incoming ice facedown until the Corp rezzes it. If it remains unrezzed, Movement passes the new occupant without an encounter. If the Corp rezzes it, the same approach leads to its encounter. The Runner retains the option to use Clone Chip after Eli is rezzed. A new Parasite with no virus counters leaves Eli at strength four, so the paid window and approach can complete without an uninstall. [v26.03 §§6.2.7b, 6.4.3–4 and 8.8.4b](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Archived Yagi-Uda ruling](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/project_yagi_uda.json)

The model derives the ordinary ice rez target from the current slot occupant each time priority resumes within the same approach window. The Runner has no rez authority, and the Corp has no normal rez choice for unrezzed Wraparound in the other server. The Parasite path binds the host departure, repeated hosted-obligation check, position retention and release. It retains the distinction between a pending phase transition and a committed Movement phase. The recovered checkpoint trash relation uses text card labels and its own discard location marker. The fixture projects those inputs and verifies its output before restoring the live physical card ID and normalized discard location. [v26.03 §§6.1.3d, 6.2.4 and 10.3.1g–i](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The terminal model boundaries are encounter paid priority, the later Movement paid-window entry, and Run Ends entry after jack-out. The model uses quiet checkpoint inputs apart from the named effects. The §6.2.7a case is an actual uninstall by trash. Moving an installed ice to another protecting position during Approach remains outside this fixture.

## Replay and provenance

```sh
python spec/formal/approach-change/check_approach_change.py /path/to/recovered/spec /path/to/tla2tools.jar
```

The manifest binds the new model, frozen draw batch utilities and the preceding ice movement run harness, recovered rules, and TLC with SHA-256. TLC build `bc1b506` checks 69 states generated, 55 distinct, depth 27. Six intentional invariant failures witness rez, decline-rez, uninstall, immediate jack-out, no change, and nonlethal Parasite. Four scratch mutations check that a stale rez target, a fabricated approach trigger, early movement, and extending the Corp's rez option to the Runner are each detected.

The card input is the pinned English publisher revision `92d6c9a4194844c77efdc3e1080ca7c76c23592b`. The archived Yagi-Uda answer is attributed to the 2019 release notes and has its verification flag unset in the corpus. The model's primary authority comes from the current rules and printed card text.

| Card or ruling | Git blob |
|---|---|
| [Project Yagi-Uda](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/project_yagi_uda.json) | `af707d4cf0546a3861b2bc6451d10175d9a5f52d` |
| [Yagi-Uda ruling](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/rulings/project_yagi_uda.json) | `0ee76cedb86150e5ac5141abcfce4f1519912405` |
| [Clone Chip](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/clone_chip.json) | `153bec87577edbb3d39bc5f358cf17650d4254ef` |
| [Parasite](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/parasite.json) | `68baef98bffcef5693b1050b29ce9ebccbf5272c` |
| [Pop-up Window](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/pop_up_window.json) | `a0527bf393e838104cd909212e0a2f754f24e930` |
| [Eli 1.0](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/eli_1_0.json) | `cde30467b7e43c96829ab1d6dfee0cbfbe5ac8ee` |
| [Wraparound](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/wraparound.json) | `5719b9cb8c4cf5410e407411293ad77777d9d4b8` |
