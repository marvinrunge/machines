#!/bin/bash
# studio.sh <sheet> <columns> az,el ...   Studio pictures of the Boss 2, all at once (FIRST=1: one after the other, for new textures)
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/boss2; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
o=$1; c=$2; shift 2; L=(); K=${LOOK:-Hd}
for v in "$@"; do d=$W/s-$K-${v/,/_}; mkdir -p $d; L+=($d/boss/boss-2-context.png)
MACHINES_LOOK=$K MACHINES_STUDIO="$d,BOSS" MACHINES_STUDIO_LOADOUT=T_BEE_BOMB MACHINES_STUDIO_VIEW=$v timeout 115 "$G" --path game res://scenes/Studio.tscn > $d.log 2>&1 &
[ -n "$FIRST" ] && wait; done; wait
for v in "$@"; do grep -h "ERROR" $W/s-$K-${v/,/_}.log | grep -v "leaked\|RID" | head -2; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S/tafel6.py -- $o $c "${L[@]}" 2>&1 | grep -i error
exit 0
