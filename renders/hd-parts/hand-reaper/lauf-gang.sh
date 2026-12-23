#!/bin/bash
# the walk: <id> <frames>
cd /c/Projekte/machines; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
O=C:/Projekte/machines/renders/hd-parts/rad/bild/hand-reaper-gang; rm -rf $O; mkdir -p $O
MACHINES_LOOK=Hd MACHINES_HD_TRIAL=C:/Projekte/machines/renders/hd-parts/probe-hand/ MACHINES_STUDIO="$O,ASSASSIN" MACHINES_STUDIO_VIEW=${3:-60,10} MACHINES_STUDIO_WALK=$1,$2 "$PY" renders/hd-parts/rad/schwer.py $O.log "$G" --path game res://scenes/Studio.tscn
grep ERROR $O.log | grep -v "leaked\|RID" | head -3; ls $O | wc -l
