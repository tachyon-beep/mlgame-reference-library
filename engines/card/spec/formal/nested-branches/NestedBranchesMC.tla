------------------------- MODULE NestedBranchesMC -------------------------
EXTENDS Section9, TLC

CONSTANT Mutation
VARIABLES world, q
vars == <<world,q>>
Empty == [i \in {} |-> i]
Corp == "Corp"
Runner == "Runner"
Seats == {Corp,Runner}
PanWeave == "pan_weave"
Skimming == "chrysopoeian_skimming"
Standoff == "standoff"
Grifter == "grifter"
Tollbooth == "tollbooth"
Cards == {PanWeave,Skimming,Standoff,Grifter,Tollbooth}
HostCard == 1
AgendaHQ == 2
CorpCard == 3
RunnerCard == 4
RD == <<5,6,7>>
Stack == <<8>>

CardFacts ==
 [card \in Cards \cup {"ice_wall","daily_casts","hostile_takeover","hedge_fund","sure_gamble"} |->
  LET side == IF card \in {Standoff,Tollbooth,"ice_wall","hostile_takeover","hedge_fund"} THEN Corp ELSE Runner
      kind == CASE card=PanWeave -> "Hardware"
               [] card \in {Skimming,"sure_gamble"} -> "Event"
               [] card \in {Standoff,"hostile_takeover"} -> "Agenda"
               [] card \in {Tollbooth,"ice_wall"} -> "Ice"
               [] card="hedge_fund" -> "Operation"
               [] OTHER -> "Resource"
  IN [owner |-> side,side |-> side,kind |-> kind,recurring |-> 0]]
NoCommands(state) == {}
NoOverride(before,command,after) == FALSE
NoCheckpointOverride(state,command) == FALSE
Core == INSTANCE Section1 WITH s <- world, CardData <- CardFacts, InitialState <- Empty,
                                 Commands <- NoCommands, CardOverride <- NoOverride,
                                 CheckpointOverrideAllowed <- NoCheckpointOverride

Card(card,zone,installed,face) ==
 [card |-> card,form |-> "Card",kind |-> CardFacts[card].kind,zone |-> zone,loc |-> zone,
  installed |-> installed,face |-> face,front |-> TRUE,rezzed |-> card=Tollbooth,host |-> 0,
  placedBy |-> CardFacts[card].owner,virtual |-> FALSE,agendaPoints |-> IF card=Standoff THEN 2 ELSE 0,marks |-> {}]
InitialObjects(card) ==
 (HostCard :> Card(card,
   CASE card=Skimming -> "Play" [] card=Standoff -> "CorpScore" [] OTHER -> "Play",
   card \in {PanWeave,Grifter,Tollbooth},"Up"))
 @@ (AgendaHQ :> Card("hostile_takeover","CorpHand",FALSE,"NA"))
 @@ (CorpCard :> Card("ice_wall","Play",TRUE,"Down"))
 @@ (RunnerCard :> Card("daily_casts","Play",TRUE,"Up"))
 @@ [id \in SubIds6(RD) |-> Card("hedge_fund","CorpDeck",FALSE,"NA")]
 @@ (Stack[1] :> Card("sure_gamble","RunnerDeck",FALSE,"NA"))

InitialWorld(card,corpCredits,runnerCredits) ==
 LET credits == [p \in Seats |-> IF p=Runner THEN runnerCredits ELSE corpCredits]
     base == [obj |-> InitialObjects(card),past |-> Empty,next |-> 9,pendingTrash |-> {},reveals |-> {},
              used |-> {},started |-> TRUE,turn |-> IF card=Standoff THEN Corp ELSE Runner,
              clicks |-> [p \in Seats |-> IF p=Runner THEN 1 ELSE 0],
              spent |-> [p \in Seats |-> 0],checkpointDue |-> FALSE,event |-> "Initial"]
 IN Core!Mint(Core!Mint(base,"Credit",credits[Corp],"CorpCredits",0,Corp,FALSE),
              "Credit",credits[Runner],"RunnerCredits",0,Runner,FALSE)

