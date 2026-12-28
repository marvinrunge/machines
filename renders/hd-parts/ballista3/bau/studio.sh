#!/bin/bash
# studio.sh <look> <loadout> <prefix> <views az_el ...>: one Godot after the other, keeps the context picture as <prefix>-<az_el>.png
cd /c/Projekte/machines
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/ballista3/bau
L=$1; O=$2; P=$3; shift 3
for v in "$@"; do
 MACHINES_LOOK=$L MACHINES_STUDIO="$W/tmp-$P-$v,BALLISTA" MACHINES_STUDIO_LOADOUT=$O MACHINES_STUDIO_VIEW=${v/_/,} timeout 115 "$G" --path game res://scenes/Studio.tscn > $W/tmp-$P.log 2>&1
 grep ERROR $W/tmp-$P.log | grep -v "leaked\|RID" | head -3
 cp $W/tmp-$P-$v/ballista/ballista-3-context.png $W/$P-$v.png; rm -rf "$W/tmp-$P-$v"
done
