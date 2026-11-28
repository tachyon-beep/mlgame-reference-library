---------------------------- MODULE AccessRevealMC ----------------------------
EXTENDS DrawFrameStore, Section10, Section10Cards

VARIABLE s
vars == <<s>>
Empty == EmptyDrawMap
LOCAL RunHarness == INSTANCE IceMovementMC WITH s <- s

Corp == "Corp"
Runner == "Runner"
RD == "R&D"
SnareA == 10
Ordinary == 11
SnareB == 12
Imp == 20
VirusIds == {101,102}
TagId == 110
RunId == RunHarness!RunId
BreachId == 301
AccessId == 302
BreachCaller == <<"RulesBreach",RunId>>
Cards == {1,2,3,SnareA,Ordinary,SnareB,Imp}
CorpIds == {SnareA,Ordinary,SnareB}
Servers == [id \in CentralServers4 |-> [kind |-> "Central"]]
Layout == [orders |-> [id \in DOMAIN Servers |-> <<>>],slots |-> Empty,used |-> {}]

Modern == "While the Runner is accessing this asset in R&D, they must reveal it."
Transitional == "While the Runner is accessing this card from R&D, they must reveal it."
Legacy == "If Snare! is accessed from R&D, the Runner must reveal it."
Sentence(printing) == CASE printing="Modern" -> Modern [] printing="Transitional" -> Transitional [] OTHER -> Legacy
HasRevealRole(text,kind) ==
    CASE text=Modern -> kind="Asset"
      [] text \in {Transitional,Legacy} -> TRUE
      [] OTHER -> FALSE

Physical(c) ==
    CASE c=SnareA -> "snare_a" [] c=SnareB -> "snare_b" [] c=Ordinary -> "hedge_fund" [] c=Imp -> "imp"
      [] c=1 -> "sure_gamble" [] c=2 -> "diesel" [] OTHER -> "corroder"
Definition(c) == IF c \in {SnareA,SnareB} THEN "snare" ELSE Physical(c)
Name(o) ==
    CASE o.definition="snare" -> "Snare!" [] o.definition="hedge_fund" -> "Hedge Fund"
      [] o.definition="sure_gamble" -> "Sure Gamble" [] o.definition="diesel" -> "Diesel"
      [] o.definition="corroder" -> "Corroder" [] OTHER -> "Imp"
Object(c,printing) ==
    LET zone == CASE c \in CorpIds -> "CorpDeck" [] c=Imp -> "Play" [] OTHER -> "RunnerHand"
    IN [card |-> Physical(c),definition |-> Definition(c),form |-> "Card",
          side |-> IF c \in CorpIds THEN Corp ELSE Runner,
          kind |-> CASE c \in {SnareA,SnareB} -> "Asset" [] c=Ordinary -> "Operation"
                    [] c \in {Imp,3} -> "Program" [] OTHER -> "Event",
          revealSentence |-> IF c \in {SnareA,SnareB} THEN Sentence(printing) ELSE "",
          zone |-> zone,loc |-> zone,face |-> IF c=Imp THEN "Up" ELSE "None",
          installed |-> c=Imp, rezzed |-> FALSE, host |-> 0, marks |-> {}, area |-> IF c=Imp THEN "RunnerRig" ELSE "None",
          server |-> "None", serverKind |-> "None", position |-> "None", virtual |-> FALSE]
VirusRow == [DamageCoreCounterRow104 EXCEPT !.kind="Virus", !.zone="Play", !.host=Imp, !.loc= <<"Host",Imp>>]
InitialObjects(printing) ==
    [id \in Cards \cup VirusIds |-> IF id \in VirusIds THEN VirusRow ELSE Object(id,printing)]
Ordering(top) == <<top>> \o AscendingIds(CorpIds \ {top})
Init ==
    \E first \in CorpIds, printing \in {"Modern","Transitional","Legacy"}, amount \in {3,4} :
       s=[stage |-> "Action", objects |-> InitialObjects(printing), used |-> Cards \cup VirusIds,
          first |-> first, printing |-> printing, deck |-> Ordering(first),
          turn |-> [OpenTurn5(Runner,4,[p \in SetupPlayers |-> 2]) EXCEPT !.formalBegun=TRUE],
          clicks |-> 4, corpCredits |-> amount, initialCorpCredits |-> amount, layout |-> Layout,
          action |-> <<>>, run |-> NoRun6, runReturn |-> <<>>, breach |-> <<>>, access |-> <<>>, memory |-> <<>>,
          history |-> Empty, movementHistory |-> Empty, reveal |-> <<>>, revealEvents |-> {},
          onAccess |-> "None", onCost |-> <<>>, tagEvent |-> <<>>, damage |-> <<>>, damageEvents |-> {},
          mid |-> "None", midPayment |-> <<>>, archive |-> 0, impUses |-> 0, accessEnd |-> {}]

