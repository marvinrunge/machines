#!/bin/bash
# studio.sh <sheet> <columns> az,el ...   Studio pictures of the Behemoth 5, one after the other (one Godot at a time). LOOK=Overhauled for the original.
# WALK=1 adds MACHINES_STUDIO_WALK=CONSTRUCTOR_5_BEHEMOTH,40
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/behemoth5/bau
o=$1; c=$2; shift 2; L=(); K=${LOOK:-Hd}
for v in "$@"; do d=$W/s-$K${TAG}-${v/,/_}; mkdir -p $d
( cd /c/Projekte/machines; export MACHINES_LOOK=$K MACHINES_STUDIO="$d,BEHEMOTH" MACHINES_STUDIO_VIEW=$v; [ -n "$WALK" ] && export MACHINES_STUDIO_WALK=CONSTRUCTOR_5_BEHEMOTH,$WALK
  timeout 115 "$G" --path game res://scenes/Studio.tscn > $d.log 2>&1 )
f=$(ls $d/behemoth/behemoth-5-context.png 2>/dev/null); [ -n "$f" ] && L+=($f)
grep -h "ERROR" $d.log | grep -v "leaked\|RID" | head -2; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $W/tafel.py -- $o $c "${L[@]}" 2>&1 | grep -i error
exit 0
