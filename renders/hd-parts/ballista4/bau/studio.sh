#!/bin/bash
# studio.sh <sheet.png> az,el ...   Studio pictures of the Ballista 4 (LOOK=Hd|Overhauled, prefix P), one Godot at a time
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/ballista4/bau
o=$1; shift; L=(); K=${LOOK:-Hd}; P=${P:-s}
cd /c/Projekte/machines
for v in "$@"; do d=$W/$P-$K-${v/,/_}; rm -rf $d; mkdir -p $d
MACHINES_LOOK=$K MACHINES_STUDIO="$d,BALLISTA" MACHINES_STUDIO_LOADOUT=MULTI_LAUNCHER2 MACHINES_STUDIO_VIEW=$v $EXTRA timeout 115 "$G" --path game res://scenes/Studio.tscn > $d.log 2>&1
grep -h "ERROR" $d.log | grep -v "leaked\|RID" | head -3; L+=($(find $d -name "ballista-4-context.png" | head -1)); done
echo "${L[@]}"
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $W/tafel.py -- $o "${L[@]}" 2>&1 | grep -i error
exit 0
