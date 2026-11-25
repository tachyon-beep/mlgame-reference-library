------------------------- MODULE ConnectedReactionsMC --------------------------
EXTENDS DefenderActionMC, Section10

\* Reuse the recovered typed fixture constructors. The occurrences, registry
\* views, instruction effects and callers below are built from this game.
LOCAL Shapes == INSTANCE Section9MC WITH block9 <- 0

VARIABLE reactions
reactionVars == <<phaseVars,reactions>>
EmptyReactionMap == [k \in {} |-> k]
InsertReactionRow(rows,key,value) ==
    [k \in DOMAIN rows \cup {key} |-> IF k=key THEN value ELSE rows[k]]

OuterMandatory == 11
OuterOptional == 12
InactiveAbility == 13
NestedOptional == 21
NestedMandatory == 22
InactiveCard == 20
AbilityIds == {OuterMandatory,OuterOptional,InactiveAbility,NestedOptional,NestedMandatory}
AbilitySeat(id) == IF id \in {OuterOptional,NestedMandatory} THEN Runner ELSE Corp
OptionalAbility(id) == id \in {OuterOptional,NestedOptional}
AbilityAmount(id) == CASE id=OuterMandatory -> 1 [] id=OuterOptional -> 2
                          [] id=NestedOptional -> 3 [] id=NestedMandatory -> 4 [] OTHER -> 9
AbilityCard(b,id) == IF id=InactiveAbility THEN InactiveCard ELSE b.identity[AbilitySeat(id)]
AbilityKind(id) == IF id=InactiveAbility THEN "Operation" ELSE "Identity"
AbilityEvent(id) == IF id<20 THEN "ActionCompleted" ELSE "OuterCreditGained"

Definition(b,id) ==
    LET seat == AbilitySeat(id)
        source == ObjectAbilitySource9(AbilityCard(b,id))
        syntax == [Shapes!SyntaxFixture93(id,"Conditional",seat,AbilityKind(id),
                       <<TextUnit93(1,"Condition","Trigger",TRUE,0),Shapes!InstructionFixture93>>)
                     EXCEPT !.source=source]
        instruction == 700+id
    IN [syntax |-> syntax, activity |-> AbilityDefinition9(id,"Conditional",source,"Printed"),
        primaryKind |-> "Trigger", primaryCondition |-> 1, instructions |-> <<instruction>>,
        instructionHasWould |-> FALSE,
        trigger |-> [kinds |-> {AbilityEvent(id)}, subject |-> "Any", actor |-> Corp, side |-> "Any"],
        triggerRequirements |-> {}, optionalParts |-> {},
        effectChoices |-> IF OptionalAbility(id) THEN {{},{1}} ELSE {{1}},
        partsByInstruction |-> [i \in {instruction} |-> {1}], delayedEffect |-> 0, thisRun |-> FALSE]
Definitions(b) ==
    [key \in {ConditionalKey96(Definition(b,id)) : id \in AbilityIds} |-> Definition(b,key.ability)]

ReactionObject(b,id) ==
    LET side == CardFaces[id].side
        identity == id=b.identity[side]
        zone == IF identity THEN side \o "Identity" ELSE "CorpDeck"
    IN [card |-> id, form |-> "Card", side |-> side, kind |-> CardFaces[id].kind,
        zone |-> zone, loc |-> zone, face |-> IF identity THEN b.identityFace[side] ELSE "None",
        host |-> 0, installed |-> FALSE, rezzed |-> FALSE, marks |-> {},
        area |-> "None", server |-> "None", serverKind |-> "None", position |-> "None"]
ReactionObjects(b) ==
    [id \in {b.identity[Corp],b.identity[Runner]} \cup ({InactiveCard} \cap SetupRange(b.deck[Corp]))
       |-> ReactionObject(b,id)]
ReactionCardFacts(b) ==
    [id \in DOMAIN ReactionObjects(b) |-> [sourceSHA |-> "ConnectedReactionsSyntheticTextV1"]]
ReactionLexemes(b) ==
    LET definitions == Definitions(b)
        facts == ReactionCardFacts(b)
    IN [key \in DOMAIN definitions |->
      LET d == definitions[key]
          c == d.syntax.source.object
          sha == facts[c].sourceSHA
      IN [tag |-> "NormalizedAbilityLexemes", definition |-> d, source |-> d.syntax.source,
          card |-> c, sourceSHA |-> sha, mentions |-> EmptyReactionMap,
          origin |-> [tag |-> "AbilityTextOrigin", recipientSource |-> d.syntax.source,
                      provider |-> "Printed", card |-> c, sourceSHA |-> sha]]]

