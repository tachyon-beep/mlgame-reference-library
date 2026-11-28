------------------------ MODULE CentralStealCoverageMC -------------------------
EXTENDS CentralStealMC

ReportCentralFinales ==
    IF FinaleDone THEN
        PrintT("CENTRAL-STEAL " \o CentralTarget
               \o " card " \o ToString(finale.chosen)
               \o " " \o finale.answer
               \o " points " \o ToString(RunnerAgendaTotal)
               \o " credits " \o ToString(board.pool[Runner])
               \o " " \o flow.winner)
    ELSE TRUE
=============================================================================
