#!/bin/bash
# studio.sh <out.png> <views...>: the Behemoth 4 in the studio from those directions, side by side (LOOK=Overhauled for the original, COLS=n).
# One Godot after the other (other agents build on this computer too).
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/behemoth4/bau
G="/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; o=$1; shift; L=""; K=${LOOK:-Hd}
for v in "$@"; do d=$W/st-$K-${v/,/_}; MACHINES_LOOK=$K MACHINES_STUDIO="$d,BEHEMOTH" MACHINES_STUDIO_LOADOUT=CONSTRUCTOR_4 MACHINES_STUDIO_VIEW=$v timeout 115 "$G" --path game res://scenes/Studio.tscn > $d.log 2>&1
  echo "$v errors: $(grep ERROR $d.log | grep -v 'leaked\|RID' | head -3)"; L="$L $d/behemoth/behemoth-4-context.png"; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $W/tafel.py -- $o ${COLS:-2} $L 2>&1 | grep Error; true
