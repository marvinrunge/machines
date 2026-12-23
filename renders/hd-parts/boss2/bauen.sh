#!/bin/bash
# The Boss 2 in red. From the project's root, after backen.py (rumpf2, gross, klein). -q: textures stay.
W=C:/Projekte/machines/renders/hd-parts/boss2; T=tools/tripo-hd; F="-b --factory-startup --python-exit-code 1 -P"; I=ADMINISTRATOR_2_BOSS_T_BEE_BOMB; J=classic/built/models/red/$I.json
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
if [ "$1" != "-q" ]; then "$B" $F $W/licht.py 2>&1 | grep -E "RESULT|Error"
"$B" $F $T/matt_paint.py -- classic/meshy/textures/administrator-2-boss-{torso,engine,engine-small} 2>&1 | grep -E "rough|Error"; fi
rm -f $J; "$BP" $T/carry_piece.py classic ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2 $I fplat || exit 1
"$BP" $W/bauen.py || exit 1; "$BP" $T/flat_parts.py $J
