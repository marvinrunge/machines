#!/bin/bash
# s.sh <C|A|kippC|kippA|O> <az_el>...   Studio pictures of a Hornet -> rad/bild/hand-hornet-<which>-<az_el>.png (O: Wired's own model as it is now)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; shift; T=$H/probe-hand/bild-hand-hornet-$W; I=ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING; mkdir -p $T; LK=Hd
case $W in C) cp $H/probe-hand/$I.json $T/;; A) cp $H/probe-hand/${I}_VARIANTE_A.json $T/$I.json;; O) LK=Original;; esac
cp $H/probe-hand/ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING.json $H/probe-hand/ADMINISTRATOR_2_BOSS_T_BEE_BOMB.json $T/
for v in "$@"; do o=$H/rad/bild/hand-hornet-roh-$W-$v; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=$LK MACHINES_STUDIO="$o,BOSS" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=1 MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; ls $o/* | grep context | tr '\n' ' ' | cut -c1-600; cp $o/*-3-context.png $H/rad/bild/hand-hornet-$W-$v.png 2>/dev/null || cp $o/*/*-3-context.png $H/rad/bild/hand-hornet-$W-$v.png; done
