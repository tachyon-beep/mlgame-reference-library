-------------------------- MODULE InstallRezPairMC --------------------------
EXTENDS Section8
VARIABLES parent, child, index, allowRez, face, stage
pairVars == <<parent,child,index,allowRez,face,stage>>
ParentOf(i) == [OpenInstall8(20+i,10+i,"Corp","Down","Batch","Normal") EXCEPT
                   !.complete=TRUE, !.installedOccurred=TRUE, !.stage="Complete"]
Caller == <<"InstallAndRez",parent.id>>
Objects == [id \in {parent.object} |->
    [form |-> "Card", kind |-> "Asset",side |-> "Corp",zone |-> "Play",installed |-> TRUE,
     face |-> face,rezzed |-> face="Up"]]
PairInit == /\ index=1 /\ parent=ParentOf(1) /\ child=0 /\ face="Down" /\ allowRez \in BOOLEAN /\ stage="Open"
OpenChild ==
    /\ stage="Open" /\ child'=OpenRez8(80+index,parent.object,Caller)
    /\ StartInstallRez8(parent,parent',[kind |-> "Rez",object |-> child'.object,caller |-> child'.caller])
    /\ parent'=[parent EXCEPT !.rezStarted=TRUE] /\ stage'="Pay" /\ UNCHANGED <<index,allowRez,face>>
PayChild ==
    /\ stage="Pay" /\ allowRez /\ child'=[child EXCEPT !.stage="CostCheckpoint",!.transaction=100+index]
    /\ PayRez8(child,child',Objects,[route |-> "CardEffect",effectAuthorizes |-> TRUE],TRUE,100+index)
    /\ stage'="CostCheckpoint" /\ UNCHANGED <<parent,index,allowRez,face>>
CancelChild ==
    /\ stage="Pay" /\ ~allowRez /\ child'=[child EXCEPT !.stage="Complete",!.complete=TRUE,!.result="NotRezzed"]
    /\ CancelRez8(child,child',TRUE,{}) /\ stage'="ReturnChild" /\ UNCHANGED <<parent,index,allowRez,face>>
CostBarrier ==
    /\ stage="CostCheckpoint" /\ child'=[child EXCEPT !.stage="TurnFaceUp"]
    /\ DrainRezCostCheckpoint8(child,child',100+index,TRUE) /\ stage'="TurnUp"
    /\ UNCHANGED <<parent,index,allowRez,face>>
TurnUp ==
    /\ stage="TurnUp" /\ face'="Up" /\ child'=[child EXCEPT !.stage="Complete",!.complete=TRUE,!.result="Rezzed"]
    /\ FinishRez8(child,child',Objects,[Objects EXCEPT ![parent.object].face=face',![parent.object].rezzed=TRUE],
            TRUE,{[tag |-> "Rez",object |-> parent.object,rezId |-> child.id]})
    /\ stage'="ReturnChild" /\ UNCHANGED <<parent,index,allowRez>>
ReturnChild ==
    /\ stage="ReturnChild" /\ child'=[child EXCEPT !.returned=TRUE] /\ ReturnRez8(child,child',TRUE,Caller)
    /\ stage'="Report" /\ UNCHANGED <<parent,index,allowRez,face>>
Report ==
    /\ stage="Report" /\ parent'=[parent EXCEPT !.rezProcessed=TRUE,!.rezPerformed=child.result="Rezzed"]
    /\ FinishInstallRez8(parent,parent',child) /\ stage'="Verify" /\ UNCHANGED <<child,index,allowRez,face>>
Verify ==
    /\ stage="Verify" /\ parent'=[parent EXCEPT !.verificationDone=TRUE]
    /\ VerifyInstalledCard8(parent,parent',FALSE,FALSE,
           [performed |-> ~allowRez,object |-> parent.object,afterInstallation |-> TRUE])
    /\ stage'="ReturnParent" /\ UNCHANGED <<child,index,allowRez,face>>
ReturnParent ==
    /\ stage="ReturnParent" /\ parent'=[parent EXCEPT !.returned=TRUE] /\ ReturnInstallToCaller8(parent,parent',TRUE,"Batch")
    /\ stage'="Advance" /\ UNCHANGED <<child,index,allowRez,face>>
Advance ==
    /\ stage="Advance" /\ NextInstallInBatch8(index,index+1,parent,TRUE)
    /\ IF index=1 THEN
           /\ index'=2 /\ parent'=ParentOf(2) /\ child'=0 /\ allowRez' \in BOOLEAN /\ face'="Down" /\ stage'="Open"
       ELSE /\ stage'="Done" /\ UNCHANGED <<parent,child,index,allowRez,face>>
PairMove == OpenChild \/ PayChild \/ CancelChild \/ CostBarrier \/ TurnUp \/ ReturnChild \/ Report \/ Verify \/ ReturnParent \/ Advance
PairSpec == PairInit /\ [][PairMove \/ (stage="Done" /\ UNCHANGED pairVars)]_pairVars /\ WF_pairVars(PairMove)
PairComplete == <>(stage="Done")
PairOrder ==
    /\ NextInstallInBatch8(index,index+1,parent,TRUE) = (stage \in {"Advance","Done"})
    /\ IF stage \in {"Report","Verify","ReturnParent","Advance","Done"} THEN child.returned /\ child.caller=Caller ELSE TRUE
    /\ IF stage="Report" THEN
           LET post == [parent EXCEPT !.rezProcessed=TRUE,!.rezPerformed=allowRez]
           IN ~FinishInstallRez8(parent,post,[child EXCEPT !.caller= <<"InstallAndRez",parent.id+1>>])
       ELSE TRUE
    /\ IF stage="Verify" THEN
           LET post == [parent EXCEPT !.verificationDone=TRUE]
               hidden == [performed |-> FALSE,object |-> parent.object,afterInstallation |-> TRUE]
           IN /\ VerifyInstalledCard8(parent,post,FALSE,FALSE,hidden)=allowRez
              /\ face=(IF allowRez THEN "Up" ELSE "Down")
       ELSE TRUE
=============================================================================
