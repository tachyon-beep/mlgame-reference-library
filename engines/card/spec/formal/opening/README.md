# Opening draw phase verification

[Play the phase](../../rules/OPENING-DRAW.md) · [TLA+ model](OpeningDrawMC.tla) · [Recovered draw comparison](DrawOracle.tla) · [Clause proof map](../clause-proof-map.csv)

The model starts at equipment admission and calls the setup transitions. At handoff the existing board and turn cursor become the inputs to §5.6.1a. The defender's deck order after any mulligan determines the mandatory draw. The phase ends at §5.6.2a or at a terminal draw. Earlier agenda, damage or card-specific wins are outside these fixture positions.

| Boundary | What was exercised |
|---|---|
| Allotment and priority | Three clicks remain available after the free draw. Each paid-window reception has a checkpoint boundary. Both seats can pass or exercise a supplied paid ability. The active seat opens, the acting seat receives priority again after using an option, and two consecutive passes close. The recovered site and rez-permission checks distinguish asset, upgrade, ice, agenda and acting seat. The admitted boards have no installed defender target for a rez or score. |
| Refill and formal beginning | The test identities can each spend one hosted credit during the window. A defender source starts with two, refills after spending to two, and stays at two after passing. The attacker source stays spent if used. Both pools reflect their actual transactions. The cursor emits one turn-begin event. In the effects fixture the defender's mandatory instruction and then the attacker's mandatory instruction finish before any mandatory card is set aside. |
| Successful draw | The recovered §8 count, prefix and set-aside transfer checks consume the actual deck order. The hand stays unchanged at the checkpoint. The recovered hand-transfer relation accepts the surviving physical cards after reactions. For an ordinary one-card draw, the resulting deck and hand also satisfy the recovered §5 mandatory-draw projection. |
| Modified draw | A synthetic modifier increases one required card to two. At the draw reaction either card can go to the bottom. The other goes to hand. With the fixed 45-card deal these are cards 6 and 7. Both branches finish with six in hand and 39 in deck. |
| Last card and shortage | The defender's fixture turn-begin instruction moves a counted prefix of the same deck into discard, leaving one or zero cards. Requiring one of one succeeds and play continues into Action with an empty deck. Requiring one of zero awards the attacker the game with no movement. Requiring two of one leaves the last card set aside in the reference trace and the original five-card hand intact. No draw checkpoint or bottoming choice follows either shortage. |

**First recovered divergence.** With two required and one available, Section8's DrawDeckoutWinner8 agrees on the attacker win. BeginDrawBatch8 rejects the candidate normal move into its Checkpoint frame. It supplies no terminal object position. Our model applies partial performance at §8.4.5a, preserves the available physical card in set-aside and stops there. A passing comparison records this precise difference. The independent one-card archived fixture was rerun as a control. The proof map retains the known limit on §8.4.5a. [Historical draw probe](../../coverage/recovery-draw/RecoveryDraw.tla) · [Textual derivation](../../coverage/RECOVERY-ASSESSMENT.md)

## Bounds and reproduction

The worked-deal configuration has 13 initial states. Eight are the unmodified ordinary, directive and secret-reverse setup assignments. Five add test instructions to the two synthetic ordinary identities. For the test positions each seat may spend one hosted credit once to gain one pool credit. At formal turn begin each gains one pool credit, and the defender also moves the specified prefix to discard in the shortage and exact-draw fixtures. These instructions construct reachable test states from the admitted 45-card decks. They are fixture card text. No published identity is assigned these abilities. The second configuration exercises ordinary setup with independent forward and reversed shuffles and replacement shuffles, and every keep/redraw combination.

Checkpoints and cost payment are summarized at the named boundaries. The turn-begin fixture represents one mandatory instruction per seat in resolution order. Full nested priority, additional card text, arbitrary checkpoint actions, phase-end triggers, scoring transactions and opponent API noninterference remain separate obligations. Fairness requires eventual execution of a continuously enabled step. The synthetic paid options are each usable once, so these finite runs establish progress under that assumption.

Use the six recovered modules and tool digest in the [setup receipt](../setup/README.md). Add Section6, Section7 and Section8 from the same verified recovery. For the archived probe also include Section8MC, RecoveryDraw.tla and RecoveryDraw.cfg. Copy the setup and opening TLA+ files and configurations into the same scratch directory. The additional recovered SHA-256 digests are below.

| Module | SHA-256 |
|---|---|
| Section6 | 8be4d5d160c7f87bd842ac1e88e32aeea706c8618a08f89ad0e0fb77da5ce1c9 |
| Section7 | 456cf0218f17d109d8e9a66c431b6a02bcfa10f4be169c88d77932a3abbbacbd |
| Section8 | ebcd5d1cced2f85f7eae42c18da84c0f61e58d6c3af1d0c9c25566c3efd28021 |
| Section8MC | 7a36f0ba6cebdce61ea59edf00c666f29c09a966592472f77e83e3bedd977b29 |

~~~sh
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC -workers 2 -seed 1 -fp 0 -config OpeningDrawMC.cfg OpeningDrawMC
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC -workers 2 -seed 1 -fp 0 -config OpeningDeals.cfg OpeningDrawMC
java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC -workers 1 -seed 1 -fp 0 -config RecoveryDraw.cfg RecoveryDraw
~~~

| Configuration | Generated | Distinct | Depth | Result |
|---|---:|---:|---:|---|
| OpeningDrawMC | 658 | 620 | 36 | Safety and eventual Action or terminal draw passed |
| OpeningDeals | 638 | 602 | 25 | Safety and eventual Action passed on all ordinary deals in the bound |
| RecoveryDraw | 2 | 1 | 1 | Positive transfer and shortage rejection passed |

**Negative controls.** In a scratch copy preserve the previous pass flag when resolving a paid option instead of clearing it. PaidOrder fails at depth 19 when the attacker's intervening ability should have restored the defender's opportunity. In a second copy empty the set-aside group on shortage while removing the available prefix from the deck. Inventory fails at depth 23 on the missing physical card. Both controls used OpeningDrawMC.cfg.
