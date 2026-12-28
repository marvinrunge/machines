#!/bin/bash
# m.sh <steps of einheit.py>...   lack is followed by gruen.py
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
for w in "$@"; do "$PY" rad/einheit.py hand-reaper $w || exit 1
 case $w in lack*) "$PY" rad/schwer.py hand-reaper/log/gruen.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P hand-reaper/gruen.py; grep -E "RESULT|Error" hand-reaper/log/gruen.log;; esac
done
