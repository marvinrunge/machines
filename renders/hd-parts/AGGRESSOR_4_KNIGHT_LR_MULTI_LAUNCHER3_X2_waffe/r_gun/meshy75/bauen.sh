set -e
cd /c/Projekte/machines
M=C:/Projekte/machines/renders/hd-parts/AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2_waffe/r_gun/meshy75
S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad
run() { "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 "$@" 2>&1 | grep "RESULT\|Error\|line" || true; }
run -P tools/tripo-hd/launcher_built.py -- $M/model.glb $M/netz.glb
run -P tools/tripo-hd/reduce_piece.py -- $M/model.glb $M/gebacken.glb $M/netz.glb 2048
run -P tools/tripo-hd/launcher_built.py -- --bores $M/gebacken.glb $M/fertig.glb
run -P $S/render_angle.py -- $M/fertig.glb $M/f 215,20 35,20
