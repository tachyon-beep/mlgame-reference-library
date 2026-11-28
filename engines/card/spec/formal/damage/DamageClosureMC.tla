---- MODULE DamageClosureMC ----
EXTENDS InterruptDamageMC

CONSTANT Fault
PrivateTitle(w) == IF w="Left" THEN "diesel" ELSE "sure_gamble"
Worlds == {"Left","Right"}
Guru == "guru_davinder"
GuruSHA == "c59952ce25e92589635e5de331d8ccd0df505fe90435fbd277f2a96216edf0ae"
GuruRow == [Row(Guru,"Play","rig",TRUE,FALSE,"Up") EXCEPT !.side="Runner"]
PairBoard(w) ==
 ReplacementOverlay99([Board("Subroutine",4) EXCEPT ![2].card=PrivateTitle(w)],
                      [i \in {15} |-> Row(Katana,"Play","remote",TRUE,TRUE,"Up")])
ClosureInit ==
 \E initial \in {"FirstOpening","CostOffer"} :
 \E guru \in IF initial="CostOffer" THEN BOOLEAN ELSE {FALSE} :
 s=[phase |-> initial, disposition |-> "None", ordinal |-> NewWouldAccounting99, occurrence |-> 1, rev |-> 0,
    amount |-> 3, runner |-> 9, corp |-> 2, priorActual |-> 0, priority |-> "Runner", passed |-> FALSE,
    boards |-> [w \in Worlds |-> PairBoard(w)], selected |-> {}, guru |-> guru,
    costBoard |-> IF guru THEN ReplacementOverlay99(Board("Steal",4),[i \in {14} |-> GuruRow])
                          ELSE Board("Steal",4)]
RunPeriod == TimingRef9("Run",80)
Criterion ==
 [kind |-> "Damage", subtype |-> "Net", actor |-> "Corp", minimumPresent |-> TRUE,
  minimum |-> 1, serverPresent |-> TRUE, server |-> "remote"]
SourceId == IF s.occurrence=1 THEN 10 ELSE 15
LiveEffects == [Atom("Subroutine") EXCEPT ![1].value=s.amount, ![1].baseOrigin=ObjectAbilitySource9(SourceId)]
LiveRef == [source |-> LiveEffects[1].baseOrigin, revision |-> s.rev]
GroupKey == <<s.occurrence,1>>
FirstNetOrdinal == WouldOrdinalAtCurrent99(s.ordinal,GroupKey,RunPeriod,Criterion)
ToriOffer ==
 /\ s.phase="InterruptChoice" /\ s.priority="Corp" /\ s.amount>0
 /\ \A w \in Worlds :
      LET board == s.boards[w]
      IN /\ board[11].card=Tori /\ board[11].installed /\ board[11].rezzed
         /\ board[11].loc=board[SourceId].loc /\ board[SourceId].rezzed
 /\ s.corp>=2
 /\ IF Fault="CountActual" THEN s.priorActual=0 ELSE FirstNetOrdinal=1
RunChoices ==
 IF s.phase#"InterruptChoice" THEN {}
 ELSE {"Pass"} \cup (IF ToriOffer THEN {"Tori"} ELSE {})
      \cup (IF s.priority="Runner" /\ s.runner>=3 /\ s.amount>0 THEN {"PreventOne"} ELSE {})

RecordImminence ==
 /\ s.phase \in {"FirstOpening","SecondOpening"}
 /\ LET groups == InitialWouldGroups99(s.occurrence,LiveEffects)
        periods == {RunPeriod}
        order == <<1>>
        snapshot == 100+10*s.occurrence+s.rev
        receipt == [tag |-> "CurrentExpectedWouldObservation", id |-> snapshot,
                    contextId |-> s.occurrence, imminenceId |-> s.occurrence,
                    reference |-> LiveRef, snapshotId |-> snapshot, effects |-> LiveEffects,
                    groups |-> groups, periods |-> periods, order |-> order]
        key == [imminenceId |-> s.occurrence,context |-> WouldContextKey99(LiveRef)]
        witness == [group |-> GroupKey,descriptor |-> WouldDescriptor99(LiveEffects[1]),
                    periods |-> periods,serial |-> s.ordinal.serial+1,
                    reference |-> LiveRef,snapshotId |-> snapshot]
        after == [s.ordinal EXCEPT !.groups=ReplacementOverlay99(@,[g \in {GroupKey} |-> key]),
                  !.evidence=Append(@,witness),!.serial=@+1,!.observationIds=@ \cup {snapshot},
                  !.latest=ReplacementOverlay99(@,[i \in {s.occurrence} |-> receipt]),
                  !.observations=ReplacementOverlay99(@,[i \in {snapshot} |-> receipt])]
    IN /\ RecordWouldDescriptors99(s.ordinal,after,s.occurrence,s.occurrence,LiveRef,snapshot,
                                    LiveEffects,groups,periods,order,receipt)
       /\ s'=[s EXCEPT !.ordinal=after,!.phase="InterruptChoice"]
