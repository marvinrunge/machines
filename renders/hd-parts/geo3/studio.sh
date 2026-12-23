#!/bin/bash
# studio.sh <folder> <look> <TYPE> <level> <prefix> <views az_el ...>: one Studio picture per view as <folder>/<prefix>-<az_el>.png
cd /c/Projekte/machines
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/$1; L=$2; T=$3; N=$4; P=$5; shift 5
for v in "$@"; do
 D="$W/tmp-$P-$v"
 MACHINES_LOOK=$L MACHINES_STUDIO="$D,$T" MACHINES_STUDIO_VIEW=${v/_/,} timeout 110 "$G" --path game res://scenes/Studio.tscn > $W/tmp-$P.log 2>&1
 grep ERROR $W/tmp-$P.log | head -3
 f=$(ls $D/*/*-$N-context.png 2>/dev/null | head -1)
 [ -z "$f" ] && { echo "none $v"; ls -R "$D" | head -20; tail -3 $W/tmp-$P.log; continue; }
 cp "$f" $W/$P-$v.png; cp $D/*/*-$N-parts.json $W/$P-parts.json; rm -rf "$D"
done
