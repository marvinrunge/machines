#!/bin/bash
# studio.sh <Hd|Original> <out name> <az_el> <trial folder or -> [walk id,frames]   one Studio run of the Reaper family -> rad/bild/<out>-<az_el>/ (pictures: */*-context.png)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; o=$H/rad/bild/$2-roh-$3; rm -rf $o; mkdir -p $o; [ "$4" != - ] && export MACHINES_HD_TRIAL=$4; [ -n "$5" ] && export MACHINES_STUDIO_WALK=$5
MACHINES_LOOK=$1 MACHINES_STUDIO="$o,ASSASSIN" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${3/_/,} MACHINES_STUDIO_RACES=${RACES:-} "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
echo "$2 $3 errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l) pictures $(find $o -name '*.png' | wc -l)"
[ -z "$5" ] && for f in $o/*/*-context.png; do b=$(basename $f -context.png); cp $f $H/rad/bild/$2-${b##*-}-$3.png; done
