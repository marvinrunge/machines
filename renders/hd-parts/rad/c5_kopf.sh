#!/bin/bash
# c5_kopf.sh: Commander 5 trial: body, head and eye box shaded as one, hip and nozzles alone -> weit.npy in c5rumpf, c5duese and c5augen
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; ID=ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2; J=/c/Projekte/machines/classic/built/models/red/$ID.json; S=$PWD/c5rumpf/hd-jetzt.json; H=administrator-5-commander-hand-2
cmp -s $S $J || { echo "the red model is not the committed one, stopping"; exit 1; }
trap "cp $S $J" EXIT; mkdir -p c5augen/bau
"$BP" rad/einbau.py $ID hip=c5rumpf/bau/hip:$H-eigen:glow body=c5rumpf/bau/body:$H-eigen:glow head=c5rumpf/bau/head:$H-eigen:glow r_hv=c5duese/bau/hv:$H-hv-eigen:glow l_hv=c5duese/bau/hv:$H-hv-eigen:flip:glow; cp $J c5rumpf/ao-stand.json
"$B" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/c5rumpf/ao-stand.json 1.2 with=body+head+fplat c5rumpf:hand-2-eigen=hip,body,head c5duese:hand-2-hv-eigen=r_hv c5augen:commander-fplat=fplat 2>&1 | grep -E "RESULT|Error|line [0-9]+, in"
