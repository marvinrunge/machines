#!/bin/bash
# bau.sh <steps>...   bau=<size>[:piece,piece], lack[:piece] by einheit.py (rein.py follows every bau); ao, setzen by setzen.py; stops under 7.0 GB free
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; W=hand-laeufer; mkdir -p $W/log
frei() { local k=$(df -k /c | tail -1 | awk '{print $4}'); [ "$k" -gt 5767168 ] || { echo "only $((k/1024)) MB free, stopped"; exit 1; }; }
for w in "$@"; do frei; case $w in
 setzen) "$PY" $W/setzen.py || exit 1;;
 ao) "$PY" $W/setzen.py ao || exit 1; L=(); n=walker-proto
  [ -f $W/rumpf/bau/karten.npz ] && L+=($W/rumpf:$n-body-hand=head,l_gun); [ -f $W/glieder/bau/karten.npz ] && L+=($W/glieder:$n-limbs-hand=hip_old,r_thigh,r_shin,r_toe,r_arm01,r_arm02,r_hand);
  "$PY" rad/schwer.py $W/log/ao.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/$W/log/ao.json 1.3 "${L[@]}" || { tail -4 $W/log/ao.log; exit 1; }; grep "RESULT weit" $W/log/ao.log;;
 bau=*) "$PY" rad/einheit.py $W $w || exit 1; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf,glieder"; for t in ${p//,/ }; do "$PY" rad/rein.py $W/$t || exit 1; done;;
 *) "$PY" rad/einheit.py $W $w || exit 1;;
esac; done; df -h /c | tail -1
