---- MODULE SymbolVocabularyMC ----
EXTENDS Section1Static

(* Each state is one printed spelling and its expected meaning in the rulebook.
   The last state probes the recovered lookup's fallback. *)
Cases == {
  <<"{c}", "Credit">>, <<"{click}", "Click">>,
  <<"{recurring}", "RecurringCredit">>, <<"{link}", "Link">>,
  <<"{MU}", "MemoryUnit">>, <<"{sub}", "SubroutineMarker">>,
  <<"{trash}", "TrashThisCardCost">>, <<"{interrupt}", "InterruptTiming">>,
  <<"{unknown}", "Unrecognized">>
}
VARIABLE spelling
Init == spelling \in Cases
Next == UNCHANGED spelling
MeaningAgrees == SymbolMeaning(spelling[1]) = spelling[2]
(* RequiresQuantity classifies tokens that require an accompanying quantity;
   memory also permits an unnumbered unit reference. *)
QuantityClassAgrees ==
    RequiresQuantity(spelling[1]) = (spelling[2] \in {"Credit", "RecurringCredit", "Link"})
ClickFormsAgree ==
    \A n \in 1..4 : ClickGlyphs(n) = n /\ ClickQuantity(n) = n
====
