#!/bin/bash
# lauf.sh <size>: both skirts from the model to the pictures. The soft shade needs both on one machine, since they share a texture: skirt5 sits on the left of a Carrier 2 for that bake alone
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; T=C:/Projekte/machines/renders/hd-parts/hand-rc/tmp/; mkdir -p hand-rc/tmp
"$PY" rad/einheit.py hand-rc bau=$1 && "$PY" rad/rein.py hand-rc/skirt || exit 1
cp ../../classic/built/models/red/RESOURCE_CARRIER_2.json hand-rc/tmp/; EINBAU_ZIEL=$T "$PY" rad/einbau.py RESOURCE_CARRIER_2 r_trs=hand-rc/skirt/bau/skirt2:resource-carrier-skirt-hand l_trs=hand-rc/skirt/bau/skirt5:resource-carrier-skirt-hand > hand-rc/tmp/einbau.txt || exit 1
"$PY" rad/schwer.py hand-rc/log/ao.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- ${T}RESOURCE_CARRIER_2.json 1.2 hand-rc/skirt:resource-carrier-skirt-hand=r_trs,l_trs || exit 1; grep "RESULT" hand-rc/log/ao.log
"$PY" rad/einheit.py hand-rc lack setzen && "$PY" hand-alle/studio.py rc 35_25,90_2,215_20 only=RESOURCE_CARRIER_2,RESOURCE_CARRIER_5; echo ENDE
