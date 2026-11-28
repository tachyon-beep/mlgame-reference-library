----------------------- MODULE SubcontractTerminalMC -----------------------
EXTENDS AttackerRoundMC

CONSTANTS ResumeAfterTerminal, SkipEndCheckpoint, EarnStartingPosition
VARIABLE terminal
terminalVars == <<roundVars, terminal>>

Subcontract == 11
IPO == 12
HedgeFund == 13
ActivistSupport == 51
ActivistInstallCost == 1
Children == {IPO,HedgeFund}
Operations == Children \cup {Subcontract}
Names == (Subcontract :> "Subcontract") @@ (IPO :> "IPO") @@ (HedgeFund :> "Hedge Fund")
Costs == (Subcontract :> 0) @@ (IPO :> 8) @@ (HedgeFund :> 5)
Gains == (IPO :> 13) @@ (HedgeFund :> 9)
FixtureFaces == [c \in DOMAIN CardFaces |->
    CASE c=Subcontract -> [CardFaces[c] EXCEPT !.name=Names[c],!.faction="Weyland Consortium",
                                                !.influence=3,!.subtypes={"Gray Ops"}]
      [] c \in Children -> [CardFaces[c] EXCEPT !.name=Names[c],!.faction="Neutral",
                                    !.subtypes=IF c=IPO THEN {"Terminal","Transaction"} ELSE {"Transaction"}]
      [] EarnStartingPosition /\ c=ActivistSupport ->
             [CardFaces[c] EXCEPT !.name="Activist Support",!.kind="Resource",
                                  !.faction="Anarch",!.influence=2]
      [] OTHER -> CardFaces[c]]
FixtureDecks == [InitialDecks EXCEPT ![Corp] = <<11,12,13>> \o ([i \in 1..10 |-> i] \o [i \in 1..32 |-> i+13])]
FixtureAdmitted ==
    ReadyForSetup(Ids("Ordinary",OrdinaryCorpId),FixtureDecks,Extras("Ordinary",OrdinaryCorpId),
        FixtureFaces,IdentityProfiles,[p \in SetupPlayers |-> TRUE],IdentityPolicy,FormatPolicy,ExtrasPolicy)
FixtureInventory ==
    /\ SetupRange(board.deck[Corp] \o board.hand[Corp] \o flow.aside \o flow.discard)
           \cup terminal.removed = SetupRange(FixtureDecks[Corp])
    /\ Len(board.deck[Corp] \o board.hand[Corp] \o flow.aside \o flow.discard)
           + Cardinality(terminal.removed) = Len(FixtureDecks[Corp])
    /\ LET rig == {terminal.rig[o].card : o \in DOMAIN terminal.rig}
           piles == board.deck[Runner] \o board.hand[Runner] \o round.heap
       IN /\ SetupRange(piles) \cup rig = SetupRange(FixtureDecks[Runner])
          /\ Len(piles)+Cardinality(rig)=Len(FixtureDecks[Runner])

Row(c) ==
    [card |-> c, form |-> "Card", side |-> Corp, kind |-> FixtureFaces[c].kind,
     zone |-> "CorpHand", loc |-> "CorpHand", face |-> "Down", host |-> 0,
     installed |-> FALSE, rezzed |-> FALSE, marks |-> {}, area |-> "None",
     server |-> "None", serverKind |-> "None", position |-> "None",
     playCost |-> Costs[c], playX |-> FALSE, subtypes |-> FixtureFaces[c].subtypes]

InitialRound ==
    [entry |-> <<>>, fixture |-> "Pending", windows |-> <<>>,
     begun |-> {}, beginDrained |-> FALSE, refill |-> FALSE,
     action |-> NewAction5(0,Runner,BasicActionKey5(Runner,"GainCredit")),
     completed |-> 0, drained |-> 0, phaseDrained |-> FALSE,
     selected |-> {}, heap |-> <<>>, checked |-> FALSE, batch |-> {},
     ending |-> {}, endDrained |-> FALSE, returned |-> 0,
     handoff |-> <<>>, secondBegin |-> {}, secondDrained |-> FALSE]

