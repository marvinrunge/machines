#!/bin/bash
# leistung_lack.sh <label> <trial folder>: 100 Commander 5 in view, what a frame costs; one run at a time
cd /c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/rad/leistung; mkdir -p $W
S=$("/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" -c "print(';'.join(f'{(\"Red\",\"Blue\",\"Green\",\"Yellow\")[i%4]}:ADMINISTRATOR,COMMANDER,5,LR_PULSE_CANNON_X2,{(i%12-6)*9},{i//12*9-28}' for i in range(100)))")
MACHINES_HD_TRIAL=$2 MACHINES_LOOK=Hd MACHINES_MAP=fortmult,m_desert MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_SCREENSHOT=$W/lack-$1.png MACHINES_SCREENSHOT_SPAWN="$S" MACHINES_SCREENSHOT_FOCUS="800,800,55,110,0" MACHINES_SCREENSHOT_AFTER=12 MACHINES_PERF=12 \
 timeout 100 "$G" --path game --disable-vsync --resolution 1920x1080 > $W/lack-$1.log 2>&1
echo "== $1 exit $?"; grep "perf:" $W/lack-$1.log | tail -2 | cut -c1-330; grep -E "ERROR|Exception" $W/lack-$1.log | sort | uniq -c | head -4
