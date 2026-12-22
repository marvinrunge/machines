#!/bin/bash
# leistung.sh <n> <spacing> <distance> [look] [seconds]: n mixed HD machines in view, what a frame costs
cd /c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/rad/leistung; mkdir -p $W
S=$("/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" renders/hd-parts/rad/leistung.py $1 $2); L=${4:-Hd}
MACHINES_LOOK=$L MACHINES_MAP=fortmult,m_desert MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_SCREENSHOT=$W/$L-$1.png MACHINES_SCREENSHOT_SPAWN="$S" MACHINES_SCREENSHOT_FOCUS="800,800,55,$3,0" MACHINES_SCREENSHOT_AFTER=${6:-12} MACHINES_PERF=${5:-20} \
 timeout 150 "$G" --path game --disable-vsync --resolution 1920x1080 > $W/$L-$1.log 2>&1
echo "== $L $1"; grep "perf:" $W/$L-$1.log | tail -2 | cut -c1-330; grep -c "perf: .*fps" $W/$L-$1.log; grep -E "ERROR|Exception" $W/$L-$1.log | sort | uniq -c | head -3
