--------------------------- MODULE MemoryShortfallMC --------------------------
EXTENDS Section10
(* F-012. Each new position is evaluated after the stated cumulative
   reductions. The fixture starts at the checkpoint, after card resolution. *)
VARIABLE plays, programs
memoryVars == <<plays,programs>>
InitMemory == /\ plays \in 0..3 /\ programs \in {{},{"Consume"},{"Corroder"},{"Consume","Corroder"}}
SignedLimit == 4 - 2*plays
Fits(removed,limit) ==
    ProgramMemoryArithmeticFits([p \in programs \ removed |-> IF p="Consume" THEN 0 ELSE 1],limit)
FitsSigned(removed) == Fits(removed,SignedLimit)
FitsFloored(removed) == Fits(removed,IF SignedLimit<0 THEN 0 ELSE SignedLimit)
SignedChoices == AppropriateTrashSets103(programs,FitsSigned)
FlooredChoices == AppropriateTrashSets103(programs,FitsFloored)
CommonFacts ==
    /\ IF plays<2 THEN SignedChoices={{}}
       ELSE IF plays=2 THEN SignedChoices={programs \intersect {"Corroder"}}
       ELSE SignedChoices={}
    /\ (CheckpointIllegalDisposition103(programs,FitsSigned)="UnsupportedNoLegalizingSet")=(plays=3)
    /\ IF plays<=2 THEN SignedChoices=FlooredChoices ELSE TRUE
FirstDifference ==
    IF plays=3 /\ programs={"Consume"} THEN
        /\ SignedLimit= -2 /\ ~FitsSigned({}) /\ ~FitsSigned(programs)
        /\ FlooredChoices={{}} /\ programs \ {}={"Consume"}
        /\ programs \ programs={} /\ ~FitsSigned(programs)
    ELSE TRUE
MemorySpec == InitMemory /\ [][UNCHANGED memoryVars]_memoryVars
=============================================================================
