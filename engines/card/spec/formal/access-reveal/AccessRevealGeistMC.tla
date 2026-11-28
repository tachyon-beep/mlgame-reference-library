-------------------------- MODULE AccessRevealGeistMC -------------------------
EXTENDS DrawFrameStore, Section10, Section10Cards, Section9Cards

VARIABLES s, childDraw
vars == <<s,childDraw>>
LOCAL Base == INSTANCE AccessRevealMC WITH s <- s

Corp == "Corp"
Runner == "Runner"
Snare == Base!SnareA
Decoy == 21
Geist == 22
DrawnCard == 3
TagWindow == 501
GeistWindow == 502
DecoyAbility == 510
GeistAbility == 511
DecoyTransaction == 520
GeistMember == 521
DrawId == 531
Empty == EmptyDrawMap

AddSources(o) ==
    LET decoy == [o[Base!Imp] EXCEPT !.card="decoy", !.definition="decoy", !.kind="Resource"]
        geist == [decoy EXCEPT !.card="armand_geist_walker_tech_lord", !.definition="armand_geist_walker_tech_lord",
                              !.zone="RunnerIdentity", !.loc="RunnerIdentity", !.area="None",
                              !.kind="Identity", !.installed=FALSE]
        put == DrawInsert(DrawInsert(o,Decoy,decoy),Geist,geist)
    IN [put EXCEPT ![DrawnCard]=DrawZone(@,"RunnerDeck","None")]
Init ==
    LET o == AddSources(Base!InitialObjects("Modern"))
    IN /\ s=[stage |-> "Action",objects |-> o,used |-> DOMAIN o,
              first |-> Snare,printing |-> "Modern",deck |-> Base!Ordering(Snare),
              turn |-> [OpenTurn5(Runner,4,[p \in SetupPlayers |-> 2]) EXCEPT !.formalBegun=TRUE],
              clicks |-> 4,corpCredits |-> 4,initialCorpCredits |-> 4,layout |-> Base!Layout,
              action |-> <<>>,run |-> NoRun6,runReturn |-> <<>>,breach |-> <<>>,access |-> <<>>,memory |-> <<>>,
              history |-> Empty,movementHistory |-> Empty,reveal |-> <<>>,revealEvents |-> {},
              onAccess |-> "None",onCost |-> <<>>,tagEvent |-> <<>>,damage |-> <<>>,damageEvents |-> {},
              mid |-> "None",midPayment |-> <<>>,archive |-> 0,impUses |-> 0,accessEnd |-> {},
              runnerDeck |-> <<DrawnCard>>, heapDecoy |-> 0, windows |-> <<>>, usedWindows |-> {},
              remainingTags |-> Empty, useEvent |-> <<>>, drawReceipt |-> <<>>, decision |-> "None",
              outcome |-> "Playing", evidence |-> <<>>, heldCaller |-> <<>>]
       /\ childDraw=Empty

TagInstruction == [id |-> 541,abilityInstance |-> 540,index |-> 1]
Site == AccessPrioritySite9(s.turn,s.access,s.objects)
AtPriority(w) == [w EXCEPT !.stage="Ready", !.checkpoint=w.id*20+w.reception]
Receive(stack,after) ==
    LET w == WindowTop9(stack)
        ready == AtPriority(w)
        receipt == [tag |-> "NormalPriorityCheckpoint",id |-> ready.checkpoint,windowId |-> w.id,
                     reception |-> w.reception,player |-> w.priority,complete |-> TRUE,reactionsDrained |-> TRUE]
    IN /\ after=ReplaceWindowTop9(stack,ready) /\ CheckpointPriority9(stack,after,receipt)
Pass(stack,after,context) ==
    LET w == WindowTop9(stack)
    IN /\ after=ReplaceWindowTop9(stack,PassPriorityFrame9(w)) /\ PassPriority9(stack,after,w.priority,context)
