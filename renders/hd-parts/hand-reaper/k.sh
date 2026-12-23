#!/bin/bash
# k.sh <out> <cols> <px> <pics>...
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
"$PY" rad/schwer.py hand-reaper/k.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P rad/kacheln.py -- "$@"; tail -1 hand-reaper/k.log
