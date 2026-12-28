# bild.sh <out prefix> : renders the temporary built model from the four cameras, then moves it into this folder
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
O=C:/Projekte/machines/renders/hd-parts/ballista4; cd /c/Projekte/machines
for v in 35,25 215,20 0,0 90,0; do d=$O/$1-${v/,/_}; MACHINES_LOOK=Hd MACHINES_STUDIO="$d,BALLISTA" MACHINES_STUDIO_LOADOUT=MULTI_LAUNCHER2 MACHINES_STUDIO_VIEW=$v timeout 110 "$G" --path game res://scenes/Studio.tscn >$d.log 2>&1; done
mv classic/built/models/red/AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2.json $O/$1.json
f(){ echo $O/$1-$2/ballista/ballista-4-context.png; }
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad/tafel6.py -- $O/$1.png 2 $(f $1 35_25) $(f $1 215_20) $(f $1 0_0) $(f $1 90_0) | tail -1; grep -h ERROR $O/$1-*.log | head -3
