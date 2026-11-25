# Card movement and access identity

[Expected trace](EXPECTATIONS.md) · [Model](IdentityAccessMC.tla) · [Configuration](IdentityAccessMC.cfg) · [Receipt](receipt.json) · [Shared contract](../SHARED-CONTRACTS.md#discriminating-checks-for-the-next-joins)

The regression follows the actual admitted board, first defender install and first attacker run in [RemoteVictoryMC](../remote/RemoteVictoryMC.tla). Object 101 is the first physical agenda’s installed incarnation. The actual first access creates access 16 and an entry for object 101 in breach 15. One branch uses the existing remote model’s normal access and steal. The other branches at the real access state and exercises movement and reentry with supplied effect authority.

| Boundary | Checked observation |
|---|---|
| Original access | The ordinary remote observation checks confirm that the attacker can inspect the facedown object. Access 16 binds the live run, breach and object. |
| Ordinary steal | The existing remote transition retires root object 101 and gives the same physical card the public score incarnation 201. Access 16 ends as `Moved` and its history still names 101. This branch stops before the victory checkpoint. |
| Move to HQ | The transfer relation derives hand incarnation 301. The connected board records physical card 1 in HQ; the fixture supplies 301 when representing that hand card for the transfer and install operators. The old current object disappears and its access ends immediately with exactly its own end event. No current look permission survives. |
| Reinstall | The install relations give the same physical card fresh incarnation 401. Its existing-server destination is the same remote. It is facedown and pending at checkpoint j. History keeps the original look and the access record for 101. Object 401 acquires its own look permission only when its access begins. |
| Admit and select | The existing breach operators return access 16 to the same caller and clear its selection. Admission makes only 401 eligible. A fresh selection consumes that offer. The attacker still has no look until the new access begins. |
| Fresh access | The existing access-begin transition attaches access 26 to the same run and breach and records a separate actual access to 401. Its look becomes available. The history for access 16 stays intact. |

`RemoteInventory` checks physical partition across the actual board’s hands, decks, draw set-aside, discard and object table on both paths. The stale reference probe is a pure query. It recreates a pending begin request from the saved frame to test target identity independently of the already-complete flag. It supplies other begin premises. The probe cannot debit a payment, rewrite history or update the board. The checks compare the retained historical observation with the live visibility of this facedown agenda. Other hidden information and active-effect authority need their own evidence.

The agenda has no bounce-and-reinstall effect. The regression supplies the two effects, keeps the remote registered between them, supplies the old access’s end-window and checkpoint completion, and selects the positive root-admission decision at checkpoint j. It calls the existing install, access and breach relations under those premises. It exercises neither a card-authorized compound effect nor a generalized checkpoint dispatcher. The projection stops once the fresh access is attached. Other server types, declines at checkpoint j, repeated reentries, hosted sources and additional costs remain open.

## Reproduction

Start with a scratch directory containing the project and recovered module basenames listed under `input_sha256` in the [receipt](receipt.json). Use the unchanged [recovery snapshot](../../coverage/RECOVERY-ASSESSMENT.md) for the Section modules. The root module extends the current remote model, which imports the existing defender and attacker turn chain. Check the recorded hashes and copy the configuration into that directory. Use the pinned TLC v1.8.0 JAR with digest `fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713`.

~~~sh
java -XX:+UseParallelGC -Xmx768m -Xss16m -cp tla2tools.jar tlc2.TLC \
  -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -dump IdentityAccessMC-states \
  -config IdentityAccessMC.cfg IdentityAccessMC
~~~

| Run | Result |
|---|---|
| Baseline | Exit 0, 118 generated, 116 distinct, zero queued, depth 114. Both terminal observations appear in the dump. Weak fairness of the fixture’s advancement drives either branch to its stop point. |
| Set only `RebindStaleAccess = TRUE` | Exit 12, `BoundAccess` fails at counterexample state 111. The old request opens against 401 once the probe substitutes the new object for the retired 101. The real fresh selection has not yet occurred. |
| Set only `RevealFromPhysicalHistory = TRUE` | Exit 12, `HistoricalVisibility` fails at counterexample state 111. The attacker sees 401 as soon as it reinstalls because the probe transfers the historical observation by physical card. The fresh access has not started. |

TLC emitted inherited lint diagnostics about the `Corp` and `Runner` record labels in the turn and remote modules. The matching record labels are literal strings. The run logs and output hashes are in the receipt.

[Pinned rules v26.03, §§1.12.1–2, 1.12.6, 7.1.7, 7.3.1a, 7.3.4, 7.4.3, 7.4.5–6a and 8.5.16](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)
