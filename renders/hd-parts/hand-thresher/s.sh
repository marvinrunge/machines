#!/bin/bash
# s.sh <plasma|kanone> <LOOK> <az_el>...   Studio pictures of the Thresher alone -> rad/bild/hand-thresher-<plasma|kanone>-<LOOK>-<az_el>.png, races beside them with RACES=1
# The Studio takes whole types; a models list of its own cannot be given, so all Reapers are photographed and only level 4 is kept.
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; L=$2; shift 2; T=$H/probe-hand/bild-hand-thresher-$W; mkdir -p $T; N=PLASMA_RIFLE; [ $W = kanone ] && N=AUTO_CANNON
cp $H/probe-hand/AGGRESSOR_4_ASSASSIN_LR_${N}_X2.json $T/AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2.json; cp $H/probe-hand/AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json $T/
one() { local v=$1 o=$H/rad/bild/hand-thresher-roh-$W-$L-$1; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=$L MACHINES_STUDIO="$o,ASSASSIN" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; cp $o/*/*-4-context.png $H/rad/bild/hand-thresher-$W-$L-$v.png; }
one $1; shift; while [ -n "$1" ]; do one $1 & [ -n "$2" ] && { one $2 & shift; }; wait; shift; done