RawSnapshot(b,id,cp,point) ==
    Shapes!ConditionalSnapshotFixture96(id,cp,point,Definitions(b),ReactionObjects(b))
        @@ [pool |-> b.pool]
LiveSnapshot(b,ledger,id,cp,point) ==
    LET bound == SnapshotWithConditionalRegistry96(RawSnapshot(b,id,cp,point),ledger)
    IN [bound EXCEPT !.activationEpoch=ConditionalEpochMap96(ledger,bound.definitions),
                      !.activationSerial=ledger.activationSerial]
ReactionInit ==
    /\ ActionInit /\ profile="Ordinary" /\ mode="Plain"
    /\ reactions=[stage |-> "Seeking", ledger |-> EmptyReactionMap,
                   frames |-> EmptyReactionMap, sites |-> {}, chain |-> <<>>, stack |-> <<>>,
                   usedWindows |-> {}, nextCP |-> 1, returned |-> 0,
                   procedures |-> EmptyReactionMap, plans |-> EmptyReactionMap,
                   uses |-> EmptyReactionMap, turnUses |-> EmptyReactionMap,
                   events |-> EmptyReactionMap, entries |-> EmptyReactionMap,
                   receipts |-> <<>>, restorations |-> <<>>, childParent |-> <<>>, entry |-> <<>>, reactionReturn |-> 0]

OuterCaller == [kind |-> "ActionCompletion", turn |-> cursor.turn.id, action |-> loop.frame.id]
Occurrence(id,kind,b,source,effect,cp) ==
    Shapes!ConditionalEventFixture96(id,kind,source,Corp,Corp,
                    RawSnapshot(b,2000+id,cp,"ActualOccurrence"),effect)
NormalCheckpoint(s,kind,caller,events,resume,player) ==
    LET id == s.nextCP
        eventId == 500+id
        inside == {TimingRef9("TurnPhase",cursor.turn.id)}
        event == [tag |-> IF kind="Priority" THEN "PriorityAboutToBeReceived" ELSE "InstructionFinished",
                   id |-> eventId, caller |-> caller, complete |-> TRUE,
                   player |-> player, origin |-> "Ability",
                   instruction |-> IF kind="Priority" THEN "None" ELSE "Gain Credit"]
        site == [kind |-> kind, snapshotId |-> 1000+id, caller |-> caller, eventId |-> eventId, inside |-> inside]
        frame == NewCheckpoint103(id,caller,site.snapshotId,inside)
        context == [id |-> id, events |-> events, resume |-> resume]
    IN [state |-> [s EXCEPT !.frames=InsertReactionRow(@,id,frame),
             !.sites=@ \cup {CheckpointSiteKey103(site)}, !.chain=Append(@,context),
             !.nextCP=@+1, !.stage="Checkpoint"],
        frame |-> frame, id |-> id, site |-> site, event |-> event, inside |-> inside]
CheckOpenedCheckpoint(before,opening) ==
    BeginCheckpointSite103(before.sites,opening.state.sites,before.frames,opening.state.frames,
                           opening.frame,opening.id,opening.site,opening.event,opening.inside)

