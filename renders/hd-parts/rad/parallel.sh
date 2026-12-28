#!/bin/bash
# parallel.sh <size> <folder>...: model.py of every folder at once (hand-built pieces), short report
cd /c/Projekte/machines/renders/hd-parts; z=$1; shift
for f in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P $f/bau/modell.py -- $z > $f/bau/lauf.log 2>&1 & done; wait
for f in "$@"; do echo "$f"; grep -E "RESULT (tri|panel)|Error|line [0-9]+, in" $f/bau/lauf.log | grep -v HIP; done
