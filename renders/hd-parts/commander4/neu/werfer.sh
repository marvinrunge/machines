#!/bin/bash
# The launcher's clean mesh, Meshy's paint baked on it, bores blackened, and a sheet of it (x9.png).
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/commander4/neu
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
r(){ "$B" -b --factory-startup --python-exit-code 1 "$@" 2>&1 | grep -E "RESULT|Error|line"; }
r -P $W/werfer_netz.py -- $W/w-netz.glb && r -P tools/tripo-hd/reduce_piece.py -- $W/werfer75c/model.glb $W/w-back.glb $W/w-netz.glb 2048 && r -P $W/werfer_netz.py -- --bores $W/w-back.glb $W/w-fertig.glb
"$B" -b --factory-startup -P $W/weiss.py -- $W/w-netz.glb $W/g-n.glb >/dev/null 2>&1
"$B" -b --factory-startup -P $S/render_quad.py -- $W/w-fertig.glb $W/wf 0,0 35,20 90,0 215,20 >/dev/null 2>&1 &
"$B" -b --factory-startup -P $S/render_quad.py -- $W/g-n.glb $W/gn 0,0 35,20 90,0 215,20 >/dev/null 2>&1 & wait
"$B" -b --factory-startup -P $S/tafel6.py -- $W/x9.png 4 $W/wf-{0_0,35_20,90_0,215_20}.png $W/gn-{0_0,35_20,90_0,215_20}.png 2>&1 | grep Error; true
