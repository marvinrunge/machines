#!/bin/bash
# The Commander 4 with two multi launchers, red, from its Meshy 7.5 pieces (neu/). Run from the project's root.
W=C:/Projekte/machines/renders/hd-parts/commander4/neu; T=tools/tripo-hd; ID=ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
r(){ "$B" -b --factory-startup --python-exit-code 1 "$@" 2>&1 | grep -E "RESULT (stretch|hip|body|head|[0-9])|Error|line [0-9]|flap|rough"; }
J=classic/built/models/red/$ID.json
if [ "$1" = netz ]; then
  r -P $W/grob.py -- $W/rumpf75/low_poly_glb.glb $W/rumpf-grob.glb 2350 4
  r -P $T/reduce_piece.py -- $W/rumpf75/model.glb $W/rumpf-klein.glb $W/rumpf-grob.glb 2048
  r -P $W/rumpf_teile.py
fi
rm -f $J
"$BP" $T/fit_piece.py classic $ID hull $W/teile.glb --turn 270 --name administrator-4-commander-hull | tail -n 6 || exit 1
"$BP" $T/fit_piece.py classic $ID ${WP:-r_gun} $W/${WG:-wA-farbe}.glb --turn ${WT:-0} --name administrator-4-commander-launcher || exit 1
"$BP" $T/carry_piece.py classic ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2 $ID fplat || exit 1
"$BP" $T/carry_piece.py classic AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2 $ID r_hv,l_hv || exit 1
"$BP" -c "import json;m=json.load(open('$J'));m['spinners']=[]
for n in m['rig']['nodes']:
    if n['name']=='fplat': n['spinners']=[]
json.dump(m,open('$J','w'),separators=(',',':'))"
# the pods where the original's stand, about 4 % larger (user 2026-12-21): shorter, further forward, inward and down
"$BP" -c "import json;m=json.load(open('$J'))
for n in m['rig']['nodes']:
    if n['name'] not in ('r_hv','l_hv'): continue
    s=1 if n['name']=='r_hv' else -1
    for p in n['parts']:
        q=p['positions']
        for i in range(0,len(q),3): q[i]=round((q[i]+.23)*.918,5); q[i+1]=round(q[i+1]-s*.11,5); q[i+2]=round(q[i+2]-.1,5)
json.dump(m,open('$J','w'),separators=(',',':'))"
r -P $T/pod_flaps.py -- $J $J --bottom -2.3
for t in hull launcher; do r -P $T/matt_paint.py -- classic/meshy/textures/administrator-4-commander-$t; done
# the launchers a little under the original's size (user 2026-12-21; fit_piece lays them on the larger Overhauled box)
"$BP" -c "import json;m=json.load(open('$J'));S=(.9,.94,.9)
for n in m['rig']['nodes']:
    if n['name']!='mult5.cdf': continue
    for p in n['parts']:
        p['positions']=[round(v*S[i%3],5) for i,v in enumerate(p['positions'])]
    V=[v for p in n['parts'] for v in p['positions']]; print('launcher',[round(max(V[i::3])-min(V[i::3]),3) for i in range(3)],type(n['parts'][0]['positions'][0]).__name__)
json.dump(m,open('$J','w'),separators=(',',':'))"
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print('triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
