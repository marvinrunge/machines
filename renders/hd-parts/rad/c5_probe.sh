#!/bin/bash
# c5_probe.sh <picture prefix> <model name> [texture suffix]: Commander 5 trial into c5rumpf/<name>.json, Studio pictures, committed model put back
cd /c/Projekte/machines/renders/hd-parts; BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; ID=ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2; J=/c/Projekte/machines/classic/built/models/red/$ID.json; S=$PWD/c5rumpf/hd-jetzt.json; H=administrator-5-commander-hand-2
cmp -s $S $J || { echo "the red model is not the committed one, stopping"; exit 1; }
trap "cp $S $J" EXIT
"$BP" rad/einbau.py $ID hip=c5rumpf/bau/hip:$H$3:glow body=c5rumpf/bau/body:$H$3:glow head=c5rumpf/bau/head:$H$3:glow r_hv=c5duese/bau/hv:$H-hv$3:glow l_hv=c5duese/bau/hv:$H-hv$3:flip:glow; "$BP" rad/c5_kern.py $J; sed -i "s/administrator-5-commander-fplat/$H-fplat/g" $J; cp $J c5rumpf/$2.json
bash rad/studio.sh COMMANDER $1 Hd 35_25 0_0 215_20 90_0 180_0 > /dev/null; cat rad/bild/t-$1-*.log | grep -c ERROR
