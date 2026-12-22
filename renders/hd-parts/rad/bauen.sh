#!/bin/bash
# The hand-modelled carriers in red.  bauen.sh <1..5> [size]   with a size: model, bake and paint again; without: only put together
cd /c/Projekte/machines; H=renders/hd-parts; T=tools/tripo-hd; n=$1; I=RESOURCE_CARRIER_$n; J=classic/built/models/red/$I.json
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; F="-b --factory-startup --python-exit-code 1 -P"
if [ -n "$2" ]; then "$B" $F $H/carrier$n/bau/modell.py -- $2 > $H/carrier$n/bau/lauf.log 2>&1 || { grep -E "Error|line [0-9]" $H/carrier$n/bau/lauf.log; exit 1; }; grep -E "RESULT (tri|pain)" $H/carrier$n/bau/lauf.log; fi
rm -f $J; E=AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2; [ $n = 1 ] && E=AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2
"$BP" $T/carry_piece.py classic $E $I fplat > /dev/null || exit 1
X=resource-carrier-$n
case $n in
 1) "$BP" $H/rad/einbau.py $I hip=carrier1/bau/hull:$X-hull:glow wheels=rad/rad:wheel-hd-lack || exit 1;;
 2) "$BP" $H/rad/einbau.py $I hip=carrier2/bau/hull:$X-hull:glow || exit 1;;
 3) "$BP" $H/rad/einbau.py $I head=carrier3/bau/head:$X-hull:glow,carrier3/bau/arme:$X-hull:glow hip=carrier3/bau/hip:$X-hull "*_thigh=carrier3/bau/thigh:$X-hull" "*_shin=carrier3/bau/shin:$X-hull" || exit 1;;
 4) "$BP" $H/rad/einbau.py $I $(cat $H/carrier4/bau/knoten.txt) || exit 1; "$BP" $H/carrier4/bau/triebwerk.py || exit 1;;
 5) "$BP" $H/rad/einbau.py $I $(cat $H/carrier5/bau/knoten.txt) || exit 1;;
esac
if [ $n = 2 ] || [ $n = 5 ]; then
 "$BP" $T/belt_overhauled.py classic $I 0.1 0.3 | tail -1; "$BP" $H/ballista4/bau/skirts_uv.py classic $I skirts-co256 | tail -1
 "$B" $F $T/sculpt_fields.py -- classic $I skirts-co256 2>&1 | grep -E "triangles|Error|assert"
 "$BP" -c "import json;m=json.load(open('$J'))
for q in [p for n in m['rig']['nodes'] if n['name'].endswith('_trx') for p in n['parts']]+m['parts']:
    if q.get('maps',{}).get('albedo','').startswith('meshy/textures/tread/'): q['maps']={k:'meshy/textures/tread-plates/'+k+'.png' for k in ('albedo','normal','orm')}
json.dump(m,open('$J','w'),separators=(',',':'))"
fi
"$BP" $T/flat_parts.py $J || exit 1
"$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print({x['name']:sum(len(p['positions'])//9 for p in x['parts']) for x in n if x['parts']});print('$I triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']))"
