# Card types in v26.03

The 82 numbered clauses and lettered subclauses below cover printed characteristics, effective characteristics and the actions each type permits. The recovered Section3 operators mostly check a local result, such as a legal destination or an eligible trash target. A caller still has to establish the actual game state, resolve costs and commit movement. The named checks below describe source inspection. [Publisher rules, pp. 25–30](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf#page=25) · [Recovered source inventory](RECOVERY-ASSESSMENT.md) · [Pinned card corpus](https://github.com/Null-Signal-Games/netrunner-cards-json/tree/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards)

| Clause | Consequence for the referee |
|---|---|
| 3.1.1 | At game start each side has exactly one active identity in play. `StartingIdentitiesValid` checks this initial count and ownership. Applying it after every action would incorrectly impose a lifetime cap. |
| 3.1.1a | Select one face of a double-sided identity. Only the face showing can be active. The front supplies minimum deck size and influence limit when building the deck. `IdentityFaceActive` and `IdentityDeckValues` take separate face and context inputs. |
| 3.1.1b | The starting identity occupies the play area without an install event. `IdentityObjectValid` rejects an installed identity. |
| 3.1.2 | Validate these two deckbuilding slots on identity metadata. A face flip during play does not require revalidating the deck. |
| 3.1.3 | Start the Runner’s link calculation with the identity’s base link, including a printed zero. `BaseLinkMetadataValid` excludes a Corp identity and `LinkValue` adds evaluated installed contributions. |
| 3.1.4 | Use the Corp identity as the marker for HQ. `IdentityServerMarker` maps that object in play to HQ. The marker does not become a card in the Corp’s hand. |
| 3.2.1 | Install an agenda in a remote root. There is one shared agenda-or-asset slot. `AgendaInstallTypeLocation` checks the destination and `AgendaAssetRootLimit` checks the completed root after any required trash. |
| 3.2.2 | Validate advancement requirements and agenda points as agenda characteristics. When an effect turns another card into an agenda, use its current characteristics to evaluate its contribution. |
| 3.2.2a | Compare advancement counters to the effective requirement. `AdvancementThresholdMet` accepts three against three and rejects two against three. Permission and timing to score are separate checks. |
| 3.2.2b | Add the effective points to the score of the player whose score area contains the agenda. `AgendaPointsInScoreArea` contributes zero for the same object in a remote. |
| 3.2.3 | No rez action exists for an agenda. By default its text is inactive while installed, active in the Corp’s score area and inactive in the Runner’s. `AgendaAbilityActive` allows the specified Runner-score exception. |
| 3.2.3a | A faceup installed agenda is neither rezzed nor unrezzed. Distinguish an agenda whose own text directs faceup installation from an ordinary agenda turned faceup by another ability. Only the former gets the printed-install activity exception. |
| 3.2.3b | Evaluate a score or steal restriction even when the agenda’s other text is inactive. `AgendaAbilityActive` accepts the exception as an input. The caller must evaluate its text and conditions. |
| 3.2.4 | An installed agenda is advanceable regardless of current advancement count. `AgendaAdvanceable` supplies eligibility. The basic action still requires its cost. |
| 3.3.1 | An asset needs a remote root and shares the agenda slot. Upgrades in the same remote do not consume that slot. `AssetInstallTypeLocation` and `AgendaAssetRootLimit` enforce the two conditions separately. |
| 3.3.2 | Install the asset facedown, unrezzed and normally inactive. `AssetRezStep` requires the installed object, Corp permission, an eligible paid window and completed costs before flipping it up and rezzing it. |
| 3.3.3 | Accessing an asset can offer the basic paid trash, including on an access from HQ. `AccessTrashCostOpportunity` excludes Archives and distinguishes zero from absent. Window selection, affordability and trash resolution follow §7.1.5. |
| 3.3.4 | Include Lady Liberty in both the asset slot and the region count. `LadyLibertyRegionDeclaration` checks its name, printed region subtype and limit declaration. |
| 3.4.1 | Normalize “ice” and “piece of ice” to the same card type, as in `IceTermRefersToType`. |
| 3.4.2 | In a standard Corp install, designate a protecting position for ice. Root cards and the ice protecting the same server belong to different locations. `IceInstallTypeLocation` checks the destination. |
| 3.4.2a | Display protecting ice horizontally with the outermost furthest away. `IceProtectionLayout` represents the ordered positions from innermost to outermost. |
| 3.4.2b | If the protecting order is [A, B], a standard install of C yields [A, B, C]. `StandardIceInsertion` also rejects reusing an existing object ID. |
| 3.4.3 | Standard ice installation leaves the card facedown, unrezzed and inactive. Pay the applicable rez cost to change that status when permission exists. |
| 3.4.3a | While approaching the outer of two unrezzed Ice Walls, only that copy has the standard ice rez opportunity. `StandardIceRezStep` compares the object ID and step 6.9.2b. See F-009 for the chart wording. |
| 3.4.4 | Supply the encountered ice’s current strength to the icebreaker interface check. A breaker equal to the ice’s strength passes this comparison. |
| 3.4.4a | For Devil Charm used against Archangel during a Gang Sign encounter outside a run, bind the run-length ice reduction to this encounter. `IceRunStrengthScope` and `StrengthScopeAlive` prevent a later encounter from reviving it. |
| 3.4.5 | Offer the basic trash choice on an actual access to ice with a trash cost. For example, Chrysalis has trash cost 1. An ice with no trash value never qualifies through this choice. |
| 3.4.5a | Encountering installed Chrysalis alone grants no basic trash choice. When accessing it from HQ, evaluate the encounter it can cause and the access it arose from separately. `IceNormalAccessInstallationGate` describes ordinary access eligibility only. |
| 3.4.6 | When two other ice still protect the destination at cost calculation, the new ice has inherent install cost 2. `IceInstallCreditCost` uses the length of the supplied order. Account for installation trash before evaluating that order (§8.5.16). |
| 3.4.7 | Attach subroutine instances only to ice. `SubroutineOwnerKindValid` allows an empty sequence on any type. The ability that grants a subroutine can originate on a different card. |
| 3.5.1 | The Corp plays operations. Activate the faceup operation at §8.6.7c, resolve its abilities, then trash the ordinary resolved source. `PlayedResolutionTrashDue` checks source form, location, hosting and retention. |
| 3.5.1a | A condition operation may install itself as a condition counter through its own conversion. `ConditionOperationSelfInstallGate` rejects generic install effects and `ConditionCounterPost` tracks the physical card in its new form. |
| 3.5.1b | An operation current survives its resolution. Another current played by either side, or a Runner steal, ends its retention. `OperationCurrentExpires` excludes the source’s own play, and checkpoint step b handles trashing. |
| 3.5.1c | A lockdown expires when the Corp’s next turn begins. `LockdownExpires` checks the turn identity and actor. `RetentionCheckpointStep` puts cleanup at §10.3.1b before triggering pending turn-begins abilities. |
| 3.5.2 | Only the Corp’s operations have play costs. `CorpHasPlayCost` supplies the type check. Resolve and pay the credit amount within §8.6. |
| 3.5.3 | Accessing Hatchet Job in HQ permits payment of its trash cost of zero. The same card in Archives fails the discard-zone gate. Many operations lack a trash cost altogether. |
| 3.6.1 | A normal upgrade may go in a central or remote root. Of the installed card types, only upgrades qualify for a central root. `UpgradeInstallTypeLocation` and `CentralRootCardTypeValid` express both directions. |
| 3.6.2 | Several upgrades can coexist even in a single central root. `StandardUpgradeCountAllowed` accepts a natural count of any size. Check region, uniqueness and individual card restrictions independently. |
| 3.6.3 | Install upgrades facedown and unrezzed. `UpgradeRezStep` takes paid-window, payment and permission inputs for the Corp to rez the installed upgrade. |
| 3.6.4 | Offer basic paid trash when accessing an upgrade with a payable trash cost. For a root upgrade at Archives its zone is Play, so the Corp-discard exclusion does not apply. |
| 3.6.5 | Track region occupancy per server root, including cards being installed there. Installation and move/swap use different remedies below. |
| 3.6.5a | Validate the limit-one declaration on printed regions. `RegionPrintedDeclarationValid` keys on the subtype, which also covers Lady Liberty. |
| 3.6.5b | Include installed and installing non-ice regions in the same root. Exclude an upgrade in the Corp’s hand and protecting ice. `RegionRootLimit` unions both object-ID sets so the same pending object counts once. |
| 3.6.5c | An unrezzed region occupies the slot. `InstalledRootRegions` tests location and subtype without an activity check. Keep that identity private from the Runner where appropriate. |
| 3.6.5d | Installing a new region into an occupied region slot requires trashing the incumbent. `RegionRequiredOldTrash` identifies the old object and `RegionReplacementTrashSatisfied` requires an actual trash. |
| 3.6.5e | A move or swap that would leave two regions in one root is illegal. Swapping the sole regions of two servers may satisfy the region rule in both. `RegionMoveSwapGate` relies on the caller listing every affected server. |
| 3.7.1 | The Runner plays events. After full resolution an ordinary event goes to the heap. `EventPlayTypeAllowed`, `PlayedCardActive` and the shared cleanup gate handle the local lifecycle. |
| 3.7.1a | On the Lam may become an installed condition counter on a resource through its own ability. `ConditionEventSelfInstallGate` excludes installing the event through a generic install instruction. |
| 3.7.1b | Another current play or a Corp score expires an event current, with trash at the next checkpoint. `EventCurrentExpires` deliberately checks a score. A Runner steal expires an operation current instead. |
| 3.7.2 | Only Runner events have a play cost. `RunnerHasPlayCost` checks type while the actual payment and play permission come from §8.6. |
| 3.8.1 | “Hardware” and “piece of hardware” denote the same type. `HardwareTermRefersToType` accepts both. |
| 3.8.2 | A standard hardware install puts the card in the play area. `RunnerPaidInstallPost` checks the resulting location and installed status. |
| 3.8.3 | Pay the applicable hardware install cost. The standard result is faceup and active. The postcondition accepts the caller’s completed-payment and permission facts. |
| 3.8.4 | Hardware has no intrinsic installed-count cap. `StandardHardwareCountAllowed` permits a second hardware even though specific subtype or uniqueness rules may then require correction. |
| 3.8.5 | Check the console limitation per controlling player at checkpoint step d, using current activity and activation history. |
| 3.8.5a | A printed console declares the limit of one per player. `ConsolePrintedDeclarationValid` validates the declaration. |
| 3.8.5b | After a second console activates, keep the one that became active most recently and trash the rest without prevention. `ConsoleCorrection` needs ordered activation history. An object’s age or number alone cannot select the survivor. |
| 3.8.5c | `ConsoleCandidates` requires hardware with the console subtype. Another hardware controlled by that player survives this correction. |
| 3.8.5d | Consider only active installed consoles. Multiple consoles, including copies of the same console, may be in the deck subject to ordinary deck limits. |
| 3.9.1 | A standard program install puts it into the play area. `RunnerPaidInstallPost` checks the installation result. Apply any hosting instructions when choosing the actual location. |
| 3.9.2 | Pay the applicable install cost and install the program faceup and active by default. Installation credit costs and memory demand have separate checks. |
| 3.9.3 | Only programs have a printed memory cost. `ProgramMemoryDemand` derives current demand from installed objects whose effective types include Program. |
| 3.9.3a | Recompute demand when a program becomes uninstalled. Removing a 2 MU program releases its 2 MU, subject to any simultaneous changes in sources or other demands. |
| 3.9.3b | During install, choose existing programs to trash until the resulting set including the new program fits. `ProgramInstallMemoryChoice` checks the caller’s whole candidate, including restricted-source allocation. |
| 3.9.3c | A subsequent limit reduction or demand increase is repaired at §10.3.1e. `ProgramMemoryCheckpointChoice` requires a legalizing set and tests individual restorations. With a negative limit and no such set, F-012 remains open. |
| 3.9.3d | Waiving the credit cost of a 2 MU program leaves the memory requirement at 2. `ProgramCreditAndMemory` changes the install payment independently of the MU characteristic. |
| 3.9.4 | Strength is a characteristic of some programs. `ProgramStrengthMetadataValid` checks the printed icebreaker subtype and the presence of a strength slot together. |
| 3.9.4a | A printed icebreaker has numerical strength, including Baba Yaga’s zero. Compare effective strength when it uses an interface ability. |
| 3.9.4b | Interpret the dash on a non-icebreaker program as absence. `StrengthLayout` emits the dash and `StrengthPart` distinguishes absence from strength zero. |
| 3.9.5 | Resolve each usable ability on its actual source. Pumping and interfacing have distinct timing restrictions, even on the same icebreaker. |
| 3.9.5a | Icebreaker is a subtype. Keep its strength and its ability list separately. Baba Yaga is a strength-0 icebreaker even when its ability list contains no interface ability. |
| 3.9.5b | An ordinary Corroder pump during an encounter lasts through that encounter. `IcebreakerBoost` binds the change to the target object and current encounter identity. |
| 3.9.5c | Gordian Blade’s run-long pump survives an encounter ending during the run. In an encounter outside a run it lasts through that encounter. `IcebreakerBoostUnexpired` accepts either still-live duration. |
| 3.9.5d | A Corroder pump between encounters has no applicable explicit duration. Keep its effect until §10.3.1b of the next checkpoint. `IcebreakerBoostCheckpointStep` removes it there. |
| 3.9.5e | Identify actual interface abilities by their flags, including those gained from hosted cards. The universal wording conflicts with an empty Baba Yaga. `PrintedIcebreakerInterfacesValid` would reject its printed text. See the comparison below. |
| 3.9.5f | Require the paid window at §6.9.3b. `InterfaceTargetsAllowed` accepts the encountered ice and its current subroutine instances, rejecting another ice even when the two share a subroutine index. Full target cardinality comes from the ability. |
| 3.9.5g | For an interface ability on an icebreaker, require breaker strength at least equal to ice strength. `InterfaceAbilityLocalGate` rejects strength 2 against 3. A non-interface pump remains available under its own terms. |
| 3.9.5h | An interface ability specifying barrier requires that current ice subtype. An unrestricted interface ability passes this subtype check on any ice. Other gates, including encounter timing and applicable strength, still apply. |
| 3.10.1 | A standard resource install puts the card into the play area. `RunnerPaidInstallPost` checks the resulting resource object. |
| 3.10.2 | Pay the resource’s applicable install cost and install it faceup and active by default. Card-specific exceptions require their own authorization. |
| 3.10.3 | Resources have no intrinsic installed-count cap. `StandardResourceCountAllowed` accepts arbitrary natural counts, alongside any applicable card-specific restrictions. |
| 3.10.4 | During its action phase the Corp can pay one click and two credits to trash an installed resource while the Runner is tagged. `ResourceTrashBasicActionLocalGate` accepts effective tags, including considered tags. Payment, prevention and actual trashing still need resolution. |

## Printed and gained interface abilities

Baba Yaga, an AI icebreaker, has two printed abilities concerning hosting and gaining abilities. Neither has an interface flag. Before it hosts another program, it supplies no interface action. Install Corroder on it, encounter an unadvanced rezzed Ice Wall, and give the Runner two credits. Baba Yaga can now use its gained pump to reach strength 1 and its gained interface ability to break the subroutine. The decision changes with the host contents while Baba Yaga’s printed record stays the same. [Publisher card text, p. 9](https://nullsignal.games/wp-content/uploads/2022/12/Null-Signal-Games-Netrunner-Card-Text-Updates-v22.12.pdf#page=9) · [Baba Yaga](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/baba_yaga.json) · [Corroder](https://github.com/Null-Signal-Games/netrunner-cards-json/blob/92d6c9a4194844c77efdc3e1080ca7c76c23592b/v2/cards/corroder.json)

The recovered `ProgramChecks3` explicitly expects a printed icebreaker with no interface ability to fail `PrintedIcebreakerInterfacesValid`. Baba Yaga fails the same existential test with its two actual, unflagged abilities. The separate `InterfaceAbilityLocalGate` can evaluate the gained Corroder ability once the caller supplies it as present and active. Its inputs do not derive the hosted ability list. Sections 3.9.5a,e merit an editorial qualification, and the recovered printed-card check needs an exception or a different catalog constraint before reuse.
