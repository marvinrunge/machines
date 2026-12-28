#!/bin/bash
# The Commander 5 with pulse cannon and big supercharge, red. Run from the project's root.
A=C:/Projekte/machines/renders/hd-parts/supercharge-super; T=tools/tripo-hd; F="-b --factory-startup --python-exit-code 1 -P"
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
I=ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER; X=administrator-5-commander-supercharge
"$B" $F $T/mirror_middle.py -- $A/t25/lader/model.glb $A/spiegel.glb --keep ${KEEP:-left} 2>&1 | grep -E "written|Error"
"$BP" $A/zwilling.py || exit 1
"$BP" $T/fit_piece.py classic $I r_gun $A/spiegel.glb --name $X || exit 1
"$B" $F $A/streifen.py 2>&1 | grep -E "RESULT|Error"
"$B" $F $T/glow_piece.py -- classic $I r_gun --hue green --energy 3 --tint 0.12,1,0.16 --bright 0.3 --colour 0.12 --pure 2>&1 | grep -E "glows|Error"
"$B" $F $T/matt_paint.py -- classic/meshy/textures/$X 2>&1 | grep -E "rough|Error"
"$BP" $T/flat_parts.py classic/built/models/red/$I.json
"$BP" -c "import json;n=json.load(open('classic/built/models/red/$I.json'))['rig']['nodes'];print('triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
