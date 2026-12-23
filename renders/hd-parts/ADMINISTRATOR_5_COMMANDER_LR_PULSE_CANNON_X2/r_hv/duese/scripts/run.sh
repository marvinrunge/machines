#!/bin/sh
# Builds the pods' new flaps and spiral onto a model JSON and renders the pod for a look.
#   sh run.sh <base json> [zcut] [xback]
set -e
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
R=C:/Projekte/machines/renders/hd-parts/ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2
D=$R/r_hv/duese
C=C:/Projekte/machines/classic
ID=ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2
BASE=${1:-$R/built-hand.json}
"$B" -b --python-exit-code 1 -P $D/scripts/textures.py -- $C 2>&1 | grep -c wrote
"$B" -b --python-exit-code 1 -P $D/scripts/flaps.py -- $BASE $D/built-klappen.json $C/remake/models/red/$ID.json ${2:--2.13} ${3:--1.17} 2>&1 | grep -i "hv:\|error\|Traceback\|line " || true
"$B" -b --python-exit-code 1 -P C:/Users/marvi/AppData/Local/Temp/claude/s/574745596072/scratchpad/node_glb.py -- $D/built-klappen.json $C $D/klappen.glb 7 2>&1 | grep -i "wrote\|error\|Traceback" || true
"$B" -b --python-exit-code 1 --factory-startup -P C:/Projekte/machines/tools/tripo-hd/sheet_glb.py -- $D/klappen.glb $D/klappen.png 768 2>&1 | grep -i "error\|Traceback" || true
