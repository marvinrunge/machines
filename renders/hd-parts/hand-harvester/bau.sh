#!/bin/bash
# bau.sh <h|w> <steps>...   bau=<size>[:piece], ao, lack[:piece], setzen     (h Harvester, w Widow)
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; m=$1; shift
O=hand-harvester; A=C:/Projekte/machines/renders/hd-parts/$O/log/ao-$m.json; [ $m = h ] && all=rumpf,bein || all=wrumpf,wbein,wleib
weit() { "$PY" rad/schwer.py $O/log/ao-$m.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- $A "$@" || { tail -4 $O/log/ao-$m.log; exit 1; }; grep "RESULT weit" $O/log/ao-$m.log; }
for w in "$@"; do case $w in
 setzen) "$PY" $O/setzen.py $m || exit 1;;
 ao) "$PY" $O/setzen.py ao $m || exit 1
  if [ $m = h ]; then weit 1.5 $O/rumpf:aggressor-5-assassin-hand=hip,body $O/bein:aggressor-5-assassin-leg-hand=l1t,l1s
  else weit 1.2 $O/wrumpf:aggressor-6-assassin-hand=hip,body $O/wbein:aggressor-6-assassin-leg-hand=l1t,l1s; weit 1.2 $O/wleib:aggressor-6-assassin-abdomen=body; fi;;
 bau=*) p=${w#*:}; s=${w%%:*}; [ "$p" = "$w" ] && p=$all; "$PY" rad/einheit.py $O $s:$p || exit 1; for t in ${p//,/ }; do "$PY" rad/rein.py $O/$t || exit 1; done;;
 lack) "$PY" rad/einheit.py $O lack:$all || exit 1;;
 *) "$PY" rad/einheit.py $O $w || exit 1;;
esac; done
