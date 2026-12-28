#!/bin/bash
# s.sh <LOOK> <name> <az_el>...   Studio pictures -> rad/bild/hand-gorilla-<name>-<az_el>.png; T=<trial folder> (default: the hand-built one), RACES=1 for all races, two at once
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; L=$1; N=$2; shift 2; ID=AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7
if [ -z "$T" ]; then T=$H/probe-hand/bild-hand-gorilla-0; mkdir -p $T; cp $H/probe-hand/$ID.json $T/; fi
one() { local v=$1 o=$H/rad/bild/hand-gorilla-roh-$N-$1; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=$L MACHINES_STUDIO="$o,NINJA" MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$N $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; cp $(ls $o/*/*-5-context.png | grep -v "blue\|green\|yellow" | head -1) $H/rad/bild/hand-gorilla-$N-$v.png; }
one $1; shift; while [ -n "$1" ]; do one $1 & [ -n "$2" ] && { one $2 & shift; }; wait; shift; done
