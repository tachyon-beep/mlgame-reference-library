---- MODULE DirectiveReturnMC ----
EXTENDS SetupHandoffMC, Section8
CONSTANT Fault
VARIABLE payment
allVars == <<vars,payment>>
Unused == [i \in {} |-> i]
Row(i,live) ==
    [form |-> "Card",card |-> i,side |-> "Runner",kind |-> "Resource",
     zone |-> IF live THEN "Play" ELSE "Outside",loc |-> IF live THEN "Rig" ELSE "Extras",
     face |-> IF live THEN "Up" ELSE "Down", installed |-> live,rezzed |-> FALSE,host |-> 0,marks |-> {}]
PayInit ==
    /\ Init /\ profile="Adam"
    /\ payment=[stage |-> "Setup",cards |-> Unused,used |-> {},oldDeck |-> <<>>,paid |-> {},
               beforeInstalled |-> {},outstanding |-> 2]
Offer ==
    /\ payment.stage="Setup" /\ board.stage="Done" /\ board.gameStarted
    /\ payment'=[payment EXCEPT !.stage="Offer",!.oldDeck=board.deck["Runner"],
                              !.cards=[i \in DirectiveCopies |-> Row(i,i \in installed)],
                              !.used=DirectiveCopies,!.beforeInstalled=installed]
    /\ UNCHANGED vars
Pairs ==
    LET pool == {i \in DOMAIN payment.cards : payment.cards[i].installed}
                \cup (IF Fault="Outside" THEN board.extras["Runner"] ELSE {})
    IN {pair \in SUBSET pool : Cardinality(pair)=2}
Transfer(pair) ==
    /\ payment.stage="Offer" /\ pair \in Pairs
    /\ LET old == payment.cards
           fresh == [i \in pair |-> 1000+i]
           updated == [i \in (DOMAIN old \ pair) \cup {fresh[j] : j \in pair} |->
                       IF i \in DOMAIN old THEN old[i]
                       ELSE [old[i-1000] EXCEPT !.zone="RunnerDeck",!.loc="Stack",!.installed=FALSE,!.face="Down"]]
       IN /\ CardBatchTransfer8(old,updated,pair,fresh,payment.used,"RunnerDeck","Down",[i \in pair |-> "Stack"])
          /\ payment'=[payment EXCEPT !.stage="Shuffle",!.cards=updated,!.used=@ \cup {fresh[i]:i \in pair},!.paid=pair]
          /\ installed'=installed \ pair
          /\ UNCHANGED <<board,cursor,decisions,profile>>
Shuffle ==
    /\ payment.stage="Shuffle"
    /\ \E first \in payment.paid :
       LET other == CHOOSE j \in payment.paid : j#first
           entered == <<first,other>> \o payment.oldDeck
       IN \E order \in {entered, payment.oldDeck \o <<other,first>>} :
            /\ SetupPermutation(entered,order)
            /\ board'=[board EXCEPT !.deck["Runner"]=
                  IF Fault="LoseCopy" THEN SelectSeq(order,LAMBDA c : c#first) ELSE order]
            /\ payment'=[payment EXCEPT !.stage="Paid",!.outstanding=0]
    /\ UNCHANGED <<installed,cursor,decisions,profile>>
Advance ==
    \/ (payment.stage="Setup" /\ Progress /\ UNCHANGED payment)
    \/ Offer \/ (\E pair \in Pairs : Transfer(pair)) \/ Shuffle
    \/ (payment.stage="Offer" /\ payment'=[payment EXCEPT !.stage="Declined"] /\ UNCHANGED vars)
PayNext == Advance \/ (payment.stage \in {"Paid","Declined"} /\ UNCHANGED allVars)
PaySpec == PayInit /\ [][PayNext]_allVars /\ WF_allVars(Advance)
OnlyInstalled ==
    payment.stage="Offer" => Pairs={p \in SUBSET installed : Cardinality(p)=2}
PhysicalCopies ==
    /\ (payment.stage="Declined" => /\ installed=payment.beforeInstalled /\ board.deck["Runner"]=payment.oldDeck)
    /\ (payment.stage="Paid" =>
        /\ payment.outstanding=0 /\ Cardinality(payment.paid)=2 /\ payment.paid \subseteq payment.beforeInstalled
        /\ board.extras["Runner"]=DirectiveCopies \ payment.beforeInstalled
        /\ installed=payment.beforeInstalled \ payment.paid
        /\ Len(board.deck["Runner"])=Len(payment.oldDeck)+2
        /\ SetupRange(board.deck["Runner"])=SetupRange(payment.oldDeck) \cup payment.paid
        /\ \A i \in payment.paid : /\ i \notin DOMAIN payment.cards
                                   /\ payment.cards[1000+i].card=i
                                   /\ payment.cards[1000+i].zone="RunnerDeck"
                                   /\ ~payment.cards[1000+i].installed)
PayEnds == <>(payment.stage \in {"Paid","Declined"})
====
