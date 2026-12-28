#!/bin/bash
# spielprobe.sh: the repainted machines of all four races standing in a real match -> rad/leistung/spielprobe.png
cd /c/Projekte/machines; G=/c/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe; W=C:/Projekte/machines/renders/hd-parts/rad/leistung
S=$("/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" -c "
M=['RESOURCE_CARRIER,-,%d,-'%i for i in (1,2,3,4,5)]+['APC,-,2,-','APC,-,4,-','APC,-,5,-','GEO_LOCATOR,-,2,-','SPY_LOCATOR,-,3,-','SPY_LOCATOR,-,5,-','TECHNICIAN,LAB_TECH,2,-','TECHNICIAN,TECH_BOY,3,-','TECHNICIAN,BRAIN_BOX,5,-']
print(';'.join(f'{r}:{m},{(i-6.5)*15:.0f},{(k-1.5)*17:.0f}' for k,r in enumerate(('Red','Blue','Green','Yellow')) for i,m in enumerate(M)))")
MACHINES_LOOK=Hd MACHINES_MAP=fortmult,m_desert MACHINES_CLOCK=noon MACHINES_WEATHER=0 MACHINES_SCREENSHOT=$W/spielprobe.png MACHINES_SCREENSHOT_SPAWN="$S" MACHINES_SCREENSHOT_FOCUS="800,800,50,85,0" MACHINES_SCREENSHOT_AFTER=6 \
 timeout 100 "$G" --path game --resolution 1920x1080 > $W/spielprobe.log 2>&1; echo "exit $?"; grep -E "ERROR|Exception" $W/spielprobe.log | sort | uniq -c | sort -rn | head -5
