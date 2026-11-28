------------------------- MODULE OccurrenceProof -------------------------
EXTENDS Integers, Sequences, TLAPS

CONSTANTS OccurrencePassNext912(_,_), OccurrenceModalInitial912(_,_)

SubIds6(order) == {order[i] : i \in 1..Len(order)}

OccurrenceModalUpdate912(r,control) ==
 IF r.pc \in DOMAIN r.specification.modal THEN
   LET old == r.modal[r.pc]
       selected == control.mode="Selected" /\ control.option#0
       next == [old EXCEPT !.currentMode=IF selected THEN control.option ELSE 0,
                  !.resolved=IF selected THEN Append(@,control.option) ELSE @,
                  !.maximum=IF @=0 /\ ~old.latched /\ control.mode="Selected" THEN control.maximum ELSE @,
                  !.upTo=IF ~old.latched /\ control.mode="Selected" THEN control.upTo ELSE @,!.latched=TRUE]
   IN [r.modal EXCEPT ![r.pc]=next]
 ELSE [selector \in DOMAIN r.modal |->
   IF r.modal[selector].currentMode#0 /\ r.pc=r.specification.modal[selector].bodies[r.modal[selector].currentMode][Len(r.specification.modal[selector].bodies[r.modal[selector].currentMode])]
   THEN [r.modal[selector] EXCEPT !.currentMode=0] ELSE r.modal[selector]]

OccurrenceModalAllowed912(r,control) ==
 IF r.pc \notin DOMAIN r.specification.modal \/ control.mode="Removed" THEN TRUE
 ELSE LET m == r.specification.modal[r.pc]
          old == r.modal[r.pc]
          maximum == IF old.latched THEN old.maximum ELSE control.maximum
          upTo == IF old.latched THEN old.upTo ELSE control.upTo
      IN /\ IF old.latched THEN control.maximum=old.maximum /\ control.upTo=old.upTo ELSE TRUE
         /\ IF control.option=0 THEN upTo
            ELSE /\ Len(old.resolved)<maximum
                 /\ control.option \in DOMAIN m.bodies
                 /\ m.allowRepeat \/ control.option \notin SubIds6(old.resolved)

OccurrenceSkipFixedDirective912(r,node) ==
 IF r.specification.repeat.kind="Fixed" /\ r.repeat.pass>0 /\ node=r.specification.repeat.node
 THEN r.program.nodes[node].next ELSE node

OccurrenceRepeatRequested912(r,control) ==
 IF r.pc=r.specification.repeat.node THEN control.mode="Selected" /\ control.requested ELSE r.repeat.requested
OccurrenceContinuation912(r,control,capture) ==
 LET within == OccurrencePassNext912(r,control)
     requested == OccurrenceRepeatRequested912(r,control)
     firstFixed == within=0 /\ r.specification.repeat.kind="Fixed" /\ ~r.repeat.captured /\ requested
     total == IF firstFixed THEN capture.count ELSE r.repeat.total
     available == IF firstFixed THEN total ELSE r.repeat.remaining
     again == within=0 /\ (IF r.specification.repeat.kind="Unbounded" THEN requested
                            ELSE r.specification.repeat.kind="Fixed" /\ (r.repeat.captured \/ firstFixed) /\ available>0)
     rep == [r.repeat EXCEPT !.requested=IF again THEN FALSE ELSE requested,
       !.captured=@ \/ firstFixed,!.total=total,!.remaining=IF again /\ r.specification.repeat.kind="Fixed" THEN available-1 ELSE available,
       !.pass=IF again THEN @+1 ELSE @]
 IN [sourceNode |-> IF again THEN OccurrenceSkipFixedDirective912([r EXCEPT !.repeat=rep],r.program.entry) ELSE within,
     repeat |-> rep,modal |-> IF again THEN OccurrenceModalInitial912(r.specification,rep.pass) ELSE OccurrenceModalUpdate912(r,control),again |-> again]

RepeatShape(r) == {"captured","total","remaining","pass"} \subseteq DOMAIN r.repeat

