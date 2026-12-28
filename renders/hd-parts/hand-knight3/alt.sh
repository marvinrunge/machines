#!/bin/bash
# alt.sh: pictures of the original and the present Knight 3, both loadouts, for the comparison -> rad/bild/hand-knight3-<orig|jetzt>-<a bolter|b plasma>-<view>.png
cd /c/Projekte/machines; H=renders/hd-parts; Z=$H/probe-hand; W=C:/Projekte/machines/$H; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
A=AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2; B=AGGRESSOR_3_KNIGHT_LR_PLASMA_CANNON1_X2
one() { # name, source json, view
 local t=$Z/bild-knight3-$1 o=$W/rad/bild/t-hand-knight3-$1-$3; mkdir -p $t; cp $2 $t/$A.json
 MACHINES_LOOK=Hd MACHINES_STUDIO="$o,KNIGHT" MACHINES_STUDIO_VIEW=${3/_/,} MACHINES_HD_TRIAL=C:/Projekte/machines/$t/ "$PY" $H/rad/schwer.py $o.log $G --path game res://scenes/Studio.tscn
 cp $o/*/*-3-context.png $W/rad/bild/hand-knight3-$1-$3.png 2>/dev/null || cp $(ls $o/*/*3-context.png | head -1) $W/rad/bild/hand-knight3-$1-$3.png; rm -rf $o $o.log; echo $1 $3; }
for v in 0_5 ${1:-}; do
 one orig-b classic/models/red/$B.json $v; one jetzt-a classic/built/models/red/$A.json $v; one jetzt-b classic/built/models/red/$B.json $v
 [ -f $W/rad/bild/hand-knights45-orig-3-$v.png ] && cp $W/rad/bild/hand-knights45-orig-3-$v.png $W/rad/bild/hand-knight3-orig-a-$v.png
done
