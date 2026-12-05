------------------------------- MODULE Attempt -------------------------------
EXTENDS Naturals
\* SPDX-License-Identifier: MIT
\* One non-final stage at position II, one keyed clause (level 2), one
\* leader (value 1), one matching carried item (value 1), no assistant.
\* A prepaid local Plan supplies each optional intervention or Reply.
VARIABLES frame, strain0, used0, local
vars == <<frame, strain0, used0, local>>

Init == /\ strain0 \in 0..2 /\ used0 \in BOOLEAN /\ local \in BOOLEAN
        /\ frame = [pc |-> "Declare", plan |-> "none", reply |-> "none",
                     ticks |-> 1, effort |-> 1, reserved |-> FALSE,
                     responses |-> 1, strain |-> strain0, used |-> used0,
                     known |-> used0, waitRewind |-> FALSE, row |-> 2,
                     allocated |-> FALSE, slot |-> "empty", leaderGives |-> FALSE,
                     itemReady |-> TRUE, discarded |-> {},
                     key |-> FALSE, checked |-> FALSE, award |-> 0,
                     result |-> "open", cleaned |-> FALSE]

Declare == frame' = [frame EXCEPT !.pc = "Intervene", !.ticks = 0, !.reserved = TRUE]
Intervene ==
  \E p \in {"none","Prevent","Negate","SuppressItem"} :
    LET fired == p # "none" /\ local /\ ~used0
    IN frame' = [frame EXCEPT !.pc = "Reply", !.plan = p,
                 !.responses = IF p = "none" THEN 1 ELSE 0,
                 !.strain = IF fired THEN strain0 + 1 ELSE strain0,
                 !.used = used0 \/ fired, !.known = used0 \/ fired,
                 !.waitRewind = fired /\ strain0 = 2]
Reply ==
  \E r \in {"none","give","satisfy"} \cup (IF frame.plan # "none" THEN {"cancel"} ELSE {}) :
    frame' = [frame EXCEPT !.pc = "Apply", !.reply = r]
Survives(p) == frame.plan = p /\ frame.reply # "cancel"
Apply == IF Survives("Prevent")
         THEN frame' = [frame EXCEPT !.pc = "Close", !.reserved = FALSE, !.result = "prevented"]
         ELSE frame' = [frame EXCEPT !.pc = "Allocate"]
Slots == CASE frame.reply = "give" -> {"empty","give"}
           [] frame.reply = "satisfy" -> {"satisfy"}
           [] OTHER -> {"empty","item"}
Allocate ==
  \E s \in Slots, g \in BOOLEAN :
    frame' = [frame EXCEPT !.allocated = TRUE, !.reserved = FALSE, !.effort = 0,
                 !.slot = s, !.leaderGives = g, !.itemReady = (s # "item"),
                 !.pc = IF Survives("Negate") THEN "Close" ELSE "Key",
                 !.result = IF Survives("Negate") THEN "negated" ELSE "open"]
Key == frame' = [frame EXCEPT !.pc = "Check", !.key = frame.leaderGives \/ frame.slot = "item"]
Met == frame.slot = "satisfy" \/
       (frame.leaderGives /\ (frame.slot = "give" \/ (frame.slot = "item" /\ ~Survives("SuppressItem"))))
Check ==
  \E outcome \in (IF Met THEN {"clear"} ELSE {"fail","concede"}) :
    frame' = [frame EXCEPT !.pc = "Close", !.checked = TRUE, !.result = outcome,
                        !.award = IF outcome = "concede" THEN 1 ELSE 0]
Close == frame' = [frame EXCEPT !.pc = "Done", !.cleaned = TRUE,
                  !.discarded = (IF frame.plan # "none" THEN {"SetterPlan"} ELSE {})
                          \cup (IF frame.reply # "none" THEN {"SolverPlan"} ELSE {}),
                  !.row = IF frame.waitRewind THEN 1 ELSE 2, !.waitRewind = FALSE]
Next == /\ UNCHANGED <<strain0, used0, local>>
        /\ CASE frame.pc = "Declare" -> Declare
             [] frame.pc = "Intervene" -> Intervene
             [] frame.pc = "Reply" -> Reply
             [] frame.pc = "Apply" -> Apply
             [] frame.pc = "Allocate" -> Allocate
             [] frame.pc = "Key" -> Key
             [] frame.pc = "Check" -> Check
             [] frame.pc = "Close" -> Close
             [] frame.pc = "Done" -> UNCHANGED frame
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)

Timing == /\ (frame.result = "prevented" => ~frame.allocated /\ ~frame.checked /\ frame.effort = 1)
          /\ (frame.result = "negated" => frame.allocated /\ ~frame.checked /\ ~frame.key)
          /\ (frame.allocated <=> frame.effort = 0)
          /\ (frame.checked => frame.allocated)
          /\ (frame.pc = "Done" => frame.cleaned /\ ~frame.reserved /\ frame.ticks = 0)
External == /\ (frame.slot = "item" => frame.reply \notin {"give","satisfy"})
            /\ (frame.itemReady <=> frame.slot # "item")
Cleanup == /\ ("SetterPlan" \in frame.discarded <=> frame.cleaned /\ frame.plan # "none")
           /\ ("SolverPlan" \in frame.discarded <=> frame.cleaned /\ frame.reply # "none")
Drive == LET fired == frame.plan # "none" /\ local /\ ~used0 IN
         /\ frame.strain = strain0 + (IF fired THEN 1 ELSE 0)
         /\ frame.used = (used0 \/ fired) /\ frame.known = (used0 \/ fired)
         /\ frame.responses = (IF frame.plan = "none" THEN 1 ELSE 0)
         /\ frame.row = (IF fired /\ strain0 = 2 /\ frame.cleaned THEN 1 ELSE 2)
         /\ frame.waitRewind = (fired /\ strain0 = 2 /\ ~frame.cleaned)
Score == /\ (frame.result = "clear" => Met)
         /\ (frame.result \in {"fail","concede"} => ~Met)
         /\ (frame.award = 1 <=> frame.result = "concede")
\* Query actual enabled transitions against the rule-derived menus. Including
\* illegal candidate labels detects both missing and extra permitted actions.
MenuCoverage ==
  /\ (frame.pc = "Reply" =>
       \A r \in {"none","cancel","give","satisfy"} :
         (ENABLED (Reply /\ frame'.reply = r)) <=> (r # "cancel" \/ frame.plan # "none"))
  /\ (frame.pc = "Allocate" =>
       \A s \in {"empty","item","give","satisfy"}, g \in BOOLEAN :
         (ENABLED (Allocate /\ frame'.slot = s /\ frame'.leaderGives = g)) <=>
           CASE s = "satisfy" -> frame.reply = "satisfy"
             [] s = "give" -> frame.reply = "give"
             [] s = "item" -> frame.reply \in {"none","cancel"}
             [] OTHER -> frame.reply # "satisfy")
Progress == <>(frame.pc = "Done")
=============================================================================
