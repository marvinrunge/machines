#!/bin/bash
# posebild.sh <az_el> <phase>...   Studio pictures of the poses pose.sh wrote -> rad/bild/hand-thresher-pose-<phase>-<az_el>.png
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines; H=C:/Projekte/machines/renders/hd-parts; v=$1; shift
for p in "$@"; do o=$H/rad/bild/hand-thresher-roh-pose; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=Hd MACHINES_STUDIO="$o,ASSASSIN" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_HD_TRIAL=$H/probe-hand/bild-hand-thresher-pose/$p "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "pose $p errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; cp $o/*/*-4-context.png $H/rad/bild/hand-thresher-pose-$p-$v.png; done
