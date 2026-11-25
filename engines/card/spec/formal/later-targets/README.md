# Targeting the second paid instruction

This bounded §9.5.7g case uses a synthetic paid ability and two synthetic paid interrupts. Its two paths share the same starting table and suspended Corp paid window.

| First interrupt | Candidate enabled by instruction 1 | Menu after the instruction checkpoint | Effect of instruction 2 |
|---|---|---|---|
| Both players pass | 3 | {3} | Place two units on object 3 |
| Corp uses the modifier, then both players pass | 4 | {4} | Place two units on object 4 |

The pre-instruction menu contains only object 2. A reaction at the first instruction checkpoint makes object 2 ineligible. The model checks that the paid procedure cannot finish that checkpoint while the reaction is pending. Instruction 2 announces its target from the resulting live menu, then opens a separate interrupt window. The supplied second modifier changes the amount from one to two and preserves the announced target. Resolution revalidates that target against the table. After the final checkpoint, control returns to the original paid window with the same caller ID. The priority recipient still needs the usual checkpoint before acting again.

The case uses recovered Section 1 target existence, eligibility, announcement, and feasible-parts operators. It exercises Section 9 paid instruction entry, interrupt priority option entry and return, instruction modification, atomic entry and step completion, checkpoint drain, and caller return. The slice starts at a supplied paid-cost boundary. The synthetic effect semantics, the supplied reaction's ledger and eligibility change, and the interrupt legality, payment and completion receipts are local finite fixture inputs. Printed-card normalization, effect-driven modifier discovery, payment execution, and reaction window execution are outside the bound. The recovered paid entry consumes an InstructionTargets receipt, so live menu derivation is verified at the adapter boundary.

## TLC evidence

| Configuration | Result |
|---|---|
| LaterTargetsMC | Pass. 40 generated states, 31 distinct states, depth 18. All fair paths return. |
| StaleMenu | Expected LiveMenu violation. The cached pre-instruction menu produces an announcement of object 2 at instruction 2. |
| Branch3 | Expected NoBranch3 violation when the pass path returns. |
| Branch4 | Expected NoBranch4 violation when the modifier path returns. |

The compressed TLC logs capture the baseline and each counterexample. The baseline invariants verify both result amounts and the preserved caller. The two endpoint controls test reachability separately.

## Replay

From the repository root, set RECOVERED_SPEC and TLC_JAR to absolute paths. The Section 1 parser correction is the same scratch-only parenthesization used by the neighboring nested-branches case.

~~~sh
case_dir="$PWD/spec/formal/later-targets"
scratch=$(mktemp -d)
cp "$RECOVERED_SPEC"/Section*.tla "$scratch/"
cp "$TLC_JAR" "$scratch/tla2tools.jar"
cp "$case_dir"/*.tla "$case_dir"/*.cfg "$scratch/"
(
  cd "$scratch" || exit 1
  sha256sum -c "$case_dir/inputs.sha256" || exit 1
  patch -p0 < "$case_dir/../nested-branches/recovered-section1-sany.patch" || exit 1
  for cfg in LaterTargetsMC StaleMenu Branch3 Branch4; do
    java -Xss16m -Xmx1g -jar tla2tools.jar -workers 2 -seed 1 -fp 0 \
      -metadir "states-$cfg" -config "$cfg.cfg" LaterTargetsMC
  done
)
~~~
