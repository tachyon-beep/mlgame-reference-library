# Central access, optional steal payment and victory

[Model](CentralStealMC.tla) · [TLC configuration](CentralStealMC.cfg) · [Endpoint report](CentralStealCoverageMC.tla) · [Expected results](expected-endpoints.txt)

The ordinary profile uses a locally adapted synthetic NBN identity and an admitted 45-card defender deck with ten agendas worth 21 points. The deck includes physical Bellona 4 and two copies of Remastered Edition, 5 and 10. Bellona is worth three points and charges five credits as an additional cost to steal. Remastered Edition is worth two points and has no additional steal cost. The model carries these characteristics into admission, access, the steal offer and scoring. Bellona's own cost remains active when its source is the accessed HQ object. The published score-only text of both cards stays outside this attacker-steal path. [Bellona publisher card data](https://nullsignal.games/blog/ss2-08/) · [Remastered Edition publisher card sheets](https://nullsignal.games/wp-content/uploads/2021/03/Downfall_-_US_Letter_Printable_Sheets_3x.pdf)

Starting with empty score areas, the attacker first steals three two-point fixture agendas from legally installed remotes. Those runs use the [unprotected remote model](../remote/README.md). The attacker gains credits with the remaining clicks on those turns. The fourth defender turn draws card 9, spends its three action clicks gaining credits and discards card 9 to keep five in HQ. The fourth attacker turn starts its central run on the live board with six points and fourteen credits. The three earlier score objects and their steal-event records remain in the position.

| Server and actual object outcome | Steal offer | Result |
|---|---|---|
| HQ samples Bellona 4 | Pay five or decline | Paying leaves nine credits, moves Bellona and wins with nine points. Declining leaves fourteen credits and six points. |
| HQ samples Remastered Edition 5 or fixture agenda 7 or 8 | Compulsory steal | The chosen card goes to the public score area and the attacker wins with eight points. |
| HQ samples operation 12 | No steal | The operation stays in HQ. The run and action return, with six points. |
| R&D accesses its current top card, Remastered Edition 10 | Compulsory steal | R&D loses that physical prefix card and the attacker wins with eight points. |

HQ gives the attacker one opaque random request. Its referee resolution covers the five live hand objects. The fourth run's R&D option exposes a deck slot only. It resolves to the actual top card in the ordered deck. Before access the seat projections disclose no selected front or steal cost. During HQ access both seats can inspect the card. During R&D access only the attacker receives that look grant. The defender has no steal menu. After a steal the new score object is face up and its front is public.

The paid branch records a five-credit debit tied to Bellona's current access and object. Its cost checkpoint checks the existing six-point score before the steal starts. The actual score move creates a fresh incarnation of the same physical card, removes the old object and ends its access. The next checkpoint declares victory at §10.3.1c. The suspended action, run and breach remain unfinished at that cutoff. The two nonwinning branches drain the access, breach and run, return to the original action and reach the next attacker-first paid window. [Pinned rules §§1.16–1.17, 4.5, 7.1–7.5 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

**Bound.** The setup decks use a fixed legal deal and synthetic filler plus the two named card records. The corporate scoring abilities, other credit sources, unaffordable Bellona payments, installed central targets, modified access quotas and arbitrary reactions are outside this trace. The checkpoint combines stages with no applicable effects while checking both agenda-victory decisions. HQ support is exhaustive for the live hand, with production randomness and weights outside TLC. Progress assumes weak fairness and stops at an immediate victory or the next paid opportunity after the nonwinning run returns.

## Reproduce

Use the dependencies, JVM and TLC v1.8.0 build `bc1b506` specified by the [central run receipt](../centrals/README.md). Add the recovered `Section9Cards.tla` and the files from this directory. Run in the scratch directory.

~~~sh
set -eu
for module in CentralStealMC CentralStealCoverageMC
do
  java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC \
    -noGenerateSpecTE -workers 2 -seed 1 -fp 0 -config "$module.cfg" "$module" > "$module.log"
done
grep '^"CENTRAL-STEAL ' CentralStealCoverageMC.log | LC_ALL=C sort -u | diff -u expected-endpoints.txt -
~~~

Both runs passed safety and eventual completion from one initial state, with 1,181 generated, 1,168 distinct, depth 572 and an empty queue. The endpoint comparison matched all seven expected outcomes.

**Distinguishing controls.** Apply one change per scratch copy.

- In `StealOffer`, add `"Decline"` to the zero-cost agenda menu. `NoHiddenOptions` fails in state 562 because the compulsory steal can now be refused.
- In `PayBellona`, keep the real board unchanged while retaining the transaction's reported debit. `ActualFinalBoard` fails in state 564 because the reported payment omitted the actual debit.
- In `MoveCentralAgenda`, go directly to stage `"Victory"` instead of `"VictoryCheckpoint"`. `FinaleOutcome` fails in state 564 because the score transfer omitted the terminal checkpoint.
- In `FinalAccessName(viewer)`, substitute `CentralAccessView(Runner)` for every viewer. `NoHiddenOptions` fails in state 561 on the leaked R&D front. These four controls return TLC exit 12.
- In `ChooseSteal`, remove `"Decline"` from the executable choices. TLC still passes safety and progress under the coverage configuration. The endpoint comparison exits 1 because the Bellona refusal trace is absent.

| Checked source | SHA-256 |
|---|---|
| CentralStealMC.tla | `5123659027474bd186bc8eb3d7767b64bf2366dd7bcbd9fc2f897ec70bab6c27` |
| CentralStealMC.cfg | `74dfda15b2bf7af087bc391879dc11aaaebff19d35da30a7b8cb2f269e3c41f8` |
| CentralStealCoverageMC.tla | `955c77331e5a71efbdd06dc66c23bac11a692137c1abed47e75be4b223f30ba9` |
| CentralStealCoverageMC.cfg | `67141f473d5cb00ca5ea3a64e5ed8a7868f3180d0d1bc96ba5d6ec27675253fc` |
| expected-endpoints.txt | `9f7c9d57f6053efe408846502b1994f3f0d290ece1264c7d0029629bd3319094` |
| CentralRunsMC.tla | `63953c4f1f2e183fcb0972f34148b8dd1ca67f68b0e5aa638d41bd14ef7a79c9` |
| Recovered Section9Cards.tla | `3bafa945090cac779d798f7da8f65d92bf15a5961180a2fa4513b4880e9ca0d4` |
