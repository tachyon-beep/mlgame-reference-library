---- MODULE AnnouncementConformanceMC ----
EXTENDS RunAnnouncementMC
CONSTANT OmitArchives

Observe(w,f) ==
    [step |-> f.stage, budget |-> f.budget, activeTax |-> f.card.rezzed,
     server |-> f.run.run.attacked, left |-> w.clicks["Runner"], spent |-> w.spent["Runner"],
     costBarrier |-> w.checkpointDue, fund |-> f.fund, begun |-> f.run.run.formalBegun]
Current == Observe(wallet,frame)
\* Rules-side relation on observable boards; it does not call the model's cost,
\* server menu, click movement, or run transition operators.
Allowed(o) ==
    CASE o.step="Action" ->
             {[o EXCEPT !.step="ActionCheckpoint",!.left=@-1,!.spent=1,!.costBarrier=TRUE]}
      [] o.step="ActionCheckpoint" ->
             {[o EXCEPT !.step="Choose",!.costBarrier=FALSE]}
      [] o.step="Choose" ->
             {[o EXCEPT !.step="Announced",!.server=server] : server \in {"HQ","R&D","Archives"}}
             \cup (IF ~o.activeTax THEN {[o EXCEPT !.step="Announced",!.server="Remote"]}
                  ELSE IF o.left>0 THEN
                       {[o EXCEPT !.step="Announced",!.server="Remote",!.left=@-1,!.spent=@+1,!.costBarrier=TRUE]}
                  ELSE {})
      [] o.step="Announced" -> {[o EXCEPT !.step="Funding",!.costBarrier=FALSE]}
      [] o.step="Funding" -> {[o EXCEPT !.step="Begin",!.fund=1]}
      [] o.step="Begin" -> {[o EXCEPT !.step="Begun",!.begun=TRUE]}
      [] OTHER -> {}

\* Stuttering is available by Spec; the endpoint has no further game moves.
ConcreteMove ==
    /\ Next /\ frame.stage#"Begun"
    /\ ~(OmitArchives /\ frame.stage="Choose" /\ frame'.run.run.attacked="Archives")
BoundedNext == ConcreteMove \/ (frame.stage="Begun" /\ UNCHANGED <<wallet,frame>>)
BoundedSpec == Init /\ [][BoundedNext]_<<wallet,frame>> /\ WF_<<wallet,frame>>(BoundedNext)

EveryExpectedMoveEnabled ==
    \A successor \in Allowed(Current) : ENABLED (ConcreteMove /\ Observe(wallet',frame')=successor)
LegalStep == Observe(wallet',frame') \in Allowed(Current)
EveryActualMoveAllowed == [][LegalStep]_<<wallet,frame>>
====
