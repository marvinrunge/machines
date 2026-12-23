#!/bin/bash
# studio pictures of the Boss: studio.sh <LIGHT|METAL> <out sheet> az,el ...
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/boss; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad; K=$1; OUT=$2; shift 2; L=""; first=1
for v in "$@"; do d=$W/hd-$K-${v/,/_}; mkdir -p $d; ( MACHINES_LOOK=Hd MACHINES_STUDIO="$d,BOSS" MACHINES_STUDIO_LOADOUT=T_WASP_${K}_STING MACHINES_STUDIO_VIEW=$v timeout 100 "$G" --path game res://scenes/Studio.tscn > $d.log 2>&1; echo "$v errors $(grep -c ERROR $d.log)" ) & [ $first = 1 ] && { wait; first=0; }; L="$L $d/boss/boss-1-context.png"; done; wait
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S/tafel6.py -- $W/$OUT 3 $L 2>&1 | grep -i error
