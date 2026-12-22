#!/bin/bash
# lauf.sh <size>: bake, paint, look
cd /c/Projekte/machines/renders/hd-parts/rad; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; F="-b --factory-startup --python-exit-code 1 -P"; W=C:/Projekte/machines/renders/hd-parts/rad
[ "$1" != "-q" ] && { "$B" $F rad.py -- ${1:-1024} 2>&1 | grep -E "RESULT|Error|line"; }
"$B" $F farbe.py 2>&1 | grep -E "RESULT|Error|line"; "$B" $F sicht.py -- $W/rad.glb C:/Projekte/machines/classic/meshy/textures/wheel-hd $W/sicht.png 0,0 35,25 90,0 2>&1 | grep -E "Error|line"; echo fertig
