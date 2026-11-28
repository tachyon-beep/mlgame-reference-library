# Preserve vacant ice positions through an installation

The Corp declares a new outermost position for Ice Wall at R&D, which starts with two pieces of ice. The three no-run branches trash the inner ice, the outer ice, or both during §8.5.16c. A fourth branch starts in an encounter with the outer ice, Drafter, and trashes both old ice as in the §6.2.6a example. All branches start with an unrelated vacancy at HQ. [Comprehensive Rules v26.03, §§6.2.6a and 8.5.16](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=43)

The model uses the recovered §8 installation relations for staging, destination and position declaration, like-card trash completion, the cost barrier, placement, and the Installed event. The trash move gives each discarded card a fresh object ID and vacates its position through `VacatePosition6`. `InstallPendingProjection8` supplies the destination to `CheckpointPositionCleanup103` at the checkpoints after trashing and after paying the inherent install cost. Both checkpoints preserve the declared position and the unreserved vacancies at R&D. The first removes the HQ vacancy. Remaining installed ice determines the cost, so removing one ice costs one credit and removing both costs zero. Placement occupies the declared position without changing its ID. [Comprehensive Rules v26.03, §§8.5.16 and 10.3](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=59) · [Checkpoint procedure](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=89)

Once the installation completes, the checkpoint removes the unreserved R&D vacancies. In the Drafter branch it retains the Runner’s former outer position because the Runner still occupies it. The recovered redirect and Movement relations carry the Runner inward from that vacancy, release the departed position, record no Pass Ice event for the empty position, and emit Approach Server. The newly installed Ice Wall remains in the only surviving position, outward of the Runner.

The shortcut control substitutes the recovered `PositionCleanup6` at the same checkpoint with the same incoming board. It preserves the reserved position but removes an unreserved R&D vacancy before the installation proceeds. `SlotsConserved` detects the lost position at the first checkpoint.

## Bounds

The fixture starts with an already-authorized single Corp install from HQ and an already-rezzed Drafter. The encounter branch starts during its second subroutine. It supplies authorization, the trash and credit-transfer receipts, and completed checkpoint and reaction work around the recovered §10.3.1i action. The checker executes the position cleanup relation and its checkpoint cursor advance. The fixture does not resolve Drafter’s card text, open and drain full checkpoints, execute paid windows, cover hosting or prevention, or continue through the Success Phase. It directly checks the inward movement and Approach Server transition. The only placement choice is outermost on R&D.

## Replay

```sh
./replay.sh /path/to/recovered/spec /path/to/tla2tools.jar
```

The script checks the recovered dependency hashes, runs both configurations, and leaves complete logs in the printed temporary directory. The baseline checked 43 distinct states to depth 16 and verified termination across all branches. The shortcut failed `SlotsConserved` at the state immediately after the first position checkpoint, at depth 5.
