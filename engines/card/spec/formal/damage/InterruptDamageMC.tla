---- MODULE InterruptDamageMC ----
EXTENDS Section10

CONSTANT AllowCostPrevention
VARIABLE s

Empty == [i \in {} |-> i]
Katana == "neural_katana"
Tori == "tori_hanzo"
Filter == "feedback_filter"
Obokata == "obokata_protocol"
GripCard(i) == IF i=4 THEN "diesel" ELSE "sure_gamble"
Sources == {Katana, Tori, Filter, Obokata}
CardSHA(c) ==
 CASE c=Katana -> "1c6d3f5bb18d78bdd17f8c13977225b1597f0c5db9efa861737ca098b32be17b"
   [] c=Tori -> "84e032d6339740f5ad950e0b7c745220eb52341c7e3387cd159697d2f2bd16b1"
   [] c=Filter -> "5ef95632be7835274b38c05fd50d1051fd3f65ae37b71a45058839997d082afa"
   [] c=Obokata -> "b2d568331813773ba8e2b4ac254c4d6e5a00e05a132998f89c1b3205d3aad2ac"
CardFacts == [c \in Sources |-> [side |-> IF c=Filter THEN "Runner" ELSE "Corp", sourceSHA |-> CardSHA(c)]]
Owners == [c \in {GripCard(1), GripCard(4), Filter} |-> "Runner"]
Row(c, zone, loc, installed, rezzed, face) ==
 [card |-> c, form |-> "Card", side |-> IF c \in {Filter,GripCard(1),GripCard(4)} THEN "Runner" ELSE "Corp", kind |-> "None", zone |-> zone, loc |-> loc,
  installed |-> installed, face |-> face, front |-> face="Up", rezzed |-> rezzed,
  host |-> 0, placedBy |-> "None", virtual |-> FALSE, agendaPoints |-> 0, marks |-> {}]
Board(profile, grip) ==
 [i \in (1..grip) \cup {10,11,12,13} |->
    CASE i=10 -> Row(Katana,"Play","remote",TRUE,TRUE,"Up")
      [] i=11 -> Row(Tori,"Play","remote",TRUE,TRUE,"Up")
      [] i=12 -> Row(Filter,"Play","rig",TRUE,FALSE,"Up")
      [] i=13 -> Row(Obokata,"Play",IF profile="Steal" THEN "remote" ELSE "other-remote",TRUE,FALSE,"Down")
      [] OTHER -> Row(GripCard(i),"RunnerHand","grip",FALSE,FALSE,"NA")]
Atom(profile) ==
 LET cost == profile="Steal"
     card == IF cost THEN Obokata ELSE Katana
 IN [i \in {1} |-> [id |-> 1, kind |-> "Damage", value |-> IF cost THEN 4 ELSE 3, damageType |-> "Net",
            actor |-> IF cost THEN "Runner" ELSE "Corp", damageVerb |-> IF cost THEN "Suffer" ELSE "Do",
            lineage |-> 1, baseController |-> IF cost THEN "Runner" ELSE "Corp",
            targeted |-> FALSE, targetCard |-> 0, server |-> "remote",
            baseOrigin |-> ObjectAbilitySource9(IF cost THEN 13 ELSE 10),
            sourceCard |-> card, sourceSHA |-> CardFacts[card].sourceSHA, preventable |-> ~cost]]
Init ==
 \E profile \in {"Subroutine","Steal"} :
 \E grip \in IF profile="Subroutine" THEN 0..3 ELSE 3..4 :
 s=[profile |-> profile, grip |-> grip, objects |-> Board(profile,grip),
    stage |-> IF profile="Subroutine" THEN "Interrupt" ELSE "StealOffer",
    effects |-> Atom(profile), rev |-> 0, toriUsed |-> FALSE, filterTrashed |-> FALSE,
    corp |-> 2, runner |-> 3, priority |-> "Runner", passed |-> FALSE, frame |-> Empty,
    replacementTrace |-> <<>>, pending |-> "None", outcome |-> "Playing", followup |-> FALSE, events |-> {}, history |-> Empty, choices |-> <<>>]

