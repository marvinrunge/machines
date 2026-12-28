#!/bin/bash
# reaper3.sh karten|lack: trial of our finish on the Reaper 3 (made by Tripo, painted by Gemini); two Blenders at once
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; M=C:/Projekte/machines/classic/built/models/red/AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json; X=aggressor-3-assassin
go() { "$B" -b --factory-startup --python-exit-code 1 -P rad/fremd_karten.py -- $M .05 .12 2.2 "$@" 2>&1 | grep -E "RESULT|Error|line [0-9]+, in" | grep -v HIP; }
case $1 in
karten) go r3rumpf:$X-hull=body,hip & go r3bein:$X-l1t=l1t,l1s & go r3becken:$X-pelvis=hip r3kasten:$X-fplat=fplat:hole:rot r3antenne:$X-antenna=fplat & wait;;
lack) bash rad/lackiere.sh r3rumpf r3bein r3becken r3kasten r3antenne zutaten;;
esac
