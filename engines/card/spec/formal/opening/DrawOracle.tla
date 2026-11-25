------------------------------- MODULE DrawOracle ------------------------------
EXTENDS Section8
(* Project the physical cards of this deal onto fresh object incarnations for
   the recovered Section 8 contracts. Only the zones used by each relation are
   in its projection. Offsets are disjoint for this fixture (card IDs 1..90). *)
NoEntries == [id \in {} |-> id]
OracleObject(c,side,zone) ==
    [card |-> c, form |-> "Card", side |-> side, zone |-> zone, loc |-> zone,
     face |-> "Down", installed |-> FALSE, rezzed |-> FALSE, host |-> 0, marks |-> {}]
CompareSetAside(batch,decks,remaining,aside,shouldOpen) ==
    LET ids == UNION {SetupRange(decks[p]) : p \in SetupPlayers}
        old == [c \in ids |-> LET p == IF c \in SetupRange(decks["Corp"]) THEN "Corp" ELSE "Runner"
                             IN OracleObject(c,p,p \o "Deck")]
        sources == SetupRange(aside)
        next == [c \in sources |-> 100+c]
        drawn == {next[c] : c \in sources}
        moved == [i \in (ids \ sources) \cup drawn |->
                    IF i \in drawn THEN OracleObject(i-100,"Corp","SetAside") ELSE old[i]]
        checkpoint == [batch EXCEPT !.stage="Checkpoint", !.initialDrawn["Corp"]=drawn,
                                       !.actualCounts["Corp"]=Len(aside)]
        transit == DrawAsideTransits8(NoEntries,old,sources,next,batch)
    IN BeginDrawBatch8(batch,checkpoint,old,moved,decks,remaining,NoEntries,transit,
                       next,ids,DrawStartEvents8(checkpoint)) = shouldOpen

CompareHandReturn(batch,physical,handBefore,handAfter,faces) ==
    LET waiting == [batch EXCEPT !.stage="Return"]
        finished == [waiting EXCEPT !.stage="Complete", !.complete=TRUE]
        corps == SetupRange(physical)
        ids == {100+c : c \in corps}
        inHand == {200+c : c \in SetupRange(handAfter) \ SetupRange(handBefore)}
        next == [id \in ids |-> 100+id]
        before == [id \in ids |-> OracleObject(id-100,"Corp","SetAside")]
        after == [id \in inHand |-> OracleObject(id-200,"Corp","CorpHand")]
        transit == [id \in ids |-> [object |-> id, effect |-> batch.id,
                                 ability |-> batch.ability, drawPlayer |-> "Corp"]]
    IN ReturnDrawnCards8(waiting,finished,before,after,transit,NoEntries,next,ids,faces,{})
=============================================================================
