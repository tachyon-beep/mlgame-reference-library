------------------------ MODULE MemoryAssignmentProof ------------------------
EXTENDS Integers, TLAPS
CONSTANT MaxOf(_,_)

MemorySourceSlots(capacities) ==
    UNION { {<<s, u>> : u \in 1..MaxOf(0, capacities[s])}
            : s \in DOMAIN capacities }
ProgramMemoryUnits(demand) ==
    UNION { {<<p, u>> : u \in 1..demand[p]}
            : p \in DOMAIN demand }

\* permits is [source -> SUBSET DOMAIN demand]; unrestricted source permits all.
ValidMemoryAssignment(capacities, demand, permits, assignment) ==
    LET units == ProgramMemoryUnits(demand)
        slots == MemorySourceSlots(capacities)
    IN /\ assignment \in [units -> slots]
       /\ \A unit \in units : unit[1] \in permits[assignment[unit][1]]
       /\ \A a, b \in units : assignment[a] = assignment[b] => a = b

Restrict(f,units) == [u \in units |-> f[u]]

THEOREM KeepAssignedSlots ==
    ASSUME NEW cap, NEW before, NEW after, NEW permits, NEW f,
           ValidMemoryAssignment(cap,before,permits,f),
           ProgramMemoryUnits(after) \subseteq ProgramMemoryUnits(before)
    PROVE ValidMemoryAssignment(cap,after,permits,Restrict(f,ProgramMemoryUnits(after)))
    BY SMT DEF ValidMemoryAssignment, Restrict

THEOREM RetainPrograms ==
    ASSUME NEW cap, NEW demand, NEW kept, NEW permits, NEW f,
           kept \subseteq DOMAIN demand, ValidMemoryAssignment(cap,demand,permits,f)
    PROVE LET reduced == Restrict(demand,kept)
          IN ValidMemoryAssignment(cap,reduced,permits,Restrict(f,ProgramMemoryUnits(reduced)))
<1>1. ProgramMemoryUnits(Restrict(demand,kept)) \subseteq ProgramMemoryUnits(demand)
    <2>1. SUFFICES ASSUME NEW u \in ProgramMemoryUnits(Restrict(demand,kept))
                   PROVE u \in ProgramMemoryUnits(demand)
        BY Zenon
    <2>2. PICK p \in DOMAIN Restrict(demand,kept) :
                u \in {<<p,i>> : i \in 1..Restrict(demand,kept)[p]}
        BY Zenon DEF ProgramMemoryUnits
    <2>3. p \in DOMAIN demand /\ Restrict(demand,kept)[p]=demand[p]
        BY <2>2, SMT DEF Restrict
    <2>4. u \in {<<p,i>> : i \in 1..demand[p]} BY <2>2,<2>3
    <2>5. {<<p,i>> : i \in 1..demand[p]} \in
             {{<<q,i>> : i \in 1..demand[q]} : q \in DOMAIN demand}
        BY <2>3, Isa
    <2>6. QED BY <2>4,<2>5, Zenon DEF ProgramMemoryUnits
<1>2. QED BY <1>1, KeepAssignedSlots

THEOREM WidenPermissions ==
    ASSUME NEW cap, NEW demand, NEW old, NEW wider, NEW f,
           ValidMemoryAssignment(cap,demand,old,f),
           \A unit \in ProgramMemoryUnits(demand) :
               old[f[unit][1]] \subseteq wider[f[unit][1]]
    PROVE ValidMemoryAssignment(cap,demand,wider,f)
    BY SMT DEF ValidMemoryAssignment

THEOREM DisallowedSlot ==
    ASSUME NEW cap, NEW demand, NEW permits, NEW f, NEW unit,
           unit \in ProgramMemoryUnits(demand), unit[1] \notin permits[f[unit][1]]
    PROVE ~ValidMemoryAssignment(cap,demand,permits,f)
    BY SMT DEF ValidMemoryAssignment
=============================================================================
