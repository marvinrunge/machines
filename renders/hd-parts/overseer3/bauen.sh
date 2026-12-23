#!/bin/bash
# The Overseer 3 (pulse rifles) from its pieces, red. Run from the project's root.
O=C:/Projekte/machines/renders/hd-parts/overseer3; T=tools/tripo-hd; ID=ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
F="-b --factory-startup --python-exit-code 1 -P"
"$B" $F $T/thin_parts.py -- $O/hull/teile.glb $O/hull/fertig.glb body=2150 head=430 2>&1 | grep -E "RESULT|Error"
"$B" $F $T/thin_parts.py -- $O/bein/teile.glb $O/bein/fertig.glb l3_thigh=100 l3_shin=210 l3_toe=130 2>&1 | grep -E "RESULT|Error"
rm -f classic/built/models/red/$ID.json
"$BP" $T/fit_piece.py classic $ID dish $O/schale/hip.glb --name administrator-3-overseer-dish $DISH || exit 1
"$BP" $T/fit_piece.py classic $ID top $O/hull/fertig.glb --name administrator-3-overseer-hull $TOP || exit 1
"$BP" $T/fit_piece.py classic $ID l3_thigh $O/bein/fertig.glb --name administrator-3-overseer-leg $LEG || exit 1
"$BP" $T/carry_piece.py classic ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2 $ID r_gun,l_gun,recoil || exit 1
"$BP" $T/carry_piece.py classic AGGRESSOR_2_ASSASSIN_L_AUTO_CANNON $ID fplat || exit 1
"$BP" $O/fertig.py || exit 1
"$B" $F $T/matt_paint.py -- classic/meshy/textures/administrator-3-overseer-hull classic/meshy/textures/administrator-3-overseer-leg classic/meshy/textures/administrator-3-overseer-dish 2>&1 | grep -E "rough|Error"
"$BP" $T/flat_parts.py classic/built/models/red/$ID.json || exit 1
