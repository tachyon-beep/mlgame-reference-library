---- MODULE ActionTakingOrderMC ----
EXTENDS BlueLevelActionMC

(* The second basic Play is the first point at which the paid costs
   exhaust three clicks attributed to Play. Its operation is already staged
   at PayPlay, so a later award cannot satisfy this observation. *)
TakingReactionBeforeEffect ==
    /\ (playState.number = 2 /\ playState.stage \in {"ActionCost", "CheckJeeves"} =>
          /\ playState.award = 0 /\ wallet.clicks[Corp] = 0
          /\ TargetVisible)
    /\ (playState.number = 2 /\ playState.stage \in {"PayPlay", "LateJeeves"} =>
          /\ playState.award = 1 /\ wallet.clicks[Corp] = 1
          /\ playState.checkpoints = <<10, 11, 20>>
          /\ Len(playState.journal) = 3
          /\ wallet.obj[playState.play.object].card = Hedge)

====
