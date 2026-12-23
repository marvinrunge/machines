R=C:/Projekte/machines; Q=$R/renders/hd-parts/pulskanone; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad; G="/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
"$B" -b --factory-startup --python-exit-code 1 -P $Q/kern.py 2>&1 | grep -E "RESULT|Error|line"
for V in 335,12 305,20 290,-12; do MACHINES_LOOK=Hd MACHINES_STUDIO="$Q/Hd-${V/,/_},COMMANDER" MACHINES_STUDIO_LOADOUT=PULSE_CANNON_X2 MACHINES_STUDIO_VIEW=$V timeout 60 "$G" --path game res://scenes/Studio.tscn 2>&1 | grep -c ERROR; done
"$B" -b --factory-startup -P $S/tafel6.py -- $Q/pruef.png 3 $Q/Hd-{335_12,305_20,290_-12}/commander/commander-5-context.png 2>&1 | grep Error
