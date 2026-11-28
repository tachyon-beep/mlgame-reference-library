--------------------------- MODULE ReactionCoverageMC -------------------------
EXTENDS ConnectedReactionsMC

ReportCompletedReactions ==
    IF ReactionDone THEN
        PrintT("REACTIONS " \o ToString([i \in 1..Len(reactions.receipts) |-> reactions.receipts[i].ability]))
    ELSE TRUE
=============================================================================
