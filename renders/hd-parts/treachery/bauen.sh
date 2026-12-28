#!/bin/bash
# The Commander 4 with launcher and Treachery, red. Run from the project's root, after netz.sh.
W=C:/Projekte/machines/renders/hd-parts/treachery; T=tools/tripo-hd; F="-b --factory-startup --python-exit-code 1 -P"
I=ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY; J=classic/built/models/red/$I.json; X=administrator-4-commander-treachery
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$BP" $W/bauen.py copy || exit 1
"$BP" $T/fit_piece.py classic $I r_gun $W/treachery.glb --name $X --turn 90 || exit 1
"$BP" $W/bauen.py size || exit 1
"$B" $F $T/glow_piece.py -- classic $I r_gun --hue red --energy ${GLOW:-2.2} --tint 1,0.035,0.025 --bright 0.16 --colour 0.12 --pure 2>&1 | grep -E "glows|Error"
"$B" $F $T/matt_paint.py -- classic/meshy/textures/$X 2>&1 | grep -E "rough|Error"
"$B" $F $T/pod_flaps.py -- $J $J --bottom -2.3 --lean 2>&1 | grep -E "flap|Error"
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print('triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
