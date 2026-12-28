#!/bin/bash
# s.sh <hummel|leer|kipp> <az_el>...   Studio pictures (the bumblebee stands in the Hornet's place) -> rad/bild/hand-hummel-<which>-<az_el>.png
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; shift; T=$H/probe-hand/bild-hand-hummel-$W; [ $W = hummel ] && T=$H/probe-hand/bild-hand-hummel
for v in "$@"; do o=$H/rad/bild/hand-hummel-roh-$W-$v; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=Hd MACHINES_STUDIO="$o,BOSS" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=1 MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; cp $o/*-3-context.png $H/rad/bild/hand-hummel-$W-$v.png 2>/dev/null || cp $o/*/*-3-context.png $H/rad/bild/hand-hummel-$W-$v.png; done
