#!/bin/bash
# The Boss 1 in red with both stings. From the project's root, after backen.py (four pieces), rotor.py.
W=C:/Projekte/machines/renders/hd-parts/boss; T=tools/tripo-hd; F="-b --factory-startup --python-exit-code 1 -P"
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" $F $W/licht.py 2>&1 | grep -E "RESULT|Error"
"$B" $F $T/matt_paint.py -- classic/meshy/textures/administrator-1-boss-{torso,engine,light-sting,metal-sting} 2>&1 | grep -E "rough|Error"
for K in LIGHT METAL; do I=ADMINISTRATOR_1_BOSS_T_WASP_${K}_STING; J=classic/built/models/red/$I.json; rm -f $J
"$BP" $T/carry_piece.py classic ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2 $I fplat || exit 1
"$BP" $W/bauen.py $K ${RADIUS:-.76} ${DEEP:--.07} || exit 1
"$BP" $T/flat_parts.py $J || exit 1; done
