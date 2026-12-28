#!/bin/bash
# studio.sh <out.png> <views...>: the Commander 4 in the studio from those directions, side by side
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/commander4/neu; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
G="/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; o=$1; shift; L=""
for v in "$@"; do MACHINES_LOOK=${LOOK:-Hd} MACHINES_STUDIO="$W/st-${v/,/_},COMMANDER" MACHINES_STUDIO_LOADOUT=MULTI_LAUNCHER5_X2 MACHINES_STUDIO_VIEW=$v timeout 90 "$G" --path game res://scenes/Studio.tscn 2>&1 | grep -c ERROR; L="$L $W/st-${v/,/_}/commander/commander-4-context.png"; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S/tafel6.py -- $o ${COLS:-2} $L 2>&1 | grep Error; true
