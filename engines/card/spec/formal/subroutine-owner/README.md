# Subroutine ownership (§9.8.1)

`SubroutineAdmission98` receives a normalized definition, its proposed owning object ID, and the current object map. It applies the recovered `SubroutineDefinitionValid98`, which calls `AbilityTextValid93` and ties the syntax and activity source to the proposed owner. It then checks the owner's current kind with `SubroutineOwnerKindValid`. The records for retired incarnations belong in history outside the current object map. [Admission relation](SubroutineAdmission.tla) · [Comprehensive Rules v26.03, §9.8.1](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

| Fixture case | Expected admission |
| --- | --- |
| Printed first subroutine on rezzed Tithe | Admitted |
| Sub Boost mounted on Tithe as a condition counter | The gained subroutine is admitted on Tithe. The grantor supplies the static ability. |
| A syntactically valid subroutine assigned to The Supplier | Rejected. The current owner is a resource. |
| The supplied owner row reports asset while the definition still reports ice | Rejected |
| The old Tithe owner is absent from the current map | Rejected |
| The same Tithe card returns with a fresh object ID while the definition retains the old one | Rejected |
| The caller proposes the Sub Boost counter as owner of the granted subroutine | Rejected |
| The subroutine symbol is missing or the definition also has a paid prefix | Rejected |

The fixture uses normalized inputs for the printed Tithe definition and Sub Boost grant. It independently checks that the prepared grant passes the recovered grant-validity relation with the current ice and condition counter. The component checks a candidate definition before admission. Parsing raw text, proving the definition came from a particular card or authorized grant, installing or rezzing the owner, deciding activity, and creating encounter occurrences remain separate integration obligations. [Bounded model](SubroutineAdmissionMC.tla) · [Pinned Tithe](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/tithe.json) · [Pinned Sub Boost](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/sub_boost.json)

TLC 1.8.0 checked all nine cases with 18 generated states, zero queued, and depth one. Each mutation failed `AdmissionMatchesOwner`. Syntax-only validation admits the non-ice owner. Checking syntax and live kind without tying the definition to the current object admits the stale definition on the new incarnation. To reproduce, copy the recovered modules named in [receipt.json](receipt.json), both local modules, and the three configurations into a scratch directory. Run the receipt command once per configuration.
