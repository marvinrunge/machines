#!/bin/bash
# The Ballista 4 in red, from the baked pieces (backen.py rumpf / werfer). Run from the project's root. -q: textures stay.
W=C:/Projekte/machines/renders/hd-parts/ballista4/bau; T=tools/tripo-hd; I=AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2; J=classic/built/models/red/$I.json
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; F="-b --factory-startup --python-exit-code 1 -P"
if [ "$1" != "-q" ]; then "$B" $F $T/matt_paint.py -- classic/meshy/textures/aggressor-4-ballista-{hull,launcher} 2>&1 | grep -E "rough|Error"; fi
"$B" $F $W/rohre.py 2>&1 | grep -E "RESULT|Error"
rm -f $J; "$BP" $T/carry_piece.py classic AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2 $I fplat || exit 1
"$BP" $W/bauen.py || exit 1
"$BP" $T/belt_overhauled.py classic $I 0.1 0.3 || exit 1
"$BP" $W/skirts_uv.py classic $I skirts-co256 || exit 1
"$B" $F $T/sculpt_fields.py -- classic $I skirts-co256 2>&1 | grep -E "triangles|Error|assert"
# the belts in the broad plates (tread-plates) like the Grunt 3 and the Dozer
"$BP" -c "import json;m=json.load(open('$J'))
for q in [p for n in m['rig']['nodes'] if n['name'].endswith('_trx') for p in n['parts']]+m['parts']:
    if q.get('maps',{}).get('albedo','').startswith('meshy/textures/tread/'): q['maps']={k:'meshy/textures/tread-plates/'+k+'.png' for k in ('albedo','normal','orm')}
json.dump(m,open('$J','w'),separators=(',',':'))"
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print({x['name']:sum(len(p['positions'])//9 for p in x['parts']) for x in n if x['parts']});print('triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
