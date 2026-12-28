#!/bin/bash
# gang.sh <id> <frames> <az,el> <name>   the walk on the spot, 720 px a frame -> rad/bild/hand-thresher-gang-<name>/
cd /c/Projekte/machines; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
H=C:/Projekte/machines/renders/hd-parts; O=$H/rad/bild/hand-thresher-gang-$4; T=$H/probe-hand/bild-hand-thresher-plasma; rm -rf $O; mkdir -p $O; cp $H/probe-hand/AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2.json $H/probe-hand/AGGRESSOR_3_ASSASSIN_LR_{PLASMA_RIFLE,AUTO_CANNON}_X2.json $T/
[ -n "$ALLEIN" ] && rm -f $T/AGGRESSOR_3*
MACHINES_LOOK=Hd MACHINES_HD_TRIAL=$T MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO="$O,ASSASSIN" MACHINES_STUDIO_VIEW=$3 MACHINES_STUDIO_WALK=$1,$2 "$PY" renders/hd-parts/rad/schwer.py $O.log "$G" --path game res://scenes/Studio.tscn
echo "$4 errors $(grep ERROR $O.log | grep -v "leaked\|RID" | wc -l) pictures $(find $O -name "*.png" | wc -l)"