CompleteSourceAction ==
    /\ flow.status="ResolveAction" /\ loop.frame.key=BasicActionKey5(Corp,"GainCredit")
    /\ FinishCredit
    /\ LET previous == RawSnapshot(board,100,0,"PreviousCheckpoint")
           occurrence == Occurrence(1,"ActionCompleted",board',board.identity[Corp],loop.frame.id,1)
           batch == InsertReactionRow(EmptyReactionMap,1,occurrence)
           seeded == [reactions EXCEPT !.ledger=NewConditionalLedger96(previous), !.events=batch,
                        !.entry= <<board,board',cursor,flow,loop.frame>>]
           opening == NormalCheckpoint(seeded,"Instruction",OuterCaller,batch,"AfterRoot","None")
       IN /\ CheckOpenedCheckpoint(seeded,opening)
          /\ reactions'=opening.state

SeekingReaction ==
    CASE flow.status="TakeAction" ->
              /\ ActionStep /\ loop'.frame.key=BasicActionKey5(Corp,"GainCredit")
              /\ UNCHANGED <<allotment,reactions>>
      [] flow.status="ResolveAction" ->
              /\ CompleteSourceAction /\ UNCHANGED <<profile,mode,installed,decisions,allotment>>
      [] OTHER -> AdvanceGame /\ UNCHANGED reactions

ActiveContext == reactions.chain[Len(reactions.chain)]
ActiveFrame == reactions.frames[ActiveContext.id]
CheckpointData(frame,events) ==
    LET ledger == reactions.ledger
        begin == LiveSnapshot(board,ledger,frame.beginSnapshotId,frame.id,"CheckpointBeginning")
        current == [begin EXCEPT !.id=frame.snapshotId, !.point="10.3.1a"]
    IN [Shapes!ConditionalCheckpointFixture96(ledger,frame.id,begin,current,events) EXCEPT !.caller=frame.caller]
CheckpointInput(frame,events) ==
    LET defs == Definitions(board)
        cp == CheckpointData(frame,events)
        cond == Shapes!ConditionalConditionsFixture96(defs,events)
        candidates == CheckpointCandidates96(defs,reactions.ledger,cp,cond)
        allocation == [key \in candidates |-> frame.id*100+key.definition.ability]
        bindings == Shapes!ConditionalBindingsFixture96(candidates,frame.id,100+frame.id,frame.id)
    IN [route |-> "Ordinary", cp |-> cp, definitions |-> defs, lexemes |-> ReactionLexemes(board),
        conditions |-> cond, allocation |-> allocation, bindings |-> bindings,
        departures |-> EmptyReactionMap, holds |-> EmptyReactionMap,
        usedWindows |-> reactions.usedWindows, cardFacts |-> ReactionCardFacts(board)]
CommittedCheckpoint(x) ==
    Shapes!ConditionalCommittedFixture96(reactions.ledger,x.definitions,x.cp,x.allocation,x.bindings,x.holds)

AuthorizedOccurrences(frame) ==
    LET ids == CASE frame.caller.kind="ActionCompletion" -> {1}
                    [] frame.caller.kind="AbilityInstruction" ->
                         IF frame.caller.abilityInstance=100+OuterMandatory THEN {2} ELSE {}
                    [] OTHER -> {}
    IN [id \in ids |-> reactions.events[id]]

RecognizeLiveCheckpoint ==
    LET f == ActiveFrame
        x == CheckpointInput(f,ActiveContext.events)
        ledger == CommittedCheckpoint(x)
        after == [f EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1a"}, !.point="10.3.1b",
                              !.recognition=x.cp, !.recognized=CheckpointMemberMap103(ledger,f.id)]
    IN /\ x.cp.occurrences=AuthorizedOccurrences(f)
       /\ RecognizeCheckpoint103(f,after,reactions.ledger,ledger,reactions.stack,reactions.stack,x)
       /\ reactions'=[reactions EXCEPT !.ledger=ledger, !.frames[f.id]=after]

AdvanceCleanup ==
    LET f == ActiveFrame
        stage == f.point
        rest == Tail(f.owed)
        after == [f EXCEPT !.owed=rest, !.done=@ \cup {stage},
                           !.point=IF rest= <<>> THEN "10.3.2" ELSE rest[1],
                           !.phase=IF rest= <<>> THEN "Completed" ELSE "Steps"]
    IN /\ IF stage="10.3.1c" THEN
              LET objects == ReactionObjects(board)
              IN CheckpointVictory103(f,after,objects,[id \in DOMAIN objects |-> 0],f.snapshotId)
          ELSE CheckpointStageAdvance103(f,after,stage,f.snapshotId)
       /\ reactions'=[reactions EXCEPT !.frames[f.id]=after]

CompleteReceipt(f) ==
    PersistentCheckpointCompletion912(reactions.ledger,f.recognition,[id |-> f.snapshotId])
ReturnedState(f,stack) ==
    [reactions EXCEPT !.frames[f.id]=f,
      !.chain=SubSeq(@,1,Len(@)-1), !.stack=stack,
      !.returned=f.id, !.stage=ActiveContext.resume]

ReturnEmptyCheckpoint ==
    LET f == ActiveFrame
        finished == [f EXCEPT !.phase="Returned", !.returned=TRUE]
        world == [id |-> f.snapshotId]
    IN /\ ReturnCheckpointWithoutReaction103(f,finished,reactions.ledger,world,CompleteReceipt(f),f.caller)
       /\ reactions'=ReturnedState(finished,reactions.stack)

OpenPublishedGroup ==
    LET f == ActiveFrame
        win == CheckpointRecognizedWindow103(f)
        site == PrioritySite9("ActionReaction","After5.6.2b","Action",
                  TimingRef9("TurnPhase",cursor.turn.id),cursor.turn.owner,cursor.turn.id,
                  0,0,0,0,FALSE,TRUE,TRUE)
        template == Shapes!OpeningFixture92(win,"Reaction",site,f.recognized,f.id,NoTimingRef9)
        opening == template @@ [checkpointId |-> f.id, caller |-> f.caller, completion |-> CompleteReceipt(f)]
        window == NewPriorityWindow9(win,"Reaction",site,f.recognized,f.id,NoTimingRef9,opening.instruction,0)
        stack == Append(reactions.stack,window)
        opened == [f EXCEPT !.phase="Reaction", !.windowId=win]
    IN /\ OpenCheckpointReaction103(f,opened,reactions.ledger,reactions.stack,stack,site,opening,reactions.usedWindows)
       /\ reactions'=[reactions EXCEPT !.frames[f.id]=opened, !.stack=stack, !.usedWindows=@ \cup {win},
                               !.childParent=IF Len(reactions.stack)=1 THEN <<WindowTop9(reactions.stack)>> ELSE @,
                               !.stage="Window"]

CheckpointStep ==
    LET f == ActiveFrame
    IN CASE f.point="10.3.1a" -> RecognizeLiveCheckpoint
         [] f.point="10.3.2" ->
                IF DOMAIN f.recognized={} THEN ReturnEmptyCheckpoint ELSE OpenPublishedGroup
         [] OTHER -> AdvanceCleanup

TopReaction == WindowTop9(reactions.stack)
StartPriorityCheckpoint ==
    LET w == TopReaction
        open == NormalCheckpoint(reactions,"Priority",ConditionalPriorityCaller96(w),
                                 EmptyReactionMap,"PriorityReady",w.priority)
    IN /\ w.open /\ w.stage="NeedCheckpoint"
       /\ CheckOpenedCheckpoint(reactions,open)
       /\ reactions'=open.state

GrantReactionPriority ==
    LET f == reactions.frames[reactions.returned]
        w == TopReaction
        after == [w EXCEPT !.stage="Ready", !.checkpoint=f.id]
        receipt == [Shapes!CheckpointFixture92(w) EXCEPT !.id=f.id,
                    !.complete=CheckpointDrained103(f,reactions.ledger,reactions.stack),
                    !.reactionsDrained=CheckpointDrained103(f,reactions.ledger,reactions.stack)]
        stack == ReplaceWindowTop9(reactions.stack,after)
    IN /\ ReceivePriorityAfterCheckpoint103(f,reactions.ledger,reactions.stack,stack,receipt)
       /\ reactions'=[reactions EXCEPT !.stack=stack, !.stage="Window"]

SelectInstance(id) ==
    LET ledger == reactions.ledger
        w == TopReaction
        item == ledger.instances[id]
        d == item.definitionCopy
        option == PriorityOption9(id,"Conditional",d.syntax.controller,d.syntax.id,id,d.syntax.source,0,{})
        legal == Shapes!LegalityFixture92(w,option)
        busy == StartPriorityOptionFrame9(w,option,legal.transactionId)
        stack == ReplaceWindowTop9(reactions.stack,busy)
        sourceZone == ReactionObjects(board)[d.syntax.source.object].zone
        p == OpenConditionalProcedure96(id,d,w,option,legal.transactionId,sourceZone)
        next == [p EXCEPT !.phase="Imminent", !.ability.phase="Imminent",
                                  !.ability.firstImminent=TRUE, !.ability.detached=TRUE]
        plan == OpenInstruction93(d.instructions[1],"Ability",id,d.syntax.source,sourceZone,1,"None",<<"Gain Credit">>,FALSE)
        announced == [plan EXCEPT !.phase="Imminent", !.announced=TRUE]
        now == LiveSnapshot(board,ledger,3000+id,ledger.lastCheckpoint,"Select")
        selected == [ledger EXCEPT !.instances[id].status="Imminent"]
    IN /\ id \in w.pending /\ item.status="Pending"
       /\ BeginConditionalResolution96(ledger,selected,reactions.stack,stack,p,next,d,now,id,option,legal,
             EmptyReactionMap,plan,announced,[Shapes!InstructionTargetsFixture93(plan) EXCEPT !.targets={}],
             Shapes!InstructionEntryFixture93(plan),reactions.turnUses,
             [tag |-> "AbilityRestrictions",ability |-> d.syntax.id,source |-> d.syntax.source,results |-> EmptyReactionMap])
       /\ reactions'=[reactions EXCEPT !.ledger=selected, !.stack=stack,
              !.procedures=InsertReactionRow(@,id,next), !.plans=InsertReactionRow(@,id,announced),
              !.entries=InsertReactionRow(@,id,[window |-> w.id, player |-> w.priority, pending |-> w.pending]),
              !.stage="Resolve"]

