----------------------------- MODULE PrecognitionMC -----------------------------
EXTENDS Section1, Sequences, FiniteSets
VARIABLE frame
vars == <<s,frame>>
Corp == "Corp"
Runner == "Runner"
Ability == "PrecognitionPlay"
Source == 9
Prints == <<"Hedge Fund","Enigma","Neural EMP","Wall of Static","Beanstalk Royalties",
           "Private Security Force","Chum","Cell Portal","Precognition">>
Data == [name \in {Prints[i] : i \in 1..9} |-> [name |-> name, owner |-> Corp, side |-> Corp]]
NoCommands(state) == {}
NoOverride(before,command,after) == FALSE
NoCheckpointOverride(state,command) == FALSE
Indices(seq) == 1..Len(seq)
Members(seq) == {seq[i] : i \in Indices(seq)}
Kind(card) ==
    CASE card \in {"Enigma","Wall of Static","Chum","Cell Portal"} -> "Ice"
      [] card="Private Security Force" -> "Agenda" [] OTHER -> "Operation"
DeckRow(card,rank) ==
    [card |-> card, form |-> "Card", kind |-> Kind(card), zone |-> Deck(Corp),
     loc |-> rank, installed |-> FALSE, face |-> "NA", front |-> TRUE,
     rezzed |-> FALSE, host |-> NoHost, placedBy |-> Corp, virtual |-> FALSE,
     agendaPoints |-> 0, marks |-> {}]
SourceRow == [DeckRow("Precognition",0) EXCEPT !.zone="Play", !.face="Up", !.loc="Resolving"]
SetupDeck(n,world) ==
    [i \in 1..n |-> IF world="B" /\ i=1 THEN Prints[8] ELSE Prints[i]]
InitialCore(deck) ==
    [obj |-> Put([i \in Indices(deck) |-> DeckRow(deck[i],i)],Source,SourceRow),
     next |-> Source+1, past |-> [i \in {} |-> i], pendingTrash |-> {}, reveals |-> {},
     checkpointDue |-> FALSE, outcome |-> "Playing", event |-> "ActivePlay",
     started |-> TRUE, turn |-> Corp]
DummyInitial == InitialCore(<<>>)
Limit(n) == IF n>5 THEN 5 ELSE n
LookInit ==
    \E n \in 0..7, world \in {"A","B"} :
      LET deck == SetupDeck(n,world)
      IN /\ s=InitialCore(deck)
         /\ frame=[stage |-> "Look", deck |-> [i \in 1..n |-> i],
                    transit |-> <<>>, start |-> deck, choice |-> <<>>, checkpoints |-> 0]
Grant(i) == [object |-> i, loc |-> s.obj[i].loc, viewers |-> {Corp}, ability |-> Ability]
Top(seq) == SubSeq(seq,1,Limit(Len(seq)))
Suffix(seq) == SubSeq(seq,Limit(Len(seq))+1,Len(seq))
Inspect ==
    /\ frame.stage="Look" /\ Live(s,Source) /\ s.obj[Source]=SourceRow
    /\ \A i \in Members(Top(frame.deck)) : Live(s,i) /\ s.obj[i].zone=Deck(Corp)
    /\ s'=[s EXCEPT !.reveals=@ \cup {Grant(i) : i \in Members(Top(frame.deck))},
                     !.event="Look", !.checkpointDue=TRUE]
    /\ frame'=[frame EXCEPT !.stage="LookCheckpoint"]
QuietCheckpoint(stage,nextStage) ==
    /\ frame.stage=stage /\ s.checkpointDue /\ s.pendingTrash={}
    /\ DoCheckpoint([readyForSection1Checks |-> TRUE, simultaneous |-> {}])
    /\ frame'=[frame EXCEPT !.stage=nextStage, !.checkpoints=@+1]
RECURSIVE Orders(_)
Orders(ids) ==
    IF ids={} THEN {<<>>}
    ELSE UNION {{<<i>> \o tail : tail \in Orders(ids \ {i})} : i \in ids}
CorpMenu(active) ==
    IF active.stage # "Arrange" \/ Len(active.transit)<2 THEN {}
    ELSE Orders(Members(active.transit))
Menus(active,player) ==
    IF player=Corp THEN CorpMenu(active) ELSE {}
Visible(t,player) ==
    {[object |-> i, card |-> t.obj[i].card, loc |-> t.obj[i].loc] :
      i \in {j \in DOMAIN t.obj \ {Source} : MayLook(t,player,j)}}
RunnerObservation(t,active) ==
    [source |-> t.obj[Source].card, stage |-> active.stage,
     deckSize |-> Len(active.deck), setAsideSize |-> Len(active.transit),
     inspection |-> Visible(t,Runner)]
OtherFront(card) ==
    CASE card="Hedge Fund" -> "Cell Portal" [] card="Cell Portal" -> "Hedge Fund" [] OTHER -> card
Paired(t) ==
    [t EXCEPT !.obj=[i \in DOMAIN @ |->
       LET card == OtherFront(@[i].card)
       IN [@[i] EXCEPT !.card=card, !.kind=Kind(card)]]]
RunnerExpected(active) ==
    [source |-> "Precognition", stage |-> active.stage, deckSize |-> Len(active.deck),
     setAsideSize |-> Len(active.transit), inspection |-> {}]
RECURSIVE MoveAll(_,_,_,_)
MoveAll(t,seq,zone,rank) ==
    IF seq = <<>> THEN [core |-> t, ids |-> <<>>]
    ELSE LET first == Relocate(t,Head(seq),zone,rank,TRUE,Corp)
             tail == MoveAll(first.state,Tail(seq),zone,rank+1)
         IN [core |-> tail.core, ids |-> <<first.successor>> \o tail.ids]