AtStep(r,step) == [r EXCEPT !.step=step]
AtPhase(r,phase,step) ==
    [r EXCEPT !.phase=phase, !.step=step, !.phaseId=@+1, !.usedPhaseIds=@ \cup {r.phaseId+1}]
StartAction == RunHarness!StartAction
AfterActionCost == RunHarness!AfterActionCost

BeginRun ==
    LET f == OpenInitiation6(s.run)
        announced == [f EXCEPT !.run.attacked=RD, !.announced=TRUE, !.costsPaid=TRUE]
        publicity == [announced EXCEPT !.run.step="6.9.1b"]
        funded == [publicity EXCEPT !.badPubAdded=TRUE]
        begin == [funded EXCEPT !.run.step="6.9.1c"]
        begun == [begin EXCEPT !.run.formalBegun=TRUE]
        locate == AtStep(begun.run,"6.9.1d")
        done == AtStep(locate,"6.9.1f")
        next == AtPhase(done,"Movement","6.9.4a")
    IN /\ AnnounceRunServer6(f,announced,RD,Servers,TRUE,TRUE,{[tag |-> "RunServerAnnounced",runId |-> RunId,server |-> RD]})
       /\ AddInitiationBadPublicity6(publicity,funded,0,0,0)
       /\ FormalRunBegin6(begin,begun,{RunBeginEvent6(begin.run)})
       /\ SetInitialRunnerPosition6(locate,locate,Layout,"6.9.1d")
       /\ RunHarness!QuietPaid(AtStep(locate,"6.9.1e"),OpenApproach6(locate),101)
       /\ CompleteInitiationRunView6(done,next,Layout,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="Movement", !.run=next]

Movement ==
    LET r == s.run
        f == OpenMovement6(r,"Initiation",0,0,TRUE)
        begun == [f EXCEPT !.begun=TRUE]
        decision == AtStep(r,"6.9.4c")
        declined == [begun EXCEPT !.declined=TRUE]
        inward == AtStep(r,"6.9.4d")
        advanced == [declined EXCEPT !.advanced=TRUE]
        approach == [advanced EXCEPT !.approachedServer=TRUE]
        done == AtStep(r,"6.9.4h")
        next == [AtPhase(done,"Success","6.9.5a") EXCEPT !.reachedSuccess=TRUE]
    IN /\ BeginMovement6(r,f,begun,Layout,{})
       /\ RunHarness!QuietPaid(AtStep(r,"6.9.4b"),OpenApproach6(r),102)
       /\ DeclineMovementJackOut6(decision,begun,declined,TRUE)
       /\ AdvanceMovement6(inward,inward,declined,advanced,Layout,Layout)
       /\ RunHarness!QuietPaid(AtStep(r,"6.9.4e"),OpenApproach6(r),103)
       /\ ApproachServer6(AtStep(r,"6.9.4g"),advanced,approach,
                            {[tag |-> "ApproachServer",runId |-> RunId,phaseId |-> r.phaseId,server |-> RD]})
       /\ CompleteMovementRunView6(done,next,approach,next.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="Success", !.run=next]

OpenBreach ==
    LET f == OpenSuccess6(s.run)
        declared == [f EXCEPT !.declarationProcessed=TRUE, !.run.successful=TRUE]
        site == [declared EXCEPT !.run.step="6.9.5b"]
        chosen == [site EXCEPT !.breachChosen=TRUE]
        order == [kind |-> "Breach",choice |-> "Breach",runId |-> RunId,server |-> RD,origin |-> "RulesRunBreach"]
        b == OpenBreach7(BreachId,RD,RD,RunId,order.origin,BreachCaller,{},BreachPolicy7("Normal",0))
        open == [b EXCEPT !.active=TRUE, !.beginMet=TRUE]
        memory == OpenCandidateMemory7(open,s.objects)
        prep == [open EXCEPT !.step="7.5.2"]
        limit == [prep EXCEPT !.step="7.5.3"]
        frozen == [limit EXCEPT !.limitSet=TRUE]
        ready == [frozen EXCEPT !.step="7.5.4"]
    IN /\ DeclareSuccessfulRun6(f,declared,TRUE,{[tag |-> "SuccessfulRun",runId |-> RunId,server |-> RD]})
       /\ ChooseRulesBreach6(site,chosen,"Breach",{"Breach"},TRUE,order)
       /\ BeginBreachWithCandidates7(b,open,memory,s.objects,0,DOMAIN Servers,TRUE,TRUE,{BreachBeginEvent7(b)})
       /\ AdvanceBreachStep7(open,prep,TRUE,TRUE) /\ AdvanceBreachStep7(prep,limit,TRUE,TRUE)
       /\ FreezeBreachLimit7(limit,frozen,TRUE) /\ AdvanceBreachStep7(frozen,ready,TRUE,TRUE)
       /\ s'=[s EXCEPT !.stage="Select", !.run=chosen.run, !.breach=ready, !.memory=memory]

