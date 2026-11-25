# Agenda steal and reaction recognition

At the last checkpoint before the steal, the accessed Offworld Office remains in HQ and the active Corp identity Poétrï Luxury Brands has no pending instance. The Runner then steals the agenda at step 7.2.3. The transfer retires the HQ incarnation, creates a faceup score-area incarnation for the same physical card, ends access to the old incarnation, and records the steal. The post-transfer checkpoint recognizes one optional Corp instance of Poétrï's install ability against that occurrence. The fixture retains Palisade in HQ as a legal non-agenda card for the ability. [CR §§1.17.7, 7.2.3, 7.3.1a and 10.3.1](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf) · [Poétrï publisher preview](https://nullsignal.games/blog/previewing-elevations-most-fashionable-corporation/)

| Runner points before the steal | After the transfer | Checkpoint outcome |
|---|---|---|
| 4 | 6, one pending ability at recognition | Cleanup completes and the reaction window opens with Poétrï pending. |
| 5 | 7, one pending ability at recognition | The agenda-point check ends the game for the Runner before the window opens. |

The model joins Section 7 steal authorization and access termination, Section 8 transfer, Section 9 conditional registration, and Section 10 checkpoint recognition, victory, and window opening. The typed occurrence carries the committed steal event and its post-transfer object snapshot. The fixture supplies prior access, costs, other quiet cleanup-stage effects, and a local normalization of the printed trigger. The witness ends at window opening or game end, before priority or any install. [State machine](StealTriggerMC.tla)

## Replay

```sh
python spec/formal/steal-trigger/check_steal_trigger.py /path/to/recovered/spec /path/to/tla2tools.jar
```

TLC build bc1b506 explores 52 states generated and 46 distinct to depth 28 with eventual arrival at either boundary under weak fairness. Three scratch mutations check premature registration, relabeling the completed steal as scoring, and omitting the stolen agenda's points from the victory check. [Input hashes](inputs.sha256) · [Replay script](check_steal_trigger.py)

The normalized card facts come from the English v2 JSON corpus at revision 92d6c9a4194844c77efdc3e1080ca7c76c23592b.

| Card record | Raw SHA-256 |
|---|---|
| [Poétrï Luxury Brands](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/poetri_luxury_brands_all_the_rage.json) | `86ba04d8f4e4297adc2c8338f8fb5192de628cc1b8bdbcf4e99c7eaaf1a79d56` |
| [Offworld Office](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/offworld_office.json) | `82de599e1879ad4eb7d7a08d8d868d26e6084f2722ee99cdc29c4198d7c8dca9` |
| [Send a Message](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/send_a_message.json) | `3b2e474c74b2b4287cccc531fc6fc6e208aabada51c4e949ade66c10697e4739` |
| [Palisade](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/palisade.json) | `dc7c8169cfb8ed44f00a06a887286d95bae37568df75f75286b219ec9535309f` |
