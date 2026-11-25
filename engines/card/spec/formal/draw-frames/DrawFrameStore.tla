----------------------------- MODULE DrawFrameStore ----------------------------
EXTENDS Section8, TLC

EmptyDrawMap == [id \in {} |-> id]
DrawInsert(rows,id,value) ==
    [i \in DOMAIN rows \cup {id} |-> IF i=id THEN value ELSE rows[i]]
DrawRemove(rows,ids) == [id \in DOMAIN rows \ ids |-> rows[id]]
DrawCards(objects,order) == [i \in 1..Len(order) |-> objects[order[i]].card]
DrawZone(o,zone,face) ==
    [o EXCEPT !.zone=zone, !.loc=zone, !.face=face, !.area="None",
               !.server="None", !.serverKind="None", !.position="None",
               !.installed=FALSE, !.rezzed=FALSE, !.host=0, !.marks={}]

OpenDrawStore(objects,decks,hands,discard) ==
    [objects |-> objects, decks |-> decks, hands |-> hands, discard |-> discard,
     transits |-> EmptyDrawMap, used |-> DOMAIN objects, frames |-> EmptyDrawMap,
     stack |-> <<>>, events |-> EmptyDrawMap, prefixes |-> EmptyDrawMap,
     initial |-> <<decks,hands,discard>>, receipts |-> <<>>, winner |-> "None"]
TopDraw(s) == s.stack[Len(s.stack)]
DrawItem(s) == s.frames[TopDraw(s)]
DrawDescendantsReturned(s,id) ==
    \A child \in DOMAIN s.frames : s.frames[child].parent=id => s.frames[child].batch.returned
DrawOrigin(s,caller) ==
    [caller |-> caller, parent |-> IF Len(s.stack)>0 THEN TopDraw(s) ELSE 0]

PushDraw(s,after,id,players,amounts,optional,active,ability,caller) ==
    /\ s.winner="None"
    /\ id \notin DOMAIN s.frames
    /\ IF Len(s.stack)>0 THEN DrawItem(s).batch.stage="DrawReactions" ELSE TRUE
    /\ LET b == OpenDrawBatch8(id,players,amounts,optional,active,ability,caller)
           frame == [batch |-> b, parent |-> DrawOrigin(s,caller).parent]
       IN /\ DrawBatchValid8(b)
          /\ after=[s EXCEPT !.frames=DrawInsert(@,id,frame), !.stack=Append(@,id)]

DrawSetBatch(s,b) == [s EXCEPT !.frames[b.id].batch=b]
DrawSelectCount(s,after,player,amount,allowed) ==
    LET b == DrawItem(s).batch
        selected == [b EXCEPT !.amounts[player]=amount, !.nextChoice=@+1,
                             !.stage=IF b.nextChoice=Len(b.order) THEN "SetAside" ELSE "Decisions"]
    IN /\ ChooseDrawAmount8(b,selected,player,amount,allowed)
       /\ after=DrawSetBatch(s,selected)
DrawLock(s,after,counts) ==
    LET b == DrawItem(s).batch
        locked == [b EXCEPT !.countsReady=TRUE, !.effective=counts]
    IN /\ LockDrawCounts8(b,locked,counts,TRUE)
       /\ after=DrawSetBatch(s,locked)

NextIncarnation(used) == 1+(CHOOSE x \in used \cup {0} : \A y \in used : y<=x)
FreshDrawMap(used,ids) ==
    [id \in ids |-> NextIncarnation(used)+Cardinality({older \in ids : older<id})]
ImagesDrawMap(f) == {f[k] : k \in DOMAIN f}
DrawObjectBatch(s,sources,successors,zone,face) ==
    LET after == ImagesDrawMap(successors)
    IN [id \in (DOMAIN s.objects \ sources) \cup after |->
          IF id \in after THEN
             DrawZone(s.objects[CHOOSE old \in sources : successors[old]=id],zone,face)
          ELSE s.objects[id]]

StageDraw(s,after) ==
    LET b == DrawItem(s).batch
        prefixes == DrawPrefixes8(b,s.decks)
        sources == DrawSources8(b,s.decks)
        next == FreshDrawMap(s.used,sources)
        objects == DrawObjectBatch(s,sources,next,"SetAside","Down")
        decks == [p \in SetupPlayers |-> IF p \in b.participants
                   THEN SubSeq(s.decks[p],Len(prefixes[p])+1,Len(s.decks[p])) ELSE s.decks[p]]
        transits == DrawAsideTransits8(s.transits,s.objects,sources,next,b)
        begun == [b EXCEPT !.stage="Checkpoint",
                          !.initialDrawn=[p \in b.participants |-> {next[id] : id \in SetupRange(prefixes[p])}],
                          !.actualCounts=[p \in b.participants |-> Len(prefixes[p])]]
        winner == DrawDeckoutWinner8(b,s.decks)
        events == IF winner="None" THEN DrawStartEvents8(begun) ELSE {}
        completion == [b EXCEPT !.stage="Complete", !.complete=TRUE]
    IN /\ b.stage="SetAside" /\ b.countsReady
       /\ IF \A p \in b.participants : b.effective[p]=0
          THEN /\ CompleteZeroDraw8(b,completion,{})
               /\ after=DrawSetBatch(s,completion)
          ELSE
            /\ IF winner="None" THEN
                  BeginDrawBatch8(b,begun,s.objects,objects,s.decks,decks,s.transits,transits,next,s.used,events)
               ELSE
                  /\ b.participants={"Corp"}
                  /\ ~BeginDrawBatch8(b,begun,s.objects,objects,s.decks,decks,s.transits,transits,next,s.used,events)
                  /\ CardBatchTransfer8(s.objects,objects,sources,next,s.used,"SetAside","Down",[i \in sources |-> "SetAside"])
            /\ after=[s EXCEPT !.objects=objects, !.decks=decks, !.transits=transits,
                    !.frames[b.id].batch=IF winner="None" THEN begun ELSE b,
                    !.used=@ \cup ImagesDrawMap(next), !.winner=winner,
                    !.prefixes=DrawInsert(@,b.id,prefixes), !.events=DrawInsert(@,b.id,events)]