THEOREM CapturedBudget ==
    ASSUME NEW r, NEW ctl, NEW supplied,
           RepeatShape(r), r.repeat.captured, r.specification.repeat.kind="Fixed",
           r.repeat.remaining \in Nat, r.repeat.pass \in Nat
    PROVE LET out == OccurrenceContinuation912(r,ctl,supplied)
              increment == IF out.again THEN 1 ELSE 0
          IN /\ out.repeat.captured /\ out.repeat.total=r.repeat.total
             /\ out.repeat.remaining=r.repeat.remaining-increment
             /\ out.repeat.pass=r.repeat.pass+increment
             /\ (out.again <=> (OccurrencePassNext912(r,ctl)=0 /\ r.repeat.remaining>0))
             /\ out.repeat.remaining+out.repeat.pass=r.repeat.remaining+r.repeat.pass
<1> DEFINE out == OccurrenceContinuation912(r,ctl,supplied)
<1>1. out.again <=> (OccurrencePassNext912(r,ctl)=0 /\ r.repeat.remaining>0)
  BY Zenon DEF OccurrenceContinuation912
<1>2. out.repeat.captured /\ out.repeat.total=r.repeat.total
  BY Zenon DEF OccurrenceContinuation912, RepeatShape
<1>3. IF out.again THEN
         /\ out.repeat.remaining=r.repeat.remaining-1 /\ out.repeat.pass=r.repeat.pass+1
      ELSE /\ out.repeat.remaining=r.repeat.remaining /\ out.repeat.pass=r.repeat.pass
  BY <1>1, Zenon DEF OccurrenceContinuation912, RepeatShape
<1>4. QED BY <1>1, <1>2, <1>3, SMT

THEOREM NoRepeatedModeSelection ==
    ASSUME NEW r, NEW ctl, r.pc \in DOMAIN r.specification.modal,
           ctl.mode="Selected", ctl.option#0, ~r.specification.modal[r.pc].allowRepeat,
           OccurrenceModalAllowed912(r,ctl)
    PROVE /\ ctl.option \in DOMAIN r.specification.modal[r.pc].bodies
          /\ \A i \in 1..Len(r.modal[r.pc].resolved) : r.modal[r.pc].resolved[i]#ctl.option
    BY Zenon DEF OccurrenceModalAllowed912, SubIds6

THEOREM SelectedHistoryAppends ==
    ASSUME NEW r, NEW ctl, r.pc \in DOMAIN r.specification.modal, r.pc \in DOMAIN r.modal,
           "resolved" \in DOMAIN r.modal[r.pc], ctl.mode="Selected", ctl.option#0
    PROVE OccurrenceModalUpdate912(r,ctl)[r.pc].resolved=Append(r.modal[r.pc].resolved,ctl.option)
    BY Zenon DEF OccurrenceModalUpdate912
THEOREM FirstFixedBudget ==
    ASSUME NEW r, NEW ctl, NEW receipt,
           RepeatShape(r), ~r.repeat.captured, r.repeat.pass=0,
           r.specification.repeat.kind="Fixed", receipt.count \in Nat,
           OccurrencePassNext912(r,ctl)=0, OccurrenceRepeatRequested912(r,ctl)
    PROVE LET out == OccurrenceContinuation912(r,ctl,receipt)
          IN /\ out.repeat.captured /\ out.repeat.total=receipt.count
             /\ (out.again <=> receipt.count>0)
             /\ out.repeat.pass=(IF receipt.count>0 THEN 1 ELSE 0)
             /\ out.repeat.remaining=(IF receipt.count>0 THEN receipt.count-1 ELSE 0)
<1>1. CASE receipt.count>0
  <2>1. r.repeat.pass+1=1 BY SMT
  <2>2. QED BY <1>1, <2>1, Zenon DEF OccurrenceContinuation912, RepeatShape
<1>2. CASE ~(receipt.count>0)
  <2>1. receipt.count=0 BY <1>2, SMT
  <2>2. QED BY <1>2, <2>1, Zenon DEF OccurrenceContinuation912, RepeatShape
<1>3. QED BY <1>1, <1>2
=============================================================================
