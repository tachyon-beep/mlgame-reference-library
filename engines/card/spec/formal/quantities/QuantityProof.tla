---------------------------- MODULE QuantityProof ----------------------------
EXTENDS Integers, Sequences, TLAPS

CONSTANTS QuantitySum912(_), QuantityEmitParts912(_,_,_,_), QuantityEmitRounds912(_,_,_)

AggregatedOperations912 ==
 {"GainCredits","LoseCredits","SpendCredits","GainClicks","LoseClicks","SpendClicks",
  "TakeTags","RemoveTags","PreventTags","TakeBadPublicity","RemoveBadPublicity","PreventBadPublicity",
  "LookAtCards","RevealCards","Draw","TrashCards","Damage","ShuffleDiscardIntoDeck"}

QuantityRepeatCount912(g) == IF g.mode="Items" THEN Len(g.items) ELSE IF g.count>0 THEN g.count ELSE 0

QuantityPartAggregates912(part) ==
 /\ part.operation \in AggregatedOperations912
 /\ IF part.operation \in {"LookAtCards","RevealCards","TrashCards"}
    THEN ("location" \in DOMAIN part.specifications /\ part.specifications.location#"None") \/
         ("locations" \in DOMAIN part.specifications /\ part.specifications.locations#{})
    ELSE TRUE
QuantityAggregates912(g) == \A part \in DOMAIN g.parts : QuantityPartAggregates912(g.parts[part])
QuantityUnitValue912(g,part,index) ==
 IF g.mode="Count" THEN g.parts[part].unit ELSE g.parts[part].units[g.items[index]]
QuantityUnitArguments912(g,part,index) ==
 IF g.mode="Count" THEN g.parts[part].arguments ELSE g.parts[part].arguments[g.items[index]]
QuantityTotal912(g,part) ==
 (IF g.parts[part].basePresent THEN g.parts[part].base ELSE 0) +
 (IF g.mode="Count" THEN g.parts[part].unit*g.count
  ELSE QuantitySum912([i \in 1..Len(g.items) |-> g.parts[part].units[g.items[i]]]))
QuantityEmission912(g,part,index,aggregated) ==
 [tag |-> "NormalizedQuantityEmission",group |-> g.id,instruction |-> g.instruction,source |-> g.source,
  part |-> part,operation |-> g.parts[part].operation,specifications |-> g.parts[part].specifications,
  value |-> IF aggregated THEN QuantityTotal912(g,part)
           ELSE IF index=0 THEN g.parts[part].base ELSE QuantityUnitValue912(g,part,index),
  occurrence |-> index,aggregated |-> aggregated,
  arguments |-> IF aggregated THEN
       (IF g.parts[part].basePresent THEN <<g.parts[part].baseArguments>> ELSE <<>>) \o
       [i \in 1..QuantityRepeatCount912(g) |-> QuantityUnitArguments912(g,part,i)]
     ELSE IF index=0 THEN g.parts[part].baseArguments ELSE QuantityUnitArguments912(g,part,index)]

QuantityEmissions912(g) ==
 IF QuantityAggregates912(g) THEN QuantityEmitParts912(g,g.partOrder,0,TRUE)
 ELSE QuantityEmitParts912(g,g.partOrder,0,FALSE) \o QuantityEmitRounds912(g,1,QuantityRepeatCount912(g))

THEOREM UnlistedPartPreventsAggregation ==
    ASSUME NEW g, NEW p \in DOMAIN g.parts,
           g.parts[p].operation \notin AggregatedOperations912
    PROVE /\ ~QuantityAggregates912(g)
          /\ QuantityEmissions912(g)=QuantityEmitParts912(g,g.partOrder,0,FALSE)
                                     \o QuantityEmitRounds912(g,1,QuantityRepeatCount912(g))
<1>1. ~QuantityAggregates912(g) BY Zenon DEF QuantityAggregates912, QuantityPartAggregates912
<1>2. QED BY <1>1 DEF QuantityEmissions912

THEOREM WholeGroupEntersAggregatePath ==
    ASSUME NEW g, \A p \in DOMAIN g.parts : QuantityPartAggregates912(g.parts[p])
    PROVE QuantityEmissions912(g)=QuantityEmitParts912(g,g.partOrder,0,TRUE)
    BY DEF QuantityAggregates912, QuantityEmissions912

THEOREM AggregateCountValue ==
    ASSUME NEW g, NEW p \in DOMAIN g.parts, g.mode="Count"
    PROVE LET event == QuantityEmission912(g,p,0,TRUE)
          IN /\ event.value=(IF g.parts[p].basePresent THEN g.parts[p].base ELSE 0)
                            +g.parts[p].unit*g.count
             /\ event.source=g.source /\ event.instruction=g.instruction /\ event.operation=g.parts[p].operation
             /\ event.aggregated
    BY DEF QuantityEmission912, QuantityTotal912
=============================================================================
