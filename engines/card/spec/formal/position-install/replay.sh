#!/usr/bin/env bash
set -euo pipefail

packet=$(cd -- "$(dirname -- "$0")" && pwd)
recovery=$(cd -- "${1:?Supply the recovered spec directory}" && pwd)
jar=${2:?Supply the pinned TLC JAR}
stage=$(mktemp -d "${TMPDIR:-/tmp}/position-install.XXXXXX")
printf '%s\n' "$stage"

cp -- "$packet"/{IceSlotInstallMC.tla,IceSlotInstallMC.cfg,Shortcut.cfg} "$stage/"
while read -r digest name; do
    if [[ $name == tla2tools.jar ]]; then
        cp -- "$jar" "$stage/$name"
    else
        cp -- "$recovery/$name" "$stage/$name"
    fi
done < "$packet/inputs.sha256"
cd -- "$stage"
sha256sum --check "$packet/inputs.sha256"

tlc=(java -XX:+UseParallelGC -Xmx768m -Xss8m -cp tla2tools.jar
    tlc2.TLC -noGenerateSpecTE -workers 1 -seed 1 -fp 0)
"${tlc[@]}" -config IceSlotInstallMC.cfg IceSlotInstallMC > baseline.log 2>&1
rg 'No error has been found|states left on queue|depth of the complete' baseline.log

status=0
"${tlc[@]}" -config Shortcut.cfg IceSlotInstallMC > shortcut.log 2>&1 || status=$?
test "$status" = 12
rg 'Invariant SlotsConserved is violated|states left on queue|depth of the complete' shortcut.log
rg -q 'milestone \|-> "Pay"' shortcut.log
