#!/bin/bash
# spiel.sh: the five carriers, driving off, in a game (12 frames) -> rad/spiel/c-*.png
cd /c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/rad/spiel; mkdir -p $W
S="Red:RESOURCE_CARRIER,-,1,-,4,30;Red:RESOURCE_CARRIER,-,2,-,-6,30;Red:RESOURCE_CARRIER,-,3,-,14,24;Red:RESOURCE_CARRIER,-,4,-,-12,14;Red:RESOURCE_CARRIER,-,5,-,8,10"
MACHINES_LOOK=Hd MACHINES_MAP=fortmult,m_desert MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_SCREENSHOT=$W/c.png MACHINES_SCREENSHOT_SPAWN="${1:-$S}" MACHINES_SCREENSHOT_FOCUS="${2:-741,697,48,50,0}" \
 MACHINES_SCREENSHOT_SELECT=${3:-RESOURCE_CARRIER} MACHINES_SCREENSHOT_MOVE="${4:-737,732,3.5}" MACHINES_SCREENSHOT_AFTER=3 MACHINES_SCREENSHOT_FRAMES=8,0.6 timeout 115 "$G" --path game --resolution 1280x720 > $W/lauf.log 2>&1
grep -E "ERROR|Exception" $W/lauf.log | sort | uniq -c | head; ls $W
