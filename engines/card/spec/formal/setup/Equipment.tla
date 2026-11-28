----------------------------- MODULE Equipment -----------------------------
EXTENDS Section1Setup, Section1Static

(* Pre-setup admission, CR 1.1.2. Decks and extras carry physical card IDs.
   profiles uses the selected identity ID as key; its fields are resolved
   deckbuilding characteristics of that identity. Supply policies for the
   chosen identity/format and the outside cards its text actually uses. *)
DeckFaces(deck, faces) == [i \in 1..Len(deck) |-> faces[deck[i]]]

ReadyForSetup(ids, decks, extras, faces, profiles, tokenAccess,
              identityPolicy(_, _, _), formatPolicy(_, _), extrasPolicy(_, _)) ==
    /\ SetupInitialIdentitiesLegal(ids, faces)
    /\ DOMAIN decks = SetupPlayers
    /\ DOMAIN extras = SetupPlayers
    /\ DOMAIN tokenAccess = SetupPlayers
    /\ LET inventory(p) == {ids[p]} \cup SetupRange(decks[p]) \cup extras[p]
       IN inventory("Corp") \intersect inventory("Runner") = {}
    /\ \A p \in SetupPlayers :
        /\ tokenAccess[p]
        /\ ids[p] \in DOMAIN profiles
        /\ profiles[ids[p]].side = p
        /\ SetupRange(decks[p]) \subseteq DOMAIN faces
        /\ Cardinality(SetupRange(decks[p])) = Len(decks[p])
        /\ extras[p] \subseteq DOMAIN faces
        /\ SetupRange(decks[p]) \intersect extras[p] = {}
        /\ ids[p] \notin extras[p]
        /\ DeckLegal(DeckFaces(decks[p], faces), profiles[ids[p]],
                     identityPolicy, formatPolicy)
        /\ extrasPolicy(ids[p], extras[p])
=============================================================================
