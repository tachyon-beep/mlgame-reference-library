------------------------ MODULE AnnouncementProof ------------------------
EXTENDS Integers, Sequences, FiniteSetTheorems, TLAPS
VARIABLE s
MinOf(a, b) == IF a <= b THEN a ELSE b
AnnouncementValid(chosen, available, wanted) ==
    /\ chosen \subseteq available
    /\ Cardinality(chosen) = MinOf(wanted, Cardinality(available))
DoAnnounce(c) ==
    /\ s.instruction.phase = "Choosing"
    /\ Len(c.announcements) = Len(c.available)
    /\ Len(c.wanted) = Len(c.available)
    /\ \A i \in 1 .. Len(c.available) :
         AnnouncementValid(c.announcements[i], c.available[i], c.wanted[i])
    /\ s' = [s EXCEPT !.instruction.phase = "Imminent",
                       !.instruction.announcements = c.announcements,
                       !.instruction.ability = c.ability,
                       !.instruction.ifAble = c.ifAble,
                       !.event = "AnnounceTargets"]

Frame(s) ==
    {"instruction","event","obj","reveals"} \subseteq DOMAIN s
    /\ {"phase","announcements","ability","ifAble"} \subseteq DOMAIN s.instruction

THEOREM IdentifiedWithoutMovingOrShowing ==
    ASSUME NEW c, Frame(s), DoAnnounce(c)
    PROVE /\ s'.obj = s.obj /\ s'.reveals = s.reveals
          /\ s'.instruction.announcements = c.announcements
          /\ s'.instruction.phase = "Imminent" /\ s'.event = "AnnounceTargets"
BY DEF Frame, DoAnnounce

THEOREM NoSecondAnnouncement ==
    ASSUME NEW c, Frame(s), DoAnnounce(c)
    PROVE s'.instruction.phase # "Choosing"
BY IdentifiedWithoutMovingOrShowing

THEOREM ShortPool ==
    ASSUME NEW a, IsFiniteSet(a), NEW chosen, NEW wanted \in Nat,
           Cardinality(a) <= wanted, AnnouncementValid(chosen,a,wanted)
    PROVE chosen = a
<1>1. Cardinality(a) \in Nat BY FS_CardinalityType
<1>2. chosen \subseteq a /\ Cardinality(a) = Cardinality(chosen)
    BY SMT, <1>1 DEF AnnouncementValid, MinOf
<1> QED BY <1>2, FS_Subset

THEOREM SufficientPool ==
    ASSUME NEW a, IsFiniteSet(a), NEW chosen, NEW wanted \in Nat,
           wanted <= Cardinality(a)
    PROVE AnnouncementValid(chosen,a,wanted) <=>
          (chosen \subseteq a /\ Cardinality(chosen) = wanted)
BY DEF AnnouncementValid, MinOf
=============================================================================
