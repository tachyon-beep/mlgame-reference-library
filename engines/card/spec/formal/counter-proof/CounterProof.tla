---------------------------- MODULE CounterProof ----------------------------
EXTENDS Integers, Sequences, FiniteSetTheorems, TLAPS
CONSTANTS NoHost, NoCard, Controller(_,_)

Pool(p) == p \o "Credits"
Live(t, id) == id \in DOMAIN t.obj
Ids(t, kind) == {id \in DOMAIN t.obj : t.obj[id].kind = kind}
CounterSet(t, kind, zone, host) ==
    {i \in DOMAIN t.obj : /\ t.obj[i].form = "Counter"
                         /\ t.obj[i].kind = kind
                         /\ t.obj[i].zone = zone /\ t.obj[i].host = host}
CounterCount(t, kind, zone, host) ==
    Cardinality(CounterSet(t, kind, zone, host))
PhysicalCounters(t, ids) == {i \in ids : ~t.obj[i].virtual}
Token(kind, zone, host, actor, virtual) ==
    [card |-> NoCard, form |-> "Counter", kind |-> kind, zone |-> zone,
     loc |-> host, installed |-> FALSE, face |-> "Up", front |-> TRUE,
     rezzed |-> FALSE, host |-> host, placedBy |-> actor, virtual |-> virtual,
     agendaPoints |-> 0, marks |-> {}]
Mint(t, kind, amount, zone, host, actor, virtual) ==
    LET fresh == t.next .. (t.next + amount - 1)
        added == [i \in fresh |-> Token(kind, zone, host, actor, virtual)]
    IN [t EXCEPT !.obj = [i \in DOMAIN @ \cup fresh |->
                 IF i \in fresh THEN added[i] ELSE @[i]],
                 !.next = @ + amount]
SpendCreditsOK(t, p, selected, amount, permittedHosted) ==
    /\ amount \in Nat /\ selected \subseteq Ids(t, "Credit")
    /\ Cardinality(selected) = amount
    /\ \A i \in selected :
         ~t.obj[i].virtual /\
         ((t.obj[i].zone = Pool(p) /\ t.obj[i].host = NoHost) \/
          (t.obj[i].host \in permittedHosted /\ Controller(t, i) = p))
CountsAsCounterPlacement(before, after, id, destinationHost) ==
    /\ Live(after, id) /\ after.obj[id].form = "Counter"
    /\ ~after.obj[id].virtual
    /\ after.obj[id].host = destinationHost
    /\ destinationHost # NoHost
    /\ (IF Live(before, id)
        THEN before.obj[id].host # destinationHost
        ELSE TRUE)                                       \* 1.9.2b

THEOREM UnlimitedFreshBatch ==
    ASSUME NEW t, NEW kind, NEW zone, NEW host, NEW who, NEW v, NEW amount \in Nat,
           {"obj","next"} \subseteq DOMAIN t, t.next \in Nat,
           \A id \in DOMAIN t.obj : id \in Nat /\ id < t.next
    PROVE LET out == Mint(t,kind,amount,zone,host,who,v)
              fresh == t.next..(t.next+amount-1)
          IN /\ DOMAIN out.obj = DOMAIN t.obj \cup fresh /\ out.next=t.next+amount
             /\ \A id \in DOMAIN t.obj : out.obj[id]=t.obj[id]
             /\ \A id \in fresh : out.obj[id]=Token(kind,zone,host,who,v)
    BY SMT DEF Mint

THEOREM FreshCount ==
    ASSUME NEW first \in Nat, NEW amount \in Nat
    PROVE Cardinality(first..(first+amount-1))=amount
    BY FS_Interval, SMT

THEOREM CountsButCannotSpend ==
    ASSUME NEW t, NEW id \in DOMAIN t.obj, NEW p, NEW amount, NEW hosts, NEW selected,
           t.obj[id].form="Counter", t.obj[id].kind="Credit", t.obj[id].virtual, id \in selected
    PROVE /\ id \in CounterSet(t,"Credit",t.obj[id].zone,t.obj[id].host)
          /\ id \notin PhysicalCounters(t,selected)
          /\ ~SpendCreditsOK(t,p,selected,amount,hosts)
    BY SMT DEF CounterSet,PhysicalCounters,SpendCreditsOK

THEOREM ConsideredIsNeverPlaced ==
    ASSUME NEW before, NEW after, NEW id \in DOMAIN after.obj, NEW dest, after.obj[id].virtual
    PROVE ~CountsAsCounterPlacement(before,after,id,dest)
    BY SMT DEF CountsAsCounterPlacement

THEOREM PlacedOnArrival ==
    ASSUME NEW before, NEW after, NEW id \in DOMAIN after.obj, NEW host,
           after.obj[id].form="Counter", ~after.obj[id].virtual, after.obj[id].host=host, host # NoHost
    PROVE CountsAsCounterPlacement(before,after,id,host) <=>
          (id \notin DOMAIN before.obj \/ before.obj[id].host # host)
    BY SMT DEF CountsAsCounterPlacement,Live
MaxOf(a, b) == IF a >= b THEN a ELSE b
RecurringRefill5(beforeCount,afterCount,effectiveRecurring,activeControlledByTurnPlayer) ==
    /\ activeControlledByTurnPlayer /\ beforeCount \in Nat /\ effectiveRecurring \in Int
    /\ afterCount = beforeCount+MaxOf(0,effectiveRecurring-beforeCount)

THEOREM RefillExact ==
    ASSUME NEW initial \in Nat, NEW recurring \in Int, NEW active, NEW result
    PROVE RecurringRefill5(initial,result,recurring,active) <=>
          (active /\ result=IF recurring>initial THEN recurring ELSE initial)
    BY SMT DEF RecurringRefill5,MaxOf

THEOREM RefillCannotAccumulate ==
    ASSUME NEW initial, NEW recurring, NEW first, NEW second,
           RecurringRefill5(initial,first,recurring,TRUE), RecurringRefill5(first,second,recurring,TRUE)
    PROVE first=second /\ first>=initial
    BY SMT DEF RecurringRefill5,MaxOf
=============================================================================