PreventFirst ==
 /\ "PreventOne" \in RunChoices
 /\ PreventExpectedAmount99(LiveEffects,[LiveEffects EXCEPT ![1].value=@-1],1,1)
 /\ s'=[s EXCEPT !.amount=@-1,!.runner=@-3,!.rev=@+1,!.passed=FALSE]
ClosurePass ==
 /\ "Pass" \in RunChoices
 /\ s'=[s EXCEPT !.priority=TurnOtherPlayer5(@),!.passed=TRUE,
                 !.phase=IF s.passed THEN "DamageDue" ELSE @]
ChooseFirstTori ==
 /\ "Tori" \in RunChoices
 /\ s'=[s EXCEPT !.phase="ToriBoundary"]
FirstOmitted ==
 /\ s.phase="DamageDue" /\ s.occurrence=1 /\ s.amount=0
 /\ LET world == [id |-> 150, outcome |-> "Playing"]
        context == [id |-> 1, currentRef |-> LiveRef, currentWorld |-> world.id, phase |-> "Resolving",
                    templates |-> Atom("Subroutine"),state |-> [effects |-> LiveEffects],
                    actualEffects |-> ActualExpectedEffects99(LiveEffects)]
        omission == [tag |-> "NoActualDamagePacket",contextId |-> context.id,reference |-> LiveRef,
                     effectId |-> 1,snapshotId |-> world.id]
    IN /\ DamageOmitted104(context,LiveRef,world,1,omission)
       /\ s'=[s EXCEPT !.phase="BetweenEncounters"]
EnterSecond ==
 /\ s.phase="BetweenEncounters"
 /\ s'=[s EXCEPT !.phase="SecondOpening",!.occurrence=2,!.amount=3,!.rev=0,!.priority="Runner",!.passed=FALSE]
ObserveFirstDamage ==
 /\ s.phase="DamageDue" /\ s.occurrence=1 /\ s.amount>0
 /\ s'=[s EXCEPT !.phase="FirstDamageBoundary",!.priorActual=s.amount]

(* A fresh public trash is the only route by which a private title enters
   the Corp projection. The same sampled positions drive both worlds. *)
GripTitles(objects) == [id \in DamageGrip104(objects) |-> objects[id].card]
PublicHeap(objects) ==
 [id \in {i \in DOMAIN objects : objects[i].zone="RunnerDiscard"} |-> objects[id].card]
CorpView(w) ==
 LET objects == s.boards[w]
 IN [phase |-> s.phase, ordinal |-> FirstNetOrdinal, gripSize |-> Cardinality(DamageGrip104(objects)),
     heap |-> PublicHeap(objects), menu |-> IF s.priority="Corp" THEN RunChoices ELSE {},
     private |-> IF Fault="LeakGrip" THEN GripTitles(objects) ELSE Empty]
RunnerView(w) ==
 [public |-> CorpView(w), grip |-> GripTitles(s.boards[w]),
  menu |-> IF s.priority="Runner" THEN RunChoices ELSE {}]
PairedWorld(w) == [id |-> 160, turn |-> [id |-> 1], objects |-> s.boards[w], outcome |-> "Playing"]
PairedContext ==
 [id |-> 2, imminenceId |-> 2, currentRef |-> LiveRef, currentWorld |-> 160, phase |-> "Resolving",
  templates |-> LiveEffects,state |-> [effects |-> LiveEffects],actualEffects |-> ActualExpectedEffects99(LiveEffects)]
PairedPacket ==
 [key |-> DamagePacketKey104(PairedContext,1), contextId |-> 2, imminenceId |-> 2,
  effectId |-> 1, reference |-> LiveRef, snapshotId |-> 160, turnId |-> 1,
  source |-> LiveEffects[1].baseOrigin, sourceCard |-> Katana, sourceSHA |-> CardSHA(Katana),
  verb |-> "Do", responsible |-> "Corp", damageType |-> "Net", amount |-> s.amount]
PairFrame(w) ==
 [packet |-> PairedPacket,beforeObjects |-> s.boards[w],grip |-> DamageGrip104(s.boards[w]),
  selected |-> {},selectionOrder |-> <<>>,selections |-> <<>>,policy |-> [id |-> 0],
  phase |-> "Selecting",outcome |-> "Playing",completion |-> [batchId |-> 0],finalObjects |-> Empty]
PairReceipt(w, selected) ==
 [tag |-> "ActualRandomDamageSelection",packet |-> PairedPacket.key,reference |-> LiveRef,
  population |-> PairFrame(w).grip,amount |-> s.amount,selected |-> selected,actor |-> "Corp"]
