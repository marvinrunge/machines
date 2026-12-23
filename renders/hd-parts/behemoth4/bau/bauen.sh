#!/bin/bash
# The Behemoth 4 in red, from the project's root. "bake": the hull anew from Meshy (m-rumpf) first, then matt paint.
W=C:/Projekte/machines/renders/hd-parts/behemoth4/bau; T=tools/tripo-hd; I=CONSTRUCTOR_4_BEHEMOTH; J=classic/built/models/red/$I.json
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd /c/Projekte/machines
if [ "$1" = bake ]; then "$B" -b --factory-startup --python-exit-code 1 -P $W/backen.py -- 3000 2>&1 | grep -E "RESULT|Error"
  "$B" -b --factory-startup --python-exit-code 1 -P $T/matt_paint.py -- classic/meshy/textures/constructor-4-behemoth-hull 2>&1 | grep -E "rough|Error"; fi
rm -f $J; "$BP" $T/carry_piece.py classic CONSTRUCTOR_3_BUILDER $I fplat || exit 1
"$BP" $W/bauen.py || exit 1
"$BP" $W/arme.py $J || exit 1
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];t={x['name']:sum(len(p['positions'])//9 for p in x['parts']) for x in n};print({k:v for k,v in t.items() if v});print('triangles',sum(t.values()))"