Candidates(st) == BreachCandidates7(st.breach,st.memory,st.objects,st.deck,{})
Offered(st,viewer) ==
    IF viewer=Runner /\ st.stage="Select"
    THEN IF Candidates(st).central#{} THEN {"NextDeckCard"} ELSE {} ELSE {}
SelectionView(st,viewer) ==
    [deckCount |-> Len(st.deck), gripCount |-> Cardinality(DamageGrip104(st.objects)),
     menu |-> Offered(st,viewer)]
Select ==
    \E handle \in Offered(s,Runner) :
       LET b == s.breach
           id == CHOOSE i \in Candidates(s).central : TRUE
           chosen == [b EXCEPT !.choices=Append(@,[object |-> id,source |-> "Central",chooser |-> Runner]),
                                !.selectionPending=TRUE, !.selectedObject=id, !.selectedSource="Central"]
           next == [chosen EXCEPT !.step="7.5.5"]
           access == OpenAccess7(AccessId,id,s.objects[id],RunId,b.id,BreachAccessCaller7(b),{})
       IN /\ handle="NextDeckCard"
          /\ ChooseSpecificBreachCard7(b,chosen,id,Candidates(s)) /\ AdvanceBreachSelection7(chosen,next,TRUE)
          /\ s'=[s EXCEPT !.stage="BeginAccess", !.breach=next, !.access=access]

(* Dependency-local projection of the identical predicate in recovered Section1. *)
AccessRevealRequired(zone, revealInRDAbility, accessInProgress) ==
    zone = "CorpDeck" /\ revealInRDAbility /\ accessInProgress
MustReveal(a,objects) ==
    IF StillAccessing7(a,objects) THEN
       LET o == objects[a.object]
       IN AccessRevealRequired(o.zone,HasRevealRole(o.revealSentence,o.kind),TRUE)
    ELSE FALSE
NewReveal(a,o) ==
    [tag |-> "AccessReveal",access |-> a.id,breach |-> a.breachId,run |-> a.runId,
     object |-> a.object,card |-> o.card,zone |-> o.zone,loc |-> o.loc,viewers |-> SetupPlayers]
ProjectReveal(grant,a,objects) ==
    IF a= <<>> \/ grant= <<>> THEN {}
    ELSE IF ~MustReveal(a,objects) THEN {}
    ELSE IF grant=NewReveal(a,objects[a.object]) THEN {grant.object} ELSE {}
RevealForAccess == ProjectReveal(s.reveal,s.access,s.objects)
MismatchedGrants ==
    LET a == s.access
        other == IF a.object=SnareA THEN SnareB ELSE SnareA
        copies == [s.reveal EXCEPT !.object=other, !.card=s.objects[other].card]
        wrongAccess == [s.reveal EXCEPT !.access=@+1]
        wrongLocation == [s.reveal EXCEPT !.loc="DifferentLocation"]
    IN {copies,wrongAccess,wrongLocation}
BeginAccess ==
    LET a == s.access
        b == s.breach
        active == [a EXCEPT !.active=TRUE, !.beginMet=TRUE]
        event == AccessBeginEvent7(a)
        attached == [b EXCEPT !.currentAccessId=a.id, !.usedAccessIds=@ \cup {a.id}]
        o == s.objects[a.object]
        reveal == IF MustReveal(active,s.objects) THEN NewReveal(active,o) ELSE <<>>
        history == DrawInsert(s.history,a.id,[object |-> a.object,runId |-> RunId,breachId |-> b.id,
                                             turnId |-> s.turn.id,hadTrashCost |-> o.kind="Asset"])
    IN /\ BeginAccess7(a,active,s.objects,TRUE,TRUE,TRUE,{event})
       /\ AttachChosenAccess7(b,attached,active,event)
       /\ RecordActualAccess7(s.history,history,active,s.turn.id,o.kind="Asset",event)
       /\ s'=[s EXCEPT !.stage="RunnerReactions", !.history=history, !.breach=attached, !.access=active,
                       !.reveal=reveal, !.revealEvents=IF reveal= <<>> THEN {} ELSE {reveal}]

