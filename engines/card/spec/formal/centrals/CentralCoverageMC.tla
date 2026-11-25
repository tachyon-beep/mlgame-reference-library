-------------------------- MODULE CentralCoverageMC ---------------------------
EXTENDS CentralRunsMC

ReportCompletedBreach ==
    IF CentralDone THEN
        LET b == remote.breach
            ids == [i \in 1..Len(b.choices) |-> b.choices[i].object]
            modeName == IF central.modified THEN "Modified" ELSE "Ordinary"
            disposition == IF central.rootTrashed THEN "Trashed" ELSE "Retained"
        IN PrintT("CENTRAL " \o CentralTarget \o " " \o modeName \o " " \o disposition \o " " \o ToString(ids))
    ELSE TRUE
=============================================================================