Expected == s.effects[1]
CanPaySteal == Cardinality(DamageGrip104(s.objects)) >= 4
FilterLive == 12 \in DOMAIN s.objects /\ s.objects[12].installed
PreventionAllowed == ExpectedEffectPreventable99(s.effects,1) \/ AllowCostPrevention
ToriRelevant ==
 /\ s.profile="Subroutine" /\ s.objects[11].rezzed
 /\ s.objects[11].loc=s.objects[10].loc /\ ~s.toriUsed
 /\ Expected.damageType="Net" /\ Expected.value>0 /\ s.corp>=2
Menu ==
 CASE s.stage="StealOffer" -> {"DeclineSteal"} \cup (IF CanPaySteal THEN {"PaySteal"} ELSE {})
   [] s.stage="Interrupt" ->
       {"Pass"} \cup
       IF s.priority="Corp" THEN (IF ToriRelevant THEN {"ReplaceNet"} ELSE {})
       ELSE
          {choice \in {"PayPreventNet","TrashPreventCore"} :
            FilterLive /\ PreventionAllowed /\ Expected.value>0 /\
            IF choice="PayPreventNet" THEN Expected.damageType="Net" /\ s.runner>=3
            ELSE Expected.damageType="Core"}
   [] OTHER -> {}

OfferSteal ==
 \E choice \in Menu:
 /\ s.stage="StealOffer"
 /\ s'=[s EXCEPT !.choices=Append(@,choice),
                 !.stage=IF choice="DeclineSteal" THEN "Declined" ELSE IF AllowCostPrevention THEN "Interrupt" ELSE "BeginDamage"]

Pass ==
 /\ "Pass" \in Menu
 /\ s'=[s EXCEPT !.choices=Append(@,<<"Pass",s.priority>>),
          !.stage=IF s.passed THEN "BeginDamage" ELSE @,
          !.passed=TRUE, !.priority=TurnOtherPlayer5(@)]
PayInterrupt ==
 \E choice \in Menu \ {"Pass","DeclineSteal","PaySteal"}:
 LET trash == choice="TrashPreventCore"
     successors == [i \in {12} |-> 112]
     objects == IF trash THEN DamageOwnerMoveMap104(s.objects,{12},successors,"Runner") ELSE s.objects
     movement == MovementEvent8(12,"Trash",{12})
     history == [i \in {12} |-> movement]
 IN /\ s.stage="Interrupt"
    /\ IF trash THEN
          /\ CardBatchTransfer8(s.objects,objects,{12},successors,DOMAIN s.objects,"RunnerDiscard","Up",[i \in {12} |-> "discard"])
          /\ RecordMovement8(s.history,history,12,"Trash",{12},"Complete",TRUE,{movement})
       ELSE TRUE
    /\ s'=[s EXCEPT !.choices=Append(@,choice), !.stage="CostCheckpoint", !.pending=choice,
                     !.runner=IF choice="PayPreventNet" THEN @-3 ELSE @,
                     !.corp=IF choice="ReplaceNet" THEN @-2 ELSE @,
                     !.filterTrashed=trash, !.objects=objects, !.history=IF trash THEN history ELSE @]

AfterCostCheckpoint ==
 /\ s.stage="CostCheckpoint"
 /\ s'=[s EXCEPT !.stage="ResolveInterrupt"]

ToriReplacement ==
 [i \in {11} |-> [id |-> 11, source |-> ObjectAbilitySource9(11), sourceSHA |-> CardSHA(Tori),
                  pattern |-> [kind |-> "Damage", damageType |-> "Net", actor |-> "Corp",
                               minValue |-> 1, server |-> "remote"],
                  behavior |-> [mode |-> "Patch", fields |-> [damageType |-> "Core", value |-> 1]]]]
FinishReplacement ==
 /\ s.stage="ResolveInterrupt" /\ s.pending="ReplaceNet" /\ ~s.toriUsed
 /\ LET before == NewReplacementState99(s.effects)
        world == [id |-> 100+s.rev, controllers |-> Empty]
        choice == ReplacementDecision99(before,1,ToriReplacement,world,11,<<1>>)
        after == ReplacementNextState99(before,1,ToriReplacement,11,<<1>>,choice)
    IN /\ ApplyReplacementStep99(before,after,1,ToriReplacement,world,choice)
       /\ ReplacementPreparationComplete99(after,ToriReplacement)
       /\ s'=[s EXCEPT !.stage="Interrupt", !.effects=after.effects, !.rev=@+1,
                        !.passed=FALSE, !.pending="None", !.toriUsed=TRUE, !.replacementTrace=after.transformations]