SnarePending ==
    IF s.stage="CorpReactions" THEN
        LET a == s.access
            o == s.objects[a.object]
            d == [kind |-> "Conditional",trigger |-> "SourceAccessed",source |-> a.object]
        IN /\ o.definition="snare" /\ a.sourceZone#"CorpDiscard"
           /\ AccessAbilityActive7(FALSE,d) /\ AccessAbilityMatches7(d,AccessBeginEvent7(a))
    ELSE FALSE
ReactionOffer(viewer) ==
    IF viewer=Corp /\ SnarePending
    THEN {"Pass"} \cup (IF s.corpCredits>=4 THEN {"Pay4"} ELSE {}) ELSE {}
PassRunnerReactions ==
    /\ StillAccessing7(s.access,s.objects)
    /\ s'=[s EXCEPT !.stage="CorpReactions"]
ResolveCorpReactions ==
    \/ /\ IF SnarePending THEN "Pass" \in ReactionOffer(Corp) ELSE TRUE
       /\ s'=[s EXCEPT !.stage="OpenMidAccess",
                     !.onAccess=IF SnarePending THEN IF s.corpCredits>=4 THEN "Declined" ELSE "Unaffordable" ELSE "Absent"]
    \/ /\ "Pay4" \in ReactionOffer(Corp)
       /\ LET receipt == [access |-> s.access.id,source |-> s.access.object,player |-> Corp,
                           price |-> 4,before |-> s.corpCredits,after |-> s.corpCredits-4]
          IN s'=[s EXCEPT !.stage="SnareCost", !.corpCredits=@-4, !.onAccess="Paid", !.onCost=receipt]
DrainSnareCost ==
    /\ s.onCost.access=s.access.id /\ s.onCost.source=s.access.object
    /\ s.onCost.before-s.onCost.after=4 /\ s.onCost.after=s.corpCredits
    /\ s'=[s EXCEPT !.stage="Tag"]

Effects(kind) ==
    [id \in {1} |-> [id |-> id,kind |-> kind,value |-> IF kind="Tags" THEN 1 ELSE 3,
      damageType |-> "Net",damageVerb |-> "Do",actor |-> Corp,baseController |-> Corp,lineage |-> 1,
      targetCard |-> 0,targeted |-> FALSE,server |-> RD,baseOrigin |-> ObjectAbilitySource9(s.access.object),
      sourceCard |-> "snare",sourceSHA |-> CardFacts10["snare"].sourceSHA,preventable |-> TRUE]]
Reference == [source |-> ObjectAbilitySource9(s.access.object),revision |-> 0]
World(id) == [id |-> id,turn |-> s.turn,objects |-> s.objects,outcome |-> "Playing"]
Context(kind,id) ==
    LET effects == Effects(kind)
    IN [id |-> id,imminenceId |-> id+1,phase |-> "Resolving",currentRef |-> Reference,currentWorld |-> id+2,
        templates |-> effects,state |-> [effects |-> effects],actualEffects |-> ActualExpectedEffects99(effects)]
Tag ==
    LET w == World(403)
        ctx == Context("Tags",401)
        tokens == [id \in {TagId} |-> TagCounterRow105]
        objects == ReplacementOverlay99(s.objects,tokens)
        event == [tag |-> "TagsTaken",contextId |-> ctx.id,reference |-> Reference,effectId |-> 1,
                  source |-> Reference.source,actor |-> Corp,player |-> Runner,amount |-> 1,counters |-> {TagId}]
    IN /\ TakeTags105(ctx,Reference,w,1,objects,tokens,s.used,event)
       /\ s'=[s EXCEPT !.stage="Damage", !.objects=objects, !.used=@ \cup {TagId}, !.tagEvent=event]

BeginDamage ==
    LET c == Context("Damage",411)
        w == World(413)
        p == [key |-> DamagePacketKey104(c,1),contextId |-> c.id,imminenceId |-> c.imminenceId,
              effectId |-> 1,reference |-> Reference,snapshotId |-> w.id,turnId |-> s.turn.id,
              source |-> Reference.source,sourceCard |-> "snare",sourceSHA |-> CardFacts10["snare"].sourceSHA,
              verb |-> "Do",responsible |-> Corp,damageType |-> "Net",amount |-> 3]
        f == [packet |-> p,beforeObjects |-> s.objects,grip |-> DamageGrip104(s.objects),selected |-> {},
               selectionOrder |-> <<>>,selections |-> <<>>,policy |-> [id |-> 0],phase |-> "Selecting",
               outcome |-> "Playing",completion |-> [batchId |-> 0],finalObjects |-> Empty]
    IN /\ s.tagEvent# <<>>
       /\ BeginDamage104(c,Reference,w,1,CardFacts10,p,f,{},"Playing",{})
       /\ s'=[s EXCEPT !.stage="SelectDamage", !.damage=f]

