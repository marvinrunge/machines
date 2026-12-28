#!/bin/bash
# umlack.sh modell|ao <folder>...: hand-built machines into the finish the game mixes. modell: model and bake anew; then put together (bauen.sh, zehn.sh);
# ao: shade of each part, edge maps, lack/maske/fest; then put together once more, so that the model names the new maps
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; M=C:/Projekte/machines/classic/built/models/red; w=$1; shift
declare -A A=([carrier1]="RESOURCE_CARRIER_1 2 resource-carrier-1 hip" [carrier2]="RESOURCE_CARRIER_2 2.5 resource-carrier-2 hip" [carrier3]="RESOURCE_CARRIER_3 2.2 resource-carrier-3 hip,head,r1_thigh,r1_shin" [carrier4]="RESOURCE_CARRIER_4 3.2 resource-carrier-4 hip" [carrier5]="RESOURCE_CARRIER_5 4 resource-carrier-5 hip"
 [apc2]="APC_2 4 apc-2 hip" [apc4]="APC_4 4 apc-4 body" [apc5]="APC_5 3.6 apc-5 body" [arme]="TECHNICIAN_5_BRAIN_BOX .9 technician-arm r_arm,r_wrt,r_fin" [kasten]="TECHNICIAN_5_BRAIN_BOX 1.2 hover-housing l_hv" [brainbox5]="TECHNICIAN_5_BRAIN_BOX 1.1 technician-5 hip,body"
 [labtech2]="TECHNICIAN_2_LAB_TECH .9 technician-2 hip,body,neck,head" [techboy3]="TECHNICIAN_3_TECH_BOY 1.3 technician-3 hip,body" [geo2]="GEO_LOCATOR_2 1.6 geo-locator-2 hip,head,radar" [geo3]="GEO_LOCATOR_3 2.4 geo-locator-3 body,r_wing,r_flap,rear_flap" [spy3]="SPY_LOCATOR_3 1.2 spy-locator-3 hip,head" [spy5]="SPY_LOCATOR_5 1.1 spy-locator-5 hip,head")
one() { local s=$SECONDS f=$1
 if [ $w = modell ]; then "$B" -b --factory-startup --python-exit-code 1 -P $f/bau/modell.py -- 2048 > $f/bau/lauf.log 2>&1; echo "$f $? $((SECONDS-s)) s $(grep -oE "triangles \{.*" $f/bau/lauf.log | head -1)"; grep -E "Error|line [0-9]+, in" $f/bau/lauf.log | grep -v HIP
 else set -- ${A[$f]}; "$B" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- $M/$1.json $2 "$f:$3=$4" > $f/bau/ao.log 2>&1; echo "$f ao $? $(grep "RESULT weit" $f/bau/ao.log | cut -c13-)"; bash rad/lackiere.sh -k $f zutaten; echo "$f $((SECONDS-s)) s"; fi; }
while [ -n "$1" ]; do one $1 & [ -n "$2" ] && { one $2 & shift; }; wait; shift; done
