#!/usr/bin/env bash
# Reproduce the fixed admission-to-victory game using a verified recovery.
set -euo pipefail
if [[ $# -ne 2 ]]; then
    echo 'Usage: check-game.sh RECOVERED_SPEC_DIRECTORY TLC_1_8_JAR' >&2
    exit 2
fi
recovered=$(realpath -- "$1")
jar=$(realpath -- "$2")
here=$(cd -- "$(dirname -- "$0")" && pwd)
formal=$(dirname -- "$here")
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

cp -- "$jar" "$scratch/tla2tools.jar"
while read -r _ path; do
    case "$path" in
        recovery/*) src="$recovered/${path#recovery/}" ;;
        formal/*) src="$formal/${path#formal/}" ;;
        tool/tla2tools.jar) continue ;;
        *) echo "Unexpected manifest input: $path" >&2; exit 2 ;;
    esac
    cp -- "$src" "$scratch/${path##*/}"
done < "$here/game-inputs.sha256"
cd -- "$scratch"
sed -E 's|  .*/|  |' "$here/game-inputs.sha256" | sha256sum --check --quiet
exec_java=(java -XX:+UseParallelGC -Xmx1g -cp tla2tools.jar tlc2.TLC)
"${exec_java[@]}" -noGenerateSpecTE -workers 2 -seed 1 -fp 0 -config RemoteVictoryMC.cfg RemoteVictoryMC
