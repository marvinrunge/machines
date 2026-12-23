#!/bin/bash
# The Ballista 3 in red, both loadouts, from the baked pieces (backen.py rumpf, vortex, werfer). From the project's root. -q: textures stay.
W=C:/Projekte/machines/renders/hd-parts/ballista3/bau; T=tools/tripo-hd; F="-b --factory-startup --python-exit-code 1 -P"
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
if [ "$1" != "-q" ]; then "$B" $F $W/licht.py 2>&1 | grep -E "RESULT|Error"
"$B" $F $T/matt_paint.py -- classic/meshy/textures/aggressor-3-ballista-{hull,vortex,launcher} 2>&1 | grep -E "rough|Error"; fi
for I in AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1 AGGRESSOR_3_BALLISTA_T_VORTEX; do J=classic/built/models/red/$I.json
rm -f $J; "$BP" $T/carry_piece.py classic AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2 $I fplat | tail -2 || exit 1
"$BP" $W/bauen.py $I || exit 1; "$BP" $T/flat_parts.py $J; done
