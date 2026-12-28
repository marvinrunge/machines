#!/bin/bash
# reihe.sh   paint, then the three picture batches side by side in the queue; asks again while no place comes free (at most 6 times)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
one() { local s=$1 i c; rm -f hand-manta/log/st-$s.txt; for i in 1 2 3 4 5 6; do "$PY" rad/schwer.py hand-manta/log/st-$s.txt "$PY" -u hand-manta/stapel.py $s; c=$?; [ -f hand-manta/log/st-$s.txt ] && break; done; echo ENDE $c >> hand-manta/log/st-$s.txt; return $c; }
if [ -n "$1" ]; then one $1; else one bau && one lack || exit 1; for s in bild1 bild2 gang rassen; do one $s & done; wait; fi