StartArrange ==
    /\ frame.stage="SetAside"
    /\ LET top == Top(frame.deck)
           moves == IF Len(top)<2 THEN [core |-> s, ids |-> <<>>]
                    ELSE MoveAll(s,top,"SetAside",1)
           chosen == [i \in Members(moves.ids) |-> [moves.core.obj[i] EXCEPT !.face="Down"]]
       IN /\ s'=[moves.core EXCEPT !.obj=[i \in DOMAIN @ |-> IF i \in DOMAIN chosen THEN chosen[i] ELSE @[i]]]
          /\ frame'=[frame EXCEPT !.stage="Arrange", !.transit=moves.ids,
                         !.deck=IF Len(top)<2 THEN @ ELSE Suffix(@)]
Arrange ==
    /\ frame.stage="Arrange"
    /\ LET choices == IF frame.transit = <<>> THEN {<<>>} ELSE Menus(frame,Corp)
       IN \E choice \in choices :
         LET moved == MoveAll(s,choice,Deck(Corp),1)
         IN /\ s'=[moved.core EXCEPT !.event="Arrange", !.checkpointDue=TRUE]
            /\ frame'=[frame EXCEPT !.stage="ArrangeCheckpoint", !.deck=moved.ids \o @,
                            !.choice=[i \in Indices(choice) |-> s.obj[choice[i]].card], !.transit = <<>>]
Finish ==
    /\ frame.stage="Finish" /\ DoAbilityEnd([ability |-> Ability])
    /\ frame'=[frame EXCEPT !.stage="Done"]
LookNext ==
    \/ Inspect \/ QuietCheckpoint("LookCheckpoint","SetAside")
    \/ StartArrange \/ Arrange \/ QuietCheckpoint("ArrangeCheckpoint","Finish")
    \/ Finish \/ (frame.stage="Done" /\ UNCHANGED vars)
LookSpec == LookInit /\ [][LookNext]_vars /\ WF_vars(LookNext)
Complete == <>(frame.stage="Done")
Audience ==
    /\ RunnerObservation(s,frame)=RunnerExpected(frame)
    /\ RunnerObservation(s,frame)=RunnerObservation(Paired(s),frame)
    /\ (frame.stage="LookCheckpoint" /\ Len(frame.start)>0 =>
          Visible(s,Corp) # Visible(Paired(s),Corp))
    /\ Menus(frame,Runner)={}
    /\ (frame.stage="Look" =>
          \A i \in Members(Top(frame.deck)) :
            ENABLED (DoReveal([object |-> i, mode |-> "Look", viewers |-> {Corp}, ability |-> Ability]) /\
              s'= [s EXCEPT !.event="Look", !.reveals=@ \cup
                {[object |-> i, loc |-> s.obj[i].loc, viewers |-> {Corp}, ability |-> Ability]}]))
    /\ \A i \in DOMAIN s.obj \ {Source} :
       (MayLook(s,Corp,i) <=>
          (s.obj[i].zone="SetAside" \/
           (s.obj[i].zone=Deck(Corp) /\ i \in Members(Top(frame.deck)) /\
            frame.stage \in {"LookCheckpoint","SetAside","Arrange","ArrangeCheckpoint","Finish"} /\
            (Len(frame.start)=1 \/ frame.stage \in {"LookCheckpoint","SetAside"}))))
    /\ \A grant \in s.reveals : grant.viewers={Corp} /\ grant.ability=Ability
    /\ (frame.stage="Done" => s.reveals={})
    /\ (frame.stage \in {"Arrange","ArrangeCheckpoint","Finish"} /\ Len(frame.start)>1 => s.reveals={})
ActualCards(seq) == [i \in Indices(seq) |-> s.obj[seq[i]].card]
DeckIntegrity ==
    LET n == Len(frame.start)
        k == Limit(n)
    IN /\ Members(ActualCards(frame.deck)) \cup Members(ActualCards(frame.transit))=Members(frame.start)
       /\ Len(frame.deck)+Len(frame.transit)=n
       /\ DOMAIN s.obj={Source} \cup Members(frame.deck) \cup Members(frame.transit)
       /\ \A i \in Indices(frame.transit) :
              s.obj[frame.transit[i]].zone="SetAside" /\ s.obj[frame.transit[i]].face="Down" /\ frame.transit[i]>Source
       /\ \A i \in Indices(frame.deck) :
              /\ s.obj[frame.deck[i]].zone=Deck(Corp) /\ s.obj[frame.deck[i]].face="NA"
              /\ s.obj[frame.deck[i]].loc=i+Len(frame.transit)
       /\ (frame.stage="Arrange" =>
              Cardinality(CorpMenu(frame))=CASE k=5 -> 120 [] k=4 -> 24 [] k=3 -> 6 [] k=2 -> 2 [] OTHER -> 0)
       /\ (frame.stage \in {"ArrangeCheckpoint","Finish","Done"} =>
              /\ frame.checkpoints=IF frame.stage="ArrangeCheckpoint" THEN 1 ELSE 2
              /\ IF k<2 THEN ActualCards(frame.deck)=frame.start /\ frame.deck=[i \in 1..n |-> i]
                 ELSE /\ Top(ActualCards(frame.deck))=frame.choice
                      /\ Suffix(ActualCards(frame.deck))=Suffix(frame.start)
                      /\ Suffix(frame.deck)=[i \in 1..(n-k) |-> k+i]
                      /\ (1..k) \subseteq DOMAIN s.past
                      /\ \A i \in 1..k : frame.deck[i]>Source /\ ~Live(s,i))
=============================================================================
