#!/bin/bash
# p.sh <name> <columns> <px> <node[+up] or -> <height m> <anim>:<frame>:<az>_<el>...  -> hand-laeufer/bild/pose-<name>.png
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; H=C:/Projekte/machines/renders/hd-parts; n=$1; shift
"$PY" $H/rad/schwer.py $H/hand-laeufer/log/posen.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P $H/hand-laeufer/posen.py -- $H/hand-laeufer/bild/pose-$n.png "$@"; grep "RESULT\|Error" $H/hand-laeufer/log/posen.log
