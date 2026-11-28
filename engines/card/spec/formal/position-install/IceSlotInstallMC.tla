-------------------------- MODULE IceSlotInstallMC --------------------------
EXTENDS Section10

CONSTANT Shortcut
VARIABLE q

Server == "R&D"
Other == "HQ"
OldIds == {1, 2}
Source == 3
Staged == 4
Reservation == "new"
Vacancy == "other-vacancy"
InstallId == 50
Servers == [server \in CentralServers4 |-> [kind |-> "Central"]]
DiscardLocation == [NoInstallDestination8 EXCEPT !.zone = "CorpDiscard", !.loc = "discard"]
MemoryUnused(selected) == TRUE
OldSlot(id) == IF id = 1 THEN "inner" ELSE "outer"
Name(id) == CASE id = 1 -> "Enigma" [] id = 2 -> "Drafter" [] OTHER -> "Ice Wall"
Destination ==
    [zone |-> "Play", loc |-> <<"Protecting", Server, Reservation>>,
     area |-> "Protecting", server |-> Server, serverKind |-> "Central",
     position |-> Reservation, host |-> 0]
IceRow(id) ==
    [card |-> Name(id), form |-> "Card", kind |-> "Ice", side |-> "Corp",
     zone |-> IF id = Source THEN "CorpHand" ELSE "Play",
     loc |-> IF id = Source THEN "hand" ELSE <<"Protecting", Server, OldSlot(id)>>,
     area |-> IF id = Source THEN "None" ELSE "Protecting",
     server |-> IF id = Source THEN "None" ELSE Server,
     serverKind |-> IF id = Source THEN "None" ELSE "Central",
     position |-> IF id = Source THEN "None" ELSE OldSlot(id),
     host |-> 0, installed |-> id # Source, face |-> CASE id = Source -> "NA" [] id = 2 -> "Up" [] OTHER -> "Down",
     rezzed |-> id = 2, marks |-> {}, installX |-> FALSE, subtypes |-> {}]
Slot(server, ice, reservation) ==
    [server |-> server, ice |-> ice, reservation |-> reservation, retained |-> FALSE]
InitialSlots == {OldSlot(1), OldSlot(2), Vacancy}
InitialLayout ==
    [orders |-> [server \in DOMAIN Servers |-> CASE server = Server -> <<"inner", "outer">>
                      [] server = Other -> <<Vacancy>> [] OTHER -> <<>>],
     slots |-> [p \in InitialSlots |-> CASE p = Vacancy -> Slot(Other, 0, 0)
                      [] p = "inner" -> Slot(Server, 1, 0) [] OTHER -> Slot(Server, 2, 0)],
     used |-> InitialSlots]
EncounterRun ==
    [OpenRun6(1, 2, "BasicRun") EXCEPT !.phase = "Encounter", !.step = "6.9.3d",
     !.attacked = Server, !.position = "outer", !.formalBegun = TRUE]
Control(run) ==
    [run |-> run, paidOpen |-> FALSE, redirect |-> NoRunRedirect6,
     redirectStage |-> "None", redirectCheckpointDue |-> FALSE,
     phaseStepsSkipped |-> FALSE, phaseEndedIds |-> {}]
Init ==
    \E encounter \in BOOLEAN :
      q = [install |-> OpenInstall8(InstallId, Source, "Corp", "Down", IF encounter THEN "DrafterSubroutine" ELSE "BasicInstall", "None"),
         objects |-> [id \in 1..Source |-> IceRow(id)], used |-> 1..Source,
         layout |-> InitialLayout, milestone |-> "Begin", trashed |-> {},
         credits |-> 2, cost |-> -1, checkpoint |-> 0, events |-> {},
         encounter |-> encounter, control |-> Control(IF encounter THEN EncounterRun ELSE NoRun6),
         movement |-> OpenMovement6(NoRun6, "None", 0, 0, FALSE),
         passEvents |-> {}, approachEvents |-> {}]
