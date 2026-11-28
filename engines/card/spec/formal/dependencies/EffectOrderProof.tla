------------------------- MODULE EffectOrderProof --------------------------
EXTENDS TLAPS

CONSTANT SimultaneousRawDependencies912(_)

SimultaneousIndependent912(s,dependencies) ==
 {id \in s.waiting : ~\E edge \in dependencies : edge.dependent=id}
SimultaneousHostedEdge912(s,edge) ==
 LET child == s.effects[edge.dependent].source
     host == s.effects[edge.prerequisite].source
 IN /\ child.kind="Object" /\ host.kind="Object" /\ child.object \in DOMAIN s.world.objects
    /\ s.world.objects[child.object].host=host.object
SimultaneousDependencies912(s) ==
 LET raw == SimultaneousRawDependencies912(s)
 IN IF SimultaneousIndependent912(s,raw)#{} THEN raw
    ELSE {edge \in raw : ~SimultaneousHostedEdge912(s,edge)}
SimultaneousEligible912(s) == SimultaneousIndependent912(s,SimultaneousDependencies912(s))

THEOREM IndependentFirst ==
    ASSUME NEW s, SimultaneousIndependent912(s,SimultaneousRawDependencies912(s)) # {}
    PROVE SimultaneousEligible912(s)=SimultaneousIndependent912(s,SimultaneousRawDependencies912(s))
    BY Zenon DEF SimultaneousEligible912, SimultaneousDependencies912

THEOREM HostedCycleEligibility ==
    ASSUME NEW s, SimultaneousIndependent912(s,SimultaneousRawDependencies912(s)) = {}
    PROVE SimultaneousEligible912(s) =
            {id \in s.waiting : \A edge \in SimultaneousRawDependencies912(s) :
               edge.dependent=id => SimultaneousHostedEdge912(s,edge)}
    BY Zenon DEF SimultaneousEligible912, SimultaneousDependencies912, SimultaneousIndependent912

THEOREM TwoEffectHostedCycle ==
    ASSUME NEW s, NEW h, NEW c, h # c, s.waiting={h,c},
           NEW up, NEW down, SimultaneousRawDependencies912(s)={up,down},
           up.dependent=c, up.prerequisite=h, down.dependent=h, down.prerequisite=c,
           SimultaneousHostedEdge912(s,up), ~SimultaneousHostedEdge912(s,down)
    PROVE SimultaneousEligible912(s)={c}
<1>1. SimultaneousIndependent912(s,SimultaneousRawDependencies912(s))={}
  BY Zenon DEF SimultaneousIndependent912
<1>2. SimultaneousDependencies912(s)={down}
  BY <1>1, Zenon DEF SimultaneousDependencies912
<1>3. QED BY <1>2, Zenon DEF SimultaneousEligible912, SimultaneousIndependent912

THEOREM NonHostedCycleStaysUnresolved ==
    ASSUME NEW s, SimultaneousIndependent912(s,SimultaneousRawDependencies912(s)) = {},
           \A edge \in SimultaneousRawDependencies912(s) : ~SimultaneousHostedEdge912(s,edge)
    PROVE SimultaneousEligible912(s)={}
    BY Zenon DEF SimultaneousEligible912, SimultaneousDependencies912, SimultaneousIndependent912
=============================================================================