TerminalInit ==
    /\ FixtureAdmitted /\ profile="Ordinary" /\ mode="Plain"
    /\ board=SetupStart(Ids(profile,OrdinaryCorpId),FixtureDecks,Extras(profile,OrdinaryCorpId))
    /\ installed={} /\ decisions= <<>> /\ cursor=PendingCursor /\ flow=InitialFlow
    /\ allotment=3 /\ loop=InitialLoop /\ discardState=EmptyDiscardState /\ round=InitialRound
    /\ \E first \in Children:
       terminal=[stage |-> "Opening", first |-> first, tagged |-> FALSE, rig |-> NoEntries,
                 action |-> <<>>, parent |-> <<>>, child |-> <<>>, selected |-> 0,
                 children |-> <<>>, returned |-> <<>>, removed |-> {},
                 objects |-> NoEntries, used |-> Operations,
                 ending |-> <<>>, endEvents |-> {}, endClicks |-> -1, events |-> <<>>]

ActivistRow ==
    [card |-> ActivistSupport,form |-> "Card",side |-> Runner,kind |-> FixtureFaces[ActivistSupport].kind,
     zone |-> "RunnerHand",loc |-> "RunnerHand",face |-> "Down",host |-> 0,installed |-> FALSE,
     rezzed |-> FALSE,marks |-> {},area |-> "None",server |-> "None",serverKind |-> "None",
     position |-> "None",installCost |-> ActivistInstallCost,installX |-> FALSE,subtypes |-> {}]

PayActivistAction ==
    LET id == round.completed+1
        key == BasicActionKey5(Runner,"Install")
        action == NewAction5(id,Runner,key)
        clickCost == BasicAction5(Runner,"Install").clicks
    IN /\ cursor.decision="Action" /\ flow.clicks[Runner]>=clickCost
       /\ ActivistSupport \in SetupRange(board.hand[Runner])
       /\ BasicCardTarget5(Runner,"Install",ActivistRow.kind,"Grip",FALSE)
       /\ ActionStart5(cursor.turn,Runner,TRUE,<<[kind |-> "SpendClicks"]>>,TRUE,
                        board.pool[Runner]>=ActivistInstallCost,TRUE,id,key,action)
       /\ UNCHANGED <<board,cursor>>
       /\ round'=[round EXCEPT !.action=action]
       /\ flow'=[flow EXCEPT !.clicks[Runner]=@-clickCost,!.status="RunnerCostReactions"]

