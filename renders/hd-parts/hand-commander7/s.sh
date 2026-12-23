#!/bin/bash
# s.sh <haupt|leer|paar|w-...> <az_el,...>   Studio pictures of the Commander 7 -> rad/bild/hand-commander7-<set>-<az_el>.png (it borrows the Marshal's place in the Studio's list)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; I=ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2; T=$H/probe-hand/bild-hand-commander7-$W; mkdir -p $T
case $W in haupt) S=$H/probe-hand/ADMINISTRATOR_7_COMMANDER.json;; *) S=$H/hand-commander7/log/$W.json;; esac
cp $S $T/$I.json
one() { local v=$1 o=$H/rad/bild/hand-commander7-roh-$W-$1; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=Hd MACHINES_STUDIO="$o,COMMANDER" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; cp $o/*/*-6-context.png $H/rad/bild/hand-commander7-$W-$v.png; [ -z "$RACES" ] || cp $o/*/*-6-races.png $H/rad/bild/hand-commander7-roh-rassen.png; rm -rf $o; }
for v in ${2//,/ }; do one $v & done; wait
