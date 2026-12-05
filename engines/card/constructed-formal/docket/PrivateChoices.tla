---------------------------- MODULE PrivateChoices ----------------------------
EXTENDS Naturals
\* SPDX-License-Identifier: MIT
\* Two copies of one joint submission with different choices by the peer.
\* "observer" may be either role; no seat learns whether the peer submitted.
CONSTANT Kind
VARIABLES myChoice, theirA, theirB, sent, released
vars == <<myChoice, theirA, theirB, sent, released>>
Roles == {"observer","peer"}
Mine == IF Kind = "discard" THEN {"own-card-1","own-card-2"} ELSE {"door-A","unbound"}
Theirs == IF Kind = "discard" THEN {"card-X","card-Y"} ELSE {"door-A","unbound"}
Init == /\ myChoice \in Mine /\ theirA \in Theirs /\ theirB \in Theirs /\ theirA # theirB
        /\ sent = {} /\ released = FALSE
Next == /\ UNCHANGED <<myChoice,theirA,theirB>>
        /\ \/ \E who \in Roles \ sent : sent' = sent \cup {who} /\ UNCHANGED released
           \/ sent = Roles /\ ~released /\ released' = TRUE /\ UNCHANGED sent
           \/ released /\ UNCHANGED <<sent,released>>
\* For recovery peerToken is a public Plan marker, never its secret identity.
Menu(submitted) == IF "observer" \in submitted THEN {} ELSE Mine
Peer(choice,identity) == [choice |-> choice, identity |-> identity, marker |-> "peerToken"]
View(peer,submitted) ==
  [moves |-> Menu(submitted), receipt |-> IF "observer" \in submitted THEN myChoice ELSE "pending",
   public |-> IF ~released THEN {} ELSE IF Kind = "discard" THEN {myChoice,peer.choice}
              ELSE {<<"ownToken",myChoice>>,<<peer.marker,peer.choice>>}]
BeforeRelease == ~released => \A other \in SUBSET Roles :
  ("observer" \in other <=> "observer" \in sent) => View(Peer(theirA,"X"),sent) = View(Peer(theirB,"Y"),other)
AfterRelease == released => sent = Roles /\ View(Peer(theirA,"X"),sent) # View(Peer(theirB,"X"),sent)
IdentityHidden == Kind = "recovery" => View(Peer(theirA,"X"),sent) = View(Peer(theirA,"Y"),sent)
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)
Progress == <>released
=============================================================================
