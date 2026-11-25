# Quantities, sets and the number of reactions

Section 9.12.2 makes the composition of an instruction observable. Under a single damage instruction, two base net damage plus three points from counters becomes one five-point instance. A trigger for that instance has one opportunity. If one calculated instruction both derezzes cards and gains credits for them, derezzing is outside the aggregation list. The gain for each card remains separate. A batch trash has yet another distinction: a condition for each trashed card can occur twice while a condition for trashing at least one occurs once. [Pinned rules §9.12.2](https://access.nullsignal.games/CompRules/Null_Signal_Games_Netrunner_Comprehensive_Rules_v26.03.pdf)

[QuantityProof.tla](QuantityProof.tla) proves the routing rule on the recovered group's actual part table. Any unlisted operation selects the nonaggregated path for the whole group. If every part satisfies the aggregation predicate, the group takes the aggregated path. For a counted component, an aggregate emission carries its source, instruction and operation and has value base (if present) plus unit value times count. These are three theorems and six obligations. The group and its calculated count are supplied. An emission record describes a prospective effect. Establishing which records a recursive emitter actually includes and which events the commitments create requires additional evidence.

| Bounded recovered discriminator | Exact consequence |
|---|---|
| Ritual / The Class Act (Section9MC.tla:15427) | A draw of three gives one interrupt instance and a look at four cards. |
| Urtica Cipher / Prāna Condenser (15433) | With three counters, a five-point instance produces one interrupt instance. |
| realloc() (15153) | The linked gain and derez occur for each card. One- and four-credit gains stay separate. |
| Singularity (15326) | One two-card trash produces two Hostile Infrastructure instances and one Warroid Tracker instance. |
| Source restrictions (15339) | For an otherwise supported look, reveal or trash operation, removing the specified location prevents aggregation. |

The Section9MC block replay checks these assertions at their specified input sizes. The theorem runner verifies the projected operators against the full Section9 source digest. It does not equate a pending instance with a subsequently resolved reaction.

The [finite-sequence refinement](EMISSION-SCOPE.md) discharges the recursive emission obligation separately.
