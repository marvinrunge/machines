#!/bin/bash
# bau.sh <steps>...   bau=<size>[:piece,piece], lack[:piece] by einheit.py (rein.py follows every bau); ao, setzen by setzen.py (the machine has no model in classic/built)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; mkdir -p hand-gorilla/log
W=hand-gorilla
for w in "$@"; do case $w in
 setzen) "$PY" $W/setzen.py || exit 1;;
 ao) "$PY" $W/setzen.py ao || exit 1; L=(); n=aggressor-5-ninja
  [ -f $W/rumpf/bau/karten.npz ] && L+=($W/rumpf:$n-hand=head); [ -f $W/bein/bau/karten.npz ] && L+=($W/bein:$n-leg-hand=hip_old,r_thigh,r_shin,r_toe)
  [ -f $W/arm/bau/karten.npz ] && L+=($W/arm:$n-arm-hand=r_arm01,l_arm01,r_arm02,r_hand,r1_fng01,r1_fng02,r2_fng01,r2_fng02); [ -f $W/werfer/bau/karten.npz ] && L+=($W/werfer:multi-launcher-7-hand=mult7.cdf)
  "$PY" rad/schwer.py $W/log/ao.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/$W/log/ao.json 1.5 "${L[@]}" || { tail -4 $W/log/ao.log; exit 1; }; grep "RESULT weit" $W/log/ao.log;;
 bau=*) "$PY" rad/einheit.py $W $w || exit 1; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf,arm,bein,werfer"; for t in ${p//,/ }; do "$PY" rad/rein.py $W/$t || exit 1; done;;
 *) "$PY" rad/einheit.py $W $w || exit 1;;
esac; done