Init ==
 \E card \in Cards : \E fact \in IF card \in {PanWeave,Grifter,Tollbooth} THEN BOOLEAN ELSE {FALSE}:
  /\ world=InitialWorld(card,IF card=PanWeave /\ fact THEN 1 ELSE 0,
                            IF card=Tollbooth /\ fact THEN 3 ELSE 2)
  /\ q=[card |-> card,fact |-> fact,stage |-> "Start",branch |-> 0,payments |-> <<>>,
        requiredPayments |-> <<>>,encounter |-> IF card=Tollbooth THEN "Encountering" ELSE "None",
        offers |-> <<>>,boundaries |-> <<>>,looked |-> <<>>,rd |-> RD,stack |-> Stack,
        firstSuccessfulHQ |-> card=PanWeave,successfulRunThisTurn |-> card=PanWeave \/ (card=Grifter /\ fact)]

(* Source-normalized clauses from the pinned English card records:
   pan_weave               8d1c5901e6356a66161ebb85dc4c76767fbdc79c4afcc7aed78fb29e1fa57e70
   chrysopoeian_skimming   f8768e7816932cae290d128cbe8d99b7b76c4cded58d6b17c852f1a19dd2f0fa
   standoff                7ca2f6e740b402852c6329849ab7d76d437aaacf56438c19a6224c265848f8ed
   grifter                 6e814780fa12ab8f40888cad9606cfe8fabce199c6c2122b52ab7712fe176078
   tollbooth               7336f325761fa1cc58bbaa0655c8edb9bbedfdda51bcb5aa1a3c45d6efd5f75e
   The preceding directive controls the two nested "otherwise" markers. *)
Clause(card,node) ==
 IF node=3 THEN [form |-> "MayRepeat",payer |-> Corp,kind |-> "TrashInstalled",object |-> CorpCard,
                 direct |-> 4,otherwise |-> 0]
 ELSE CASE card=PanWeave -> [form |-> "RequiredIfDo",payer |-> Corp,kind |-> "LoseCredit",
                             object |-> 0,direct |-> 2,otherwise |-> 0]
        [] card=Skimming -> [form |-> "MayIfDoOtherwise",payer |-> Corp,kind |-> "RevealHQAgenda",
                             object |-> AgendaHQ,direct |-> 2,otherwise |-> 3]
        [] card=Standoff -> [form |-> "MayIfNotOtherwise",payer |-> Runner,kind |-> "TrashInstalled",
                             object |-> RunnerCard,direct |-> 2,otherwise |-> 3]
        [] card=Tollbooth -> [form |-> "RequiredIfNot",payer |-> Runner,kind |-> "SpendCredits",
                              object |-> 0,direct |-> 2,otherwise |-> 0]
        [] OTHER -> [form |-> "IfOtherwise",payer |-> Runner,kind |-> "SuccessfulRunThisTurn",
                      object |-> 0,direct |-> 2,otherwise |-> 3]
PaymentArms == {"Pay","Decline"}
FirstContinuation(clause,paid) ==
 LET directOnPayment == clause.form="MayIfDoOtherwise"
     reversed == (q.card=Skimming /\ Mutation="ReversePositiveOtherwise")
                 \/ (q.card=Standoff /\ Mutation="ReverseNegativeOtherwise")
 IN IF NestedBranch(paid,IF reversed THEN ~directOnPayment ELSE directOnPayment)
    THEN clause.direct ELSE clause.otherwise

