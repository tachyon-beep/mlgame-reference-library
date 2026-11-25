# Drive By announces a facedown target

The §1.15.2a fixture starts after the Runner has paid to play Drive By and before target announcement. PAD Campaign and Ash 2X3ZB9CY occupy distinct slots in one remote root. Both are unrezzed. Zaibatsu Loyalty is already rezzed in a different remote and the Corp has one credit. TLC checks both assignments of the two concealed cards to slots and both choices of target in each assignment. [Comprehensive Rules v26.03, §1.15](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=14) · [Drive By text update](https://nullsignal.games/wp-content/uploads/2022/12/Null-Signal-Games-Netrunner-Card-Text-Updates-v22.12.pdf) · [Zaibatsu Loyalty text update](https://fra1.digitaloceanspaces.com/access-nullsignal-games/CompRules/Netrunner_Card_Text_Updates_v24.02.pdf)

The recovered `DoAnnounce` stores one exact object ID as the instruction becomes imminent. The public target designation includes the object's zone, server, root slot and facedown status. Both installed rows retain their IDs, locations and faces. The fixture derives identity and kind visibility from recovered `MayLook`. Swapping the hidden fronts leaves the Runner's view unchanged while changing the Corp's view. The public target designation stays tied to the chosen slot in both assignments.

The Corp may pay one credit using `DoSpendCredits` and prevent the expose. The target stays unrezzed in its original slot and Drive By's dependent trash fails. If the Corp declines, `DoReveal` gives both seats access to the chosen front without turning it faceup or moving it. Drive By then trashes that card to Archives with a fresh object ID. The other card retains its original state in both branches. The archived publisher FAQ also confirms the prevented outcome. [Fantasy Flight FAQ v3.1, p. 18](https://images-cdn.fantasyflightgames.com/filer_public/95/7a/957a59a2-5fe6-4961-96fa-47560f337346/adn_faq_v31.pdf#page=18)

This adapter supplies the card sequence and the choice to pay or decline. Its checkpoints are quiet. The initial play costs, Zaibatsu's optional rez and self-trash payment, and the remainder of the play procedure are outside this model.

## Replay

```sh
./replay.sh /path/to/recovered/spec /path/to/tla2tools.jar
```

The script stages the model, checks the dependency hashes and applies a parser compatibility normalization to recovered `Section1.tla`. It saves full TLC logs in the printed temporary directory and checks for a named invariant failure for each control.

| Run | Generated | Distinct | Queued | Depth | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Baseline | 42 | 34 | 0 | 6 | All three invariants and termination pass |
| Early disclosure | 3 | 3 | 1 | 2 | `Audience` fails at imminence when announcement grants both seats a view of the front |
| Move at announcement | 3 | 3 | 1 | 2 | `AnnouncementFrame` fails when announcement changes the chosen root position |
| Trash after prevention | 23 | 23 | 7 | 5 | `Outcome` fails when Drive By trashes the target after prevention |
