#!/bin/bash
# studio.sh <out.png> <views...>, env LOOK, COLS, L (loadout); two pictures at a time
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/commander4/super; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
G="/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; o=$1; shift; P=""; K=${LOOK:-Hd}; i=0
for v in "$@"; do ( MACHINES_LOOK=$K MACHINES_STUDIO="$W/$K-${v/,/_},COMMANDER" MACHINES_STUDIO_LOADOUT=${L:-MULTI_LAUNCHER5_R_SUPERCHARGE} MACHINES_STUDIO_VIEW=$v timeout 90 "$G" --path game res://scenes/Studio.tscn 2>&1 | grep -c ERROR ) & P="$P $W/$K-${v/,/_}/commander/commander-4-context.png"; i=$((i+1)); [ $((i%3)) = 0 ] && wait; done; wait
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S/tafel6.py -- $o ${COLS:-3} $P 2>&1 | grep Error; true
