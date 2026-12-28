#!/bin/bash
# los.sh <steps of einheit.py...>: the family; after "bau" the four real arms are cut out of one (arme.py)
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
for s in "$@"; do "$PY" rad/einheit.py hand-behemoth $s || exit 1; [[ $s == bau* ]] && { "$PY" hand-behemoth/arme.py; "$PY" rad/rein.py hand-behemoth/hull4 hand-behemoth/hull5 hand-behemoth/skirt hand-behemoth/arm $([ -f hand-behemoth/hull6/bau/karten.npz ] && echo hand-behemoth/hull6); }; done 2>&1
exit 0