FinishOption(stack,after) ==
    LET w == WindowTop9(stack)
        payment == [tag |-> "PriorityOptionPayment",windowId |-> w.id,option |-> w.busy,
                    transactionId |-> w.busyTransaction,allTriggerCostsPaid |-> TRUE,costCheckpointAndReactionsDrained |-> TRUE]
        receipt == [tag |-> "PriorityOptionReturn",windowId |-> w.id,option |-> w.busy,transactionId |-> w.busyTransaction,
                    triggerPayment |-> payment,allCostsPaid |-> TRUE,optionComplete |-> TRUE,childrenReturned |-> TRUE,reactionsDrained |-> TRUE]
    IN /\ after=ReplaceWindowTop9(stack,CompletePriorityOptionFrame9(w)) /\ CompletePriorityOption9(stack,after,receipt)

OpenTagInterrupt ==
    LET w == NewPriorityWindow9(TagWindow,"Interrupt",Site,Empty,1,NoTimingRef9,TagInstruction,1)
        receipt == [tag |-> "PriorityWindowOpening",windowId |-> w.id,kind |-> "Interrupt",site |-> Site,
                     members |-> {},instances |-> Empty,group |-> 1,beginning |-> NoTimingRef9,
                     instruction |-> TagInstruction,effectRevision |-> 1,modifiersExist |-> TRUE,
                     preparation |-> <<"ExpectedEffects","ReplacementEffects","ConditionalPending">>]
    IN /\ s.onAccess="Paid" /\ s.onCost.access=s.access.id
       /\ OpenPriorityWindow9(<<>>,<<w>>,w.id,"Interrupt",Site,Empty,receipt,s.usedWindows)
       /\ s'=[s EXCEPT !.stage="TagInterrupt", !.windows= <<w>>, !.usedWindows=@ \cup {w.id},
                      !.remainingTags=Base!Effects("Tags"), !.evidence=Append(@,"TagImminent")]

DecoyLegal ==
    IF Decoy \in DOMAIN s.objects THEN
       /\ s.objects[Decoy].installed /\ s.objects[Decoy].face="Up" /\ s.objects[Decoy].kind=CardFacts9["decoy"].kind
       /\ ExpectedEffectPreventable99(s.remainingTags,1) /\ s.remainingTags[1].value=1
    ELSE FALSE
CurrentTag ==
    [tag |-> "CurrentImminentEffect",windowId |-> TagWindow,instruction |-> TagInstruction,
     revision |-> IF s.decision="Used" /\ s.remainingTags[1].value=0 THEN 2 ELSE 1,
     relevantConditional |-> {},paidInterruptAbilities |-> IF DecoyLegal THEN {DecoyAbility} ELSE {}]
InterruptMenu(viewer) ==
    IF s.stage="TagInterrupt" THEN
       LET w == WindowTop9(s.windows)
       IN IF w.open /\ w.stage="Ready" /\ w.priority=viewer THEN
                {"Pass"} \cup (IF DecoyLegal /\ viewer=Runner THEN {"Decoy"} ELSE {})
          ELSE {}
    ELSE {}
PayDecoy ==
    LET w == WindowTop9(s.windows)
        option == PriorityOption9(DecoyAbility,"PaidInterrupt",Runner,DecoyAbility,0,
                                  ObjectAbilitySource9(Decoy),0,{})
        wAfter == StartPriorityOptionFrame9(w,option,DecoyTransaction)
        paid == ReplaceWindowTop9(s.windows,wAfter)
        legal == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                   option |-> option,legal |-> TRUE,active |-> TRUE,transactionId |-> DecoyTransaction,costsPayable |-> TRUE]
        fresh == FreshDrawMap(s.used,{Decoy})
        objects == DrawObjectBatch(s,{Decoy},fresh,"RunnerDiscard","Up")
        used == [tag |-> "PaidAbilityUsed",player |-> Runner,source |-> option.source,
                  ability |-> DecoyAbility,transaction |-> DecoyTransaction,costKinds |-> {"TrashSource"},
                  trashArrival |-> fresh[Decoy],access |-> s.access.id]
    IN /\ "Decoy" \in InterruptMenu(Runner)
       /\ BeginPriorityOption9(s.windows,paid,option,s.objects,legal,CurrentTag)
       /\ CardBatchTransfer8(s.objects,objects,{Decoy},fresh,s.used,"RunnerDiscard","Up",
                               [i \in {Decoy} |-> "RunnerDiscard"])
       /\ s'=[s EXCEPT !.stage="GeistPending", !.windows=paid, !.objects=objects,
                       !.used=@ \cup ImagesDrawMap(fresh), !.useEvent=used, !.heapDecoy=fresh[Decoy],
                       !.decision="Used", !.evidence=Append(@,"DecoyCost")]

