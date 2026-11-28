---- MODULE BasicEffectOccurrenceMC ----
EXTENDS Section5

CONSTANT ChargeMutation
VARIABLE state

ActionId == 17

Effect(id, action, target, kind, subtype) ==
    [id |-> id, action |-> action, target |-> target, kind |-> kind, subtype |-> subtype]

Effects ==
    <<Effect(1, ActionId, 10, "TrashResource", "Connection"),
      Effect(2, ActionId, 11, "TrashResource", "Connection"),
      Effect(3, ActionId, 12, "TrashResource", "Other"),
      Effect(4, 18, 13, "TrashResource", "Connection"),
      Effect(5, ActionId, 14, "OtherEffect", "Connection")>>

Init ==
    state \in [origin: {"Basic", "Card"}, initialHand: {{20}, {20, 21}},
               hand: {{20}, {20, 21}}, charges: {<<>>}, resolved: {{}}, index: {1}]
    /\ state.hand = state.initialHand

(* The caller has already specified distinct, ordered effect occurrences.
   An effect outside the selected action has its own caller and journal. *)
IsLocal(effect) == effect.action = ActionId
Applicable(effect) ==
    WithBasicEffect5(state.origin, ActionId, effect.action, effect.kind, "TrashResource")
    /\ effect.subtype = "Connection"

ChargeNeeded(effect) ==
    Applicable(effect) /\ (ChargeMutation # "FirstOnly" \/ Len(state.charges) = 0)

PayAndResolve ==
    /\ state.index \in 1..Len(Effects)
    /\ LET effect == Effects[state.index]
           charge == ChargeNeeded(effect)
       IN IF ~IsLocal(effect) \/ (charge /\ state.hand = {})
          THEN state' = [state EXCEPT !.index = @ + 1]
          ELSE IF charge
               THEN \E card \in state.hand :
                    state' = [state EXCEPT !.index = @ + 1, !.hand = @ \ {card},
                                  !.charges = Append(@, <<effect.id, card>>),
                                  !.resolved = @ \cup {effect.id}]
               ELSE state' = [state EXCEPT !.index = @ + 1, !.resolved = @ \cup {effect.id}]

Next == PayAndResolve \/ (state.index > Len(Effects) /\ UNCHANGED state)
Processed == 1..(state.index - 1)
Required == IF state.origin = "Basic" THEN Processed \cap {1, 2} ELSE {}
ExpectedPaid == {id \in Required : id <= Cardinality(state.initialHand)}

PerEffectCharge ==
    LET ids == 1..Len(state.charges)
        paid == {state.charges[i][1] : i \in ids}
        cards == {state.charges[i][2] : i \in ids}
    IN /\ paid = ExpectedPaid
       /\ Cardinality(cards) = Len(state.charges)
       /\ cards = state.initialHand \ state.hand
       /\ state.resolved = ((Processed \ {4}) \ Required) \cup paid

FinishEffects == <>(state.index > Len(Effects))
Spec == Init /\ [][Next]_state /\ WF_state(PayAndResolve)
====