Source == ObjectAbilitySource9(HostCard)
AbilityKind == IF q.card=Skimming THEN "Play" ELSE "Conditional"
SourceZone == world.obj[HostCard].zone
AbilityId == 20
Program ==
 LET clause == Clause(q.card,1)
     nodes == IF q.card=Standoff THEN 1..4 ELSE 1..3
     first == [choice \in PaymentArms |-> FirstContinuation(clause,choice="Pay")]
     repeat == [choice \in PaymentArms |-> IF NestedBranch(choice="Pay",TRUE) THEN 4 ELSE 0]
     steps == IF q.card=Skimming THEN <<"RevealAgenda","GainClickAndDraw","LookAtRD">>
              ELSE <<"TrashRunnerCard","DrawAndGainCredits","TrashCorpCardToRepeat","Repeat">>
 IN [tag |-> "NormalizedInstructionProgram",source |-> Source,ability |-> AbilityId,entry |-> 1,
     definition |-> [syntax |-> [source |-> Source,kind |-> AbilityKind,id |-> AbilityId],
                     instructions |-> IF q.card=Standoff THEN <<1,2,3,4>> ELSE <<1,2,3>>],
     nodes |-> [id \in nodes |-> InstructionNode911(id,IF id=1 \/ (id=3 /\ q.card=Standoff) THEN "NestedCost" ELSE "Plain",
                  <<steps[id]>>,FALSE,0,IF id=1 THEN first ELSE IF id=3 /\ q.card=Standoff THEN repeat ELSE Empty,
                  5-id,{id})],
     units |-> [id \in nodes |-> [category |-> "Directive"]],nonoperative |-> {},linked |-> {}]
NestedRuntime(node) ==
 LET program == Program
     base == NewInstructionRuntime911(21,program,AbilityKind,SourceZone,22)
     prior == IF node=1 THEN <<>> ELSE <<1>>
 IN [base EXCEPT !.pc=node,!.visited=prior,!.phase="Resolve",
      !.ability.instructions=Append(prior,node),!.ability.phase="Resolving",
      !.ability.cursor=Len(prior)+1,!.ability.firstImminent=TRUE,!.ability.detached=TRUE]

NestedReturn(node,choice) ==
 LET clause == Clause(q.card,node)
     payer == clause.payer
     r == NestedRuntime(node)
     current == r.program.nodes[node]
     plan == [OpenInstruction93(node,"Ability",r.id,Source,SourceZone,Len(r.visited)+1,"None",current.steps,FALSE)
              EXCEPT !.announced=TRUE,!.phase="Resolving"]
     ref == InstructionWindowRef93(plan)
     specification == [category |-> "Nested",kind |-> clause.kind,object |-> clause.object,amount |-> 1]
     effects == 1 :> [kind |-> "NestedCostChoice",controlNode |-> node,chooser |-> payer,payer |-> payer,
                       cost |-> specification,options |-> PaymentArms]
     context == [id |-> 30+node,phase |-> "Resolving",currentRef |-> ref,actualEffects |-> effects]
     returned == [tag |-> "ExpectedEffectsProcedureReturn",contextId |-> context.id,instruction |-> ref,
                  effects |-> effects,complete |-> TRUE,childrenReturned |-> TRUE]
     control == [tag |-> "ResolvedInstructionControl",instance |-> r.id,node |-> node,instruction |-> ref,
                 contextId |-> context.id,actualEffects |-> effects,completion |-> returned,
                 mode |-> "Selected",operation |-> 1,option |-> choice,chooser |-> payer]
     paid == choice="Pay"
     next == RuntimeNext911(r,control)
     projected == RuntimeFinishFrame911(r,next)
     ability == IF next=0 THEN [projected EXCEPT !.phase="Complete",!.lastFinished=TRUE,!.complete=TRUE]
                ELSE [projected EXCEPT !.phase="Between"]
     receipt == [tag |-> "CompletedCostTransaction",id |-> 100+node,instance |-> r.id,instruction |-> ref,
                 source |-> Source,payer |-> payer,specification |-> specification,allCostsPaid |-> TRUE]
     payment == IF paid THEN [tag |-> "CompletedInstructionCost",id |-> receipt.id,transaction |-> receipt.id,
                  instance |-> r.id,instruction |-> ref,source |-> Source,operation |-> 1,payer |-> payer,
                  specification |-> specification,receipt |-> receipt,paid |-> TRUE,lastAction |-> TRUE,
                  completion |-> returned]
                ELSE [tag |-> "NoInstructionPayment"]
     boundary == GraphInstructionBoundary911(r,context,
                  IF paid THEN {"InstructionEnd","CostPaid"} ELSE {"InstructionEnd"},IF paid THEN receipt.id ELSE 0)
     after == [r EXCEPT !.ability=ability,!.visited=Append(@,node),!.pc=next,
               !.choices=(Len(r.visited)+1) :> control,!.phase="Checkpoint",!.boundary=boundary]
     afterPlan == [plan EXCEPT !.phase="Complete",!.cursor=2,!.completedSteps=current.steps]
     step == [tag |-> "InstructionStepReturn",instruction |-> node,index |-> 1,step |-> current.steps[1],
              complete |-> TRUE,expectedReturn |-> returned]
 IN [checked |-> FinishRuntimeInstruction911(r,after,plan,afterPlan,context,returned,step,control,payment,boundary),
     next |-> next,boundary |-> boundary,receipt |-> receipt]