SelectDamage ==
    LET f == s.damage
        p == f.packet
    IN \E selected \in RandomDamageChoices104(f.grip,p.amount) :
        LET random == [tag |-> "ActualRandomDamageSelection",packet |-> p.key,reference |-> p.reference,
                       population |-> f.grip,amount |-> p.amount,selected |-> selected,actor |-> Corp]
            ready == [f EXCEPT !.selected=selected, !.selections= <<random>>, !.phase="ReadyToTrash"]
        IN /\ SelectDamageRandomBatch104(f,ready,s.objects,selected,Corp,random)
           /\ s'=[s EXCEPT !.stage="TrashDamage", !.damage=ready]

TrashDamage ==
    LET f == s.damage
        fresh == FreshDrawMap(s.used,f.selected)
        objects == DamageOwnerMoveMap104(s.objects,f.selected,fresh,Runner)
        owners == [name \in {Physical(i) : i \in Cards} |->
                   IF name \in {Physical(i) : i \in CorpIds} THEN Corp ELSE Runner]
        trash == MovementEvent8(414,"Trash",f.selected)
        suffered == DamageSufferedEvent104(f,414,fresh)
        done == [f EXCEPT !.phase="Complete", !.finalObjects=objects,
                      !.completion=[batchId |-> 414,damageEvent |-> suffered,movementEvent |-> trash]]
        history == DrawInsert(s.movementHistory,414,trash)
    IN /\ ResolveDamageBatch104(f,done,s.objects,objects,fresh,s.used,owners,Empty,
                                 s.movementHistory,history,414,{trash,suffered})
       /\ DamageBatchReadyForConditionals104(done,objects,suffered)
       /\ s'=[s EXCEPT !.stage="OpenMidAccess", !.objects=objects, !.used=@ \cup ImagesDrawMap(fresh),
                        !.movementHistory=history, !.damage=done, !.damageEvents={trash,suffered}]

OpenMidAccess ==
    LET a == s.access
        ready == [a EXCEPT !.step="7.2.2"]
    IN /\ AdvanceAccessStep7(a,ready,s.objects,TRUE,TRUE)
       /\ s'=[s EXCEPT !.stage="MidAccess", !.access=ready]
ImpOnline == s.objects[Imp].installed /\ s.objects[Imp].face="Up" /\ s.impUses=0
ImpCounters ==
    {id \in (DOMAIN s.objects \cap VirusIds) : s.objects[id].host=Imp /\ s.objects[id].kind="Virus"}
Options ==
    LET o == s.objects[s.access.object]
        trash == [exists |-> o.definition="snare",amount |-> 0,applicable |-> o.definition="snare"]
        imp == MidOption7("Imp",TRUE,ImpCounters#{},ImpOnline)
    IN AccessMidOptions7(o,{imp},trash,TRUE,TRUE)
MidOffer(viewer) ==
    IF viewer=Runner /\ s.stage="MidAccess" THEN {"Decline"} \cup {x.id : x \in PayableMidOptions7(Options)} ELSE {}
TakeMidOption ==
    \E option \in PayableMidOptions7(Options) :
       \E counters \in IF option.id="Imp" THEN {{id} : id \in ImpCounters} ELSE {{}} :
          LET a == s.access
              acting == [a EXCEPT !.midUsed=TRUE, !.midResolving=TRUE]
              o == DrawRemove(s.objects,counters)
              receipt == [access |-> a.id,object |-> a.object,option |-> option.id,
                          tokens |-> counters,credits |-> 0]
          IN /\ option.id \in MidOffer(Runner)
             /\ BankSpendReturn4(s.objects,o,counters,TRUE)
             /\ UseMidAccess7(a,acting,s.objects,option,Options,FALSE,FALSE,TRUE,TRUE)
             /\ s'=[s EXCEPT !.stage="MidCost", !.access=acting, !.objects=o, !.mid=option.id, !.midPayment=receipt,
                       !.impUses=IF option.id="Imp" THEN @+1 ELSE @]
DrainMidCost ==
    /\ s.midPayment.access=s.access.id /\ s.midPayment.object=s.access.object
    /\ s.midPayment.tokens \cap DOMAIN s.objects={}
    /\ s'=[s EXCEPT !.stage="MidTrash"]
CurrentViewers ==
    IF s.access= <<>> THEN {} ELSE AccessViewers7(s.access,s.objects,{},s.access.object \in RevealForAccess)
