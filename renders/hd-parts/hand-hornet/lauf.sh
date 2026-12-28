#!/bin/bash
# lauf.sh <steps>...   bau=<size>[:piece,..], lack[:piece,..] by einheit.py; ao, setzen by setzen.py; rein.py after every bau; bild=<az_el,..> pictures of C and A. Ends with ENDE
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; L=hand-hornet/log
ao() { "$PY" rad/schwer.py $L/$1.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/$L/$1.json 1.5 "$2"; echo "ao $1 $?"; grep "RESULT weit\|Error" $L/$1.log; }
for w in "$@"; do case $w in
 setzen) "$PY" hand-hornet/setzen.py || break;;
 ao) "$PY" hand-hornet/setzen.py ao || break; ao ao hand-hornet/rumpf:administrator-3-boss-hand=body,head,ab,tail & ao aoa hand-hornet/rumpfa:administrator-3-boss-variant-hand=body,head,ab,tail & wait;;
 bau=*) "$PY" rad/einheit.py hand-hornet $w || break; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf rumpfa pod"; for t in ${p//,/ }; do "$PY" rad/rein.py hand-hornet/$t || break; done;;
 bild=*) for v in $(echo ${w#*=} | tr , ' '); do bash hand-hornet/s.sh C $v & bash hand-hornet/s.sh A $v & wait; done;;
 *) "$PY" rad/einheit.py hand-hornet $w || break;;
esac; done; echo ENDE
