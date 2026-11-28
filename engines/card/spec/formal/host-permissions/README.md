# Hosting permission and install orientation

This directory checks four hosting clauses against the recovered Section 1 and Section 8 relations. The fixtures encode only the parts of each card or instruction needed by the sampled procedure. [Pinned v26.03 rules, §§1.13.5–7 and 8.5.16](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Clause | Model and assertion | Distinguishing observations |
| --- | --- | --- |
| §1.13.5 | [HostRouteMC!RouteAdmission and HostedResult](HostRouteMC.tla) | Glenn Station's own action hosts a card from HQ. A second otherwise identical instruction leaves the next card in HQ. In the counterfactual with the numerical limit removed, both cards arrive on the same host. The two attempts use the updated object map. |
| §1.13.6b | [HostRouteMC!RouteAdmission](HostRouteMC.tla) | Glenn Station accepts an instruction identified by its own ability key. A different ability on the same source and the same ability slot on another source both fail. Glenn Station also fails the separate play-area install destination test. Identical synthetic hosts in the play area isolate the role of the self-hosting ability. The passive host appears in the independent install menu, and the self-hosting host does not appear. |
| §1.13.6c | [MandatoryHostMC!MandatoryAdmission](MandatoryHostMC.tla) | Egret remains in the grip when both pieces of ice are unrezzed. With one installed rezzed piece of ice, it stages and declares exactly that destination. An injected loss of eligibility after staging prevents declaration. The Runner rig is excluded throughout. |
| §1.13.7a | [HostedInstallMC!Orientation](HostedInstallMC.tla) | A Connection with Off-Campus Apartment has the ordinary Runner faceup result. An authorized synthetic Runner install uses an explicit facedown instruction and a generic host. The same synthetic Corp host and asset yield a facedown default and a faceup result when expressly authorized. Checks cover staging, final placement and the installation occurrence. |

`HostAdmission` interprets local fixture declarations, counts direct children of card form, and matches the originating source object and ability slot. The score-area scenario assumes the ability has reached resolution with its cost paid. It runs recovered `DoHost`, which handles the object renewal and keeps these hosted cards uninstalled. The play-area comparison isolates destination permission by running recovered `InstallDestinationAllowed8` against the same location and candidate card under both policy profiles.

The mandatory-host fixture derives eligibility from installed ice and its recovered rez status. It supplies the existence check to `BeginInstall8` and validates each proposed destination against the current map in `DeclareInstallDestination8`. The inter-stage change is a controlled input to distinguish current state from a stale snapshot. The fixture exercises rejection at either boundary and stops upon acceptance or rejection; it does not establish a timing window for derezzing ice between those steps or model failure disposition.

The orientation fixture drives the recovered stages through the installation occurrence. The Corp fixture supplies permission to install the asset hosted, and both explicit orientation fixtures supply special install authority. The fixture assumes payment succeeds and the cost checkpoint drains when required. Its install stages cover the fixture's object movement, face, installation flag and event. Broader timing, costs, payment ledgers, arbitrary ability text, mandatory-host failure disposition and post-placement repair are outside this check.

## Replay

```sh
python spec/formal/host-permissions/check_host_permissions.py /path/to/recovered/spec /path/to/tla2tools.jar
```

The runner checks the recovery modules and TLC jar against [inputs.sha256](inputs.sha256). In its temporary copy of recovered Section1, it applies the parser grouping described by the [descendants source check](../hosting/DESCENDANTS-SCOPE.md). It checks the three baselines, confirms the reachable branches with negated witnesses, and requires each mutated model to violate its named invariant. The mutations remove the capacity check, admit an unrelated install, substitute the ability slot or source, discard an explicit orientation, borrow the ordinary hosting faceup default, skip one of Egret's checks, and reuse the pre-staging snapshot at declaration.