Begin ==
    /\ q.milestone = "Begin"
    /\ q' = [q EXCEPT !.objects = [id \in OldIds \cup {Staged} |->
           IF id = Staged THEN InstallStagingRow8(q.objects[Source], "Down", TRUE) ELSE q.objects[id]],
           !.install.object = Staged, !.install.stage = "8.5.16b",
           !.used = @ \cup {Staged}, !.milestone = "Declare"]
    /\ BeginInstall8(q.install, q'.install, q.objects, q'.objects, Staged, q.used, TRUE, FALSE, TRUE)
Declare ==
    /\ q.milestone = "Declare"
    /\ q' = [q EXCEPT !.install.destination = Destination, !.install.stage = "8.5.16c",
           !.layout.orders[Server] = Append(@, Reservation),
           !.layout.slots = [p \in DOMAIN @ \cup {Reservation} |->
                 IF p = Reservation THEN Slot(Server, 0, InstallId) ELSE @[p]],
           !.layout.used = @ \cup {Reservation}, !.milestone = "Trash"]
    /\ DeclareInstallDestination8(q.install, q'.install, q.objects, Destination,
                         FALSE, Servers, DOMAIN Servers, FALSE, TRUE, {}, {})
    /\ DeclareInstallIcePosition8(q.install, q'.install, q.layout, q'.layout,
                         2, "Outermost", "None", [gap |-> 0, server |-> Server])

TrashChoices == IF q.encounter THEN {OldIds} ELSE {{1}, {2}, OldIds}
AfterDrafterLeaves(control) ==
    LET target == IceChangeRedirectTarget6(IceChangeRunPlan6(control.run, "Uninstall", "None", "None"), 3)
    IN [control EXCEPT !.redirect = target, !.phaseStepsSkipped = TRUE,
           !.run.usedPhaseIds = @ \cup {3}, !.phaseEndedIds = @ \cup {control.run.phaseId},
           !.redirectStage = "Checkpoint", !.redirectCheckpointDue = TRUE]
Successor(id) == id + Staged
Discarded(o) ==
    [WithCardLocation8(o, DiscardLocation) EXCEPT !.installed = FALSE, !.rezzed = FALSE]
