# gang.sh <ID> <frames> <az,el> : the machine walking, from the trial models -> hand-overseer/tmp/gang/
R=C:/Projekte/machines/renders/hd-parts; o=$R/hand-overseer/tmp/gang; rm -rf /c/Projekte/machines/renders/hd-parts/hand-overseer/tmp/gang; mkdir -p $o; cd /c/Projekte/machines
MACHINES_LOOK=Hd MACHINES_STUDIO="$o,OVERSEER" MACHINES_STUDIO_VIEW=$3 MACHINES_STUDIO_WALK=$1,$2 MACHINES_HD_TRIAL=$R/probe-hand/ "/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" $R/rad/schwer.py $R/hand-overseer/tmp/gang.log C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe --path game res://scenes/Studio.tscn
grep ERROR $R/hand-overseer/tmp/gang.log | grep -v "leaked\|RID" | head -3; find $o -name "*.png" | wc -l