DestIsRAndDCard(id) == id=Head(s.deck) /\ s.objects[id].zone="CorpDeck"
TrashAccess ==
    LET a == s.access
        old == a.object
        fresh == FreshDrawMap(s.used,{old})
        destFace == DiscardArrivalFace4(Corp,a.sourceZone,"Trash",Runner \in CurrentViewers)
        objects == DrawObjectBatch(s,{old},fresh,"CorpDiscard",destFace)
        ended == [a EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Moved"]
        drained == [ended EXCEPT !.midResolving=FALSE, !.midDone=TRUE]
        returned == [drained EXCEPT !.returned=TRUE]
    IN /\ a.midResolving /\ DestIsRAndDCard(old) /\ destFace="Up"
       /\ CardBatchTransfer8(s.objects,objects,{old},fresh,s.used,"CorpDiscard",destFace,[i \in {old} |-> "CorpDiscard"])
       /\ AccessMovementOutcome7(a,ended,objects,TRUE,{AccessEndEvent7(a)})
       /\ FinishMidAccess7(ended,drained,TRUE)
       /\ ReturnAccessToCaller7(drained,returned,TRUE,BreachAccessCaller7(s.breach))
       /\ s'=[s EXCEPT !.stage="AfterAccess", !.access=returned, !.objects=objects,
                        !.used=@ \cup ImagesDrawMap(fresh), !.deck=Tail(@), !.archive=fresh[old],
                        !.accessEnd={AccessEndEvent7(a)}]

DeclineMid ==
    LET a == s.access
        skipped == [a EXCEPT !.midDone=TRUE]
        check == [skipped EXCEPT !.step="7.2.3"]
        noSteal == [check EXCEPT !.stealDone=TRUE]
        last == [noSteal EXCEPT !.step="7.2.4"]
        ended == [last EXCEPT !.active=FALSE, !.complete=TRUE, !.step="Complete", !.completionReason="Normal"]
        returned == [ended EXCEPT !.returned=TRUE]
    IN /\ "Decline" \in MidOffer(Runner)
       /\ DeclineMidAccess7(a,skipped,s.objects,Options,FALSE,FALSE,TRUE)
       /\ AdvanceAccessStep7(skipped,check,s.objects,TRUE,TRUE)
       /\ ResolveAccessSteal7(check,noSteal,s.objects,FALSE,FALSE,TRUE,TRUE,FALSE,FALSE)
       /\ AdvanceAccessStep7(noSteal,last,s.objects,TRUE,TRUE)
       /\ CompleteNormalAccess7(last,ended,s.objects,TRUE,{AccessEndEvent7(last)})
       /\ ReturnAccessToCaller7(ended,returned,TRUE,BreachAccessCaller7(s.breach))
       /\ s'=[s EXCEPT !.stage="AfterAccess", !.access=returned, !.mid="Decline", !.accessEnd={AccessEndEvent7(last)}]

ReturnBreach ==
    LET b == s.breach
        drained == [b EXCEPT !.selectionPending=FALSE, !.selectedObject=0, !.selectedSource="None", !.currentAccessId=0]
        again == [drained EXCEPT !.step="7.5.6"]
        menu == [again EXCEPT !.step="7.5.4"]
        last == [menu EXCEPT !.step="7.5.7"]
        end == [last EXCEPT !.step="Complete", !.active=FALSE, !.complete=TRUE, !.completionReason="Normal"]
        returned == [end EXCEPT !.returned=TRUE]
        f == [OpenSuccess6(s.run) EXCEPT !.declarationProcessed=TRUE, !.breachChosen=TRUE]
        confirmed == [f EXCEPT !.breachFinished=TRUE]
        done == [confirmed EXCEPT !.run.step="6.9.5c"]
        exit == [done EXCEPT !.run=[AtPhase(@,"RunEnds","6.9.6a") EXCEPT !.ending=TRUE]]
    IN /\ FinishBreachAccessInstruction7(b,drained,s.access.returned)
       /\ AdvanceBreachStep7(drained,again,TRUE,TRUE) /\ AdvanceBreachStep7(again,menu,TRUE,TRUE)
       /\ SkipBreachSelection7(menu,last,s.memory,s.objects,s.deck,{},FALSE,TRUE)
       /\ CompleteNormalBreach7(last,end,TRUE,{BreachEndEvent7(last)})
       /\ ReturnBreachToCaller7(end,returned,TRUE,BreachCaller)
       /\ FinishRulesBreachInstruction6(f,confirmed,returned.returned)
       /\ CompleteSuccessRunView6(done,exit,exit.run.phaseId,TRUE)
       /\ s'=[s EXCEPT !.stage="RunEnd", !.run=exit.run, !.breach=returned]
ReturnRun == RunHarness!ReturnRun

