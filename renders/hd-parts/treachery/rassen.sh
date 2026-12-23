#!/bin/bash
# races.png: the four races from the front and the back; the first run alone writes the textures' cache
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/treachery; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
G="/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
for v in 335,15 215,20; do MACHINES_LOOK=Hd MACHINES_STUDIO="$W/r-${v/,/_},COMMANDER" MACHINES_STUDIO_RACES=1 MACHINES_STUDIO_LOADOUT=R_TREACHERY MACHINES_STUDIO_VIEW=$v timeout 110 "$G" --path game res://scenes/Studio.tscn > $W/r-${v/,/_}.log 2>&1; grep -c ERROR $W/r-${v/,/_}.log; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S/tafel6.py -- $W/races.png 1 $W/r-335_15/commander/commander-4-races.png $W/r-215_20/commander/commander-4-races.png 2>&1 | grep Error; true