PayEffect(clause) ==
 LET target == clause.object
 IN CASE clause.kind="RevealHQAgenda" ->
          /\ target \in Core!CardsIn(world,"CorpHand") /\ world.obj[target].kind="Agenda"
          /\ Core!DoReveal([object |-> target,mode |-> "Reveal",viewers |-> Seats,ability |-> AbilityId])
       [] clause.kind="TrashInstalled" ->
          /\ target \in DOMAIN world.obj /\ world.obj[target].installed
          /\ Core!Controller(world,target)=clause.payer
          /\ Core!DoTrash([object |-> target,allowed |-> TRUE])
       [] OTHER -> FALSE
Offer(node) ==
 \E choice \in IF node=1 THEN PaymentArms ELSE {"Decline"}:
  LET clause == Clause(q.card,node)
      result == NestedReturn(node,choice)
      paid == choice="Pay"
  IN /\ result.checked
     /\ IF paid THEN PayEffect(clause) ELSE UNCHANGED world
     /\ q'=[q EXCEPT !.stage=IF node=1 THEN "Branch"
                              ELSE IF Mutation="RepeatDeclineFallsThrough" THEN "CorpDraw" ELSE "End",
             !.branch=IF node=1 THEN result.next ELSE @,
             !.offers=Append(@,[payer |-> clause.payer,choice |-> choice,node |-> node,
                               successor |-> result.next]),
             !.boundaries=Append(@,IF paid /\ Mutation="DropPaidBoundary"
                                   THEN [result.boundary EXCEPT !.causes={"InstructionEnd"}]
                                   ELSE result.boundary),
             !.payments=IF paid THEN Append(@,result.receipt) ELSE @]

MandatoryLoss ==
 LET ids == Core!CounterSet(world,"Credit","CorpCredits",0)
     selected == IF ids={} THEN {} ELSE {Core!Least(ids)}
     succeeded == selected#{}
     clause == Clause(q.card,1)
     fake == Mutation="LossAsPayment" /\ succeeded
 IN /\ q.firstSuccessfulHQ
    /\ Core!DoLoseCredits([amount |-> 1,player |-> Corp,selected |-> selected])
    /\ q'=[q EXCEPT !.stage="Branch",!.branch=IF succeeded THEN clause.direct ELSE clause.otherwise,
             !.payments=IF fake THEN Append(@,[payer |-> Corp]) ELSE @]
MandatorySpend ==
 LET clause == Clause(q.card,1)
     ids == Core!CounterSet(world,"Credit","RunnerCredits",0)
     amount == 3
     feasible == Cardinality(ids)>=amount
     canPay == feasible /\ Mutation#"DeclineRequiredPayment"
 IN /\ q.encounter="Encountering"
    /\ IF canPay
        THEN \E selected \in SUBSET ids:
               Core!DoSpendCredits([player |-> clause.payer,selected |-> selected,amount |-> amount,
                                     permittedHosted |-> {},announced |-> TRUE,restrictionsHold |-> TRUE,
                                     mandatoryPrevents |-> FALSE,permissionSources |-> Empty])
        ELSE UNCHANGED world
    /\ q'=[q EXCEPT !.stage="End",!.branch=IF canPay THEN clause.otherwise ELSE clause.direct,
             !.encounter=IF canPay THEN "Continues" ELSE "RunEnded",
             !.requiredPayments=IF canPay THEN Append(@,[payer |-> Runner,amount |-> amount]) ELSE @]

