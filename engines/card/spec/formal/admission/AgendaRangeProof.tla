---------------------------- MODULE AgendaRangeProof ----------------------------
EXTENDS Integers, TLAPS

StandardAgendaRange(n) ==
    IF n < 40 THEN {}
    ELSE LET low == 18 + 2 * ((n - 40) \div 5)
         IN {low, low + 1}

(* The four rows of CR 1.4.6, for finite standard defender decks.
   P is the resolved total contribution. Other deck restrictions are separate. *)
StandardPointsPermitted(n, P) ==
    IF n < 40 THEN FALSE
    ELSE IF n < 45 THEN P \in {18, 19}
    ELSE IF n < 50 THEN P \in {20, 21}
    ELSE IF n < 55 THEN P \in {22, 23}
    ELSE LET additional == 2 * ((n - 50) \div 5)
         IN P \in {22 + additional, 23 + additional}

THEOREM AgendaRangeAgreement ==
    ASSUME NEW n \in Nat, n >= 40, NEW P \in Int
    PROVE  (P \in StandardAgendaRange(n)) <=> StandardPointsPermitted(n, P)
    BY SMT DEF StandardAgendaRange, StandardPointsPermitted

(* The operator encodes an undefined range as empty below the first table row. *)
THEOREM BelowTableRepresentation ==
    ASSUME NEW n \in Nat, n < 40
    PROVE StandardAgendaRange(n) = {}
    BY SMT DEF StandardAgendaRange

=============================================================================
