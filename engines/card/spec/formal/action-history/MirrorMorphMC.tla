----------------------------- MODULE MirrorMorphMC ---------------------------
EXTENDS Section5MC
CONSTANT Misidentify
VARIABLES board, choices, keys, frame, phase
histVars == <<block5,board,choices,keys,frame,phase>>
Options == {"Gain","AdvanceLeft","AdvanceRight","LoadLeft","LoadRight"}
Advances == {"AdvanceLeft","AdvanceRight"}
Loads == {"LoadLeft","LoadRight"}
Identity(o) ==
    CASE o="Gain" -> BasicActionKey5("Corp","GainCredit")
      [] o \in Advances -> BasicActionKey5("Corp",IF Misidentify="ByTarget" THEN o ELSE "Advance")
      [] OTHER -> CardActionKey5(IF Misidentify="ByTitle" THEN "MarkedAccounts" ELSE o,"Load")
Turn == [OpenTurn5("Corp",1,ZeroBegunCounts5) EXCEPT !.phase="Action",!.formalBegun=TRUE]
ClickCost == <<[kind |-> "SpendClicks",amount |-> 1]>>
StartBoard == [pool |-> 2,clicks |-> 3,advanced |-> [o \in Advances |-> 0],hosted |-> [o \in Loads |-> 0]]
HistoryInit ==
    /\ block5=2 /\ board=StartBoard /\ choices= <<>> /\ keys= <<>>
    /\ frame="None" /\ phase="Action"
Used == {keys[i] : i \in 1..Len(keys)}
Legal(o) == o \in Options /\ (o \in Advances => board.pool>0)
Available(o) == Legal(o) /\ IF phase="Bonus" THEN Identity(o) \notin Used ELSE board.clicks>0
Pay(o) ==
    /\ phase \in {"Action","Bonus"} /\ Available(o)
    /\ LET key == Identity(o)
           a == NewAction5(Len(keys)+1,"Corp",key)
       IN /\ frame'=a /\ choices'=Append(choices,o) /\ keys'=Append(keys,key)
          /\ IF phase="Action" THEN ActionStart5(Turn,"Corp",TRUE,ClickCost,TRUE,TRUE,TRUE,a.id,key,a)
             ELSE OwnActionPhase5(Turn,"Corp") /\ IsAction5(TRUE,ClickCost)
    /\ board'=[board EXCEPT !.clicks=IF phase="Bonus" THEN @ ELSE @-1,
                            !.pool=IF o \in Advances THEN @-1 ELSE @]
    /\ phase'="Paid" /\ UNCHANGED block5
Resolve ==
    /\ phase="Paid" /\ ActionEffectsBegin5(frame,frame',TRUE)
    /\ LET o==choices[Len(choices)]
       IN board'=CASE o="Gain" -> [board EXCEPT !.pool=@+1]
                  [] o \in Advances -> [board EXCEPT !.advanced[o]=@+1]
                  [] OTHER -> [board EXCEPT !.hosted[o]=@+3]
    /\ phase'="Effects" /\ UNCHANGED <<choices,keys,block5>>
Finish ==
    /\ phase="Effects" /\ ActionComplete5(frame,frame',TRUE)
    /\ phase'=CASE Len(keys)<3 -> "Action"
                  [] Len(keys)=3 /\ AllDifferentActions5(keys) -> "Reaction"
                  [] OTHER -> "Done"
    /\ UNCHANGED <<board,choices,keys,block5>>
ChooseReward ==
    /\ phase="Reaction" /\ phase' \in {"Done","Bonus"}
    /\ IF phase'="Bonus" THEN (\E o \in Options : Legal(o) /\ Identity(o) \notin Used) /\ board'=board
       ELSE board' \in {board,[board EXCEPT !.pool=@+1]}
    /\ UNCHANGED <<choices,keys,frame,block5>>
Progress == (\E o \in Options : Pay(o)) \/ Resolve \/ Finish \/ ChooseReward
HistorySpec == HistoryInit /\ [][Progress]_histVars /\ WF_histVars(Progress)
Done == <> (phase="Done")

Equivalent(a,b) == a=b \/ (a \in Advances /\ b \in Advances)
DifferentFirstThree == \A i,j \in 1..3 : i#j => ~Equivalent(choices[i],choices[j])
EarnedReaction == (phase="Effects" /\ Len(choices)=3 /\ DifferentFirstThree) ~> (phase="Reaction")
IdentityCheck ==
    /\ board.pool>=0 /\ board.clicks>=0
    /\ Len(keys)=Len(choices)
    /\ \A i,j \in 1..Len(keys) : (keys[i]=keys[j])=Equivalent(choices[i],choices[j])
    /\ phase \in {"Reaction","Bonus"} => Len(choices)=3 /\ frame.status="Complete" /\ DifferentFirstThree
    /\ phase="Bonus" => \A o \in Options : Available(o)=(Legal(o) /\ (\A i \in 1..3 : ~Equivalent(o,choices[i])))
    /\ Len(choices)=4 => DifferentFirstThree /\ board.clicks=0 /\ (\A i \in 1..3 : ~Equivalent(choices[4],choices[i]))
=============================================================================
