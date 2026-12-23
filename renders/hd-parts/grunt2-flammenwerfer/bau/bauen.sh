#!/bin/bash
# The Grunt 2 with flame thrower in red: everything but the weapon from the finished HD Grunt 2 with electric charge
# (same rig), the weapon (l_gun) from Meshy 7.5 multi-image on sheet A (m-waffe/). Run from anywhere.
# -q: skip mesh and bake (netz.glb, back.glb, farbe.glb stay).
cd /c/Projekte/machines; W=C:/Projekte/machines/renders/hd-parts/grunt2-flammenwerfer/bau; T=tools/tripo-hd; ID=AGGRESSOR_2_GRUNT_L_FLAME_THROWER2
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
r(){ "$B" -b --factory-startup --python-exit-code 1 "$@" 2>&1 | grep -E "RESULT|Error|rough"; }
J=classic/built/models/red/$ID.json
if [ "$1" != "-q" ]; then
  r -P $W/netz.py -- $W/netz.glb 1500 330                                           # lean mesh, funnel spared, flat diamond plate
  r -P $T/reduce_piece.py -- $W/m-waffe/model.glb $W/back.glb $W/netz.glb 2048      # Meshy's fine model baked on it
  r -P $W/zeichen_malen.py                                                          # the original's flame sign on the plate
fi
"$BP" -c "
import json
m=json.load(open('classic/built/models/red/AGGRESSOR_2_GRUNT_L_ELECTRIC_CHARGE.json'))
m['id']='$ID'; m['meshy']={'taken':{'from':'AGGRESSOR_2_GRUNT_L_ELECTRIC_CHARGE.json','nodes':['agg2.cdf','hip','body','fplat','r_trx','r_trs','l_trx','l_trs']},'l_gun':'Meshy 7.5 multi-image from renders/hd-parts/grunt2-flammenwerfer/bau (sheet A)'}
for n in m['rig']['nodes']:
    if n['name']=='l_gun': n['parts']=[]
json.dump(m,open('$J','w'),separators=(',',':'))" || exit 1
# fit_piece.py copy: reads pieces.json from this folder
"$BP" $W/fit_piece.py classic $ID l_gun $W/farbe.glb --name aggressor-2-grunt-flame-thrower | tail -n 4 || exit 1
r -P $T/matt_paint.py -- classic/meshy/textures/aggressor-2-grunt-flame-thrower
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print(' '.join(f\"{x['name']} {sum(len(p['positions'])//9 for p in x['parts'])}\" for x in n));print('triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