TagInterrupt ==
    LET w == WindowTop9(s.windows)
    IN CASE ~w.open ->
             /\ PopClosedPriorityWindow9(s.windows,<<>>)
             /\ s'=[s EXCEPT !.stage=IF s.remainingTags[1].value=0 THEN "Damage" ELSE "TakeTag",
                            !.windows= <<>>, !.decision=IF @="None" THEN "Declined" ELSE @,
                            !.evidence=Append(@,"TagInstructionReady")]
         [] w.stage="NeedCheckpoint" ->
             LET ready == ReplaceWindowTop9(s.windows,AtPriority(w))
             IN /\ Receive(s.windows,ready)
                /\ s'=[s EXCEPT !.windows=ready]
         [] w.stage="Ready" ->
             \/ PayDecoy
             \/ LET passed == ReplaceWindowTop9(s.windows,PassPriorityFrame9(w))
                IN /\ "Pass" \in InterruptMenu(w.priority)
                   /\ Pass(s.windows,passed,CurrentTag)
                   /\ s'=[s EXCEPT !.windows=passed]
         [] OTHER -> FALSE

GeistQualifies ==
    /\ s.objects[Geist].zone="RunnerIdentity" /\ s.objects[Geist].face="Up"
    /\ s.objects[Geist].kind=CardFacts9["armand_geist_walker_tech_lord"].kind
    /\ s.useEvent.tag="PaidAbilityUsed" /\ s.useEvent.player=Runner
    /\ s.useEvent.costKinds={"TrashSource"} /\ s.useEvent.source=ObjectAbilitySource9(Decoy)
    /\ s.useEvent.access=s.access.id /\ s.useEvent.transaction=DecoyTransaction
    /\ Decoy \notin DOMAIN s.objects /\ s.objects[s.useEvent.trashArrival].card="decoy"
OpenGeist ==
    LET membership == [id \in {GeistMember} |-> ConditionalInstance9(id,GeistAbility,ObjectAbilitySource9(Geist),Runner,TRUE,2,GeistWindow,FALSE)]
        w == NewPriorityWindow9(GeistWindow,"Reaction",Site,membership,2,NoTimingRef9,Empty,0)
        receipt == [tag |-> "PriorityWindowOpening",windowId |-> w.id,kind |-> "Reaction",site |-> Site,
                    members |-> DOMAIN membership,instances |-> membership,group |-> 2,beginning |-> NoTimingRef9,
                    instruction |-> Empty,effectRevision |-> 0,preparation |-> <<"ConditionsMet","PendingGroup">>]
        after == Append(s.windows,w)
    IN /\ GeistQualifies /\ WindowTop9(s.windows).busyTransaction=DecoyTransaction
       /\ OpenPriorityWindow9(s.windows,after,w.id,"Reaction",Site,membership,receipt,s.usedWindows)
       /\ s'=[s EXCEPT !.stage="GeistReaction", !.windows=after, !.usedWindows=@ \cup {w.id}]

DrawCaller == [kind |-> "Conditional", source |-> Geist, instance |-> GeistMember,
                paidParent |-> DecoyTransaction, access |-> s.access.id]