OrdinaryCondition ==
 LET clause == Clause(q.card,1)
     positive == q.successfulRunThisTurn # (Mutation="ReversePlainOtherwise")
 IN /\ q'=[q EXCEPT !.stage="Branch",!.branch=IF positive THEN clause.direct ELSE clause.otherwise]
    /\ UNCHANGED world

Gain(player,amount,next) ==
 /\ Core!DoGainCredits([player |-> player,amount |-> amount])
 /\ q'=[q EXCEPT !.stage=next]
Draw(player) ==
 LET deck == IF player=Corp THEN q.rd ELSE q.stack
     view == Core!DrawView(deck,1)
     moved == Core!Relocate(world,view.drawn[1],Core!Hand(player),Core!Hand(player),FALSE,player)
 IN /\ Len(deck)>=1
    /\ world'=[moved.state EXCEPT !.event="Draw"]
    /\ q'=[q EXCEPT !.stage=IF player=Corp THEN "CorpGain" ELSE "End",
             !.rd=IF player=Corp THEN view.remaining ELSE @,
             !.stack=IF player=Runner THEN view.remaining ELSE @]
LookAtRD ==
 LET top == DeckArrangePrefix8(q.rd,3)
     seen == Len(q.looked)
     object == top[seen+1]
 IN /\ seen<Len(top)
    /\ Core!DoReveal([object |-> object,mode |-> "Look",viewers |-> IF Mutation="PublicLook" THEN Seats ELSE {Runner},ability |-> AbilityId])
    /\ q'=[q EXCEPT !.stage=IF seen+1=Len(top) THEN "End" ELSE "Look",!.looked=Append(@,object)]
Branch ==
 CASE q.branch=0 -> /\ q'=[q EXCEPT !.stage="End"] /\ UNCHANGED world
   [] q.card=PanWeave -> Gain(Runner,1,"End")
   [] q.card=Grifter -> IF q.branch=2 THEN Gain(Runner,1,"End")
                        ELSE /\ Core!DoTrash([object |-> HostCard,allowed |-> TRUE])
                             /\ q'=[q EXCEPT !.stage="End"]
   [] q.card=Skimming -> IF q.branch=2
                         THEN /\ Core!DoClicks([player |-> Runner,mode |-> "Gain",amount |-> 1])
                              /\ q'=[q EXCEPT !.stage="RunnerDraw"]
                         ELSE LookAtRD
   [] OTHER -> IF q.branch=2 THEN Draw(Corp) ELSE Offer(3)

Progress ==
 CASE q.stage="Start" ->
        LET clause == Clause(q.card,1)
        IN CASE clause.form="RequiredIfDo" -> MandatoryLoss
             [] clause.form="RequiredIfNot" -> MandatorySpend
             [] clause.form="IfOtherwise" -> OrdinaryCondition
             [] OTHER -> Offer(1)
   [] q.stage="Branch" -> Branch
   [] q.stage="RunnerDraw" -> Draw(Runner)
   [] q.stage="CorpDraw" -> Draw(Corp)
   [] q.stage="CorpGain" -> Gain(Corp,5,"End")
   [] q.stage="Look" -> LookAtRD
   [] q.stage="End" ->
        IF world.checkpointDue
        THEN /\ world'=[world EXCEPT !.checkpointDue=FALSE,!.event="Checkpoint"]
             /\ UNCHANGED q
        ELSE /\ Core!DoAbilityEnd([ability |-> AbilityId])
             /\ q'=[q EXCEPT !.stage="Done"]
   [] OTHER -> FALSE
Spec == Init /\ [][Progress]_vars /\ WF_vars(Progress)
Termination == <>(q.stage="Done")