InstallActivist ==
    LET caller == [kind |-> "Action",id |-> round.action.id,turn |-> cursor.turn.id]
        id == 106
        old == [c \in {ActivistSupport} |-> ActivistRow]
        staged == [c \in {id} |-> InstallStagingRow8(ActivistRow,"Up",TRUE)]
        dest == [NoInstallDestination8 EXCEPT !.zone="Play",!.loc="RunnerRig",!.area="RunnerRig"]
        a == OpenInstall8(1,ActivistSupport,Runner,"Up",caller,"None")
        b == [a EXCEPT !.object=id,!.stage="8.5.16b"]
        c == [b EXCEPT !.destination=dest,!.stage="8.5.16c"]
        d == [c EXCEPT !.stage="8.5.16d"]
        part == InstallInherentPart8(staged[id],"Up",staged,dest,0)
        tx == [id |-> 1,procedureId |-> a.id,object |-> id,
               allPaid |-> board.pool[Runner]>=part.amount,basePart |-> part,
               installCostIgnored |-> FALSE,paidSomething |-> TRUE,checkpointRequired |-> TRUE]
        barrier == [d EXCEPT !.stage="CostBarrier",!.transaction=tx.id,!.checkpointRequired=TRUE]
        e == [barrier EXCEPT !.stage="8.5.16e"]
        f == [e EXCEPT !.stage="8.5.16f"]
        done == [f EXCEPT !.stage="Complete",!.complete=TRUE,!.installedOccurred=TRUE]
        checked == [done EXCEPT !.verificationDone=TRUE]
        returned == [checked EXCEPT !.returned=TRUE]
        rig == [staged EXCEPT ![id]=[WithCardLocation8(@,dest) EXCEPT !.installed=TRUE]]
        action == [round.action EXCEPT !.status="Complete"]
    IN /\ ActivistSupport \in SetupRange(board.hand[Runner])
       /\ BeginInstall8(a,b,old,staged,id,SetupRange(FixtureDecks[Runner]),TRUE,FALSE,TRUE)
       /\ DeclareInstallDestination8(b,c,staged,dest,FALSE,NoEntries,{},FALSE,TRUE,{}, {})
       /\ FinishInstallLikeTrash8(c,d,staged,{}, {},[i \in {id} |-> "Resource"],
                                    [i \in {id} |-> Runner],LAMBDA ignored: TRUE,TRUE)
       /\ PayInstallStep8(d,barrier,staged,tx,0,TRUE)
       /\ DrainInstallCostBarrier8(barrier,e,tx.id,1,TRUE)
       /\ InstallAtDestination8(e,f,staged,rig,NoEntries,NoEntries,{}, {},TRUE)
       /\ FinishInstall8(f,done,rig,{InstallBeginEvent8(f)})
       /\ VerifyInstalledCard8(done,checked,FALSE,TRUE,0)
       /\ ReturnInstallToCaller8(checked,returned,TRUE,caller)
       /\ ActionComplete5(round.action,action,TRUE)
       /\ board'=[board EXCEPT !.pool[Runner]=@-part.amount,
                               !.hand[Runner]=SelectSeq(@,LAMBDA obj: obj#ActivistSupport)]
       /\ round'=[round EXCEPT !.action=action,!.completed=@+1]
       /\ flow'=[flow EXCEPT !.status="RunnerActionReactions"]
       /\ terminal'=[terminal EXCEPT !.rig=rig]
       /\ UNCHANGED cursor

ActivistActive ==
    \E id \in DOMAIN terminal.rig:
        LET o == terminal.rig[id]
        IN o.card=ActivistSupport /\ o.installed /\ o.face="Up" /\ o.side=Runner

PriorTurnStep ==
    CASE flow.status="RunnerPayAction" /\ ~ActivistActive ->
           PayActivistAction /\ UNCHANGED <<terminal,installed,decisions,allotment,loop,discardState>>
      [] flow.status="RunnerEffect" /\ round.action.key=BasicActionKey5(Runner,"Install") ->
           InstallActivist /\ UNCHANGED <<installed,decisions,allotment,loop,discardState>>
      [] flow.status="SecondBeginReactions" ->
           /\ LET before == [cursor.turn EXCEPT !.formalBegun=FALSE,!.begunCounts[Corp]=@-1]
              IN round.secondBegin={TurnBeginEvent5(before)}
           /\ ActivistActive /\ ~terminal.tagged
           /\ SecondDefenderDrain /\ terminal'=[terminal EXCEPT !.tagged=TRUE]
           /\ UNCHANGED <<installed,decisions,allotment,loop,discardState>>
      [] OTHER ->
           /\ RoundMove /\ UNCHANGED terminal
           /\ (flow.status="TakeAction" => loop'.frame.key=BasicActionKey5(Corp,"GainCredit"))
           /\ (flow.status="DiscardEntry" => discardState'.fixture="Standard"
                                   /\ discardState'.selected={3})
           /\ (flow.status="RunnerEntry" => round'.fixture="Standard")

EnterTerminalWindow ==
    /\ cursor.step="5.6.2a" /\ flow.clicks[Corp]=3
    /\ Operations \subseteq SetupRange(board.hand[Corp])
    /\ IF EarnStartingPosition
       THEN /\ cursor.turn.id=3 /\ board.pool[Corp]=8 /\ terminal.tagged
            /\ UNCHANGED board
       ELSE /\ cursor.turn.id=1 /\ board.pool[Corp]=5
            /\ board'=[board EXCEPT !.pool[Corp]=@+3]
    /\ UNCHANGED <<cursor,installed,decisions,allotment,loop,discardState,round>>
    /\ flow'=[flow EXCEPT !.status="PaidCheckpoint",!.priority=Corp,
                          !.passSeen=FALSE,!.history= <<>>,!.checkpoints=0]
    /\ terminal'=[terminal EXCEPT !.stage="Window",!.tagged=TRUE,
                          !.objects=[c \in Operations |-> Row(c)]]

PlayOpening ==
    /\ terminal.stage="Opening"
    /\ IF flow.status="Action" /\ (cursor.turn.id=3 \/ ~EarnStartingPosition)
       THEN EnterTerminalWindow
       ELSE IF EarnStartingPosition THEN PriorTurnStep
       ELSE Move /\ UNCHANGED <<terminal,allotment,loop,discardState,round>>

Window ==
    /\ terminal.stage="Window"
    /\ CASE flow.status="PaidCheckpoint" -> PaidCheckpoint /\ UNCHANGED terminal
         [] flow.status="PaidReady" -> PaidChoiceAt("Decision") /\ UNCHANGED terminal
         [] flow.status="Decision" ->
                /\ CorpLatchDecision5(cursor,cursor',flow.clicks[Corp],TRUE)
                /\ UNCHANGED <<board,flow>>
                /\ terminal'=[terminal EXCEPT !.stage="Start"]
         [] OTHER -> FALSE

ActionKey == BasicActionKey5(Corp,"Play")
ActionCaller == [kind |-> "Action",id |-> 1,turn |-> cursor.turn.id]
ChildCaller == [kind |-> "PlayAbility",id |-> terminal.parent.id,object |-> terminal.parent.object]
StartTerminalAction ==
    /\ terminal.stage="Start"
    /\ cursor.step="5.6.2b" /\ cursor.decision="Action"
    /\ Subcontract \in SetupRange(board.hand[Corp]) /\ terminal.tagged
    /\ BasicCardTarget5(Corp,"Play",terminal.objects[Subcontract].kind,"HQ",FALSE)
    /\ LET a == NewAction5(1,Corp,ActionKey)
           cost == BasicAction5(Corp,"Play").clicks
       IN /\ flow.clicks[Corp]>=cost
          /\ ActionStart5(cursor.turn,Corp,TRUE,<<[kind |-> "SpendClicks"]>>,
                          TRUE,TRUE,TRUE,a.id,ActionKey,a)
          /\ flow'=[flow EXCEPT !.clicks[Corp]=@-cost]
          /\ terminal'=[terminal EXCEPT !.stage="StartParent",!.action=a]
    /\ UNCHANGED <<board,cursor>>

PlayPlacement(c, f, frame, objects, fresh) ==
    /\ c \in SetupRange(board.hand[Corp])
    /\ BeginPlay8(f,frame,terminal.objects,objects,fresh,terminal.used,TRUE)
    /\ board'=[board EXCEPT !.hand[Corp]=SelectSeq(@,LAMBDA obj: obj#c)]

PlacedFrame(f,id) ==
    [f EXCEPT !.object=id,!.stage="8.6.7b",!.kind="Operation",
              !.subtypes=FixtureFaces[f.object].subtypes]
PlacedObjects(c,id) ==
    [o \in (DOMAIN terminal.objects \ {c}) \cup {id} |->
       IF o=id THEN PlayedPlacementRow8(terminal.objects[c],TRUE) ELSE terminal.objects[o]]

StartParent ==
    /\ terminal.stage="StartParent"
    /\ LET a == [terminal.action EXCEPT !.status="Effects"]
           f == OpenPlay8(10,Subcontract,Corp,ActionCaller)
           fresh == 102
           frame == PlacedFrame(f,fresh)
           objects == PlacedObjects(Subcontract,fresh)
       IN /\ ActionEffectsBegin5(terminal.action,a,TRUE)
          /\ PlayPlacement(Subcontract,f,frame,objects,fresh)
          /\ terminal'=[terminal EXCEPT !.stage="PayParent",!.parent=frame,!.action=a,
                           !.objects=objects,!.used=@ \cup {fresh},!.removed=@ \cup {Subcontract}]
    /\ UNCHANGED <<flow,cursor>>

ChildCanFollow ==
    IF Len(terminal.children)=0 THEN TRUE
    ELSE IF Len(terminal.returned)=0 THEN FALSE
    ELSE LET prior == terminal.returned[Len(terminal.returned)]
         IN NextPlayInBatch8(Len(terminal.children),Len(terminal.children)+1,prior,TRUE)

ChooseChild(c) ==
    /\ (terminal.stage="Choose" /\ terminal.tagged /\ ChildCanFollow)
       \/ (ResumeAfterTerminal /\ terminal.stage="PhaseEndCheckpoint")
    /\ c \in SetupRange(board.hand[Corp])
    /\ (Len(terminal.children)=0 => c=terminal.first)
    /\ board.pool[Corp]>=Costs[c]
    /\ LET n == Len(terminal.children)+1
           f == OpenPlay8(n,c,Corp,ChildCaller)
           fresh == 102+n
           frame == PlacedFrame(f,fresh)
           objects == PlacedObjects(c,fresh)
       IN /\ PlayPlacement(c,f,frame,objects,fresh)
          /\ terminal'=[terminal EXCEPT !.stage="PayChild",!.child=frame,!.selected=c,
                          !.children=Append(@,c),!.objects=objects,
                          !.used=@ \cup {fresh},!.removed=@ \cup {c}]
    /\ UNCHANGED <<flow,cursor>>

Payment(f, paid) ==
    LET base == PlayInherentPart8(terminal.objects[f.object],0)
        tx == [id |-> 20+f.id,procedureId |-> f.id,object |-> f.object,
               allPaid |-> board.pool[Corp]>=base.amount,basePart |-> base,
               playCostIgnored |-> FALSE,paidSomething |-> TRUE,checkpointRequired |-> TRUE]
    IN /\ PayPlayStep8(f,paid,terminal.objects,tx,FALSE,0,TRUE)
       /\ board'=[board EXCEPT !.pool[Corp]=@-base.amount]

PaidFrame(f) ==
    [f EXCEPT !.stage="CostBarrier",!.transaction=20+f.id,!.checkpointRequired=TRUE]
PayParent ==
    /\ terminal.stage="PayParent"
    /\ Payment(terminal.parent,PaidFrame(terminal.parent))
    /\ terminal'=[terminal EXCEPT !.stage="ParentPaymentCheckpoint",!.parent=PaidFrame(@)]
    /\ UNCHANGED <<flow,cursor>>

Paid(id,credits) == [kind |-> "Payment",id |-> id,credits |-> credits]
ChildFinished(id,credits) == [kind |-> "Finish",id |-> id,credits |-> credits]

PayChild ==
    /\ terminal.stage="PayChild"
    /\ Payment(terminal.child,PaidFrame(terminal.child))
    /\ terminal'=[terminal EXCEPT !.stage="ChildPaymentCheckpoint",!.child=PaidFrame(@),
                      !.events=Append(@,Paid(terminal.child.id,board'.pool[Corp]))]
    /\ UNCHANGED <<flow,cursor>>

Resolving(f) == [f EXCEPT !.stage="8.6.7f",!.activationReached=TRUE]
OpenAbilities(f,after) ==
    LET drained == [f EXCEPT !.stage="8.6.7c"]
        active == [drained EXCEPT !.stage="8.6.7d",!.activationReached=TRUE]
        met == [active EXCEPT !.stage="8.6.7e"]
    IN /\ DrainPlayCostBarrier8(f,drained,f.transaction,40+f.id,TRUE)
       /\ ActivatePlayedCard8(drained,active)
       /\ MeetPlayedConditions8(active,met,{PlayedCondition8(active)})
       /\ OpenPlayAbilities8(met,after,60+f.id,TRUE)

ResolveParent ==
    /\ terminal.stage="ParentPaymentCheckpoint"
    /\ OpenAbilities(terminal.parent,Resolving(terminal.parent))
    /\ terminal'=[terminal EXCEPT !.stage="Choose",!.parent=Resolving(@)]
    /\ UNCHANGED <<board,flow,cursor>>

ResolveChild ==
    /\ terminal.stage="ChildPaymentCheckpoint"
    /\ OpenAbilities(terminal.child,Resolving(terminal.child))
    /\ board'=[board EXCEPT !.pool[Corp]=@+Gains[terminal.selected]]
    /\ terminal'=[terminal EXCEPT !.stage="FinishChild",!.child=Resolving(@)]
    /\ UNCHANGED <<flow,cursor>>

FinishChild ==
    /\ terminal.stage="FinishChild"
    /\ LET f == terminal.child
           g == [f EXCEPT !.stage="8.6.7g"]
           h == [g EXCEPT !.stage="8.6.7h"]
           i == [h EXCEPT !.stage="8.6.7i"]
           done == [i EXCEPT !.stage="Complete",!.complete=TRUE]
           returned == [done EXCEPT !.returned=TRUE]
           abilities == [playId |-> f.id,object |-> f.object,allPlayAbilitiesResolved |-> TRUE,
                         ownedTimingIds |-> {},returnedTimingIds |-> {},ownEndTriggersResolved |-> TRUE]
           cleanup == [playId |-> f.id,object |-> f.object,disposition |-> "Trash",
                       trashInstructionComplete |-> TRUE]
           remaining == [o \in DOMAIN terminal.objects \ {f.object} |-> terminal.objects[o]]
           resolved == [tag |-> "PlayResolved",object |-> f.object,kind |-> f.kind,
                        actor |-> f.actor,playId |-> f.id]
       IN /\ FinishPlayAbilities8(f,g,abilities)
          /\ FinishPlayCleanup8(g,h,terminal.objects,FALSE,FALSE,cleanup,{}, {},0)
          /\ MeetPlayResolvedConditions8(h,i,{resolved})
          /\ CompletePlay8(i,done)
          /\ IF terminal.selected=IPO
             THEN terminal'=[terminal EXCEPT !.stage="TerminalReaction",!.child=done,
                              !.removed=@ \ {terminal.selected},!.objects=remaining,
                              !.events=Append(@,ChildFinished(f.id,board.pool[Corp]))]
             ELSE /\ ReturnPlayToCaller8(done,returned,TRUE,ChildCaller)
                  /\ terminal'=[terminal EXCEPT !.stage="Choose",!.child=returned,
                                   !.returned=Append(@,returned),
                                   !.removed=@ \ {terminal.selected},!.objects=remaining,
                                   !.events=Append(@,ChildFinished(f.id,board.pool[Corp]))]
    /\ UNCHANGED board
    /\ flow'=[flow EXCEPT !.discard=Append(@,terminal.selected)]
    /\ UNCHANGED cursor

EndEvent(kind) == [kind |-> kind,id |-> 0,credits |-> board.pool[Corp]]
ForceIPOEnd ==
    /\ terminal.stage="TerminalReaction" /\ terminal.selected=IPO /\ "Terminal" \in terminal.child.subtypes
    /\ terminal.child.complete /\ ~terminal.child.returned
    /\ LET abilities == {terminal.parent.id,terminal.child.id}
           old == [turn |-> cursor.turn,ending |-> FALSE,step |-> cursor.step,
                   remainingSteps |-> <<"5.6.2c","5.6.2a">>,openWindows |-> {"IPOReaction"},
                   priority |-> "none",pending |-> {},pendingWindow |-> NoEntries,
                   completedActions |-> {},completedAbilities |-> {},
                   resolvingActions |-> {terminal.action.id},resolvingAbilities |-> abilities,
                   checkpointDue |-> FALSE]
           ended == [old EXCEPT !.ending=TRUE,!.step="EndingCheckpoint",!.remainingSteps= <<>>,
                     !.openWindows={},!.completedActions={terminal.action.id},!.completedAbilities=abilities,
                     !.resolvingActions={},!.resolvingAbilities={},!.checkpointDue=TRUE]
           events == {ActionPhaseEndEvent5(cursor.turn)}
       IN /\ ForceActionPhaseEnd5(old,ended,Corp,TRUE,events)
          /\ terminal'=[terminal EXCEPT !.stage="PhaseEndCheckpoint",!.ending=ended,
                           !.action.status="Complete",!.endClicks=flow.clicks[Corp],!.endEvents=events,
                           !.events=Append(@,EndEvent("PhaseEnd"))]
    /\ cursor'=[cursor EXCEPT !.phaseEndMet=TRUE]
    /\ UNCHANGED <<board,flow>>