StartGeist ==
    LET w == WindowTop9(s.windows)
        option == PriorityOption9(GeistAbility,"Conditional",Runner,GeistAbility,GeistMember,ObjectAbilitySource9(Geist),0,{})
        transaction == 550
        invoking == ReplaceWindowTop9(s.windows,StartPriorityOptionFrame9(w,option,transaction))
        legal == [tag |-> "PriorityOptionLegality",windowId |-> w.id,reception |-> w.reception,
                  option |-> option,legal |-> TRUE,active |-> TRUE,transactionId |-> transaction,costsPayable |-> TRUE]
        decks == [p \in SetupPlayers |-> IF p=Corp THEN s.deck ELSE s.runnerDeck]
        hands == [p \in SetupPlayers |-> IF p=Runner THEN AscendingIds(DamageGrip104(s.objects)) ELSE <<>>]
        discard == [p \in SetupPlayers |-> IF p=Runner THEN <<s.heapDecoy>> ELSE <<>>]
        initial == [OpenDrawStore(s.objects,decks,hands,discard) EXCEPT !.used=s.used]
    IN /\ GeistMember \in PendingOwned9(w,Runner,TRUE)
       /\ BeginPriorityOption9(s.windows,invoking,option,s.objects,legal,Empty)
       /\ PushDraw(initial,childDraw',DrawId,{Runner},[p \in {Runner} |-> 1],FALSE,Runner,GeistAbility,DrawCaller)
       /\ s'=[s EXCEPT !.stage="GeistDraw", !.windows=invoking, !.heldCaller=DrawCaller, !.evidence=Append(@,"GeistBegins")]

ReceiveGeist ==
    LET ready == ReplaceWindowTop9(s.windows,AtPriority(WindowTop9(s.windows)))
    IN /\ Receive(s.windows,ready)
       /\ s'=[s EXCEPT !.windows=ready]
       /\ UNCHANGED childDraw

PhysicalFacts ==
    [name \in {Base!Physical(i) : i \in Base!Cards} |->
      [owner |-> IF name \in {Base!Physical(i) : i \in Base!CorpIds} THEN Corp ELSE Runner]]
ProcessChildDraw ==
    LET b == DrawItem(childDraw).batch
    IN /\ CASE b.stage="SetAside" ->
                 IF b.countsReady THEN StageDraw(childDraw,childDraw')
                 ELSE DrawLock(childDraw,childDraw',b.amounts)
            [] b.stage="Checkpoint" -> StartDrawWindow(childDraw,childDraw')
            [] b.stage="DrawReactions" -> DrainDrawWindow(childDraw,childDraw')
            [] b.stage="Return" -> TransferDrawnToHands(childDraw,childDraw',PhysicalFacts)
            [] b.stage="Complete" -> ReturnDrawFrame(childDraw,childDraw',s.heldCaller)
            [] OTHER -> FALSE
       /\ s'=[s EXCEPT !.objects=childDraw'.objects, !.runnerDeck=childDraw'.decks[Runner], !.used=childDraw'.used,
              !.stage=IF Len(childDraw'.stack)=0 THEN "GeistFinish" ELSE @,
              !.drawReceipt=IF Len(childDraw'.stack)=0 THEN childDraw'.frames[DrawId].batch ELSE @,
              !.evidence=IF Len(childDraw'.stack)=0 THEN Append(@,"GeistDrawReturned") ELSE @]

FinishGeist ==
    LET w == WindowTop9(s.windows)
        after == ReplaceWindowTop9(s.windows,CompletePriorityOptionFrame9(w))
    IN /\ s.drawReceipt.returned /\ s.drawReceipt.caller=s.heldCaller
       /\ FinishOption(s.windows,after)
       /\ s'=[s EXCEPT !.stage="GeistDrain", !.windows=after]

DrainGeist ==
    LET w == WindowTop9(s.windows)
    IN CASE ~w.open ->
         /\ PopClosedPriorityWindow9(s.windows,<<s.windows[1]>>)
         /\ s'=[s EXCEPT !.stage="ResolveDecoy", !.windows= <<@[1]>>]
       [] w.stage="NeedCheckpoint" ->
         LET ready == ReplaceWindowTop9(s.windows,AtPriority(w))
         IN /\ Receive(s.windows,ready)
            /\ s'=[s EXCEPT !.windows=ready]
       [] w.stage="Ready" ->
         LET passed == ReplaceWindowTop9(s.windows,PassPriorityFrame9(w))
         IN /\ Pass(s.windows,passed,Empty)
            /\ s'=[s EXCEPT !.windows=passed]
       [] OTHER -> FALSE

ResolveDecoy ==
    LET w == WindowTop9(s.windows)
        after == ReplaceWindowTop9(s.windows,CompletePriorityOptionFrame9(w))
        effects == [s.remainingTags EXCEPT ![1].value=0]
    IN /\ Len(s.windows)=1 /\ w.busyTransaction=DecoyTransaction /\ s.drawReceipt.returned
       /\ PreventExpectedAmount99(s.remainingTags,effects,1,1)
       /\ FinishOption(s.windows,after)
       /\ s'=[s EXCEPT !.stage="TagInterrupt", !.windows=after, !.remainingTags=effects,
                      !.evidence=Append(@,"DecoyPrevents")]

BeginDamage ==
    LET c == Base!Context("Damage",411)
        w == Base!World(413)
        p == [key |-> DamagePacketKey104(c,1),contextId |-> c.id,imminenceId |-> c.imminenceId,
              effectId |-> 1,reference |-> Base!Reference,snapshotId |-> w.id,turnId |-> s.turn.id,
              source |-> Base!Reference.source,sourceCard |-> "snare",sourceSHA |-> CardFacts10["snare"].sourceSHA,
              verb |-> "Do",responsible |-> Corp,damageType |-> "Net",amount |-> 3]
        grip == DamageGrip104(s.objects)
        fatal == Cardinality(grip)<p.amount
        f == [packet |-> p,beforeObjects |-> s.objects,grip |-> grip,selected |-> {},
               selectionOrder |-> <<>>,selections |-> <<>>,policy |-> [id |-> 0],
               phase |-> IF fatal THEN "Flatlined" ELSE "Selecting",
               outcome |-> IF fatal THEN Corp ELSE "Playing",completion |-> [batchId |-> 0],finalObjects |-> Empty]
    IN /\ s.windows= <<>>
       /\ BeginDamage104(c,Base!Reference,w,1,CardFacts10,p,f,{},f.outcome,{})
       /\ s'=[s EXCEPT !.stage=IF fatal THEN "Flatline" ELSE "SelectDamage", !.outcome=f.outcome, !.damage=f,
                      !.evidence=Append(@,IF fatal THEN "Flatline" ELSE "DamageBegins")]

OrdinaryStep ==
    CASE s.stage="Action" -> Base!StartAction
      [] s.stage="ActionCost" -> Base!AfterActionCost
      [] s.stage="Initiation" -> Base!BeginRun
      [] s.stage="Movement" -> Base!Movement
      [] s.stage="Success" -> Base!OpenBreach
      [] s.stage="Select" -> Base!Select
      [] s.stage="BeginAccess" -> Base!BeginAccess
      [] s.stage="RunnerReactions" -> Base!PassRunnerReactions
      [] s.stage="CorpReactions" -> Base!ResolveCorpReactions
      [] s.stage="SnareCost" -> Base!DrainSnareCost
      [] s.stage="Tag" -> OpenTagInterrupt
      [] s.stage="TagInterrupt" -> TagInterrupt
      [] s.stage="GeistPending" -> OpenGeist
      [] s.stage="GeistFinish" -> FinishGeist
      [] s.stage="GeistDrain" -> DrainGeist
      [] s.stage="ResolveDecoy" -> ResolveDecoy
      [] s.stage="TakeTag" -> Base!Tag
      [] s.stage="Damage" -> BeginDamage
      [] s.stage="SelectDamage" -> Base!SelectDamage
      [] s.stage="TrashDamage" -> Base!TrashDamage
      [] s.stage="OpenMidAccess" -> Base!OpenMidAccess
      [] s.stage="MidAccess" -> Base!DeclineMid \/ Base!TakeMidOption
      [] s.stage="MidCost" -> Base!DrainMidCost
      [] s.stage="MidTrash" -> Base!TrashAccess
      [] s.stage="AfterAccess" -> Base!ReturnBreach
      [] s.stage="RunEnd" -> Base!ReturnRun
      [] OTHER -> FALSE

Move ==
    CASE s.stage="GeistReaction" ->
         IF WindowTop9(s.windows).stage="NeedCheckpoint" THEN ReceiveGeist ELSE StartGeist
      [] s.stage="GeistDraw" -> ProcessChildDraw
      [] OTHER -> OrdinaryStep /\ UNCHANGED childDraw
Next == Move \/ (s.stage \in {"Done","Flatline"} /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

GeistStages == {"GeistPending","GeistReaction","GeistDraw","GeistFinish","GeistDrain","ResolveDecoy"}
DrawView(viewer) ==
    LET cards == {i \in DOMAIN childDraw.objects : childDraw.objects[i].form="Card"}
        projected == [childDraw EXCEPT !.objects=[i \in cards |-> @[i]]]
    IN DrawObserver(projected,viewer,{}).ownAside
Observe(viewer) ==
    IF s.outcome=Corp THEN [current |-> "None",interrupt |-> {},drawn |-> Empty]
    ELSE [current |-> Base!CurrentFront(viewer),interrupt |-> InterruptMenu(viewer),
          drawn |-> IF s.stage="GeistDraw" THEN DrawView(viewer) ELSE Empty]

Chronology ==
    /\ (s.stage \in GeistStages =>
        /\ s.remainingTags[1].value=1
        /\ s.windows[1].busyTransaction=DecoyTransaction /\ s.damage= <<>>)
    /\ (s.stage="GeistReaction" /\ WindowTop9(s.windows).stage="Ready" =>
        ~CanPassPriority9(WindowTop9(s.windows),Empty))
    /\ (s.stage="GeistFinish" =>
        /\ s.drawReceipt.returned /\ s.runnerDeck= <<>> /\ DrawnCard \notin DOMAIN s.objects
        /\ Cardinality(DamageGrip104(s.objects))=3)
    /\ (s.decision="Used" =>
         /\ TagQuantity105(s.objects)=0 /\ Decoy \notin DOMAIN s.objects
         /\ s.objects[s.heapDecoy].card="decoy" /\ s.objects[s.heapDecoy].zone="RunnerDiscard"
         /\ s.objects[s.heapDecoy].face="Up"
         /\ (s.damage# <<>> =>
             s.evidence= <<"TagImminent","DecoyCost","GeistBegins","GeistDrawReturned","DecoyPrevents","TagInstructionReady","DamageBegins">>))

Observations ==
    /\ Base!Disclosure
    /\ (s.stage \in GeistStages => \A p \in SetupPlayers : Observe(p).current="Snare!")
    /\ (s.stage="GeistDraw" =>
        /\ Observe(Corp).drawn=Empty
        /\ (DOMAIN childDraw.transits # {} =>
              DOMAIN Observe(Runner).drawn=DOMAIN childDraw.transits))
    /\ (s.stage="Flatline" => \A p \in SetupPlayers :
        Observe(p)=[current |-> "None",interrupt |-> {},drawn |-> Empty])

Conservation ==
    LET ids == {i \in DOMAIN s.objects : s.objects[i].form="Card"}
        physical == {Base!Physical(i) : i \in Base!Cards} \cup {"decoy","armand_geist_walker_tech_lord"}
    IN /\ {s.objects[i].card : i \in ids}=physical
       /\ Cardinality(ids)=Cardinality(physical) /\ DOMAIN s.objects \subseteq s.used
       /\ DeckOrderValid7(s.objects,s.deck)
       /\ SetupRange(s.runnerDeck)={i \in DOMAIN s.objects : s.objects[i].zone="RunnerDeck"}

Terminal ==
    /\ (s.stage="Flatline" <=>
        s.outcome=Corp)
    /\ (s.stage="Flatline" =>
         /\ s.onAccess="Paid" /\ s.decision="Declined" /\ s.damage.phase="Flatlined"
         /\ s.evidence= <<"TagImminent","TagInstructionReady","Flatline">>
         /\ Cardinality(DamageGrip104(s.objects))=2 /\ TagQuantity105(s.objects)=1
         /\ s.archive=0 /\ s.mid="None" /\ s.access.active /\ ~s.access.returned
         /\ s.deck[1]=Snare /\ s.damageEvents={} /\ childDraw=Empty /\ Decoy \in DOMAIN s.objects)
    /\ (s.stage="Done" =>
         /\ s.outcome="Playing" /\ s.access.returned /\ s.breach.returned
         /\ IF s.onAccess="Paid"
             THEN s.decision="Used" /\ s.damage.phase="Complete" /\ Cardinality(s.damage.selected)=3
             ELSE s.decision="None" /\ Cardinality(DamageGrip104(s.objects))=2)

Completes == <>(s.stage \in {"Done","Flatline"})

NoSurvival == ~(s.stage="Done" /\ s.decision="Used" /\ s.mid="BasicTrash")
NoFlatline == s.stage#"Flatline"
NoDrawInspection == ~(s.stage="GeistDraw" /\ DOMAIN Observe(Runner).drawn# {})
NoCorpDecline == ~(s.stage="Done" /\ s.onAccess="Declined")
=============================================================================
