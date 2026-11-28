----------------------- MODULE StaticProjectionProof -----------------------
EXTENDS Integers, Sequences, TLAPS
CONSTANTS TextUnitIds93(_,_), ConditionReceiptMatches93(_,_,_), NoTimingRef9

StaticConditionIds94(a) ==
 {a.units[i].id : i \in {j \in 1..Len(a.units) : a.units[j].category="Condition" /\ a.units[j].subtype="Static"}}
StaticConditionSnapshot94(a,actualConditions) ==
 /\ actualConditions.tag="StaticConditionSnapshot" /\ actualConditions.ability=a.id /\ actualConditions.source=a.source
 /\ DOMAIN actualConditions.receipts=StaticConditionIds94(a)
StaticPartApplies94(a,part,active,actualConditions) ==
 /\ a.kind="Static" /\ part.id \in TextUnitIds93(a.units,"Declaration") \cup TextUnitIds93(a.units,"Restriction")
 /\ part.ability=a.id /\ active
 /\ StaticConditionSnapshot94(a,actualConditions) /\ part.conditions \subseteq StaticConditionIds94(a)
 /\ \A id \in part.conditions :
      LET unit == a.units[CHOOSE i \in 1..Len(a.units) : a.units[i].id=id]
      IN ConditionReceiptMatches93(unit,a.id,actualConditions.receipts[id])
StaticProjection94(a,part,currentValue) ==
 [ability |-> a.id,source |-> a.source,part |-> part.id,target |-> part.target,property |-> part.property,
  mode |-> "Continuous",value |-> currentValue,duration |-> NoTimingRef9,window |-> NoTimingRef9,resolving |-> FALSE,lingering |-> FALSE]
ObserveStaticDeclarations94(a,parts,active,actualConditions,currentValues,after) ==
 /\ a.kind="Static" /\ DOMAIN currentValues=DOMAIN parts
 /\ DOMAIN parts=TextUnitIds93(a.units,"Declaration") /\ StaticConditionSnapshot94(a,actualConditions)
 /\ \A id \in DOMAIN parts : parts[id].id=id /\ parts[id].ability=a.id
 /\ after=[id \in {i \in DOMAIN parts : StaticPartApplies94(a,parts[i],active,actualConditions)} |->
       StaticProjection94(a,parts[id],currentValues[id])]
ModifyValuePreservingSpecifications94(before,after,newAmount) ==
 /\ before.amount \in Int /\ newAmount \in Int
 /\ after=[before EXCEPT !.amount=newAmount]

THEOREM IndependentConditions ==
    ASSUME NEW a, NEW part, NEW active, NEW left, NEW right,
           StaticConditionSnapshot94(a,left), StaticConditionSnapshot94(a,right),
           \A id \in part.conditions : left.receipts[id]=right.receipts[id]
    PROVE StaticPartApplies94(a,part,active,left) <=> StaticPartApplies94(a,part,active,right)
    BY Zenon DEF StaticPartApplies94

THEOREM InactiveProjectsNothing ==
    ASSUME NEW a, NEW parts, NEW conditions, NEW values, NEW result,
           ObserveStaticDeclarations94(a,parts,FALSE,conditions,values,result)
    PROVE DOMAIN result={}
    BY SMT DEF ObserveStaticDeclarations94, StaticPartApplies94

THEOREM UnchangedQualifications ==
    ASSUME NEW before, NEW after, NEW amount, NEW field,
           ModifyValuePreservingSpecifications94(before,after,amount),
           field \in DOMAIN before, field#"amount"
    PROVE after[field]=before[field]
    BY SMT DEF ModifyValuePreservingSpecifications94

THEOREM CurrentProjection ==
    ASSUME NEW a, NEW part, NEW value
    PROVE LET projected == StaticProjection94(a,part,value)
          IN /\ projected.value=value /\ projected.target=part.target /\ projected.source=a.source
             /\ projected.window=NoTimingRef9 /\ projected.duration=NoTimingRef9
             /\ ~projected.lingering /\ ~projected.resolving
    BY SMT DEF StaticProjection94
=============================================================================
