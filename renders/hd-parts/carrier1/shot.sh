#!/bin/bash
# shot.sh <folder> <prefix> <look> <n> : cameras of carrier n, two at a time (FOUR=1: only the four sheet cameras)
cd /c/Projekte/machines
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
D=C:/Projekte/machines/renders/hd-parts/$1
one(){ MACHINES_LOOK=$3 MACHINES_STUDIO="$D/$2-$5_$6,${TYPE:-RESOURCE_CARRIER}" MACHINES_STUDIO_LOADOUT=CARRIER_$4 MACHINES_STUDIO_VIEW=$5,$6 timeout 110 "$G" --path game res://scenes/Studio.tscn > "$D/$2-$5_$6.log" 2>&1; }
one "$1" "$2" "$3" "$4" 35 25 & one "$1" "$2" "$3" "$4" 0 0 & wait
one "$1" "$2" "$3" "$4" 90 0 & one "$1" "$2" "$3" "$4" 215 20 & wait
[ -n "$FOUR" ] || { one "$1" "$2" "$3" "$4" 180 0 & one "$1" "$2" "$3" "$4" 0 85 & wait; }
