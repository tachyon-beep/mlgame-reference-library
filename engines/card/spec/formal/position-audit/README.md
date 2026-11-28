# Run positions and vacancies

[positions.csv](positions.csv) cites the prepared states, accepted and rejected transitions, and invariants behind 20 previously family-only rows of §6.2. Read the source ranges against the files identified in the [recovery manifest](../recovery-audit/source.sha256). In particular, §6.2.2e has a wrong-server rejection only. The fixture supplies its remembered gap. It never resolves Mutate.

Three family-only rows need a distinguishing case before attributing a concrete result to them.

| Clause | Missing comparison |
|---|---|
| 6.2.1a | Put one installed ice on a host and a second ice protecting that host's server. Verify that only the second has a protecting position. Chapter 6 accepts the protecting set supplied by its caller. |
| 6.2.2d | Compare both ends, every internal gap and an out-of-range gap under the *same* any-position permission. Section6.tla lines 135–145 define placement modes. The assertions for the separate outermost, innermost and directly-inward permissions do not exercise this mode. |
| 6.2.6a | Add outer ice after the Runner has already reached the original outer position. Continue the run and check which ice is passed or approached. The insertion in Section6MC.tla lines 92–95 is inward. |

## Which checkpoint relation applies

Section6.tla lines 183–191 use the individual slot reservation to decide which vacancies survive step i. Section10.tla lines 441–451 inspect pending ice installations to identify the protected **server**. Consider two vacant positions at that server, only one reserved, and a third vacancy at a different server. With the Runner elsewhere, the Chapter 6 helper drops the unreserved sibling. The Chapter 10 checkpoint preserves both siblings and removes the third vacancy. Section10MC.tla lines 290–303 and 338–340 supply the checkpoint fixture and assertions. The clean rule uses the Chapter 10 result. A theorem about the Chapter 6 helper alone needs an explicit restriction on its application during installation. [Clean run rule](../../rules/RUNS.md#track-positions-when-the-ice-changes-62)

Section6.tla lines 192–200 distinguish a vacancy already retained at a checkpoint from one that arose since that checkpoint. Section6MC.tla lines 129–142 exercise departure in both cases. A proof about cleanup at step i answers a different question from a proof about immediate release upon departure.

## Question for editorial judgment

A retained inner vacancy can make the Chapter 4 count of inward *ice* disagree with the Chapter 6 count of inward *positions* when comparing ice across servers. Both calculations can be checked on one board. Choosing which wording should govern a future cross-server comparison requires editorial judgment. The existing review identifies a reachable vacancy but leaves open whether any printed effect can query the competing ranks during that interval. [F-023 board, timing and card search](../objects/ICE-POSITION-REVIEW.md)

The [placement check](../position-proof/README.md#choosing-the-gap-for-installation) subsequently exercised hosted ice and all gaps on rows of zero to four ice. The [Drafter comparison](../position-install/README.md) exercised the remaining outward-install case, the two vacancies at the destination server, and the continuation into Success.

The [chapter 6 ledger](run-clauses.csv) records the other 56 clauses that previously cited only a recovered family. Two bounded comparisons subsequently supplied missing inputs. The [server announcement](../run-announcement/README.md) derives a live server tax, its debit and the affordable menu. The [run outcome comparison](../run-outcomes/README.md) follows the loss of the last card in a remote and distinguishes suppression of success from an ordinary unsuccessful run.
