--------------------------- MODULE RepairMenuProof ---------------------------
EXTENDS TLAPS
CONSTANTS E, L

AppropriateTrashSets103(eligible,LegalAfterTrash(_)) ==
 {selected \in SUBSET eligible : LegalAfterTrash(selected) /\ \A smaller \in SUBSET selected : smaller#selected => ~LegalAfterTrash(smaller)}

OneObjectRepairChoices(eligible,legalSets) ==
    {candidate \in legalSets \cap SUBSET eligible :
        \A object \in candidate : (candidate \ {object}) \notin legalSets}

Legal(s) == s \in L
Recovered == AppropriateTrashSets103(E,Legal)
TextChoices == OneObjectRepairChoices(E,L)
Upward == \A s,t \in SUBSET E : (Legal(s) /\ s \subseteq t) => Legal(t)

THEOREM RecoveredIsTextChoice ==
    Recovered \subseteq TextChoices
    BY Zenon DEF Recovered, TextChoices, AppropriateTrashSets103, OneObjectRepairChoices, Legal

THEOREM SameChoicesWhenUpward ==
    Upward => Recovered = TextChoices
<1>1. SUFFICES ASSUME Upward, NEW c \in TextChoices PROVE c \in Recovered
    BY RecoveredIsTextChoice, Zenon
<1>2. Legal(c) /\ c \subseteq E /\ \A x \in c : ~Legal(c \ {x})
    BY Zenon DEF TextChoices, OneObjectRepairChoices, Legal
<1>3. \A s \in SUBSET c : s # c => ~Legal(s)
    <2>1. SUFFICES ASSUME NEW s \in SUBSET c, s # c, Legal(s) PROVE FALSE BY Zenon
    <2>2. PICK x \in c : x \notin s BY <2>1, SMT
    <2>3. s \subseteq (c \ {x}) /\ (c \ {x}) \subseteq E /\ s \subseteq E BY <1>2,<2>2, Zenon
    <2>4. Legal(c \ {x}) BY <1>1,<2>1,<2>3, Zenon DEF Upward
    <2>5. QED BY <1>2,<2>2,<2>4, Zenon
<1>4. QED BY <1>2,<1>3, Zenon DEF Recovered, AppropriateTrashSets103

OneDeletionSuffices ==
    \A c \in SUBSET E :
        Legal(c) /\ (\E s \in SUBSET c : s # c /\ Legal(s))
        => \E x \in c : Legal(c \ {x})

THEOREM ExactAgreementCriterion ==
    (Recovered = TextChoices) <=> OneDeletionSuffices
<1>1. (Recovered = TextChoices) => OneDeletionSuffices
    BY Zenon DEF OneDeletionSuffices, Recovered, TextChoices,
                 AppropriateTrashSets103, OneObjectRepairChoices, Legal
<1>2. OneDeletionSuffices => TextChoices \subseteq Recovered
    BY Zenon DEF OneDeletionSuffices, Recovered, TextChoices,
                 AppropriateTrashSets103, OneObjectRepairChoices, Legal
<1>3. QED BY <1>1,<1>2, RecoveredIsTextChoice, SMT
=============================================================================
