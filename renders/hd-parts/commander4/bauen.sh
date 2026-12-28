#!/bin/bash
# The Commander 4 with two multi launchers, red, from its pieces. Run from the project's root (after teile.py).
W=C:/Projekte/machines/renders/hd-parts/commander4; T=tools/tripo-hd; ID=ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
F="-b --factory-startup --python-exit-code 1 -P"; J=classic/built/models/red/$ID.json
rm -f $J
"$BP" $T/fit_piece.py classic $ID hull $W/teile.glb --name administrator-4-commander-hull $TURN || exit 1
"$BP" $T/carry_piece.py classic ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2 $ID fplat || exit 1
"$BP" $T/carry_piece.py classic AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2 $ID r_hv,l_hv || exit 1
"$BP" $W/werfer.py || exit 1
"$BP" -c "import json;m=json.load(open('$J'));m['spinners']=[]
for n in m['rig']['nodes']:
    if n['name']=='fplat': n['spinners']=[]
json.dump(m,open('$J','w'),separators=(',',':'))"
"$B" $F $T/pod_flaps.py -- $J $J 2>&1 | grep -E "flap|Error"
"$B" $F $T/matt_paint.py -- classic/meshy/textures/administrator-4-commander-hull 2>&1 | grep -E "rough|Error"
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print('triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