PairReady(w, selected) ==
 [PairFrame(w) EXCEPT !.selected=selected, !.selections = <<PairReceipt(w,selected)>>, !.phase="ReadyToTrash"]
PublicationSample ==
 /\ s.phase="DamageDue" /\ s.occurrence=2
 /\ \A w \in Worlds :
      BeginDamage104(PairedContext,LiveRef,PairedWorld(w),1,CardFacts,PairedPacket,PairFrame(w),{},"Playing",{})
 /\ s'=[s EXCEPT !.phase="PublicationBoundary"]
SamplePaired ==
 /\ s.phase="PublicationBoundary"
 /\ \E selected \in RandomDamageChoices104(PairFrame("Left").grip,s.amount):
    /\ \A w \in Worlds :
      SelectDamageRandomBatch104(PairFrame(w),PairReady(w,selected),s.boards[w],selected,"Corp",PairReceipt(w,selected))
    /\ s'=[s EXCEPT !.selected=selected,!.phase="PrivateSample"]
PublishPaired ==
 /\ s.phase="PrivateSample"
 /\ LET successors == [i \in s.selected |-> i+100]
        after == [w \in Worlds |-> DamageOwnerMoveMap104(s.boards[w],s.selected,successors,"Runner")]
        movement == MovementEvent8(161,"Trash",s.selected)
        history == [i \in {161} |-> movement]
    IN /\ \A w \in Worlds :
             LET before == PairReady(w,s.selected)
                 event == DamageSufferedEvent104(before,161,successors)
                 complete == [before EXCEPT !.phase="Complete",!.finalObjects=after[w],
                                !.completion=[batchId |-> 161,damageEvent |-> event,movementEvent |-> movement]]
             IN ResolveDamageBatch104(before,complete,s.boards[w],after[w],successors,DOMAIN s.boards[w],
                                        Owners,Empty,Empty,history,161,{movement,event})
       /\ s'=[s EXCEPT !.boards=after,!.phase="Published"]

GuruActive ==
 /\ 14 \in DOMAIN s.costBoard /\ s.costBoard[14].installed
 /\ s.costBoard[14].card=Guru
GuruFacts == [sha |-> GuruSHA, forced |-> TRUE, types |-> {"Net","Meat"}]
StealExpected == Atom("Steal")
CostDeniedByGuru ==
 /\ GuruActive /\ GuruFacts.forced /\ StealExpected[1].damageType \in GuruFacts.types
 /\ PreventExpectedAllDamageOrTags99([StealExpected EXCEPT ![1].preventable=TRUE],Empty,1)
CostPayable ==
 Cardinality(DamageGrip104(s.costBoard))>=StealExpected[1].value /\
 (Fault="IgnoreGuru" \/ ~CostDeniedByGuru)
CostMenu == {"Decline"} \cup (IF CostPayable THEN {"Pay"} ELSE {})
Agenda == [kind |-> IF s.costBoard[13].card=Obokata THEN "Agenda" ELSE "None"]
CostDisposition == AccessStealDisposition7(Agenda,TRUE,TRUE,CostPayable,TRUE)
ResolveCostChoice ==
 /\ s.phase="CostOffer"
 /\ \E choice \in CostMenu :
    LET disposition == AccessStealDisposition7(Agenda,TRUE,choice="Pay",CostPayable,TRUE)
    IN s'=[s EXCEPT !.phase="CostChoiceResolved", !.disposition=disposition]

ClosureNext ==
 \/ RecordImminence \/ PreventFirst \/ ClosurePass \/ ChooseFirstTori \/ FirstOmitted \/ EnterSecond
 \/ ObserveFirstDamage \/ PublicationSample \/ SamplePaired \/ PublishPaired \/ ResolveCostChoice
 \/ (s.phase \in {"ToriBoundary","FirstDamageBoundary","Published","CostChoiceResolved"} /\ UNCHANGED s)
OrdinalIntegrity ==
 /\ (s.phase="InterruptChoice" => FirstNetOrdinal=s.occurrence)
 /\ (s.occurrence=2 => s.priorActual=0 /\ ~ToriOffer)
HiddenGrip ==
 IF s.phase="Published" /\ 2 \in s.selected
 THEN CorpView("Left")#CorpView("Right")
 ELSE CorpView("Left")=CorpView("Right")
GripOwner ==
 IF s.phase="Published" /\ 2 \in s.selected
 THEN RunnerView("Left").grip=RunnerView("Right").grip
 ELSE RunnerView("Left").grip#RunnerView("Right").grip
CostGuard ==
 /\ ("Pay" \in CostMenu)=~s.guru
 /\ (s.guru => CostDisposition="Unable" /\ s.disposition#"Steal")
 /\ (s.phase="CostChoiceResolved" => s.disposition \in {"DeclineAdditional","Steal"})
====
