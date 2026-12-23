#!/bin/bash
# spiel.sh   a Wired run of the automatic mounts' scene (Game.AutoGunScene.cs) with the bumblebee's trial model -> hand-hummel/spiel/boss4-*.png, spiel.log
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; G=C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
cd /c/Projekte/machines; H=C:/Projekte/machines/renders/hd-parts; O=$H/hand-hummel/spiel; mkdir -p $O; rm -f $O/*; T=$H/probe-hand/bild-hand-hummel-spiel; mkdir -p $T; cp $H/probe-hand/ADMINISTRATOR_4_BOSS.json $T/
MACHINES_WIRED=1 MACHINES_MAP=m_green,m_green MACHINES_WIRED_PROFILE=$O/wired.json MACHINES_WIRED_SCENE=$O,autoguns MACHINES_LOOK=Hd MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_HD_TRIAL=$T "$PY" renders/hd-parts/rad/schwer.py $H/hand-hummel/log/spiel.log "$G" --path game --resolution 1600x900 --fixed-fps 30
grep "boss4\|ERROR" $H/hand-hummel/log/spiel.log | grep -v "leaked\|RID\|MAX_MESH" | cut -c1-260 | head -40; rm -f $O/commander7* $O/manta7*
