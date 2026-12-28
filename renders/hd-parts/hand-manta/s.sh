#!/bin/bash
# s.sh <haupt|leer|waffen2|...> <az_el,az_el...> [frames]   Studio pictures -> rad/bild/hand-manta-<set>-<az_el>.png; races with RACES=1; with frames the walk on the spot -> rad/bild/hand-manta-roh-gang-<az_el>/
# The Studio lists only machines of the game's own lists: the Manta stands in the Gorilla's place (trial folder), which is of no other use here.
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; I=AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7; T=$H/probe-hand/bild-hand-manta-$W; mkdir -p $T
if [ $W = haupt ]; then cp $H/probe-hand/AGGRESSOR_7_MANTA.json $T/$I.json; else cp $H/hand-manta/log/$W.json $T/$I.json; fi
one() { local v=$1 o=$H/rad/bild/hand-manta-roh-$W-$1; [ -n "$2" ] && o=$H/rad/bild/hand-manta-roh-gang-$1; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=${LOOK:-Hd} MACHINES_STUDIO="$o,NINJA" MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_STUDIO_WALK=${2:+$I,$2} MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l) pictures $(find $o -name '*.png' | wc -l)"; [ -n "$2" ] || cp $o/*/*-5-context.png $H/rad/bild/hand-manta-$W${RACES:+-rassen}-$v.png; }
for v in ${2//,/ }; do one $v $3 & done; wait
