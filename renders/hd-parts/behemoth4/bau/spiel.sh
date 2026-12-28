#!/bin/bash
# spiel.sh <name> [extra env ...]: the Behemoth 4 (red) in a game on fortmult, 12 frames 0.4 s apart, from 3 s on
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/behemoth4/bau; n=$1; shift; mkdir -p $W/spiel
G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe
env MACHINES_LOOK=Hd MACHINES_MAP=fortmult,m_desert MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_SCREENSHOT=$W/spiel/$n.png \
 MACHINES_SCREENSHOT_SPAWN="CONSTRUCTOR,BEHEMOTH,4,-,6,25" MACHINES_SCREENSHOT_FOCUS="${FOCUS:-741,697,34,55,0}" MACHINES_SCREENSHOT_AFTER=3 \
 MACHINES_SCREENSHOT_FRAMES=${FRAMES:-12,0.4} "$@" timeout 115 "$G" --path game --resolution 1280x720 > $W/spiel/$n.log 2>&1
echo "exit $?"; grep ERROR $W/spiel/$n.log | grep -v "leaked\|RID" | head -5; ls $W/spiel | grep "^$n" | head -3
