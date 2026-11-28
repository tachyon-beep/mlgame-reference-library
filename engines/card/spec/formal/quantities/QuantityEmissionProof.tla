--------------------- MODULE QuantityEmissionProof ---------------------
EXTENDS SequencesExtTheorems, SequenceTheorems, WellFoundedInduction, TLAPS
CONSTANTS Parts, g, index, aggregated, QuantityTotal912(_,_), QuantityEmission912(_,_,_,_)

Step(result,parts) ==
 LET part == Head(parts)
     include == IF aggregated THEN QuantityTotal912(g,part)>0 ELSE index#0 \/ g.parts[part].basePresent
 IN (IF include THEN <<QuantityEmission912(g,part,index,aggregated)>> ELSE <<>>) \o result

SourceUnfold(result,parts) ==
 IF parts= <<>> THEN <<>>
 ELSE LET part == Head(parts)
          include == IF aggregated THEN QuantityTotal912(g,part)>0 ELSE index#0 \/ g.parts[part].basePresent
      IN (IF include THEN <<QuantityEmission912(g,part,index,aggregated)>> ELSE <<>>) \o
         result

THEOREM SourceBodyBridge == \A result,parts : SourceUnfold(result,parts) =
   (IF parts= <<>> THEN <<>> ELSE Step(result,parts))
 BY DEF SourceUnfold, Step

Emit == CHOOSE f : f = [parts \in Seq(Parts) |-> IF parts= <<>> THEN <<>> ELSE Step(f[Tail(parts)],parts)]

THEOREM Equation ==
    TailInductiveDefConclusion(Emit,Parts,<<>>,Step)
<1>1. TailInductiveDefHypothesis(Emit,Parts,<<>>,Step)
  BY DEF Emit, TailInductiveDefHypothesis
<1>2. QED BY <1>1, TailInductiveDef, Isa
Rows == {QuantityEmission912(g,p,index,aggregated) : p \in Parts}
Keep(p) == IF aggregated THEN QuantityTotal912(g,p)>0 ELSE index#0 \/ g.parts[p].basePresent
Chunk(p) == IF Keep(p) THEN <<QuantityEmission912(g,p,index,aggregated)>> ELSE <<>>

THEOREM ChunkType == \A p \in Parts : Chunk(p) \in Seq(Rows)
<1>1. SUFFICES ASSUME NEW p \in Parts PROVE Chunk(p) \in Seq(Rows) BY Zenon
<1>2. QuantityEmission912(g,p,index,aggregated) \in Rows BY Zenon DEF Rows
<1>3. <<>> \in Seq(Rows) BY EmptySeq
<1>4. <<QuantityEmission912(g,p,index,aggregated)>> \in Seq(Rows)
  BY <1>2, SMT
<1>5. QED BY <1>3, <1>4, Zenon DEF Chunk

THEOREM OutputType == Emit \in [Seq(Parts) -> Seq(Rows)]
<1>1. <<>> \in Seq(Rows) BY SMT
<1>2. \A v \in Seq(Rows), s \in Seq(Parts) : s#<<>> => Step(v,s) \in Seq(Rows)
  <2>1. SUFFICES ASSUME NEW v \in Seq(Rows), NEW s \in Seq(Parts), s#<<>>
                 PROVE Step(v,s) \in Seq(Rows) BY Zenon
  <2>2. Head(s) \in Parts BY <2>1, HeadTailProperties, Zenon
  <2>3. Chunk(Head(s)) \in Seq(Rows) BY <2>2, ChunkType, Zenon
  <2>4. Step(v,s)=Chunk(Head(s)) \o v BY DEF Step, Chunk, Keep
  <2>5. QED BY <2>3, <2>4, ConcatProperties, Zenon
<1>3. QED BY <1>1, <1>2, Equation, TailInductiveDefType, Isa

THEOREM AggregateHeadLaw ==
  ASSUME NEW p \in Parts, NEW s \in Seq(Parts), aggregated=TRUE
  PROVE Emit[Cons(p,s)] =
        IF QuantityTotal912(g,p)>0 THEN <<QuantityEmission912(g,p,index,TRUE)>> \o Emit[s] ELSE Emit[s]
<1>1. Cons(p,s) \in Seq(Parts) /\ Cons(p,s)#<<>> /\ Head(Cons(p,s))=p /\ Tail(Cons(p,s))=s
  BY ConsProperties, Zenon
<1>2. Emit[Cons(p,s)]=Chunk(p) \o Emit[s]
  BY <1>1, Equation, Zenon DEF TailInductiveDefConclusion, Step, Chunk, Keep
<1>3. Emit[s] \in Seq(Rows) BY OutputType, Zenon
<1>4. QED BY <1>2, <1>3, ConcatEmptySeq, Zenon DEF Chunk, Keep
THEOREM UniqueOnFiniteLists ==
  ASSUME NEW f, TailInductiveDefConclusion(f,Parts,<<>>,Step)
  PROVE \A s \in Seq(Parts) : f[s]=Emit[s]
<1> DEFINE P(s) == f[s]=Emit[s]
<1>1. <<>> \in Seq(Parts) BY SMT
<1>2. P(<<>>) BY <1>1, Equation, Zenon DEF TailInductiveDefConclusion, P
<1>3. \A s \in Seq(Parts), e \in Parts : P(s) => P(Cons(e,s))
  <2>1. SUFFICES ASSUME NEW s \in Seq(Parts), NEW e \in Parts, P(s)
                 PROVE P(Cons(e,s)) BY Zenon
  <2>2. Cons(e,s) \in Seq(Parts) /\ Cons(e,s)#<<>> /\ Tail(Cons(e,s))=s
    BY ConsProperties, Zenon
  <2>3. f[Cons(e,s)]=Step(f[s],Cons(e,s)) BY <2>2, Zenon DEF TailInductiveDefConclusion
  <2>4. Emit[Cons(e,s)]=Step(Emit[s],Cons(e,s)) BY <2>2, Equation, Zenon DEF TailInductiveDefConclusion
  <2>5. QED BY <2>1, <2>3, <2>4, Zenon DEF P
<1>4. QED BY <1>2, <1>3, SequencesInductionCons, Isa DEF P
========================================================================
