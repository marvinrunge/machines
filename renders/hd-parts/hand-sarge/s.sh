#!/bin/bash
# s.sh <haupt|vor|jetzt> <LOOK> <az_el>...   Studio pictures of levels 3, 4 and 5 -> rad/bild/hand-sarge-<set>-<level>-<az_el>.png (jetzt: the present models); the races with RACES=1
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; L=$2; shift 2; T=$H/probe-hand/bild-hand-sarge-$W; mkdir -p $T; S=""; [ $W = vor ] && S=_VORSTUFE
[ $W = haupt -o $W = vor ] && for n in 4 5; do I=AGGRESSOR_${n}_GRUNT_LR_HEAVY_BOLTER1_X2; cp $H/probe-hand/$I$S.json $T/$I.json 2>/dev/null; done; [ "${W:0:4}" = paar -o "${W:0:4}" = dreh ] || cp $H/probe-hand/AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2.json $T/
one() { local v=$1 o=$H/rad/bild/hand-sarge-roh-$W-$1; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=$L MACHINES_STUDIO="$o,GRUNT" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; for n in 3 4 5; do cp $o/*/*-$n-context.png $H/rad/bild/hand-sarge-$W-$n-$v.png; done; }
one $1; shift; while [ -n "$1" ]; do one $1 & [ -n "$2" ] && { one $2 & shift; }; wait; shift; done
