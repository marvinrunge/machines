#!/bin/bash
# The mesh and a sheet of it (t.png, the last picture is the colour map).
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; W=C:/Projekte/machines/renders/hd-parts/treachery; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
"$B" -b --factory-startup --python-exit-code 1 -P $W/netz.py 2>&1 | grep -E "RESULT|Error|line"
for v in -90,0 -40,20 0,0 40,20 90,0; do ( "$B" -b --factory-startup -P $S/render_quad.py -- $W/treachery.glb $W/t $v 2>&1 | grep Error ) & done; wait
P=""; for v in -90_0 -40_20 0_0 40_20 90_0; do P="$P $W/t-$v.png"; done
"$B" -b --factory-startup -P $S/tafel6.py -- $W/t.png 3 $P $W/karte.png 2>&1 | grep Error; true
