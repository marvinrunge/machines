#!/bin/bash
# s.sh <which> <LOOK> <az_el>...   Studio pictures of the Phantom -> rad/bild/hand-phantom-<which>-<az_el>.png; which: a folder probe-hand/bild-hand-phantom-<which>/ with SPY_LOCATOR_6.json (paar.py), neu = the finished one, alt = as it is now
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; cd /c/Projekte/machines
H=C:/Projekte/machines/renders/hd-parts; W=$1; L=$2; shift 2; T=$H/probe-hand/bild-hand-phantom-$W; mkdir -p $T
[ $W = neu ] && cp $H/probe-hand/SPY_LOCATOR_6.json $T/; [ -f $H/probe-hand/SPY_LOCATOR_5.json ] && cp $H/probe-hand/SPY_LOCATOR_5.json $T/
for v in "$@"; do o=$H/rad/bild/hand-phantom-roh-$W-$v; rm -rf $o; mkdir -p $o
 MACHINES_LOOK=$L MACHINES_STUDIO="$o,SPY_LOCATOR" MACHINES_STUDIO_WIRED=1 MACHINES_STUDIO_VIEW=${v/_/,} MACHINES_STUDIO_RACES=${RACES:-} MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $o.log "$G" --path game res://scenes/Studio.tscn
 echo "$W $v errors $(grep ERROR $o.log | grep -v 'leaked\|RID' | wc -l)"; cp $(find $o -name "*-6-context.png") $H/rad/bild/hand-phantom-$W-$v.png; done
