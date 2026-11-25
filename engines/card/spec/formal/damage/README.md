# Interrupts, damage, and flatline

The first profile starts at the first imminent net damage instruction of a Runner-turn remote encounter. Neural Katana supplies “Do 3 net damage.” A rezzed Tori Hanzō in that remote can replace the net damage with 1 core damage for 2 credits. An installed Feedback Filter can prevent 1 net damage for 3 credits or trash itself to prevent up to 2 core damage. The initial pools let either player pay for their relevant choice. [Neural Katana](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/neural_katana.json) · [Tori Hanzō](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/tori_hanzo.json) · [Feedback Filter](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/feedback_filter.json)

The Runner gets priority first. Either seat can pass, and two consecutive passes close the window. A payment updates credits or trashes the physical hardware, then a checkpoint boundary precedes the interrupt effect and return to the paying seat. Replacement changes the imminent value and damage type before the next menu is offered. The two Feedback Filter abilities consume different costs. In the full chain, a credit payment reduces 3 net to 2, Tori replaces 2 net with 1 core, and the hardware trash reduces 1 core to 0. The hardware reaches the live heap as a fresh object and the zero expected amount produces an omission receipt. [Comprehensive Rules v26.03, §§9.2.9, 9.9 and 10.3.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

The second profile starts during access to Obokata Protocol. With three grip cards, the Runner can decline. With four, the Runner can decline or choose to suffer 4 net damage as the additional steal cost. That cost produces a damage packet with the Runner as the responsible player and resolves a four-card batch that leaves an empty grip. The mutation opens an interrupt window for this cost and offers the Runner Feedback Filter's net prevention. TLC reports the first forbidden menu at state 2. [Obokata Protocol](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/obokata_protocol.json) · [Comprehensive Rules v26.03, §§1.16.1a–b and 10.4.1](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Checked outcomes

| Path | Verified effect |
| --- | --- |
| Two grip, 3 incoming net, both pass | Immediate Corp win with no damage selection, trash batch, or continuation |
| Two grip, 1 net prevented, Corp declines replacement | Both grip objects move in one trash batch and the Runner survives |
| One grip, Tori replaces net, Runner passes | One card moves to the heap and one core counter is minted. The Runner survives |
| Empty grip, Tori replaces net, Runner passes | Immediate Corp win before card movement or counter minting |
| Empty grip, Tori replaces net, Runner pays hardware trash | The hardware moves and the damage packet is omitted. The Runner survives |
| Four grip, Obokata damage cost paid | All four grip objects move together and the Runner survives |

The model invokes recovered §9.9 operators for replacement matching, selection, application, ancestry, and numeric prevention. Recovered §10.4 operators validate the revised packet, start damage, bind the exact randomly selected subset, resolve the atomic trash and core-counter batch, and permit continuation of a surviving instruction. The flatline branch has a terminal self-loop. [Comprehensive Rules v26.03, §§1.7, 9.9 and 10.4](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

## Bounds and reproduction

The six initial states supply the encounter or access, the legal cards and initial credit pools, and the first-imminence ordinal. The local priority driver and cost-checkpoint step cover this fixed interrupt roster. Checkpoint reaction discovery, installation, run or access preparation, later net imminences, and Obokata's agenda transfer are outside this fixture. The single prospective core damage fixes the exercised prevention amount to one. The damage sampler enumerates subsets without assigning probabilities. The fixture has one instruction per branch, at most three interrupt payments and one damage batch, and no simultaneous win claim. The recovered arithmetic and damage checks serve as dependencies. The receipt includes the parsed dependency hashes, log hashes, nine reachability witnesses, and the first mutant violation.

Copy the module, selected configuration, and recovered modules named in the receipt to a clean directory with TLC 1.8.0. Substitute AllowCostPrevention.cfg for the second run.

```sh
java -XX:+UseParallelGC -Xmx512m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump InterruptDamageMC-states \
  -config InterruptDamageMC.cfg InterruptDamageMC
```

| Configuration | Exit | Generated | Distinct | Queued | Depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| InterruptDamageMC | 0 | 231 | 196 | 0 | 15 |
| AllowCostPrevention | 12 | 17 | 17 | 10 | 2 |