DrainPhaseEndCheckpoint ==
    /\ terminal.stage="PhaseEndCheckpoint"
    /\ LET after == [terminal.ending EXCEPT !.step="EndingReactions",!.checkpointDue=FALSE]
       IN /\ ActionPhaseEndCheckpoint5(terminal.ending,after,TRUE)
          /\ terminal'=[terminal EXCEPT !.stage="PhaseEndReactions",!.ending=after,
                           !.events=Append(@,EndEvent("CheckpointDone"))]
    /\ UNCHANGED <<board,flow,cursor>>

EnterDiscard ==
    /\ (terminal.stage="PhaseEndReactions"
        \/ (SkipEndCheckpoint /\ terminal.stage="PhaseEndCheckpoint"))
    /\ LET after == [terminal.ending EXCEPT !.turn.phase="Discard",!.ending=FALSE,!.step="DiscardStep"]
       IN /\ (IF terminal.stage="PhaseEndCheckpoint" THEN TRUE
              ELSE ActionPhaseEndDrain5(terminal.ending,after,TRUE))
          /\ terminal'=[terminal EXCEPT !.stage="DiscardEntry",!.ending=after]
          /\ cursor'=[cursor EXCEPT !.turn=after.turn,!.step="5.6.3a",!.decision="None"]
    /\ UNCHANGED <<board,flow>>

