#!/bin/bash
# c.sh <out> <px> <picture>:x0:y0:x1:y1...   cuttings side by side
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
"$PY" rad/schwer.py hand-thresher/log/c.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P hand-thresher/crop.py -- "$@"; grep -i error hand-thresher/log/c.log