StartDrawWindow(s,after) ==
    LET b == DrawItem(s).batch
        next == [b EXCEPT !.stage="DrawReactions", !.checkpointId=1000+b.id, !.reactionId=2000+b.id]
    IN /\ s.winner="None"
       /\ OpenDrawReactions8(b,next,next.checkpointId,next.reactionId,TRUE)
       /\ after=DrawSetBatch(s,next)
DrainDrawWindow(s,after) ==
    LET b == DrawItem(s).batch
        next == [b EXCEPT !.stage="Return"]
    IN /\ s.winner="None"
       /\ FinishDrawReactions8(b,next,DrawDescendantsReturned(s,b.id))
       /\ after=DrawSetBatch(s,next)

AscendingIds(ids) ==
    [i \in 1..Cardinality(ids) |-> CHOOSE id \in ids : Cardinality({x \in ids : x<id})=i-1]
OwnerDrawn(s,id,cardData) == cardData[s.objects[id].card].owner

TransferDrawnToHands(s,after,cardData) ==
    LET b == DrawItem(s).batch
        group == AsideGroupIds8(s.objects,s.transits,b.id)
        fresh == FreshDrawMap(s.used,group)
        transits == DrawRemove(s.transits,group)
        retained == DrawRemove(s.objects,group)
        objects == [id \in DOMAIN retained \cup ImagesDrawMap(fresh) |->
                     IF id \in DOMAIN retained THEN retained[id]
                     ELSE LET old == CHOOSE x \in group : fresh[x]=id
                               recipient == OwnerDrawn(s,old,cardData)
                          IN DrawZone(s.objects[old],recipient \o "Hand","None")]
        \* Recovered hand-return predicate uses Down for the hidden hand.
        legacy == [id \in DOMAIN objects |-> IF id \in ImagesDrawMap(fresh)
                           THEN [objects[id] EXCEPT !.face="Down"] ELSE objects[id]]
        received == [p \in SetupPlayers |-> AscendingIds({fresh[id] : id \in {x \in group : OwnerDrawn(s,x,cardData)=p}})]
        returned == [b EXCEPT !.stage="Complete", !.complete=TRUE]
        receipt == [batch |-> b.id, sources |-> group, fresh |-> fresh, received |-> received,
                    rest |-> DOMAIN s.transits \ group, parent |-> DrawItem(s).parent]
    IN /\ s.winner="None"
       /\ ReturnDrawnCards8(b,returned,s.objects,legacy,s.transits,transits,fresh,s.used,cardData,{})
       /\ after=[s EXCEPT !.frames[b.id].batch=returned, !.objects=objects,
                    !.transits=transits, !.hands=[p \in SetupPlayers |-> s.hands[p] \o received[p]],
                    !.used=@ \cup ImagesDrawMap(fresh), !.receipts=Append(@,receipt)]

ReturnDrawFrame(s,after,caller) ==
    LET b == DrawItem(s).batch
        done == [b EXCEPT !.returned=TRUE]
    IN /\ s.winner="None"
       /\ DrawDescendantsReturned(s,b.id)
       /\ ReturnDrawToCaller8(b,done,TRUE,caller)
       /\ after=[DrawSetBatch(s,done) EXCEPT !.stack=SubSeq(@,1,Len(@)-1)]

DrawObserver(s,viewer,known) ==
    LET controllers == [id \in DOMAIN s.objects |-> s.objects[id].side]
        observe(frame) == {id \in DOMAIN s.transits : DrawLookGrant8(frame,s.objects,s.transits,controllers,viewer,id)}
        seen == IF s.winner#"None" THEN {} ELSE UNION {observe(s.frames[i].batch) : i \in SetupRange(s.stack)}
    IN [counts |-> SetAsidePublicGroupCounts4(FacedownSetAsideGroupView4(s.objects,s.transits)).counts,
        ownAside |-> [id \in seen |-> s.objects[id].card],
        ownHand |-> DrawCards(s.objects,s.hands[viewer]), known |-> known,
        handCounts |-> [p \in SetupPlayers |-> Len(s.hands[p])],
        deckCounts |-> [p \in SetupPlayers |-> Len(s.decks[p])]]
=============================================================================
