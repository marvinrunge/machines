#!/bin/bash
# lauf.sh <steps>...   bau=<size>[:piece,..], lack[:piece,..] by einheit.py; ao, setzen, leer, kippen=<deg> by setzen.py; rein.py after every bau; bild[=<which>]=<az_el,..>. Log log/lauf.txt, ends with ENDE
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; L=hand-hummel/log
ao() { "$PY" rad/schwer.py $L/ao-$1.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/$L/ao.json 1.8 "$2"; echo "ao $1 $?"; grep "RESULT weit\|Error" $L/ao-$1.log; }
( for w in "$@"; do case $w in
 setzen|leer) "$PY" hand-hummel/setzen.py $w || break;;
 kippen=*) "$PY" hand-hummel/setzen.py kippen ${w#*=} || break;;
 ao) "$PY" hand-hummel/setzen.py ao || break; ao rumpf hand-hummel/rumpf:administrator-4-boss-hand=body,head,ab & ao waffen hand-hummel/waffen:administrator-4-boss-weapons-hand=r_recoil,recoil,auto1_weapon,auto3_weapon & wait;;
 bau=*) "$PY" rad/einheit.py hand-hummel $w || break; p=${w#*:}; [ "$p" = "$w" ] && p="rumpf waffen"; for t in ${p//,/ }; do "$PY" rad/rein.py hand-hummel/$t || break; done;;
 bild=*) q=${w#*=}; k=hummel; case $q in *=*) k=${q%%=*}; q=${q#*=};; esac; for v in ${q//,/ }; do bash hand-hummel/s.sh $k $v & done; wait;;
 *) "$PY" rad/einheit.py hand-hummel $w || break;;
esac; done; echo ENDE ) > $L/lauf.txt 2>&1
