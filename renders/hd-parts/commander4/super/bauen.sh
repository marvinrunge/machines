#!/bin/bash
# Run from the project's root, after commander4/neu/bauen.sh.
W=C:/Projekte/machines/renders/hd-parts/commander4/super; T=tools/tripo-hd; J=classic/built/models/red/ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_SUPERCHARGE_SUPER.json
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$BP" $W/bauen.py || exit 1
"$B" -b --factory-startup --python-exit-code 1 -P $T/pod_flaps.py -- $J $J --bottom -2.3 --lean 2>&1 | grep -E "flap|Error"
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print('triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