Vacated(layout, p) == [layout EXCEPT !.slots[p] = Slot(Server, 0, 0)]
Trash(ids) ==
    /\ q.milestone = "Trash"
    /\ LET successors == [id \in ids |-> Successor(id)]
           afterInner == IF 1 \in ids THEN Vacated(q.layout, "inner") ELSE q.layout
           afterBoth == IF 2 \in ids THEN Vacated(afterInner, "outer") ELSE afterInner
           fresh == {successors[id] : id \in ids}
       IN /\ q' = [q EXCEPT !.install.stage = "8.5.16d", !.trashed = ids,
                     !.objects = [id \in (DOMAIN @ \ ids) \cup fresh |->
                           IF id \in fresh THEN Discarded(@[id - Staged]) ELSE @[id]],
                     !.used = @ \cup fresh, !.layout = afterBoth, !.milestone = "AfterTrash",
                     !.control = IF q.encounter THEN AfterDrafterLeaves(@) ELSE @]
          /\ FreshSuccessors8(ids, successors, q.used)
          /\ \A id \in ids :
                /\ DiscardArrivalPost4(q'.objects[successors[id]], "Corp", "Play", "Trash", id = 2)
                /\ InstallTrashArrivalFace8(q.objects[id], q'.objects[successors[id]])
          /\ (1 \in ids => VacatePosition6(q.layout, afterInner, "inner", ~q'.objects[Successor(1)].installed))
          /\ (2 \in ids => VacatePosition6(afterInner, afterBoth, "outer", ~q'.objects[Successor(2)].installed))
          /\ FinishInstallLikeTrash8(q.install, q'.install, q.objects, ids, ids,
                [id \in DOMAIN q.objects |-> {"Ice"}], [id \in DOMAIN q.objects |-> "Corp"],
                MemoryUnused, TRUE)
          /\ (q.encounter =>
                LET plan == IceChangeRunPlan6(q.control.run, "Uninstall", "None", "None")
                IN /\ plan.needsRedirect
                   /\ RequestRunRedirect6(q.control, q'.control, IceChangeRedirectTarget6(plan, 3),
                              ~q'.objects[Successor(2)].installed, RunPhaseEndEventsOnce6(q.control)))

Pending == InstallPendingProjection8([id \in {InstallId} |-> q.install], q.objects)
AtPositionStep(id, caller) ==
    [NewCheckpoint103(id, caller, id, {}) EXCEPT !.point = "10.3.1i",
      !.owed = SubSeq(CheckpointStages103, 9, 12), !.done = SetupRange(SubSeq(CheckpointStages103, 1, 8))]
AfterPositionStep(frame) ==
    [frame EXCEPT !.point = "10.3.1j", !.owed = SubSeq(CheckpointStages103, 10, 12),
      !.done = @ \cup {"10.3.1i"}]
RemoveSlots(layout, removed) ==
    [layout EXCEPT !.slots = [p \in DOMAIN @ \ removed |-> @[p]],
      !.orders = [server \in DOMAIN @ |-> SelectSeq(@[server], LAMBDA p : p \notin removed)]]
PositionCheckpoint(start, next, id, caller) ==
    /\ q.milestone = start
    /\ LET before == AtPositionStep(id, caller)
           after == AfterPositionStep(before)
           runnerPos == q.control.run.position
           vacant == {p \in DOMAIN q.layout.slots : q.layout.slots[p].ice = 0}
           eligible == vacant \ {runnerPos}
           removed == IF Shortcut
                      THEN {p \in eligible : q.layout.slots[p].reservation = 0}
                      ELSE {p \in eligible : q.layout.slots[p].server \notin CheckpointPendingIceServers103(Pending)}
       IN /\ q' = [q EXCEPT !.layout = LET kept == RemoveSlots(@, removed)
                   IN IF runnerPos \in vacant THEN [kept EXCEPT !.slots[runnerPos].retained = TRUE] ELSE kept,
                    !.milestone = next, !.checkpoint = id]
          /\ IF Shortcut THEN
               /\ PositionCleanup6(q.layout, q'.layout, runnerPos, before.point)
               /\ CheckpointStageAdvance103(before, after, "10.3.1i", id)
             ELSE CheckpointPositionCleanup103(before, after, q.layout, q'.layout, runnerPos, Pending, id)

Pay ==
    /\ q.milestone = "Pay"
    /\ LET base == InstallInherentPart8(q.objects[Staged], "Down", q.objects, Destination, 0)
           receipt == [id |-> 80, procedureId |-> InstallId, object |-> Staged, allPaid |-> TRUE,
                basePart |-> base, installCostIgnored |-> FALSE, paidSomething |-> TRUE,
                checkpointRequired |-> TRUE]
       IN /\ q.credits >= base.amount
          /\ q' = [q EXCEPT !.install.stage = "CostBarrier", !.install.transaction = receipt.id,
                !.install.checkpointRequired = TRUE, !.credits = @ - base.amount, !.cost = base.amount,
                !.milestone = "AfterPay"]
          /\ PayInstallStep8(q.install, q'.install, q.objects, receipt, 0, TRUE)
Resume ==
    /\ q.milestone = "Resume"
    /\ q' = [q EXCEPT !.install.stage = "8.5.16e", !.milestone = "Place"]
    /\ DrainInstallCostBarrier8(q.install, q'.install, 80, q.checkpoint, TRUE)
Place ==
    /\ q.milestone = "Place"
    /\ q' = [q EXCEPT !.install.stage = "8.5.16f",
          !.objects[Staged] = [WithCardLocation8(@, Destination) EXCEPT !.installed = TRUE],
          !.layout.slots[Reservation] = Slot(Server, Staged, 0), !.milestone = "Finish"]
    /\ InstallAtDestination8(q.install, q'.install, q.objects, q'.objects,
                Servers, Servers, DOMAIN Servers, {}, TRUE)
    /\ OccupyInstallIcePosition8(q.install, q'.install, q.layout, q'.layout, TRUE)
Finish ==
    /\ q.milestone = "Finish"
    /\ q' = [q EXCEPT !.install.stage = "Complete", !.install.complete = TRUE,
          !.install.installedOccurred = TRUE, !.milestone = "AfterInstall",
          !.events = {InstallBeginEvent8(q.install)}]
    /\ FinishInstall8(q.install, q'.install, q.objects, q'.events)
EnterMovement ==
    /\ q.milestone = "EnterMovement"
    /\ LET ready == [q.control EXCEPT !.redirectStage = "Ready", !.redirectCheckpointDue = FALSE]
           moved == [ready EXCEPT !.run.phase = "Movement", !.run.step = "6.9.4a", !.run.phaseId = 3,
                          !.redirect = NoRunRedirect6, !.redirectStage = "None", !.phaseStepsSkipped = FALSE]
       IN /\ q' = [q EXCEPT !.control = moved,
                  !.movement = OpenMovement6(moved.run, "Encounter", 2, 2, FALSE),
                  !.milestone = "BeginMovement"]
          /\ FinishRedirectCheckpoint6(q.control, ready, q.checkpoint = 104)
          /\ CommitRunRedirect6(ready, q'.control)
BeginMovement ==
    /\ q.milestone = "BeginMovement"
    /\ LET begun == [q.movement EXCEPT !.begun = TRUE]
           decision == [q.control.run EXCEPT !.step = "6.9.4c"]
       IN /\ q' = [q EXCEPT !.movement = [begun EXCEPT !.declined = TRUE],
                   !.control.run.step = "6.9.4d", !.milestone = "AdvanceInward"]
          /\ BeginMovement6(q.control.run, q.movement, begun, q.layout, q'.passEvents)
          /\ DeclineMovementJackOut6(decision, begun, q'.movement, TRUE)
AdvanceInward ==
    /\ q.milestone = "AdvanceInward"
    /\ q' = [q EXCEPT !.control.run.position = "None", !.control.run.step = "6.9.4g",
                       !.layout = RemoveSlots(@, {"outer"}), !.movement.advanced = TRUE,
                       !.milestone = "ApproachServer"]
    /\ AdvanceMovement6(q.control.run, [q'.control.run EXCEPT !.step = "6.9.4d"],
                        q.movement, q'.movement, q.layout, q'.layout)
ApproachEvents == {[tag |-> "ApproachServer", runId |-> 1, server |-> Server, phaseId |-> 3]}
ApproachServer ==
    /\ q.milestone = "ApproachServer"
    /\ LET approached == [q.movement EXCEPT !.approachedServer = TRUE]
           beforeSuccess == [q.control.run EXCEPT !.step = "6.9.4h"]
       IN /\ q' = [q EXCEPT !.movement = approached, !.approachEvents = ApproachEvents,
                   !.control.run = [beforeSuccess EXCEPT !.phase = "Success", !.step = "6.9.5a",
                                      !.phaseId = 4, !.usedPhaseIds = @ \cup {4}, !.reachedSuccess = TRUE],
                   !.milestone = "Done"]
          /\ ApproachServer6(q.control.run, q.movement, q'.movement, q'.approachEvents)
          /\ CompleteMovementRunView6(beforeSuccess, q'.control.run, q'.movement, 4, TRUE)
Next ==
    \/ Begin \/ Declare \/ (\E ids \in TrashChoices : Trash(ids))
    \/ PositionCheckpoint("AfterTrash", "Pay", 101, <<"InstallLikeTrash", InstallId>>)
    \/ Pay \/ PositionCheckpoint("AfterPay", "Resume", 102, <<"CostPaid", 80>>)
    \/ Resume \/ Place \/ Finish
    \/ PositionCheckpoint("AfterInstall", IF q.encounter THEN "RedirectCheckpoint" ELSE "Done",
                           103, <<"InstallFinished", InstallId>>)
    \/ PositionCheckpoint("RedirectCheckpoint", "EnterMovement", 104, <<"EncounterEnd", 2>>)
    \/ EnterMovement \/ BeginMovement \/ AdvanceInward \/ ApproachServer
    \/ (q.milestone = "Done" /\ UNCHANGED q)
InstallSpec == Init /\ [][Next]_q /\ WF_q(Next)
Complete == <>(q.milestone = "Done")
AllTrashChoices == q.milestone = "Trash" => \A ids \in TrashChoices : ENABLED Trash(ids)

SlotsConserved ==
    /\ PositionLayoutValid6(q.layout, ProtectingIceForPositions6(q.objects))
    /\ (q.milestone \in {"Trash", "AfterTrash", "Pay", "AfterPay", "Resume", "Place", "Finish", "AfterInstall"} =>
        /\ q.layout.orders[Server] = <<"inner", "outer", Reservation>>
        /\ q.layout.used = InitialSlots \cup {Reservation}
        /\ q.layout.slots[Reservation] =
                IF q.milestone \in {"Finish", "AfterInstall"} THEN Slot(Server, Staged, 0)
                ELSE Slot(Server, 0, InstallId)
        /\ \A id \in OldIds :
             q.layout.slots[OldSlot(id)] =
               [Slot(Server, IF id \in q.trashed THEN 0 ELSE id, 0) EXCEPT
                 !.retained = q.encounter /\ id = 2 /\ q.milestone # "AfterTrash" /\ id \in q.trashed])
    /\ (q.milestone \in {"Pay", "AfterPay", "Resume", "Place", "Finish", "AfterInstall", "Done"} =>
        /\ Vacancy \notin DOMAIN q.layout.slots
        /\ q.layout.orders[Other] = <<>>)
    /\ (q.milestone = "Done" =>
        /\ q.layout.orders[Server] = SelectSeq(<<"inner", "outer">>,
                      LAMBDA pos : \E id \in OldIds \ q.trashed : pos = OldSlot(id)) \o <<Reservation>>
        /\ q.layout.slots[Reservation] = Slot(Server, Staged, 0)
        /\ q.layout.used = InitialSlots \cup {Reservation}
        /\ Pending = [id \in {} |-> id])
InstallIntegrity ==
    /\ \A id \in q.trashed :
          /\ id \notin DOMAIN q.objects /\ Successor(id) \in DOMAIN q.objects
          /\ q.objects[Successor(id)] = Discarded(IceRow(id))
    /\ \A id \in OldIds \ q.trashed : q.objects[id] = IceRow(id)
    /\ (q.cost >= 0 => q.cost = 2 - Cardinality(q.trashed) /\ q.credits = 2 - q.cost)
    /\ (q.install.complete =>
         /\ q.install.complete /\ q.objects[Staged].installed
         /\ CardLocation8(q.objects[Staged]) = Destination
         /\ q.events = {InstallBeginEvent8(q.install)})
InwardContinuation ==
    /\ RunnerPositionValid6(q.control.run, q.layout)
    /\ RetainedPositionValid6(q.layout, q.control.run)
    /\ (q.encounter =>
        IF q.milestone \in {"ApproachServer", "Done"}
        THEN /\ q.control.run.position = "None"
             /\ q.layout.orders[Server] = <<Reservation>>
             /\ q.passEvents = {}
             /\ q.movement.passedIce = 0
             /\ (q.milestone = "Done" =>
                   /\ q.control.run.reachedSuccess /\ q.movement.approachedServer
                   /\ q.approachEvents = ApproachEvents)
        ELSE /\ q.control.run.position = "outer"
             /\ (q.milestone \in {"RedirectCheckpoint", "EnterMovement", "BeginMovement", "AdvanceInward"} =>
                   /\ q.layout.orders[Server] = <<"outer", Reservation>>
                   /\ q.layout.slots["outer"].retained))
=============================================================================
