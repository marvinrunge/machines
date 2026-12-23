#!/bin/bash
# close pictures of the weapon in the studio: c.png
W=C:/Projekte/machines/renders/hd-parts/treachery; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
G="/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; cd /c/Projekte/machines
for v in 0,0 335,15 30,15; do ( MACHINES_LOOK=Hd MACHINES_STUDIO="$W/e-${v/,/_},COMMANDER" MACHINES_STUDIO_LOADOUT=R_TREACHERY MACHINES_STUDIO_VIEW=$v timeout 90 "$G" --path game res://scenes/Studio.tscn > $W/e-${v/,/_}.log 2>&1 ) & done; wait
grep -A2 ERROR $W/e-*.log | cut -c1-400
i=0; for v in 0_0 335_15 30_15; do i=$((i+1)); "$B" -b --factory-startup -P $S/crop.py -- $W/e-$v/commander/commander-4-context.png $W/c$i.png 270 600 720 1120 2>&1 | grep Error; done
"$B" -b --factory-startup -P $S/tafel6.py -- $W/c.png 3 $W/c1.png $W/c2.png $W/c3.png 2>&1 | grep Error; true
