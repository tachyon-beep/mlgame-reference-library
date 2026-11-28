# Which programs may the runner trash after using Puffer?

Start with the ordinary four unrestricted memory units, an active MemStrips supplying three virus-only units, and exactly three active programs. Torch costs one MU and is a decoder. Hemorrhage costs one MU and is a virus. Puffer is a killer with printed cost one MU, printed strength two, and one additional MU and one strength for each power counter on it. Only Hemorrhage can use MemStrips. The counters on Puffer are power counters; Hemorrhage’s virus counters have no effect on its MU. Assume the runner controls all these cards and no other ability changes capacity, demand or the counter placement. [Puffer](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/puffer.json) · [MemStrips](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/memstrips.json) · [Torch](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/torch.json) · [Hemorrhage](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/hemorrhage.json)

## Decision sequence

1. Begin at a runner action window with one or more clicks and two power counters on Puffer. This starting position can be reached by placing counters on two earlier actions, with a legal memory assignment after each. The runner may activate Puffer’s printed click ability. On payment, spend one click and process the cost-paid checkpoint. All three programs still fit.
2. Choose whether to place a power counter on Puffer or remove one of its hosted power counters. At two counters both effects are possible. Per §9.11.4g the choice ends an instruction; the checkpoint following that choice still sees two counters. After that checkpoint the chosen instruction becomes imminent. Its resolution changes the actual count. A second click, install payment or encounter is unnecessary.
3. Recalculate both Puffer’s strength and its MU immediately. In the add branch, Puffer now costs four MU and has strength five. The runner has exceeded the restrictions on their MU. At the **next checkpoint, step e**, the runner chooses a legalizing trash set. In the remove branch, Puffer costs two MU and has strength three. Continue with no compulsory trash. [CR §§1.20.1–4, 3.9.3, 5.2.1–2, 9.5, 9.11.4g, 10.3.1e](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| State | Program demand | Numeric unused MU | Can all demands be assigned? |
|---|---:|---:|---|
| Two counters, before the effect | 3 + 1 + 1 = 5 | 7 − 5 = 2 | Yes. Puffer and Torch occupy the four ordinary units. Hemorrhage uses one restricted unit. |
| Remove one counter | 2 + 1 + 1 = 4 | 3 | Yes. A general unit and two restricted units can remain unfilled. |
| Add one counter | 4 + 1 + 1 = 6 | 1 | No. Puffer and Torch alone require five ordinary units. Moving Hemorrhage between eligible sources cannot create a fifth. |

Section 1.20.4a includes unused virus-only MU in calculations that refer directly to unused MU or the memory limit. For example, with two counters, an active Data Folding at the beginning of a later turn could see two unused MU even though no unrestricted unit is free. Section 1.20.4b separately asks whether every installed program unit can be assigned to an eligible source, with no source over capacity. This is an existence test. The runner need not commit to a lasting allocation that could later turn a legal board into an illegal one. [Data Folding](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/data_folding.json)

## The complete repair menu

| Trash set after the third counter | Result |
|---|---|
| Puffer alone | Legal. Torch and Hemorrhage both fit; unused MU becomes five. Puffer and the other departing objects retain their actual movement and cleanup timing. Its hosted power counters are cleared under §§1.13.13 and 10.3.1g. |
| Torch alone | Legal. Puffer occupies all four ordinary units, Hemorrhage occupies one dedicated unit and two MU remain numerically unused. Puffer keeps all three power counters and strength five. |
| Hemorrhage alone or the empty set | Illegal. Puffer and Torch still need five unrestricted units. Removing a virus frees no unit they can use in the best possible assignment. |
| Any pair or all three programs | Superfluous. Every such set contains Puffer or Torch, either of which restores legality alone. MemStrips is hardware and cannot be chosen under the program-memory correction. |

The criterion is inclusion minimality, **not minimum MU lost**. Both singleton repairs must be available, even though one gives up four MU of installed demand and the other gives up just one. Rank the two answers by neither value nor card cost. Installed cards, counters and the runner’s actual choice are public. After the choice, check the identity of the surviving programs and remaining counters. Checking the resulting numeric limit alone would accept losing Hemorrhage improperly.

**Control with two physical Torches.** With both nonunique Torches present, begin instead with one power counter on Puffer. Before placement the nonvirus demand is 2 + 1 + 1 = 4. After placement it is five. The repair menu has three distinct singleton choices: Puffer, first Torch, second Torch. Trashing both Torches together is superfluous. A title-keyed menu would hide a legal physical choice.

**F-012 boundary.** Every conflict above has a restoring set at a positive memory limit. F-012 instead asks what to do when a sole source can be reduced below zero. With a limit of −2 even an empty rig’s total demand of zero is too high under signed arithmetic. The Puffer examples settle neither the treatment of a zero-MU program nor how step e completes when the set of numeric repairs is empty. A whole-game referee must expose its decision in that case. [F-012 and its printed Bad Times/Consume witness](../coverage/UPSTREAM-FEEDBACK.md#f-012--a-memory-reduction-can-leave-no-set-of-programs-that-restores-legality)