ReceiptBoundary ==
 IF q.card \in {PanWeave,Grifter,Tollbooth} THEN q.payments= <<>> /\ q.offers= <<>> /\ q.boundaries= <<>>
 ELSE /\ Len(q.offers)=Len(q.boundaries)
      /\ Len(q.payments)=Cardinality({i \in 1..Len(q.offers) : q.offers[i].choice="Pay"})
      /\ \A i \in 1..Len(q.offers) :
           LET offer == q.offers[i]
               paid == offer.choice="Pay"
               boundary == q.boundaries[i]
           IN /\ boundary.node=offer.node /\ boundary.source=Source
              /\ boundary.causes=(IF paid THEN {"InstructionEnd","CostPaid"} ELSE {"InstructionEnd"})
              /\ boundary.costTransaction=(IF paid THEN 100+offer.node ELSE 0)
              /\ paid => \E j \in 1..Len(q.payments) :
                   q.payments[j].id=boundary.costTransaction /\ q.payments[j].payer=offer.payer
Disclosure ==
 q.card=Skimming /\ q.stage#"Done" =>
  world.reveals=
    (IF q.looked#<<>> THEN
       {[object |-> id,loc |-> "CorpDeck",viewers |-> {Runner},ability |-> AbilityId] :
        id \in SubIds6(q.looked)}
     ELSE {})
    \cup (IF Len(q.payments)>0 THEN
       {[object |-> AgendaHQ,loc |-> "CorpHand",viewers |-> Seats,ability |-> AbilityId]}
     ELSE {})

Credit(player) == Core!Credits(world,player)
MovedTo(card,zone) == \E i \in DOMAIN world.obj : world.obj[i].card=card /\ world.obj[i].zone=zone
Outcome ==
 q.stage="Done" =>
  /\ world.reveals={}
  /\ (q.card#Tollbooth => q.requiredPayments = <<>>)
  /\ CASE q.card=PanWeave ->
       /\ Credit(Corp)=0 /\ Credit(Runner)=(IF q.fact THEN 3 ELSE 2)
       /\ world.clicks[Runner]=1 /\ q.looked= <<>>
     [] q.card=Skimming ->
       /\ world.obj[AgendaHQ]=InitialObjects(Skimming)[AgendaHQ]
       /\ q.offers[1].payer=Corp /\ q.rd=RD /\ Credit(Runner)=2
       /\ IF q.offers[1].choice="Pay" THEN
            /\ world.clicks[Runner]=2 /\ q.stack= <<>> /\ q.looked= <<>>
            /\ MovedTo("sure_gamble","RunnerHand")
          ELSE /\ world.clicks[Runner]=1 /\ q.stack=Stack /\ q.looked=RD
     [] q.card=Standoff ->
       /\ world.obj[CorpCard]=InitialObjects(Standoff)[CorpCard] /\ q.offers[1].payer=Runner
       /\ IF q.offers[1].choice="Pay" THEN
             /\ q.rd=RD /\ Credit(Corp)=0 /\ Len(q.offers)=2
             /\ q.offers[2]=[payer |-> Corp,choice |-> "Decline",node |-> 3,successor |-> 0]
             /\ RunnerCard \notin DOMAIN world.obj /\ MovedTo("daily_casts","RunnerDiscard")
          ELSE /\ q.rd=Tail(RD) /\ Credit(Corp)=5 /\ Len(q.offers)=1
               /\ world.obj[RunnerCard]=InitialObjects(Standoff)[RunnerCard] /\ MovedTo("hedge_fund","CorpHand")
     [] q.card=Tollbooth ->
       IF q.fact THEN /\ Credit(Runner)=0 /\ q.encounter="Continues"
                      /\ q.requiredPayments = <<[payer |-> Runner,amount |-> 3]>>
       ELSE /\ Credit(Runner)=2 /\ q.encounter="RunEnded" /\ q.requiredPayments = <<>>
     [] OTHER ->
       IF q.fact THEN /\ Credit(Runner)=3 /\ HostCard \in DOMAIN world.obj
       ELSE /\ Credit(Runner)=2 /\ HostCard \notin DOMAIN world.obj /\ MovedTo(Grifter,"RunnerDiscard")
=============================================================================
