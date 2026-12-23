#!/bin/bash
# c.sh <out> <px> <picture:x0:y0:x1:y1>...
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
"$PY" rad/schwer.py hand-manta/log/crop.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P hand-manta/crop.py -- "$@" || tail -4 hand-manta/log/crop.log
