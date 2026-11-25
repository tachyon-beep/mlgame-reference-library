----------------------------- MODULE SecretSetMC -----------------------------
EXTENDS SecretSet

VARIABLES provided, event, left, right
vars == <<provided, event, left, right>>

Copies == {"mA", "mB", "mC"}
Back(c) == CASE c = "mA" -> "HQ" [] c = "mB" -> "R&D" [] OTHER -> "Archives"
Data == [c \in Copies |-> [name |-> "Melies U: Only the Brightest",
    back |-> Back(c), owner |-> "Corp", side |-> "Corp", kind |-> "Identity",
    identityFamily |-> "Melies"]]

Init ==
    /\ provided \in (SUBSET Copies) \ {{}}
    /\ event = "Setup"
    /\ \E a \in provided : left = MeliesPresentation(a, provided)
    /\ right = left

Advance(from, to) ==
    /\ event = from /\ event' = to
    /\ UNCHANGED <<provided, left, right>>

(* Self-composition with a common public clock and common initial copy.
   Keep on the left; allow every physical copy on the right, including keep.
   The recovered relation must admit both candidate post-states. *)
Resolve ==
    /\ event = "CorpDiscardPhaseEnd"
    /\ event' = "SecretSetResolved"
    /\ UNCHANGED provided
    /\ left' = MeliesPresentation(left.active, provided)
    /\ MeliesResolve(event, left, left', provided, left.active, Data)
    /\ \E chosen \in provided :
        /\ right' = MeliesPresentation(chosen, provided)
        /\ MeliesResolve(event, right, right', provided, chosen, Data)

Next ==
    \/ Advance("Setup", "CorpTurnBegin")
    \/ Advance("CorpTurnBegin", "CorpDiscardPhaseEnd")
    \/ Resolve
    \/ (event = "SecretSetResolved" /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars

EligibleEvents ==
    {"Setup", "CorpTurnBegin", "RunnerDiscardPhaseEnd", "CorpDiscardPhaseEnd",
     "CorpDiscardPhaseBegin", "SecretSetResolved"}

(* Direct enablement checks keep a disabled branch from passing by vacuity. *)
TimingAndChoices ==
    \A e \in EligibleEvents, c \in provided, front \in BOOLEAN, face \in {"Up", "Down"} :
        LET before == [left EXCEPT !.front[left.active] = front, !.face[left.active] = face]
            after == [before EXCEPT !.active = c, !.outside = provided \ {c},
                       !.front[c] = TRUE,
                       !.face = [x \in provided |-> IF x = c THEN "Up" ELSE "NA"]]
            expected == e = "CorpDiscardPhaseEnd" /\ front /\ face = "Up"
        IN /\ MeliesResolve(e, before, after, provided, c, Data) = expected
           /\ (c \in MeliesMenu(e, before, "Corp", provided)) = expected
           /\ MeliesMenu(e, before, "Runner", provided) = {}

PairedPrivacy ==
    MeliesObservation(event, left, "Runner", provided, Data) =
    MeliesObservation(event, right, "Runner", provided, Data)

PresentationAndOwner ==
    /\ MeliesInitialPrivacy(provided, Data)
    /\ \A id \in {left, right} :
        /\ id.active \in provided
        /\ id.outside = provided \ {id.active}
        /\ id.face[id.active] = "Up" /\ id.front[id.active]
        /\ \A c \in id.outside : id.face[c] = "NA"
        /\ MeliesView(id, "Runner", Data).visibleFace = Data[id.active].name
        /\ MeliesView(id, "Corp", Data).ownerBack = Back(id.active)
=============================================================================
