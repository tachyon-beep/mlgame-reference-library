#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 3 ]]; then
    printf 'Usage: %s RECOVERED_SPEC_DIR TLA2TOOLS_JAR OUTPUT_DIR\n' "$0" >&2
    exit 2
fi

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source_dir=$(realpath -- "$1")
jar=$(realpath -- "$2")
mkdir -p -- "$3"
output=$(realpath -- "$3")
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

cp -- "$source_dir"/Section*.tla "$scratch"
cp -- "$here"/../action-payment/BlueLevelActionMC.tla "$here"/*.tla "$here"/*.cfg "$scratch"
cd -- "$scratch"

python3 - <<'PY'
from pathlib import Path

p = Path("Section1.tla")
original = r"UNION {Children(t, i) : i \in frontier} \ visited"
grouped = r"(UNION {Children(t, i) : i \in frontier}) \ visited"
text = p.read_text()
assert text.count(original) == 1
p.write_text(text.replace(original, grouped))
PY

run() {
    local configuration=$1 module=$2 expected=$3
    local log_name=${4:-"$configuration"} invariant=${5:-}
    local status=0 log="$output/$log_name.log"
    java -XX:+UseParallelGC -Xmx512m -Xss16m -cp "$jar" tlc2.TLC -noGenerateSpecTE \
        -workers 1 -seed 1 -fp 0 -config "$configuration.cfg" "$module" >"$log" 2>&1 || status=$?
    printf '%s exit %s\n' "$log_name" "$status"
    if [[ "$status" != "$expected" ]] ||
       { [[ -n "$invariant" ]] && ! grep -Fq "Invariant $invariant is violated" "$log"; }; then
        tail -40 "$log" >&2
        return 1
    fi
}

run JuliAction-Baseline JuliActionMC 0
run JuliAction-Late JuliActionMC 12 JuliAction-Late DirectReactionOrder
sed '/^INVARIANT DirectReactionOrder$/d' JuliAction-Late.cfg > JuliBalancesOnly.cfg
run JuliBalancesOnly JuliActionMC 0 JuliAction-LateBalances
run ActionTakingOrderMC ActionTakingOrderMC 0
run Section10ResourceCosts Section10MC 0
run BasicEffectOccurrence-None BasicEffectOccurrenceMC 0
run BasicEffectOccurrence-FirstOnly BasicEffectOccurrenceMC 12 BasicEffectOccurrence-FirstOnly PerEffectCharge
run RunnerMenu-None RunnerMenuMC 0
run RunnerMenu-OmitBasic RunnerMenuMC 12 RunnerMenu-OmitBasic BasicAndCardChoices
run RunnerMenu-OmitCard RunnerMenuMC 12 RunnerMenu-OmitCard BasicAndCardChoices

# Delay the reaction until after the second operation is staged, while still
# awarding the click before its ordinary play payment and preserving the end.
python3 - <<'PY'
from pathlib import Path

p = Path("BlueLevelActionMC.tla")
text = p.read_text()
changes = {
    '!.stage="CheckJeeves",!.checkpoints=Append(@,Latest.id)': (
        '!.stage=IF playState.number=2 THEN "BeginPlay" ELSE "CheckJeeves",'
        '!.checkpoints=Append(@,Latest.id)'
    ),
    'playState.stage="CheckJeeves" /\\ ~wallet.checkpointDue': (
        'playState.stage \\in {"CheckJeeves","LateJeeves"} /\\ ~wallet.checkpointDue'
    ),
    '!.stage="BeginPlay",!.award=IF trigger THEN 1 ELSE @': (
        '!.stage=IF playState.stage="LateJeeves" THEN "PayPlay" ELSE "BeginPlay",'
        '!.award=IF trigger THEN 1 ELSE @'
    ),
    '!.stage="PayPlay",!.action=busy,!.play=nextFrame': (
        '!.stage=IF playState.number=2 THEN "LateJeeves" ELSE "PayPlay",'
        '!.action=busy,!.play=nextFrame'
    ),
}
for original, replacement in changes.items():
    assert text.count(original) == 1, original
    text = text.replace(original, replacement)
p.write_text(text)
PY

run ActionTakingOrderMC ActionTakingOrderMC 12 ActionTakingOrder-Late TakingReactionBeforeEffect
sed '/^INVARIANT TakingReactionBeforeEffect$/d' ActionTakingOrderMC.cfg > FinalBalancesOnly.cfg
run FinalBalancesOnly ActionTakingOrderMC 0 ActionTakingOrder-LateBalances
