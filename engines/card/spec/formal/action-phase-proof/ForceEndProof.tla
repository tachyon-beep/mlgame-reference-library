--------------------------- MODULE ForceEndProof ---------------------------
EXTENDS Integers, Sequences, TLAPS
CONSTANT TurnFrameValid5(_)
OwnActionPhase5(turn, player) ==
    TurnFrameValid5(turn) /\ turn.owner = player /\ turn.phase = "Action" /\ ~turn.formalEnded
ActionPhaseMayTakeAction5(turn,ending,player) == OwnActionPhase5(turn,player) /\ ~ending
ActionPhaseDecision5(turn,ending,clicks,actualDecisionStep,precedingProceduresDrained) ==
    IF ActionPhaseMayTakeAction5(turn,ending,turn.owner) /\ actualDecisionStep
       /\ precedingProceduresDrained
    THEN IF clicks > 0 THEN "MustTakeAction" ELSE "ProceedToFormalEnd"
    ELSE "Unavailable"
ActionPhaseEndEvent5(turn) ==
    [tag |-> "ActionPhaseEnds",actor |-> turn.owner,turnId |-> turn.id]
ForceActionPhaseEnd5(before,after,player,actualAuthorizedEndInstruction,events) ==
    /\ actualAuthorizedEndInstruction
    /\ OwnActionPhase5(before.turn,player) /\ ~before.ending
    /\ events = {ActionPhaseEndEvent5(before.turn)}
    /\ after = [before EXCEPT
         !.ending = TRUE,!.step = "EndingCheckpoint",!.remainingSteps = <<>>,
         !.openWindows = {},!.priority = "none",
         !.pending = {a \in @: before.pendingWindow[a] \notin before.openWindows},
         !.completedActions = @ \cup before.resolvingActions,
         !.completedAbilities = @ \cup before.resolvingAbilities,
         !.resolvingActions = {},!.resolvingAbilities = {},!.checkpointDue = TRUE]
ActionPhaseEndOutsidePhase5(before,after,player,events) ==
    ~OwnActionPhase5(before.turn,player) /\ after = before /\ events = {}
ActionPhaseEndCheckpoint5(before,after,actualNormalCheckpointCompleted) ==
    /\ before.ending /\ before.step = "EndingCheckpoint" /\ before.checkpointDue
    /\ actualNormalCheckpointCompleted
    /\ after = [before EXCEPT !.step = "EndingReactions",!.checkpointDue = FALSE]
ActionPhaseEndDrain5(before,after,allEndingReactionWindowsDrained) ==
    /\ before.ending /\ before.step = "EndingReactions" /\ ~before.checkpointDue
    /\ allEndingReactionWindowsDrained
    /\ after = [before EXCEPT !.turn.phase = "Discard",!.ending = FALSE,!.step = "DiscardStep"]

Frame(b) ==
    {"turn","ending","step","remainingSteps","openWindows","priority","pending",
     "pendingWindow","completedActions","completedAbilities","resolvingActions",
     "resolvingAbilities","checkpointDue"} \subseteq DOMAIN b
    /\ {"owner","phase","id","formalEnded"} \subseteq DOMAIN b.turn
    /\ b.pending \subseteq DOMAIN b.pendingWindow

THEOREM ForcedCompletion ==
    ASSUME NEW b, NEW a, NEW p, NEW ok, NEW ev, Frame(b),
           ForceActionPhaseEnd5(b,a,p,ok,ev)
    PROVE /\ a.completedActions = b.completedActions \cup b.resolvingActions
          /\ a.completedAbilities = b.completedAbilities \cup b.resolvingAbilities
          /\ a.resolvingActions = {} /\ a.resolvingAbilities = {}
          /\ a.remainingSteps = <<>> /\ a.openWindows = {} /\ a.priority = "none"
          /\ a.turn = b.turn /\ a.ending /\ a.checkpointDue
          /\ ev = {ActionPhaseEndEvent5(b.turn)}
BY SMT DEF Frame, ForceActionPhaseEnd5

THEOREM PendingOwnership ==
    ASSUME NEW b, NEW a, NEW p, NEW ok, NEW ev, NEW item, Frame(b),
           ForceActionPhaseEnd5(b,a,p,ok,ev)
    PROVE (item \in a.pending) <=>
          (item \in b.pending /\ b.pendingWindow[item] \notin b.openWindows)
BY SMT DEF Frame, ForceActionPhaseEnd5

THEOREM NoNextAction ==
    ASSUME NEW b, NEW a, NEW p, NEW ok, NEW ev, NEW clicks, NEW decision, NEW ready,
           Frame(b), ForceActionPhaseEnd5(b,a,p,ok,ev)
    PROVE ActionPhaseDecision5(a.turn,a.ending,clicks,decision,ready) = "Unavailable"
BY SMT DEF Frame, ForceActionPhaseEnd5, ActionPhaseDecision5, ActionPhaseMayTakeAction5

THEOREM PhaseEndOrder ==
    ASSUME NEW b, NEW a, NEW c, NEW d, NEW p, NEW ok, NEW ev, NEW finished, NEW drained,
           Frame(b), ForceActionPhaseEnd5(b,a,p,ok,ev),
           ActionPhaseEndCheckpoint5(a,c,finished), ActionPhaseEndDrain5(c,d,drained)
    PROVE /\ a.turn.phase = "Action" /\ c.turn = b.turn /\ c.ending
          /\ a.step = "EndingCheckpoint" /\ c.step = "EndingReactions"
          /\ ~c.checkpointDue /\ finished /\ drained
          /\ d.turn.phase = "Discard" /\ d.step = "DiscardStep" /\ ~d.ending
          /\ d.completedActions = a.completedActions
          /\ d.completedAbilities = a.completedAbilities
BY SMT DEF Frame, OwnActionPhase5, ForceActionPhaseEnd5, ActionPhaseEndCheckpoint5, ActionPhaseEndDrain5

THEOREM NoActionInEndingReactions ==
    ASSUME NEW b, NEW a, NEW c, NEW p, NEW ok, NEW ev, NEW finished, NEW clicks,
           Frame(b), ForceActionPhaseEnd5(b,a,p,ok,ev),
           ActionPhaseEndCheckpoint5(a,c,finished)
    PROVE /\ c.turn.phase = "Action"
          /\ ActionPhaseDecision5(c.turn,c.ending,clicks,TRUE,TRUE) = "Unavailable"
BY SMT DEF Frame, OwnActionPhase5, ForceActionPhaseEnd5, ActionPhaseEndCheckpoint5,
           ActionPhaseDecision5, ActionPhaseMayTakeAction5

THEOREM CannotDrainAtForcedEnd ==
    ASSUME NEW b, NEW a, NEW d, NEW p, NEW ok, NEW ev, NEW drained,
           Frame(b), ForceActionPhaseEnd5(b,a,p,ok,ev)
    PROVE ~ActionPhaseEndDrain5(a,d,drained)
BY SMT DEF Frame, ForceActionPhaseEnd5, ActionPhaseEndDrain5

THEOREM OutsidePhase ==
    ASSUME NEW b, NEW a, NEW p, NEW ev, ActionPhaseEndOutsidePhase5(b,a,p,ev)
    PROVE a = b /\ ev = {} /\ ~OwnActionPhase5(b.turn,p)
BY DEF ActionPhaseEndOutsidePhase5
=============================================================================
