#!/bin/bash
# sehen.sh <TYPE,TYPE> <prefix of old pictures> <out> [shown ID=other ID]...: every level of a type, old beside new (from probe-modelle), front and back -> rad/bild/<out>.png
# shown=other: another loadout put in the shown one's place, in a trial folder of its own; then only the new pictures count
cd /c/Projekte/machines/renders/hd-parts/rad; H=C:/Projekte/machines/renders/hd-parts; T=$1; V=$2; O=$3; shift 3; X=$H/probe-modelle
if [ -n "$1" ]; then X=$H/rad/fremd/probe-$O; mkdir -p $X; cp $H/probe-modelle/*.json $X/; for w in "$@"; do cp $H/probe-modelle/${w#*=}.json $X/${w%%=*}.json; done; fi
RACES=1 MACHINES_HD_TRIAL=$X bash studio.sh $T n$O Hd 35_25 215_20 > /dev/null; echo "$O errors $(cat bild/t-n$O-*.log | grep -v "leaked\|RID" | grep -c ERROR)"
P=$H/rad/bild; L=(); for f in bild/n$O-*-35_25.png; do n=$(basename $f -35_25.png); n=${n##*-}; [ "$V" != - ] && [ -f bild/$V-$n-35_25.png ] && L+=($P/$V-$n-35_25.png); L+=($P/n$O-$n-35_25.png $P/n$O-$n-215_20.png); done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P kacheln.py -- $P/$O.png $([ "$V" = - ] && echo 4 || echo 3) 760 "${L[@]}" 2>&1 | grep Error; exit 0
