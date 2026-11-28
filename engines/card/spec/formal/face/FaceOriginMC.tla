----------------------------- MODULE FaceOriginMC -----------------------------
EXTENDS Section8
VARIABLES front, method
vars == <<front,method>>
Empty == [id \in {} |-> id]
DownCard == [i \in {1} |-> [form |-> "Card", side |-> "Runner", zone |-> "Play", installed |-> TRUE, face |-> "Down"]]
Known == method="TurnedFacedown"
Identity == [known |-> Known, card |-> IF Known THEN front ELSE "Hidden"]
Event == [id |-> 15, object |-> 1, tag |-> IF Known THEN "TurnFacedown" ELSE "Installed",
          face |-> "Down", serial |-> 9, ability |-> 6, previousFaceupIdentity |-> Identity]
Origins == [id \in {1} |-> [method |-> method, serial |-> 9, ability |-> 6, eventId |-> 15]]
History == [id \in {15} |-> Event]
TaggedHistory == [History EXCEPT ![15].previousFaceupIdentity.card=front]
Recorded(event) == RecordRunnerFaceOrigin8(Empty,Origins,1,method,9,6,event)
Check ==
    /\ Recorded(Event)
    /\ ~Recorded([Event EXCEPT !.tag=IF Known THEN "Installed" ELSE "TurnFacedown"])
    /\ ~Recorded([Event EXCEPT !.previousFaceupIdentity.known=~Known])
    /\ IF Known THEN TRUE ELSE ~Recorded([Event EXCEPT !.face="Up"])
    /\ RunnerOriginsComplete8(DownCard,Origins,History)
    /\ PublicRunnerOrigins8(DownCard,Origins,TaggedHistory)[1].previousFaceupIdentity=Identity
    /\ PublicRunnerOrigins8(DownCard,Origins,History)[1] =
          [method |-> method, serial |-> 9, ability |-> 6, previousFaceupIdentity |-> Identity]
FaceSpec == /\ front \in {"A","B"} /\ method \in {"InstalledFacedown","TurnedFacedown"}
            /\ [][UNCHANGED vars]_vars
=============================================================================
