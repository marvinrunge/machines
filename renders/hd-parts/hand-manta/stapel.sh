#!/bin/bash
# stapel.sh <batch>...   one after the other through the queue, again when no place came free -> log/st-<batch>.txt, ends with ENDE
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
for s in "$@"; do rm -f hand-manta/log/st-$s.txt; "$PY" rad/schwer.py hand-manta/log/st-$s.txt "$PY" -u hand-manta/stapel.py $s; c=$?; [ -f hand-manta/log/st-$s.txt ] || { "$PY" rad/schwer.py hand-manta/log/st-$s.txt "$PY" -u hand-manta/stapel.py $s; c=$?; }; echo ENDE $c >> hand-manta/log/st-$s.txt; [ $c = 0 ] || exit $c; done
