----------------------------- MODULE HostedMint ------------------------------
EXTENDS Section1
(* Structural guard for a resolved counter-placement instruction with a
   specified host. The caller still has to establish authority and capacity. *)
PlacementHost(t, id, zone) ==
    IF id = NoHost THEN TRUE ELSE
    IF id \notin DOMAIN t.obj THEN FALSE ELSE
    LET h == t.obj[id]
    IN /\ h.zone \in {"Play","CorpScore","RunnerScore"}
       /\ h.zone = zone
       /\ h.form = "Card" \/ h.kind = "Condition"
PlaceMint(c) == PlacementHost(s,c.host,c.zone) /\ DoMint(c)
=============================================================================
