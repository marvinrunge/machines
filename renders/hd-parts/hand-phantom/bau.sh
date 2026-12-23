#!/bin/bash
# bau.sh <steps>...   bau=<size>[:piece], lack[:piece] by einheit.py; ao, setzen by setzen.py (Wired's models lie elsewhere); rein.py follows every bau
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; mkdir -p hand-phantom/log
for w in "$@"; do case $w in
 setzen) "$PY" hand-phantom/setzen.py || exit 1;;
 ao) "$PY" hand-phantom/setzen.py ao || exit 1; "$PY" rad/schwer.py hand-phantom/log/ao.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/hand-phantom/log/ao.json 1.6 hand-phantom/rumpf:spy-locator-6-hand=hip,head hand-phantom/mantel:spy-locator-6-cloak-hand=blatt,r_hv || { tail -4 hand-phantom/log/ao.log; exit 1; }; grep "RESULT weit" hand-phantom/log/ao.log;;
 bau=*) "$PY" rad/einheit.py hand-phantom $w || exit 1; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf mantel"; for t in $p; do "$PY" rad/rein.py hand-phantom/$t || exit 1; done;;
 *) "$PY" rad/einheit.py hand-phantom $w || exit 1;;
esac; done
