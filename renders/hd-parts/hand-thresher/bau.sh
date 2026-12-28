#!/bin/bash
# bau.sh <steps>...   bau=<size>[:piece], lack[:piece] by einheit.py; ao, setzen by setzen.py (Wired's models lie elsewhere); rein.py follows every bau
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; mkdir -p hand-thresher/log
for w in "$@"; do case $w in
 setzen) "$PY" hand-thresher/setzen.py || exit 1;;
 ao) "$PY" hand-thresher/setzen.py ao || exit 1; "$PY" rad/schwer.py hand-thresher/log/ao.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/hand-thresher/log/ao.json 1.4 hand-thresher/rumpf:aggressor-4-assassin-hand=hip,body hand-thresher/bein:aggressor-4-assassin-leg-hand=l1t,l1s || { tail -4 hand-thresher/log/ao.log; exit 1; }; grep "RESULT weit" hand-thresher/log/ao.log;;
 bau=*) "$PY" rad/einheit.py hand-thresher $w || exit 1; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf bein"; for t in $p; do "$PY" rad/rein.py hand-thresher/$t || exit 1; done;;
 *) "$PY" rad/einheit.py hand-thresher $w || exit 1;;
esac; done
