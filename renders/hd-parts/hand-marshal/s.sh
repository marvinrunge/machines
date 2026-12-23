#!/bin/bash
# s.sh <haupt|leer|alt|c5|paar> <az_el,az_el...>   Studio pictures -> rad/bild/hand-marshal-<set>-<az_el>.png; races beside them with RACES=1. alt: the present model, c5: the hand-built Commander 5
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; I=ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2; T=$H/probe-hand/bild-hand-marshal-$W; mkdir -p $T; N=6
case $W in haupt) cp $H/probe-hand/$I.json $T/$I.json;; leer) cp $H/hand-marshal/log/leer.json $T/$I.json;; w-*|r-*) cp $H/hand-marshal/log/$W.json $T/$I.json;; dreh) cp $H/hand-marshal/log/dreh.json $T/$I.json;; paar) cp $H/hand-marshal/log/paar.json $T/$I.json;; c5) N=5; cp $H/probe-hand/ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2.json $T/;; esac
one() { local v=$1 o=$H/rad/bild/hand-marshal-roh-$W-$1; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=${LOOK:-Hd} MACHINES_STUDIO="$o,COMMANDER" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; cp $o/*/*-$N-context.png $H/rad/bild/hand-marshal-$W-$v.png; }
for v in ${2//,/ }; do one $v & done; wait