FinishPrevention ==
 /\ s.stage="ResolveInterrupt" /\ s.pending \in {"PayPreventNet","TrashPreventCore"}
 /\ LET before == IF AllowCostPrevention THEN [s.effects EXCEPT ![1].preventable=TRUE] ELSE s.effects
        after == [before EXCEPT ![1].value=@-1]
    IN /\ PreventExpectedAmount99(before,after,1,1)
       /\ s'=[s EXCEPT !.stage="Interrupt", !.effects[1].value=@-1, !.rev=@+1, !.passed=FALSE, !.pending="None"]

Reference == [source |-> Expected.baseOrigin, revision |-> s.rev]
World == [id |-> 100+s.rev, turn |-> [id |-> 1], objects |-> s.objects, outcome |-> s.outcome]
Context == [id |-> 90, imminenceId |-> 91, phase |-> "Resolving", currentRef |-> Reference,
            currentWorld |-> World.id, templates |-> Atom(s.profile), state |-> [effects |-> s.effects],
            actualEffects |-> ActualExpectedEffects99(s.effects)]
Packet == [key |-> DamagePacketKey104(Context,1), contextId |-> Context.id, imminenceId |-> Context.imminenceId,
           effectId |-> 1, reference |-> Reference, snapshotId |-> World.id, turnId |-> World.turn.id,
           source |-> Expected.baseOrigin, sourceCard |-> Expected.sourceCard, sourceSHA |-> Expected.sourceSHA,
           verb |-> Expected.damageVerb, responsible |-> Expected.actor, damageType |-> Expected.damageType,
           amount |-> Expected.value]
Begin ==
 /\ s.stage="BeginDamage"
 /\ IF Expected.value=0
    THEN LET receipt == [tag |-> "NoActualDamagePacket",contextId |-> Context.id,reference |-> Reference,
                         effectId |-> 1,snapshotId |-> World.id]
         IN /\ DamageOmitted104(Context,Reference,World,1,receipt)
            /\ s'=[s EXCEPT !.stage="Omitted", !.events={receipt}]
    ELSE LET grip == DamageGrip104(s.objects)
             fatal == Packet.amount>Cardinality(grip)
             outcome == IF fatal THEN "Corp" ELSE "Playing"
             frame == [packet |-> Packet,beforeObjects |-> s.objects,grip |-> grip,selected |-> {},selectionOrder |-> <<>>,
                       selections |-> <<>>,policy |-> [id |-> 0],phase |-> IF fatal THEN "Flatlined" ELSE "Selecting",
                       outcome |-> outcome,completion |-> [batchId |-> 0],finalObjects |-> Empty]
         IN /\ BeginDamage104(Context,Reference,World,1,CardFacts,Packet,frame,{},outcome,{})
            /\ s'=[s EXCEPT !.stage=frame.phase, !.frame=frame, !.outcome=outcome]
Select ==
 /\ s.stage="Selecting"
 /\ \E selected \in RandomDamageChoices104(s.frame.grip,s.frame.packet.amount):
    LET packet == s.frame.packet
        receipt == [tag |-> "ActualRandomDamageSelection",packet |-> packet.key,reference |-> packet.reference,
                    population |-> s.frame.grip,amount |-> packet.amount,selected |-> selected,actor |-> packet.responsible]
        ready == [s.frame EXCEPT !.selected=selected, !.selections = <<receipt>>, !.phase="ReadyToTrash"]
    IN /\ SelectDamageRandomBatch104(s.frame,ready,s.objects,selected,packet.responsible,receipt)
       /\ s'=[s EXCEPT !.frame=ready, !.stage=ready.phase]
