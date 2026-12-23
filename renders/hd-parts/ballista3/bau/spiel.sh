#!/bin/bash
# spiel.sh <look> <loadout> <out prefix>: the Ballista 3 in a game against a Grunt 3 (fires?), 12 frames
cd /c/Projekte/machines
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
W=C:/Projekte/machines/renders/hd-parts/ballista3/bau
MACHINES_LOOK=$1 MACHINES_MAP=fortmult,m_desert MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_SCREENSHOT=$W/$3.png \
MACHINES_SCREENSHOT_SPAWN="AGGRESSOR,BALLISTA,3,$2,6,25;Blue:AGGRESSOR,GRUNT,3,-,-19,6" MACHINES_SCREENSHOT_FOCUS="741,697,34,55,0" \
MACHINES_SCREENSHOT_AFTER=${AFTER:-3} MACHINES_SCREENSHOT_FRAMES=12,0.4 timeout 115 "$G" --path game --resolution 1280x720 > $W/$3.log 2>&1
grep -E "ERROR|Exception" $W/$3.log | grep -v "leaked\|RID" | head -5
ls $W/$3* | head -20
