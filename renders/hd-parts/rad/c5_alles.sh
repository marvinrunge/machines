#!/bin/bash
# c5_alles.sh: both trial versions brought up to date after a change of the mesh: own paint, Meshy (20 credits), Studio, vote page, picture for the post
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; W=C:/Projekte/machines/renders/hd-parts; H=administrator-5-commander-hand-2; V=C:/Projekte/machines/renders/commander5-vote
bash rad/c5_lauf.sh
me() { bash rad/meshy.sh $1 - "" -neu > $1/lauf.txt 2>&1; "$B" -b --factory-startup --python-exit-code 1 -P rad/rein.py -- $W/$1/bau $2 $2-meshy > $1/rein.log 2>&1 || tail -3 $1/rein.log; grep "SUCC\|Error" $1/lauf.txt | grep -v "http\|HIP"; }
me c5rumpf $H & me c5duese $H-hv & wait
bash rad/c5_probe.sh c5ZweiO hand2-meshy -meshy
(cd $V; bash konvertieren.sh 2>&1 | grep -E "RESULT|Error") &
"$B" -b --factory-startup --python-exit-code 1 -P rad/vergleich.py -- $V/discord-varianten.png 960 35_25,215_20 "c5Overhauled-5=A   Overhauled" "c5Hd-5=B   Meshy" "c5ZweiO-5=C   Opus 5.6 + Meshy" "c5ZweiE-5=D   Opus 5.6" 2>&1 | grep -E "RESULT|Error"; wait
git -C /c/Projekte/machines status --short classic/built/models/red/ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2.json