Resolve ==
 /\ s.stage="ReadyToTrash"
 /\ LET before == s.frame
        successors == [i \in before.selected |-> i+100]
        cardsAfter == DamageOwnerMoveMap104(s.objects,before.selected,successors,"Runner")
        added == IF before.packet.damageType="Core" THEN [i \in {120} |-> DamageCoreCounterRow104] ELSE Empty
        objects == ReplacementOverlay99(cardsAfter,added)
        movement == MovementEvent8(121,"Trash",before.selected)
        damage == DamageSufferedEvent104(before,121,successors)
        history == ReplacementOverlay99(s.history,[i \in {121} |-> movement])
        complete == [before EXCEPT !.phase="Complete", !.finalObjects=objects,
                                     !.completion=[batchId |-> 121,damageEvent |-> damage,movementEvent |-> movement]]
    IN /\ ResolveDamageBatch104(before,complete,s.objects,objects,successors,DOMAIN s.objects,
                               Owners,added,s.history,history,121,{movement,damage})
       /\ s'=[s EXCEPT !.frame=complete, !.objects=objects, !.events={movement,damage}, !.history=history, !.stage="Complete"]
Continue ==
 /\ s.stage="Complete"
 /\ DamageBatchReadyForConditionals104(s.frame,s.objects,s.frame.completion.damageEvent)
 /\ s'=[s EXCEPT !.stage="Returned", !.followup=TRUE]
End == s.stage \in {"Flatlined","Omitted","Returned","Declined"} /\ UNCHANGED s
Next == OfferSteal \/ Pass \/ PayInterrupt \/ AfterCostCheckpoint \/ FinishReplacement \/ FinishPrevention \/
        Begin \/ Select \/ Resolve \/ Continue \/ End

TimingAndMenus ==
 /\ (s.profile="Steal" => Menu \cap {"PayPreventNet","TrashPreventCore","ReplaceNet"}={})
 /\ (s.profile="Steal" /\ s.stage="StealOffer" => ("PaySteal" \in Menu)=(s.grip=4))
 /\ (s.stage="Interrupt" /\ s.priority="Runner" /\ s.toriUsed =>
       /\ "PayPreventNet" \notin Menu
       /\ ("TrashPreventCore" \in Menu)=(Expected.value=1 /\ FilterLive))
 /\ (s.toriUsed =>
       /\ s.corp=0 /\ Expected.damageType="Core" /\ Len(s.replacementTrace)=1
       /\ s.replacementTrace[1].chosen=11 /\ s.replacementTrace[1].inputEffect.damageType="Net")
 /\ (s.filterTrashed =>
       /\ ~FilterLive
       /\ s.objects[112].zone="RunnerDiscard"
       /\ Expected.value=(IF s.stage \in {"CostCheckpoint","ResolveInterrupt"} THEN 1 ELSE 0))
 /\ (s.stage \in {"CostCheckpoint","ResolveInterrupt"} =>
       /\ Menu={}
       /\ IF s.pending="ReplaceNet" THEN s.corp=0 /\ Expected.damageType="Net"
          ELSE IF s.pending="PayPreventNet" THEN s.runner=0 /\ Expected.damageType="Net"
          ELSE s.pending="TrashPreventCore" /\ s.filterTrashed /\ Expected.damageType="Core")

DamageBoundary ==
 /\ (s.stage="Flatlined" =>
       /\ s.outcome="Corp" /\ Expected.value>s.grip /\ s.events={} /\ ~s.followup
       /\ s.objects=s.frame.beforeObjects /\ s.frame.selected={})
 /\ (s.stage="Omitted" =>
       /\ Expected.value=0 /\ s.outcome="Playing" /\ Cardinality(DamageGrip104(s.objects))=s.grip
       /\ CoreDamageQuantity104(s.objects)=0)
 /\ (s.stage \in {"Complete","Returned"} =>
       /\ s.outcome="Playing" /\ Expected.value<=s.grip
       /\ Cardinality(DamageGrip104(s.objects))=s.grip-Expected.value
       /\ CoreDamageQuantity104(s.objects)=IF Expected.damageType="Core" THEN Expected.value ELSE 0
       /\ (s.profile="Steal" => Expected.value=4 /\ s.frame.packet.responsible="Runner"))
====
