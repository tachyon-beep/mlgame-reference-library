------------------ MODULE MintHost ------------------
EXTENDS Section1RuntimeMC
BadStart == WithObjects([i \in 1..2 |-> IF i = 1 THEN Card("program","Play",TRUE,"Up",0) ELSE Token("Power","Play",1,"Runner",FALSE)])
Attempt(t) == IF t.event = "Initial" THEN
 {[op |-> "Mint",kind |-> "Power",amount |-> 1,zone |-> "Play",
   host |-> 2,actor |-> "Runner",virtual |-> FALSE]} ELSE {}
InitProbe == /\ s = BadStart /\ caseNo = 0 /\ pc = 0
StepProbe == Next /\ UNCHANGED <<caseNo,pc>>
Probe == InitProbe /\ [][StepProbe]_mcvars
=====================================================
