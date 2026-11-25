# Puffer and restricted memory

The prepared Runner board has Puffer with two power counters, Torch, Hemorrhage with one virus counter, and active MemStrips. Puffer's printed memory and strength are one and two, and each hosted power counter adds one to both. Torch and Hemorrhage each cost one MU. The Runner has four ordinary MU and MemStrips supplies three only for virus programs. Hemorrhage is the sole eligible program. The fixture checks the default four-MU projection and the equivalent four-MU publisher metadata for Ken “Express” Tenma. The earlier installation and power-counter actions are supplied. [Independent expectations](../MEMORY-EXPECTATIONS.md) · [v26.03 §§1.20, 3.9.3 and 10.3.1e](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The Runner spends one click to activate Puffer. The cost-paid checkpoint sees two power counters and a legal assignment. The Runner then chooses place or remove. That choice ends an instruction under §9.11.4g and a separate checkpoint again sees the original count and legal assignment. The following instruction places a fresh power counter or removes a selected hosted one. It changes demand and strength before the next checkpoint reaches step e. No additional click or install payment is due. The action returns through its normal completion and loop step, with one or zero clicks remaining.

| Position | Ordinary demand from Puffer and Torch | All program demand and arithmetic unused MU | Legal assignment |
|---|---:|---|---|
| Before either effect | 4 | 5 used, 2 unused | The ordinary source is full. Hemorrhage uses MemStrips. |
| Place the third counter | 5 | 6 used, 1 unused | No assignment exists. Puffer and Torch require five units from the source of four. |
| Remove a counter | 3 | 4 used, 3 unused | Hemorrhage can use either source. No repair is required. |

At step e the Runner controls both legal singleton repairs. Trashing Puffer places the same physical card faceup in the heap under a fresh incarnation and leaves three power counters awaiting hosted cleanup. The repeated step g check removes those three before the action can return. Trashing Torch leaves all three counters on Puffer and its strength at five. Hemorrhage, its virus counter and MemStrips remain in either case. Trashing only Hemorrhage leaves five ordinary MU demanded. Larger sets that legalize are superfluous because they contain a legal singleton. The positive-capacity board agrees under both the text's one-object removal test and the recovered all-subsets minimum. The separate two-Torch fixture starts with one power counter and reaches a three-option menu, with either physical Torch available separately. [v26.03 §§1.13.13, 3.9.3c and 10.3.1e–g](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The allocation check constructs and validates concrete slot assignments whenever the non-virus demand fits the unrestricted source. The sole eligible virus demand always fits the dedicated source in this bound. The converse follows from each of the non-virus units requiring a distinct ordinary slot. Arithmetic-only legality would allow the 6/7 position without any repair. Reversing the printed plus sign would generate a negative Puffer memory demand and violates the nonnegative demand contract. These are independent negative controls for this positive-capacity position. [F-012's negative-capacity question](../../coverage/UPSTREAM-FEEDBACK.md#f-012--a-memory-reduction-can-leave-no-set-of-programs-that-restores-legality) remains a separate packet.

## Replay

```sh
python spec/formal/restricted-memory/check_restricted_memory.py /path/to/recovered/spec /path/to/tla2tools.jar
```

The SHA-256 manifest binds the new model and configuration, the recovered rule modules, the unchanged local repair and inventory helpers, and TLC build `bc1b506`. The baseline checks eight initial positions, 224 generated states, 192 distinct states, depth 10 and an empty queue. Seven intentionally false invariants witness the two standard repairs, the second Torch, counter removal, the last-click case, the choice checkpoint and the hosted cleanup boundary. Five mutations test arithmetic-only legality, reversed sign, offered supersets, the virus-only trash offer and retention of orphan counters after cleanup.

The pinned English card corpus is revision `92d6c9a4194844c77efdc3e1080ca7c76c23592b`.

| Card | Git blob |
|---|---|
| [Puffer](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/puffer.json) | `fc174d48a728f14a9c4d3d6cbb44548bbc41a1c0` |
| [Torch](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/torch.json) | `01caf54adf56499181c9a2f078d4e023dc496ff5` |
| [Hemorrhage](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/hemorrhage.json) | `a8fd5e27e205e5c911adf1baea9b99ec51c6597f` |
| [MemStrips](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/memstrips.json) | `2c3c2638435764c8fcb912e87e0b7a920132ec40` |
| [Ken “Express” Tenma](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/ken_express_tenma_disappeared_clone.json) | `1dd5a1f97f567d937c2cdadb9ab513453b0d9438` |