ResolveInstance ==
    LET id == TopReaction.busy.instance
        p == reactions.procedures[id]
        plan == reactions.plans[id]
        e == [tag |-> "ConditionalExpectedEffects",point |-> "ExpectedEffectsBeforeInterrupt",
              instruction |-> InstructionWindowRef93(plan), effects |-> {1}]
        r == [p EXCEPT !.phase="Resolve", !.ability.phase="Resolving"]
        working == [plan EXCEPT !.phase="Resolving"]
        before == reactions.ledger
        ledger == [before EXCEPT !.instances[id].status="Resolving",
                   !.instances[id].expected=InsertReactionRow(@,1,[instruction |-> e.instruction,effects |-> e.effects])]
    IN /\ ResolveConditionalWithoutInterrupt96(before,ledger,reactions.stack,p,r,plan,working,
                    Shapes!NoModifiersFixture95(plan),Shapes!InstructionClearanceFixture93(plan,0,0),e)
       /\ reactions'=[reactions EXCEPT !.ledger=ledger, !.procedures[id]=r, !.plans[id]=working, !.stage="Execute"]

ApplyConditionalCredit ==
    LET id == TopReaction.busy.instance
        p == reactions.procedures[id]
        plan == reactions.plans[id]
        ability == p.definition.syntax.id
        pSeat == p.definition.syntax.controller
        amount == AbilityAmount(ability)
        ledger == reactions.ledger
        optional == OptionalAbility(ability)
        useId == 900+id
        event == [tag |-> "AbilityUsed",useId |-> useId,abilityInstance |-> id,source |-> p.ability.source,player |-> pSeat]
        used == IF optional THEN [ledger EXCEPT !.instances[id].used=TRUE] ELSE ledger
        uses == IF optional THEN InsertReactionRow(reactions.uses,useId,event) ELSE reactions.uses
        turnUses == IF optional THEN
              InsertReactionRow(reactions.turnUses,useId,
                [turnId |-> cursor.turn.id, ability |-> ability, source |-> p.ability.source,useId |-> useId])
              ELSE reactions.turnUses
        execution == [tag |-> "ConditionalEffectExecution",instruction |-> InstructionWindowRef93(plan),
                      abilityInstance |-> id, source |-> p.ability.source,partIds |-> {1}]
        completed == [p EXCEPT !.phase="InstructionCheckpoint", !.ability.phase="Complete",
                                  !.ability.complete=TRUE, !.ability.lastFinished=TRUE]
        carried == [plan EXCEPT !.phase="Complete", !.cursor=2, !.completedSteps= <<"Gain Credit">>]
        step == [tag |-> "InstructionStepReturn",instruction |-> plan.id,index |-> 1,step |-> "Gain Credit",complete |-> TRUE]
        after == [used EXCEPT !.instances[id].status="Complete"]
    IN /\ board'=[board EXCEPT !.pool[pSeat]=@+amount]
       /\ RecordConditionalExecutionUse96(ledger,used,p,plan,execution,reactions.uses,uses,reactions.turnUses,turnUses,
                       useId,IF optional THEN {event} ELSE {})
       /\ CarryConditionalInstruction96(used,after,after,reactions.stack,reactions.stack,p,completed,plan,carried,step,
                 LiveSnapshot(board,used,4000+2*id,used.lastCheckpoint,"InstructionBefore"),
                 LiveSnapshot(board',after,4001+2*id,used.lastCheckpoint,"InstructionAfter"))
       /\ LET batch == IF ability=OuterMandatory
                        THEN InsertReactionRow(EmptyReactionMap,2,
                             Occurrence(2,"OuterCreditGained",board',p.ability.source.object,plan.id,reactions.nextCP))
                        ELSE EmptyReactionMap
              published == [reactions EXCEPT !.ledger=after, !.procedures[id]=completed, !.plans[id]=carried,
                         !.uses=uses, !.turnUses=turnUses, !.events=@ @@ batch,
                         !.receipts=Append(@,[instance |-> id, ability |-> ability, seat |-> pSeat, amount |-> amount,
                                               oldPool |-> board.pool, newPool |-> board'.pool])]
              open == NormalCheckpoint(published,"Instruction",ConditionalInstructionCaller96(completed),
                                         batch,"ReturnInstruction","None")
          IN /\ CheckOpenedCheckpoint(published,open)
             /\ reactions'=open.state

ReturnConditionalInstruction ==
    LET id == TopReaction.busy.instance
        p == reactions.procedures[id]
        f == reactions.frames[reactions.returned]
        done == [p EXCEPT !.phase="Complete", !.checkpoint=f.id]
        returned == [done EXCEPT !.phase="Returned", !.ability.returned=TRUE]
        drained == CheckpointDrained103(f,reactions.ledger,reactions.stack)
        receipt == [tag |-> "ConditionalInstructionCheckpoint",id |-> f.id,abilityInstance |-> id,
                    transactionId |-> p.transaction,source |-> p.ability.source,
                    instruction |-> p.ability.instructions[p.ability.cursor],index |-> p.ability.cursor,
                    complete |-> drained,allNewerChainsComplete |-> drained]
        return == [Shapes!PaidReturnFixture95(TopReaction,f.id) EXCEPT !.childrenReturned=drained,
                        !.reactionsDrained=drained]
        stack == ReplaceWindowTop9(reactions.stack,CompletePriorityOptionFrame9(TopReaction))
    IN /\ ResumeConditionalInstructionAfterCheckpoint103(f,reactions.ledger,reactions.stack,p,done,receipt)
       /\ FinishConditionalProcedure96(reactions.stack,stack,done,returned,return)
       /\ reactions'=[reactions EXCEPT !.procedures[id]=returned, !.stack=stack, !.stage="Window"]

PassReaction ==
    LET w == TopReaction
        ledger == reactions.ledger
        stack == ReplaceWindowTop9(reactions.stack,PassPriorityFrame9(w))
        next == ConditionalPendingAfterWindows96(ledger,stack)
        stamp == 7000+10*ledger.lastCheckpoint+w.reception
        before == LiveSnapshot(board,ledger,stamp,ledger.lastCheckpoint,"BeforePass")
        after == LiveSnapshot(board,next,stamp+1,ledger.lastCheckpoint,"AfterPass")
    IN /\ PassConditionalPriority96(ledger,next,next,reactions.stack,stack,w.priority,EmptyReactionMap,before,after)
       /\ reactions'=[reactions EXCEPT !.ledger=next, !.stack=stack]

PopReturnedReaction ==
    LET f == ActiveFrame
        w == TopReaction
        done == [f EXCEPT !.phase="Returned", !.returned=TRUE]
        stack == SubSeq(reactions.stack,1,Len(reactions.stack)-1)
        state == ReturnedState(done,stack)
    IN /\ ReturnCheckpointAfterReaction103(f,done,reactions.ledger,reactions.stack,stack,f.caller)
       /\ reactions'=IF Len(stack)=0 THEN state
           ELSE [state EXCEPT !.restorations=Append(@,
               [child |-> f.id, parent |-> WindowTop9(stack), pending |-> WindowTop9(stack).pending,
                instance |-> WindowTop9(stack).busy.instance])]

ReactionWindowStep ==
    LET w == TopReaction
    IN CASE ~w.open -> PopReturnedReaction
         [] w.stage="NeedCheckpoint" -> StartPriorityCheckpoint
         [] w.stage="Ready" ->
               PassReaction \/ (\E id \in w.pending : SelectInstance(id))
         [] OTHER -> FALSE

ReactionMove ==
    CASE reactions.stage="Seeking" -> SeekingReaction
      [] reactions.stage="AfterRoot" ->
           /\ reactions.returned=1 /\ CheckpointDrained103(reactions.frames[1],reactions.ledger,reactions.stack)
           /\ CompletionReactions
           /\ reactions'=[reactions EXCEPT !.reactionReturn=reactions.returned, !.stage="NextWindow"]
           /\ UNCHANGED <<profile,installed,decisions,mode,allotment>>
      [] reactions.stage="NextWindow" ->
           /\ StartWindow /\ reactions'=[reactions EXCEPT !.stage="Done"]
           /\ UNCHANGED <<profile,installed,decisions,mode,allotment>>
      [] OTHER ->
           /\ UNCHANGED <<profile,installed,decisions,mode,allotment,cursor,flow,loop>>
           /\ IF reactions.stage="Execute" THEN ApplyConditionalCredit
               ELSE /\ UNCHANGED board
                    /\ CASE reactions.stage="Checkpoint" -> CheckpointStep
                         [] reactions.stage="Window" -> ReactionWindowStep
                         [] reactions.stage="PriorityReady" -> GrantReactionPriority
                         [] reactions.stage="Resolve" -> ResolveInstance
                         [] reactions.stage="ReturnInstruction" -> ReturnConditionalInstruction
                         [] OTHER -> FALSE

ReactionDone == reactions.stage="Done"
ReactionNext == ReactionMove \/ (ReactionDone /\ UNCHANGED reactionVars)
ReactionSpec == ReactionInit /\ [][ReactionNext]_reactionVars /\ WF_reactionVars(ReactionMove)
AfterNestedReturns == <>ReactionDone

SourcePosition ==
    IF reactions.entry= <<>> THEN Inventory ELSE
    LET old == reactions.entry[1]
        credited == reactions.entry[2]
        origin == reactions.entry[3]
        clicks == reactions.entry[4].clicks
        a == reactions.entry[5]
        gains(p) == SumMap([k \in {i \in 1..Len(reactions.receipts) : reactions.receipts[i].seat=p}
                              |-> reactions.receipts[k].amount])
    IN /\ Inventory
       /\ origin.turn.id=1 /\ origin.turn.owner=Corp /\ origin.step="5.6.2b"
       /\ a.status="Effects" /\ a.id=1 /\ a.key=BasicActionKey5(Corp,"GainCredit")
       /\ old.pool=[p \in SetupPlayers |-> 5] /\ clicks[Corp]=2
       /\ credited=[old EXCEPT !.pool[Corp]=@+1]
       /\ board=[credited EXCEPT !.pool=[p \in SetupPlayers |-> credited.pool[p]+gains(p)]]
       /\ flow.clicks=clicks
       /\ (reactions.stage \notin {"NextWindow","Done"} => cursor=origin /\ flow.status="AfterAction")
       /\ reactions.events[1].snapshot.pool=credited.pool /\ reactions.events[1].effectId=a.id
       /\ IF 2 \in DOMAIN reactions.events THEN
             /\ reactions.events[2].snapshot.pool=[p \in SetupPlayers |-> IF p=Corp THEN 7 ELSE 5]
             /\ reactions.events[2].object=credited.identity[Corp]
             /\ reactions.events[2].effectId=700+OuterMandatory
          ELSE TRUE

TakenAbilities == {reactions.receipts[i].ability : i \in 1..Len(reactions.receipts)}
RecognitionIntegrity ==
    IF reactions.entry= <<>> THEN TRUE ELSE
    LET l == reactions.ledger
        seen == {id \in DOMAIN reactions.frames : reactions.frames[id].recognition.id#0}
        windows == {reactions.frames[id].windowId : id \in DOMAIN reactions.frames} \ {0}
    IN /\ l.processed \subseteq {1,2} /\ l.processed \subseteq DOMAIN reactions.events
       /\ l.checkpointIds=seen /\ l.serial=Cardinality(seen)
       /\ reactions.usedWindows=windows
       /\ Len(reactions.stack)<=2
       /\ \A f \in seen :
              LET frame == reactions.frames[f]
              IN /\ frame.recognition.occurrences=AuthorizedOccurrences(frame)
                 /\ frame.recognition.previousCheckpoint=f-1
                 /\ CheckpointCaptured103(frame,l)
       /\ IF 1 \in seen THEN
              LET frame == reactions.frames[1]
                  batch == frame.recognized
                  snapshot == frame.recognition.processingSnapshot
                  active == {key \in DOMAIN snapshot.definitions :
                             ConditionalActive96(snapshot.definitions[key],snapshot)}
              IN /\ {batch[id].ability : id \in DOMAIN batch}={OuterMandatory,OuterOptional}
                 /\ {key.ability : key \in active}=AbilityIds \ {InactiveAbility}
            ELSE TRUE
       /\ \A id \in DOMAIN l.instances :
              LET row == l.instances[id]
              IN /\ row.member.ability#InactiveAbility
                 /\ row.member.controller=AbilitySeat(row.member.ability)
                 /\ row.member.mandatory=~OptionalAbility(row.member.ability)
                 /\ (row.status="Lost" => OptionalAbility(row.member.ability))
       /\ \A i \in 1..Len(reactions.stack) :
              LET w == reactions.stack[i]
                  current == {id \in DOMAIN w.members : l.instances[id].status="Pending"}
              IN /\ w.pending=current
                 /\ w.active=Corp
                 /\ IF w.stage="Ready" /\ i=Len(reactions.stack) /\ reactions.stage="Window" THEN
                        LET due == {id \in current : w.members[id].controller=w.priority /\ w.members[id].mandatory}
                        IN /\ CanPassPriority9(w,EmptyReactionMap)=(due={})
                           /\ (ENABLED PassReaction)=(due={})
                           /\ \A id \in current : (ENABLED SelectInstance(id))=(w.members[id].controller=w.priority)
                      ELSE TRUE
       /\ \A i \in 1..Len(reactions.receipts) :
             LET r == reactions.receipts[i]
             IN /\ r.newPool=[r.oldPool EXCEPT ![r.seat]=@+r.amount]
                /\ r.amount=AbilityAmount(r.ability)
                /\ reactions.entries[r.instance].player=r.seat
       /\ Len(reactions.receipts)=Cardinality(TakenAbilities)
       /\ {reactions.uses[id].abilityInstance : id \in DOMAIN reactions.uses}=
              {id \in DOMAIN l.instances : l.instances[id].status="Complete" /\ OptionalAbility(l.instances[id].member.ability)}

NestedRestoration ==
    IF reactions.childParent= <<>> THEN TRUE ELSE
    LET outer == reactions.childParent[1]
        inner == reactions.frames[3]
    IN /\ outer.id=101 /\ outer.busy.instance=100+OuterMandatory
       /\ outer.stage="Resolving" /\ outer.pending={100+OuterOptional}
       /\ {inner.recognized[id].ability : id \in DOMAIN inner.recognized}={NestedOptional,NestedMandatory}
       /\ IF Len(reactions.stack)=2 THEN reactions.stack[1]=outer ELSE TRUE
       /\ IF Len(reactions.restorations)=0 THEN TRUE ELSE
              /\ Len(reactions.restorations)=1
              /\ reactions.restorations[1].parent=outer
              /\ reactions.restorations[1].child=inner.id
              /\ reactions.restorations[1].instance=100+OuterMandatory

ReplacementRecognitionAllowed(frame,events) ==
    LET x == CheckpointInput(frame,events)
        ledger == CommittedCheckpoint(x)
        after == [frame EXCEPT !.owed=Tail(@), !.done=@ \cup {"10.3.1a"}, !.point="10.3.1b",
                                !.recognition=x.cp, !.recognized=CheckpointMemberMap103(ledger,frame.id)]
    IN RecognizeCheckpoint103(frame,after,reactions.ledger,ledger,reactions.stack,reactions.stack,x)
EventReplayControl ==
    IF reactions.stage="Checkpoint" /\ ActiveFrame.point="10.3.1a" /\ ActiveContext.id=3 THEN
        LET original == reactions.events[1]
            old == [id \in {1} |-> original]
            reminted == [id \in {99} |-> [original EXCEPT !.id=99]]
        IN /\ ~ReplacementRecognitionAllowed(ActiveFrame,old)
           /\ ReplacementRecognitionAllowed(ActiveFrame,reminted)
           /\ reminted#AuthorizedOccurrences(ActiveFrame)
    ELSE TRUE

ReactionOutcome ==
    IF ~ReactionDone THEN TRUE ELSE
    LET l == reactions.ledger
        order == [i \in 1..Len(reactions.receipts) |-> reactions.receipts[i].ability]
        taken == SetupRange(order)
    IN /\ l.processed={1,2}
       /\ taken \subseteq {OuterMandatory,OuterOptional,NestedOptional,NestedMandatory}
       /\ {OuterMandatory,NestedMandatory} \subseteq taken
       /\ order[1]=OuterMandatory
       /\ order[IF NestedOptional \in taken THEN 3 ELSE 2]=NestedMandatory
       /\ (NestedOptional \in taken => order[2]=NestedOptional)
       /\ (OuterOptional \in taken => order[Len(order)]=OuterOptional)
       /\ \A id \in DOMAIN l.instances :
              LET m == l.instances[id]
              IN IF m.member.ability \in taken
                 THEN m.status="Complete" /\ reactions.procedures[id].ability.returned
                 ELSE m.status="Lost"
       /\ Len(reactions.restorations)=1 /\ reactions.reactionReturn=1
       /\ reactions.stack= <<>> /\ reactions.chain= <<>>
       /\ \A id \in DOMAIN reactions.frames : CheckpointDrained103(reactions.frames[id],l,reactions.stack)
       /\ cursor.step="5.6.2a" /\ loop.drained=1 /\ flow.priority=Corp /\ flow.status="PaidCheckpoint"
       /\ ~ENABLED ReactionMove
=============================================================================
