--------------------------- MODULE ZoneControlMC ---------------------------
EXTENDS Section1RuntimeMC

ZoneControlStart == WithObjects(
    [id \in {1} |-> Card("program", "RunnerHand", FALSE, "NA", NoHost)])

PoolMint(p) ==
    [op |-> "Mint", kind |-> "Credit", amount |-> 1, zone |-> Pool(p),
     host |-> NoHost, actor |-> IF p = "Corp" THEN "Runner" ELSE "Corp",
     virtual |-> FALSE]

ZoneControlCommands(t) ==
    CASE pc = 0 ->
           {[op |-> "Move", object |-> 1, zone |-> "Play", loc |-> "placed",
             hidden |-> FALSE, actor |-> "Corp"]}
      [] pc = 1 -> {[op |-> "Trash", object |-> 2, allowed |-> TRUE]}
      [] pc = 2 -> {PoolMint("Corp")}
      [] pc = 3 -> {PoolMint("Runner")}
      [] OTHER -> {}

ZoneControlInit == /\ s = ZoneControlStart /\ pc = 0 /\ caseNo = 0
ZoneControlProgress ==
    /\ pc < 4 /\ Next /\ pc' = pc + 1 /\ UNCHANGED caseNo
ZoneControlNext == ZoneControlProgress \/ (pc = 4 /\ UNCHANGED mcvars)
ZoneControlSpec == ZoneControlInit /\ [][ZoneControlNext]_mcvars /\ WF_mcvars(ZoneControlProgress)
ZoneControlCompleted == <>(pc = 4)

OutOfPlayControl ==
    /\ (pc = 1 =>
         /\ CardsIn(s,"Play") = {2}
         /\ s.obj[2].placedBy = "Corp"
         /\ Owner(s,2) = "Runner" /\ Controller(s,2) = "Corp")
    /\ (pc >= 2 =>
         /\ ~Live(s,2) /\ CardsIn(s,"RunnerDiscard") = {3}
         /\ s.obj[3].card = s.past[2].card
         /\ s.obj[3].placedBy = s.past[2].placedBy /\ s.obj[3].placedBy = "Corp"
         /\ Owner(s,3) = "Runner" /\ Controller(s,3) = "Runner")

CreditPoolControl ==
    \A p \in Players :
      LET ids == CounterSet(s,"Credit",Pool(p),NoHost)
          expected == IF p = "Corp" THEN IF pc >= 3 THEN {4} ELSE {}
                      ELSE IF pc >= 4 THEN {5} ELSE {}
      IN /\ ids = expected
         /\ \A id \in ids :
              /\ s.obj[id].placedBy \in Players \ {p}
              /\ Owner(s,id) = NoPlayer /\ Controller(s,id) = p
=============================================================================