DiscardWindow ==
    /\ terminal.stage="DiscardEntry"
    /\ LET hand == SetupRange(board.hand[Corp])
           pos == [hand |-> hand,discard |-> SetupRange(flow.discard),
                   faces |-> [c \in hand |-> "Up"]]
       IN CorpDiscardAtStep5(cursor,pos,pos,FALSE,MaximumHandSize5(Corp,0,0),{},TRUE,"None",{})
    /\ Advance /\ UNCHANGED board
    /\ flow'=[flow EXCEPT !.status="PaidCheckpoint",!.priority=Corp,
                          !.passSeen=FALSE,!.history= <<>>,!.checkpoints=0]
    /\ terminal'=[terminal EXCEPT !.stage="DiscardWindow"]

CloseDiscardWindow ==
    /\ terminal.stage="DiscardWindow"
    /\ CASE flow.status="PaidCheckpoint" -> PaidCheckpoint
         [] flow.status="PaidReady" -> PaidChoiceAt("DiscardClickLoss")
         [] OTHER -> FALSE
    /\ UNCHANGED terminal

LoseRemainingClicks ==
    /\ terminal.stage="DiscardWindow" /\ flow.status="DiscardClickLoss"
    /\ LET clicks == [flow.clicks EXCEPT ![Corp]=0]
       IN /\ CorpLoseClicksAtStep5(cursor,flow.clicks,clicks)
          /\ flow'=[flow EXCEPT !.clicks=clicks]
    /\ Advance /\ UNCHANGED board
    /\ terminal'=[terminal EXCEPT !.stage="Done"]

