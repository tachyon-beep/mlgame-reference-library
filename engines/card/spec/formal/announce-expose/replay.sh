#!/usr/bin/env bash
set -euo pipefail

packet=$(cd -- "$(dirname -- "$0")" && pwd)
recovery=${1:?Supply the recovered spec directory}
jar=${2:?Supply the pinned TLC 1.8.0 JAR}
stage=$(mktemp -d "${TMPDIR:-/tmp}/drive-by-replay.XXXXXX")
printf '%s\n' "$stage"

cp -- "$packet"/DriveByMC.{tla,cfg} "$stage/"
cp -- "$recovery"/{Section1,Section1Setup,Section1Static}.tla "$stage/"
cp -- "$jar" "$stage/tla2tools.jar"
cd -- "$stage"
sha256sum --check <<'HASHES'
795aaf0d2faca69068e26a1a3d7b5c00a2b58d327fbd2ab55cd8db6e26890d12  Section1.tla
5c4b5b55b3ec9e7d78a6efa300a81f33f211f4b9762fa5bd9ee7a1bbe263b3f4  Section1Setup.tla
a83d5d36e068469c055733a563fba909e613787e697a853c7fbd564d8c1645ed  Section1Static.tla
fdffef247f563ef6edbfd44958d2a82db79e7564e07cb673262d896353fa6713  tla2tools.jar
HASHES
# Parenthesize the recovered UNION before set difference for the newer parser.
sed -i 's/UNION {Children(t, i) : i \\in frontier} \\ visited/(UNION {Children(t, i) : i \\in frontier}) \\ visited/' Section1.tla
sha256sum --check <<'HASHES'
f1f45a1ff186d18640b3fd12cd1c15a9a731a168ed38b109fbe0e8853ad39b7d  Section1.tla
HASHES

tlc=(java -XX:+UseParallelGC -Xmx768m -Xss8m -cp tla2tools.jar
    tlc2.TLC -noGenerateSpecTE -workers 1 -seed 1 -fp 0 -config DriveByMC.cfg DriveByMC)
"${tlc[@]}" > baseline.log 2>&1
rg 'No error has been found|states left on queue|depth of the complete' baseline.log

check_control() {
    local name=$1 invariant=$2 status=0
    "${tlc[@]}" > "$name.log" 2>&1 || status=$?
    test "$status" = 12
    rg "Invariant $invariant is violated|states left on queue|depth of the complete" "$name.log"
}

cp Section1.tla Section1.baseline
sed -i '/!.event = "AnnounceTargets"]/i\                       !.reveals = @ \\cup {[object |-> i, loc |-> s.obj[i].loc, viewers |-> Players, ability |-> c.ability] : i \\in c.announcements[1]},' Section1.tla
sha256sum Section1.tla
check_control early-disclosure Audience

cp Section1.baseline Section1.tla
sed -i '/!.event = "AnnounceTargets"]/i\                       !.obj[Least(c.announcements[1])].loc.position = 3 - @,' Section1.tla
sha256sum Section1.tla
check_control moved-at-announcement AnnouncementFrame

cp Section1.baseline Section1.tla
sed -i 's/trash == \/\\ frame.stage = "Exposed"/trash == \/\\ TRUE/' DriveByMC.tla
sha256sum DriveByMC.tla
check_control trash-after-prevention Outcome
