#!/bin/bash
# Both Overseers with pulse rifle and supercharge, red. Run from the project's root.
A=C:/Projekte/machines/renders/hd-parts/supercharge; T=tools/tripo-hd; F="-b --factory-startup --python-exit-code 1 -P"
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
I2=ADMINISTRATOR_2_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED; I3=ADMINISTRATOR_3_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED
"$B" $F $T/mirror_middle.py -- $A/t25/lader/model.glb $A/spiegel.glb --keep top 2>&1 | grep -E "written|Error"
"$B" $F $T/thin_parts.py -- $A/spiegel.glb $A/fertig.glb Mesh_0=1050 2>&1 | grep -E "RESULT|Error"
"$BP" $A/zwilling.py || exit 1
"$BP" $T/fit_piece.py classic $I2 r_gun $A/fertig.glb --name administrator-2-overseer-supercharge || exit 1
"$B" $F $T/glow_piece.py -- classic $I2 r_gun --hue green --energy 3 --tint 0.12,1,0.16 --bright 0.3 --colour 0.12 --pure 2>&1 | grep -E "glows|Error"
"$B" $F $T/matt_paint.py -- classic/meshy/textures/administrator-2-overseer-supercharge 2>&1 | grep -E "rough|Error"
"$BP" $T/carry_piece.py classic $I2 $I3 r_gun || exit 1
for i in $I2 $I3; do "$BP" $T/flat_parts.py classic/built/models/red/$i.json; done