Move ==
    CASE s.stage="Action" -> StartAction
      [] s.stage="ActionCost" -> AfterActionCost
      [] s.stage="Initiation" -> BeginRun
      [] s.stage="Movement" -> Movement
      [] s.stage="Success" -> OpenBreach
      [] s.stage="Select" -> Select
      [] s.stage="BeginAccess" -> BeginAccess
      [] s.stage="RunnerReactions" -> PassRunnerReactions
      [] s.stage="CorpReactions" -> ResolveCorpReactions
      [] s.stage="SnareCost" -> DrainSnareCost
      [] s.stage="Tag" -> Tag
      [] s.stage="Damage" -> BeginDamage
      [] s.stage="SelectDamage" -> SelectDamage
      [] s.stage="TrashDamage" -> TrashDamage
      [] s.stage="OpenMidAccess" -> OpenMidAccess
      [] s.stage="MidAccess" -> DeclineMid \/ TakeMidOption
      [] s.stage="MidCost" -> DrainMidCost
      [] s.stage="MidTrash" -> TrashAccess
      [] s.stage="AfterAccess" -> ReturnBreach
      [] s.stage="RunEnd" -> ReturnRun
      [] OTHER -> FALSE
Next == Move \/ (s.stage="Done" /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars /\ WF_vars(Move)

LiveAccess == IF s.access= <<>> THEN FALSE ELSE StillAccessing7(s.access,s.objects)
BreachLook(viewer) ==
    IF viewer=Runner /\ s.breach# <<>> THEN
        {Name(s.objects[id]) : id \in {i \in DOMAIN s.objects : BreachObjectVisible7(s.breach,s.history,s.objects,i)}}
    ELSE {}
ArchiveFronts ==
    {Name(s.objects[id]) : id \in {i \in DOMAIN s.objects : s.objects[i].form="Card" /\
                                         s.objects[i].zone="CorpDiscard" /\ s.objects[i].face="Up"}}
CurrentFront(viewer) ==
    IF viewer \in CurrentViewers THEN Name(s.objects[s.access.object]) ELSE "None"
Observe(viewer) ==
    [select |-> SelectionView(s,viewer),current |-> CurrentFront(viewer),
     breachLook |-> BreachLook(viewer),archive |-> ArchiveFronts,
     reaction |-> ReactionOffer(viewer), midAccess |-> MidOffer(viewer),
     corpCredits |-> s.corpCredits, tags |-> TagQuantity105(s.objects)]
HasSnare == s.first \in {SnareA,SnareB}

Inventory ==
    LET identities == {i \in DOMAIN s.objects : s.objects[i].form="Card"}
    IN /\ {s.objects[i].card : i \in identities}={Physical(i) : i \in Cards}
       /\ Cardinality(identities)=Cardinality(Cards) /\ DOMAIN s.objects \subseteq s.used
       /\ DeckOrderValid7(s.objects,s.deck)
       /\ \A id \in SetupRange(s.deck) : s.objects[id].face="None"
       /\ s.clicks=4-(IF s.stage="Action" THEN 0 ELSE 1)
       /\ s.impUses=(IF s.mid="Imp" THEN 1 ELSE 0)
       /\ Cardinality(ImpCounters)=2-s.impUses
       /\ (s.archive#0 =>
            /\ s.first \notin DOMAIN s.objects /\ s.archive \notin Cards
            /\ s.objects[s.archive].card=Physical(s.first) /\ s.objects[s.archive].zone="CorpDiscard"
            /\ s.objects[s.archive].face="Up")

Disclosure ==
    /\ HasRevealRole(Modern,"Asset") /\ HasRevealRole(Transitional,"Asset") /\ HasRevealRole(Legacy,"Asset")
    /\ ~HasRevealRole("","Operation") /\ ~HasRevealRole(Modern,"Operation")
    /\ (s.stage="Select" =>
          /\ Offered(s,Runner)={"NextDeckCard"} /\ Offered(s,Corp)={}
          /\ \A top \in CorpIds, p \in SetupPlayers :
                SelectionView(s,p)=SelectionView([s EXCEPT !.deck=Ordering(top)],p))
    /\ (s.access= <<>> \/ s.stage="BeginAccess" =>
           /\ s.revealEvents={} /\ s.reveal= <<>> /\ RevealForAccess={}
           /\ CurrentFront(Corp)="None" /\ CurrentFront(Runner)="None")
    /\ (LiveAccess =>
           /\ s.access.object=s.first /\ s.access.id=AccessId /\ s.access.breachId=BreachId
           /\ s.objects[s.access.object].zone="CorpDeck" /\ s.objects[s.access.object].face="None"
           /\ CurrentFront(Runner)=Name(s.objects[s.access.object])
           /\ IF HasSnare
              THEN /\ RevealForAccess={s.first} /\ CurrentViewers=SetupPlayers /\ CurrentFront(Corp)="Snare!"
                   /\ s.revealEvents={NewReveal(s.access,s.objects[s.first])}
                   /\ \A grant \in MismatchedGrants : ProjectReveal(grant,s.access,s.objects)={}
              ELSE /\ RevealForAccess={} /\ CurrentViewers={Runner} /\ CurrentFront(Corp)="None" /\ s.revealEvents={})
    /\ (~LiveAccess => RevealForAccess={} /\ CurrentViewers={})
    /\ (s.stage="AfterAccess" =>
           /\ s.access.returned /\ ~LiveAccess /\ s.breach.active
           /\ CurrentFront(Corp)="None" /\ CurrentFront(Runner)="None"
           /\ IF s.archive=0 THEN BreachLook(Runner)={Name(s.objects[s.first])}
              ELSE /\ BreachLook(Runner)={}
                   /\ Observe(Corp).archive={Name(s.objects[s.archive])}
                   /\ Observe(Runner).archive=Observe(Corp).archive)
    /\ BreachLook(Corp)={}
    /\ (s.stage="Done" => BreachLook(Runner)={} /\ RevealForAccess={})
    /\ (s.archive#0 => s.archive \notin RevealForAccess)

AbilitySeparation ==
    /\ ReactionOffer(Runner)={} /\ MidOffer(Corp)={}
    /\ s.corpCredits=s.initialCorpCredits-(IF s.onAccess="Paid" THEN 4 ELSE 0)
    /\ (s.stage="CorpReactions" =>
            ReactionOffer(Corp)=(IF HasSnare THEN {"Pass"} \cup (IF s.initialCorpCredits=4 THEN {"Pay4"} ELSE {}) ELSE {}))
    /\ (s.stage="MidAccess" =>
            MidOffer(Runner)={"Decline","Imp"} \cup (IF HasSnare THEN {"BasicTrash"} ELSE {}))
    /\ (s.onCost# <<>> =>
           /\ s.onAccess="Paid" /\ s.onCost.access=AccessId /\ s.onCost.source=s.first /\ HasSnare
           /\ s.onCost.before-s.onCost.after=4)
    /\ (s.damageEvents#{} =>
           /\ TagQuantity105(s.objects)=1 /\ DamageGrip104(s.objects)={}
           /\ s.damage.packet.source=ObjectAbilitySource9(s.first)
           /\ s.damage.packet.damageType="Net" /\ s.damage.packet.amount=3)
    /\ (s.stage="Done" =>
           /\ s.action.status="Complete" /\ s.runReturn.returned /\ s.breach.returned /\ s.access.returned
           /\ (s.onAccess="Paid" => Cardinality(s.damageEvents)=2 /\ s.tagEvent# <<>>)
           /\ (s.onAccess#"Paid" => TagQuantity105(s.objects)=0 /\ Cardinality(DamageGrip104(s.objects))=3)
           /\ (s.mid="BasicTrash" => HasSnare /\ s.midPayment.credits=0 /\ s.midPayment.tokens={})
           /\ (s.mid="Imp" => Cardinality(s.midPayment.tokens)=1 /\ s.impUses=1))

NoSnarePaidWitness == ~(s.stage="Done" /\ s.printing="Modern" /\ s.onAccess="Paid" /\ s.mid="BasicTrash")
NoUnaffordableWitness == ~(s.stage="Done" /\ s.printing="Modern" /\ s.onAccess="Unaffordable" /\ s.mid="Decline")
NoLateOrdinaryWitness == ~(s.stage="Done" /\ ~HasSnare /\ s.mid="Imp" /\ ArchiveFronts={"Hedge Fund"})
NoKeptOrdinaryWitness == ~(s.stage="Done" /\ ~HasSnare /\ s.mid="Decline" /\ ArchiveFronts={})
NoLegacyWitness == ~(s.stage="MidCost" /\ s.printing="Legacy" /\ HasSnare /\ RevealForAccess={s.first})
NoTransitionalWitness == ~(s.stage="MidCost" /\ s.printing="Transitional" /\ HasSnare /\ RevealForAccess={s.first})
NoOtherCopyWitness == ~(s.stage="Done" /\ s.first=SnareB /\ s.reveal.object=SnareB /\ s.archive#0)
NoPaidDeclineWitness == ~(s.stage="Done" /\ s.onAccess="Declined" /\ s.initialCorpCredits=4)
Completes == <> (s.stage="Done")
==============================================================================
