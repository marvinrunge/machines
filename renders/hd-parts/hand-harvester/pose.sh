#!/bin/bash
# pose.sh <speed> <sideways> <turn> [phase]...   pose.py inside Blender (it needs mathutils)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
"$PY" rad/schwer.py hand-harvester/log/pose.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P hand-harvester/pose.py -- "$@"; grep -v "^Blender\|^$" hand-harvester/log/pose.log
