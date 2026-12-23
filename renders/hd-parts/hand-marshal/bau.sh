#!/bin/bash
# bau.sh <steps>...   bau=<size>[:piece], ao, lack[:piece], setzen, bild=<az_el,...>[/<set>]; everything into log/lauf.txt, which ends with ENDE
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; M=hand-marshal; H=C:/Projekte/machines/renders/hd-parts
go() { for w in "$@"; do case $w in
 setzen) "$PY" $M/setzen.py || return 1;;
 ao) "$PY" $M/setzen.py ao || return 1; "$PY" rad/schwer.py $M/log/ao.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- $H/$M/log/ao.json 1.5 $M/rumpf:administrator-6-commander-hand=body,head $M/duese:administrator-6-commander-nozzle-hand=r_hv || { tail -4 $M/log/ao.log; return 1; }; grep "RESULT weit" $M/log/ao.log;;
 bau=*) "$PY" rad/einheit.py $M $w || return 1; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf duese"; for t in ${p//,/ }; do "$PY" rad/rein.py $M/$t || return 1; done;;
 bild=*) v=${w#bild=}; s=haupt; [ "${v%/*}" = "$v" ] || s=${v#*/}; bash $M/s.sh $s ${v%/*} || return 1;;
 *) "$PY" rad/einheit.py $M $w || return 1;;
esac; done; }
rm -f $M/log/lauf.txt; go "$@" > $M/log/lauf.txt 2>&1 || echo STOPPED >> $M/log/lauf.txt; echo ENDE >> $M/log/lauf.txt
