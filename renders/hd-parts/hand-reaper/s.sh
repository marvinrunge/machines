#!/bin/bash
# s.sh <prefix> <LOOK> <views>...
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
"$PY" rad/schwer.py - "C:/Program Files/Git/bin/bash.exe" rad/studio.sh ASSASSIN "$@"