ProgressTerminal ==
    /\ UNCHANGED <<profile,mode>>
    /\ IF terminal.stage="Opening" THEN PlayOpening
       ELSE
       /\ UNCHANGED <<installed,decisions,allotment,loop,discardState,round>>
       /\ (\/ Window \/ StartTerminalAction \/ StartParent \/ PayParent \/ ResolveParent
            \/ \E c \in Children: ChooseChild(c)
            \/ PayChild \/ ResolveChild \/ FinishChild \/ ForceIPOEnd
            \/ DrainPhaseEndCheckpoint \/ EnterDiscard \/ DiscardWindow
            \/ CloseDiscardWindow \/ LoseRemainingClicks)

TerminalNext == ProgressTerminal \/ (terminal.stage="Done" /\ UNCHANGED terminalVars)
TerminalSpec == TerminalInit /\ [][TerminalNext]_terminalVars /\ WF_terminalVars(ProgressTerminal)

ExpectedChildren == IF terminal.first=IPO THEN <<IPO>> ELSE <<HedgeFund,IPO>>
ExpectedChildEvents ==
    IF terminal.first=IPO
    THEN <<Paid(1,0),ChildFinished(1,13)>>
    ELSE <<Paid(1,3),ChildFinished(1,12),Paid(2,4),ChildFinished(2,17)>>

