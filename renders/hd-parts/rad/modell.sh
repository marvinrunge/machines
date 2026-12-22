#!/bin/bash
# modell.sh <size> <folder>...: model and bake hand-built machines one after the other, short report
cd /c/Projekte/machines/renders/hd-parts; z=$1; shift
for n in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P $n/bau/modell.py -- $z > $n/bau/lauf.log 2>&1; echo "$n $?"; grep -E "RESULT (tri|pai)|Error|line [0-9]+, in" $n/bau/lauf.log | grep -v HIP; done
