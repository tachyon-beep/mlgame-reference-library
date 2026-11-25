------------------------- MODULE DrawFrameProof -------------------------
EXTENDS Integers, Sequences, TLAPS

(* The transfer and membership operators are source excerpts. Unrelated
   computations are universally quantified opaque parameters, including
   the legality guard. No postcondition is attributed to these helpers. *)
CONSTANTS DrawItem(_), FreshDrawMap(_,_), DrawZone(_,_,_), SetupPlayers,
          AscendingIds(_), ReturnDrawnCards8(_,_,_,_,_,_,_,_,_,_),
          OpenDrawBatch8(_,_,_,_,_,_,_), DrawBatchValid8(_),
          DrawOrigin(_,_), DrawDescendantsReturned(_,_), ReturnDrawToCaller8(_,_,_,_)

DrawRemove(rows,ids) == [id \in DOMAIN rows \ ids |-> rows[id]]

ImagesDrawMap(f) == {f[k] : k \in DOMAIN f}

OwnerDrawn(s,id,cardData) == cardData[s.objects[id].card].owner

AsideGroupIds8(objects,transits,effectId) ==
 {id \in DOMAIN objects \cap DOMAIN transits :
    objects[id].form = "Card" /\ objects[id].zone = "SetAside" /\ transits[id].effect = effectId}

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

THEOREM ChildReturnDoesNotConsumeOtherGroup ==
    ASSUME NEW s, NEW after, NEW data, NEW other,
           "transits" \in DOMAIN s, "objects" \in DOMAIN s,
           DOMAIN s.transits \subseteq DOMAIN s.objects,
           other # DrawItem(s).batch.id,
           TransferDrawnToHands(s,after,data)
    PROVE /\ AsideGroupIds8(after.objects,after.transits,other)
                = AsideGroupIds8(s.objects,s.transits,other)
          /\ \A k \in AsideGroupIds8(s.objects,s.transits,other) :
                /\ after.objects[k] = s.objects[k]
                /\ after.transits[k] = s.transits[k]
<1> DEFINE group == AsideGroupIds8(s.objects,s.transits,DrawItem(s).batch.id)
           retained == DrawRemove(s.objects,group)
           survivors == DrawRemove(s.transits,group)
<1>1. after.transits = survivors
  BY Zenon DEF TransferDrawnToHands
<1>2. \A k \in DOMAIN retained :
       /\ k \in DOMAIN after.objects /\ after.objects[k] = retained[k]
  BY Zenon DEF TransferDrawnToHands
<1>3. \A k \in AsideGroupIds8(s.objects,s.transits,other) :
       k \notin group
  BY Zenon DEF AsideGroupIds8
<1>4. \A k \in AsideGroupIds8(s.objects,s.transits,other) :
       /\ k \in DOMAIN after.objects /\ after.objects[k] = s.objects[k]
       /\ k \in DOMAIN after.transits /\ after.transits[k] = s.transits[k]
  BY <1>1, <1>2, <1>3, Zenon DEF AsideGroupIds8, DrawRemove
<1>5. AsideGroupIds8(s.objects,s.transits,other)
       \subseteq AsideGroupIds8(after.objects,after.transits,other)
  BY <1>4, Zenon DEF AsideGroupIds8
<1>6. AsideGroupIds8(after.objects,after.transits,other)
       \subseteq AsideGroupIds8(s.objects,s.transits,other)
  <2>1. SUFFICES ASSUME NEW k \in AsideGroupIds8(after.objects,after.transits,other)
           PROVE k \in AsideGroupIds8(s.objects,s.transits,other)
    BY Zenon
  <2>2. k \in DOMAIN s.transits /\ k \notin group /\ after.transits[k]=s.transits[k]
    BY <2>1, <1>1, Zenon DEF DrawRemove, AsideGroupIds8
  <2>3. k \in DOMAIN retained
    BY <2>2, Zenon DEF DrawRemove
  <2>4. after.objects[k] = s.objects[k]
    BY <2>3, <1>2, Zenon DEF DrawRemove
  <2>5. QED BY <2>1, <2>2, <2>4, Zenon DEF AsideGroupIds8
<1>7. QED BY <1>4, <1>5, <1>6, Zenon

DrawInsert(rows,id,value) ==
    [i \in DOMAIN rows \cup {id} |-> IF i=id THEN value ELSE rows[i]]

PushDraw(s,after,id,players,amounts,optional,active,ability,caller) ==
    /\ s.winner="None"
    /\ id \notin DOMAIN s.frames
    /\ IF Len(s.stack)>0 THEN DrawItem(s).batch.stage="DrawReactions" ELSE TRUE
    /\ LET b == OpenDrawBatch8(id,players,amounts,optional,active,ability,caller)
           frame == [batch |-> b, parent |-> DrawOrigin(s,caller).parent]
       IN /\ DrawBatchValid8(b)
          /\ after=[s EXCEPT !.frames=DrawInsert(@,id,frame), !.stack=Append(@,id)]

DrawSetBatch(s,b) == [s EXCEPT !.frames[b.id].batch=b]

ReturnDrawFrame(s,after,caller) ==
    LET b == DrawItem(s).batch
        done == [b EXCEPT !.returned=TRUE]
    IN /\ s.winner="None"
       /\ DrawDescendantsReturned(s,b.id)
       /\ ReturnDrawToCaller8(b,done,TRUE,caller)
       /\ after=[DrawSetBatch(s,done) EXCEPT !.stack=SubSeq(@,1,Len(@)-1)]

THEOREM PushingDrawPreservesExistingFrame ==
    ASSUME NEW s, NEW after, NEW id, NEW players, NEW amounts,
           NEW optional, NEW active, NEW ability, NEW caller, NEW other,
           "frames" \in DOMAIN s, other \in DOMAIN s.frames,
           PushDraw(s,after,id,players,amounts,optional,active,ability,caller)
    PROVE other \in DOMAIN after.frames /\ after.frames[other] = s.frames[other]
    BY Zenon DEF PushDraw, DrawInsert

THEOREM ReturningToCallerPreservesOtherFrame ==
    ASSUME NEW s, NEW after, NEW caller, NEW other,
           other \in DOMAIN s.frames, other # DrawItem(s).batch.id,
           "id" \in DOMAIN DrawItem(s).batch,
           "frames" \in DOMAIN s, "returned" \in DOMAIN DrawItem(s).batch,
           ReturnDrawFrame(s,after,caller)
    PROVE other \in DOMAIN after.frames /\ after.frames[other] = s.frames[other]
    BY Zenon DEF ReturnDrawFrame, DrawSetBatch
=============================================================================
