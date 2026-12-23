#!/bin/bash
# flug.sh [look]   a Wired run with the Hornet as hero (Game.HornetScene.cs) -> hand-hornet/flug/*.png, flug.log
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
cd /c/Projekte/machines; H=C:/Projekte/machines/renders/hd-parts; O=$H/hand-hornet/${OUT:-flug}; mkdir -p $O; rm -f $O/*.png $O/wired.json
MACHINES_WIRED=1 MACHINES_MAP=m_green,m_green MACHINES_WIRED_PROFILE=$O/wired.json MACHINES_WIRED_SCENE=$O,hornet MACHINES_LOOK=${1:-Hd} MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_HD_TRIAL=${TRIAL-$H/probe-hand/bild-hand-hornet-C} "$PY" renders/hd-parts/rad/schwer.py $O.log "$G" --path game --resolution 1600x900 --fixed-fps 30
grep "hornet:\|ERROR\|guns" $O.log | grep -v "leaked\|RID" | cut -c1-220 | head -80
