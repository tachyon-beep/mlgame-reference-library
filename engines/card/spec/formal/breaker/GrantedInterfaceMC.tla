-------------------------- MODULE GrantedInterfaceMC --------------------------
EXTENDS Section3
VARIABLE hosted, credits, boost, broken
vars == <<hosted,credits,boost,broken>>
Program == [form |-> "Card",kind |-> "Program"]
PrintedHost == <<[isInterface |-> FALSE],[isInterface |-> FALSE]>>
BarrierBreak == [isInterface |-> TRUE,interfaceFlag |-> "Interface",presentActive |-> TRUE,
                 restriction |-> [present |-> TRUE,name |-> "Barrier"]]
Context == [encounterActive |-> TRUE,step |-> "6.9.3b",iceId |-> 9,
            iceForm |-> "Card",iceKind |-> "Ice",subroutines |-> {1}]
Target == [kind |-> "Subroutine",object |-> 9,subroutine |-> 1]
PrintedCheck == ~PrintedIcebreakerInterfacesValid([printedIcebreaker |-> TRUE],PrintedHost)
(* Host 1 is Baba Yaga and program 2 is Corroder. The hosted program
   retains its own abilities. Only uses whose source is 1 are explored. *)
Parents == [i \in {2} |-> IF hosted THEN 1 ELSE 0]
Gained == IF Parents[2]=1 THEN {"Boost","Break"} ELSE {}
CanBreak == "Break" \in Gained /\ credits>0 /\ ~broken /\
    InterfaceAbilityLocalGate("Runner",Program,{"Icebreaker","AI"},BarrierBreak,Context,
       [exists |-> TRUE,amount |-> boost],[exists |-> TRUE,amount |-> 1],{"Barrier"},{Target})
BoostMove == /\ "Boost" \in Gained /\ credits>0 /\ ~broken
             /\ credits'=credits-1 /\ boost'=boost+1 /\ UNCHANGED <<hosted,broken>>
BreakMove == /\ CanBreak /\ credits'=credits-1 /\ broken'=TRUE /\ UNCHANGED <<hosted,boost>>
Start == /\ hosted \in BOOLEAN /\ credits=2 /\ boost=0 /\ broken=FALSE
Move == BoostMove \/ BreakMove \/ UNCHANGED vars
GrantSpec == Start /\ [][Move]_vars
GrantCheck ==
    /\ PrintedCheck /\ credits+boost+(IF broken THEN 1 ELSE 0)=2
    /\ (ENABLED BreakMove)=(hosted /\ boost>=1 /\ credits>0 /\ ~broken)
    /\ (~hosted => (Gained={} /\ ~ENABLED BoostMove /\ ~broken))
    /\ (broken => (hosted /\ boost=1 /\ credits=0))
NeverBroken == ~broken
=============================================================================