PlayIdentifiers ==
    /\ IF terminal.child= <<>> THEN Len(terminal.children)=0
       ELSE /\ terminal.child.id=Len(terminal.children)
            /\ terminal.child.caller=ChildCaller
            /\ terminal.child.object=102+terminal.child.id
            /\ IF terminal.child.complete
               THEN terminal.selected \in SetupRange(flow.discard)
               ELSE terminal.objects[terminal.child.object].card=terminal.selected
    /\ \A i \in 1..Len(terminal.returned):
          /\ terminal.returned[i].id=i /\ terminal.returned[i].caller=ChildCaller
          /\ terminal.returned[i].returned
          /\ terminal.returned[i].object=102+i
          /\ terminal.children[i] \in SetupRange(flow.discard)

TerminalCutsContinuation ==
    terminal.endClicks>=0 =>
        /\ terminal.stage \in {"PhaseEndCheckpoint","PhaseEndReactions","DiscardEntry","DiscardWindow","Done"}
        /\ terminal.children=ExpectedChildren
        /\ Drop(flow.discard,Cardinality(discardState.selected))=ExpectedChildren
        /\ Len(terminal.returned)=Len(terminal.children)-1
        /\ terminal.child.complete /\ ~terminal.child.returned
        /\ terminal.action.id \in terminal.ending.completedActions
        /\ terminal.parent.id \in terminal.ending.completedAbilities
        /\ SetupRange(board.hand[Corp]) \cap Operations = IF terminal.first=IPO THEN {HedgeFund} ELSE {}
        /\ board.pool[Corp]=IF terminal.first=IPO THEN 13 ELSE 17

