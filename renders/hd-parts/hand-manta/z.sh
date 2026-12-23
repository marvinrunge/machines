#!/bin/bash
# z.sh <name> <size> <pose> <az,el>...   quick look (skizze.py) -> log/<name>.png
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; n=$1; shift
rm -f hand-manta/log/z-$n.log; "$PY" rad/schwer.py hand-manta/log/z-$n.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P hand-manta/skizze.py -- C:/Projekte/machines/renders/hd-parts/hand-manta/log/$n.png "$@"; grep -a "RESULT\|Error\|, line" hand-manta/log/z-$n.log | grep -v "panel vanished" | tail -12; grep -a "vanished" hand-manta/log/z-$n.log
