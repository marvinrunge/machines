#!/bin/bash
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; H=C:/Projekte/machines/renders/hd-parts
"$PY" $H/rad/schwer.py $H/hand-gorilla/log/crop.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P $H/hand-thresher/crop.py -- "$@"