EndOrderAndClicks ==
    terminal.endClicks>=0 =>
        /\ terminal.endClicks=2
        /\ flow.clicks[Corp]=IF terminal.stage="Done" THEN 0 ELSE 2
        /\ terminal.endEvents={ActionPhaseEndEvent5(cursor.turn)}
        /\ LET endEvents == Append(ExpectedChildEvents,EndEvent("PhaseEnd"))
           IN terminal.events=IF terminal.stage="PhaseEndCheckpoint"
                              THEN endEvents ELSE Append(endEvents,EndEvent("CheckpointDone"))
        /\ CASE terminal.stage="PhaseEndCheckpoint" ->
                   cursor.turn.phase="Action" /\ terminal.ending.checkpointDue
             [] terminal.stage="PhaseEndReactions" ->
                   cursor.turn.phase="Action" /\ ~terminal.ending.checkpointDue
             [] OTHER -> cursor.turn.phase="Discard" /\ ~terminal.ending.ending
        /\ (terminal.stage="Done" => cursor.step="5.6.3d")

PriorTurnEarned ==
    IF ~EarnStartingPosition THEN TRUE ELSE
    /\ round.secondDrained => terminal.tagged
    /\ terminal.tagged => ActivistActive /\ cursor.turn.id=3 /\ cursor.turn.formalBegun
    /\ terminal.stage#"Opening" =>
        /\ terminal.tagged /\ loop.starts=3 /\ loop.finishes=3
        /\ loop.frame.key=BasicActionKey5(Corp,"GainCredit")
        /\ round.completed=4 /\ board.pool[Runner]=7
        /\ (terminal.stage="Window" => board.pool[Corp]=8)

EventuallyDiscardClickLoss == <>(terminal.stage="Done")

=============================================================================
