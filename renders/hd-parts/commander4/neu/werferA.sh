#!/bin/bash
# Launcher A: lean mesh, Meshy's paint baked on it, a sheet (gA2.png)
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/commander4/neu
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
r(){ "$B" -b --factory-startup --python-exit-code 1 "$@" 2>&1 | grep -E "RESULT|Error|line"; }
r -P $W/werferA_netz.py -- $W/wA-netz.glb ${1:-780} && r -P tools/tripo-hd/reduce_piece.py -- $W/werferA75/model.glb $W/wA-back.glb $W/wA-netz.glb 2048
[ -f $W/werferA_farbe.py ] && r -P $W/werferA_farbe.py; F=$W/wA-back.glb; [ -f $W/wA-farbe.glb ] && F=$W/wA-farbe.glb
"$B" -b --factory-startup -P $W/weiss.py -- $W/wA-netz.glb $W/gA-n.glb >/dev/null 2>&1
"$B" -b --factory-startup -P $S/render_quad.py -- $F $W/wAf 0,0 45,20 135,20 >/dev/null 2>&1 &
"$B" -b --factory-startup -P $S/render_quad.py -- $W/gA-n.glb $W/gAn 0,0 45,20 135,20 >/dev/null 2>&1 & wait
"$B" -b --factory-startup -P $S/tafel6.py -- $W/gA2.png 3 $W/gAn-{0_0,45_20,135_20}.png $W/wAf-{0_0,45_20,135_20}.png 2>&1 | grep Error; true
