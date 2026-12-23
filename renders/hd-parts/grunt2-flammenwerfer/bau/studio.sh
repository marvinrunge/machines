#!/bin/bash
# studio.sh <sheet> <columns> az,el ...   Studio pictures of the Grunt 2 flame thrower, one Godot after the other. LOOK=Overhauled for the original.
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/grunt2-flammenwerfer/bau; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
o=$1; c=$2; shift 2; L=(); K=${LOOK:-Hd}
cd /c/Projekte/machines
for v in "$@"; do d=$W/s-$K-${v/,/_}; mkdir -p $d
MACHINES_LOOK=$K MACHINES_STUDIO="$d,GRUNT" MACHINES_STUDIO_LOADOUT=L_FLAME_THROWER2 MACHINES_STUDIO_VIEW=$v timeout 115 "$G" --path game res://scenes/Studio.tscn > $d.log 2>&1
L+=($(ls $d/*/*-2-context.png 2>/dev/null | head -1)); grep -h "ERROR" $d.log | grep -v "leaked\|RID" | head -2; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S/tafel6.py -- $o $c "${L[@]}" 2>&1 | grep -i error
exit 0
