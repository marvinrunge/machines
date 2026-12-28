#!/bin/bash
# The ten hand-modelled machines of 2026-12-22 put together in red.  zehn.sh <ID>...
cd /c/Projekte/machines; H=renders/hd-parts; T=tools/tripo-hd
BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; F="-b --factory-startup --python-exit-code 1 -P"
AS=AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2; GR=AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2; arm(){ echo "l_arm$1=arme/bau/arm:technician-arm l_wrt$1=arme/bau/wrt:technician-arm l_fin$1=arme/bau/fin:technician-arm r_arm$1=arme/bau/arm:technician-arm:flip r_wrt$1=arme/bau/wrt:technician-arm:flip r_fin$1=arme/bau/fin:technician-arm:flip"; }
hv(){ echo "r_hv=kasten/bau/hv:hover-housing:glow$1 l_hv=kasten/bau/hv:hover-housing:glow$1:flip"; }
for I in "$@"; do
 J=classic/built/models/red/$I.json; rm -f $J
 case $I in APC_*) E=RESOURCE_CARRIER_3;; GEO_LOCATOR_2) E=$AS;; GEO_LOCATOR_3|SPY_LOCATOR_5) E=CONSTRUCTOR_4_BEHEMOTH;; TECHNICIAN_5*) E=CONSTRUCTOR_5_BEHEMOTH;; *) E=$GR;; esac
 "$BP" $T/carry_piece.py classic $E $I fplat > /dev/null || exit 1
 case $I in
  APC_2) P="hip=apc2/bau/hull:apc-2-hull:glow";;
  APC_4) P="body=apc4/bau/hull:apc-4-hull:glow";;
  APC_5) P="body=apc5/bau/hull:apc-5-hull:glow";;
  TECHNICIAN_2_LAB_TECH) X=technician-2-lab-tech; P="hip=labtech2/bau/hip:$X:glow body=labtech2/bau/body:$X neck=labtech2/bau/neck:$X head=labtech2/bau/head:$X:glow wheels=rad/rad:wheel-hd-lack $(arm '' | sed 's/technician-arm/technician-arm:s.745/g')";;
  TECHNICIAN_3_TECH_BOY) X=technician-3-tech-boy; P="hip=techboy3/bau/hip:$X body=techboy3/bau/body:$X:glow:y-.12 $(arm '')";;
  TECHNICIAN_5_BRAIN_BOX) X=technician-5-brain-box; P="hip=brainbox5/bau/hip:$X body=brainbox5/bau/body:$X:glow $(hv '') $(arm '') $(arm 01)";;
  GEO_LOCATOR_2) X=geo-locator-2-hull; P="hip=geo2/bau/hip:$X head=geo2/bau/head:$X,geo2/bau/antenna:$X radar=geo2/bau/radar:$X:glow";;
  GEO_LOCATOR_3) X=geo-locator-3-hull; P="body=geo3/bau/body:$X:glow r_wing=geo3/bau/wing:$X l_wing=geo3/bau/wing:$X:flip r_flap=geo3/bau/flap:$X l_flap=geo3/bau/flap:$X:flip rear_flap=geo3/bau/rear:$X";;
  SPY_LOCATOR_3) X=spy-locator-3-hull; P="hip=spy3/bau/hip:$X head=spy3/bau/head:$X:glow,spy3/bau/kam:$X:glow $(hv :s.75/.75/.61:y.09)";;
  SPY_LOCATOR_5) X=spy-locator-5-hull; P="hip=spy5/bau/hip:$X head=spy5/bau/head:$X:glow,spy5/bau/kam-r:spy-locator-3-hull:glow,spy5/bau/kam-l:spy-locator-3-hull:glow $(hv :s.61)";;
 esac
 case $I in SPY*) "$BP" $H/rad/zusatz.py lage || exit 1;; esac
 set -f; "$BP" $H/rad/einbau.py $I $P || exit 1; set +f
 case $I in
  APC_2) "$BP" $H/rad/band_ohne_blech.py $I 0.2 0.5 || exit 1;;
  GEO_LOCATOR_2) "$BP" $T/belt_overhauled.py classic $I 0.1 0.3 | tail -1;;
  TECHNICIAN_3*) "$BP" $T/carry_piece.py classic CONSTRUCTOR_3_BUILDER $I l_trx,r_trx > /dev/null && "$BP" $T/carry_piece.py classic $GR $I l_trs,r_trs > /dev/null || exit 1;;
 esac
 [ $I = GEO_LOCATOR_2 ] && { "$BP" $T/carry_piece.py classic CONSTRUCTOR_1_DOZER $I l_trs,r_trs > /dev/null || exit 1; }
 "$BP" $H/rad/zusatz.py $I && "$BP" $T/flat_parts.py $J || exit 1
 "$BP" -c "import json;n=json.load(open('$J'))['rig']['nodes'];print('$I triangles',sum(len(p['positions'])//9 for x in n for p in x['parts']),{x['name']:sum(len(p['positions'])//9 for p in x['parts']) for x in n if x['parts']})"
done
