#!/bin/bash
# bau.sh <steps>...   bau=<size>[:piece], lack[:piece] by einheit.py; rein.py follows every bau; ao[:<piece>], setzen by setzen.py
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; cd /c/Projekte/machines/renders/hd-parts; F=hand-sarge; mkdir -p $F/log
ao1() { "$PY" rad/schwer.py $F/log/ao-$1.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- C:/Projekte/machines/renders/hd-parts/$F/log/ao-$2.json 1.3 "${@:3}" || { tail -4 $F/log/ao-$1.log; return 1; }; grep "RESULT weit" $F/log/ao-$1.log; }
for w in "$@"; do case $w in
 setzen) "$PY" $F/setzen.py || exit 1;;
 ao*) "$PY" $F/setzen.py ao; p=${w#ao}; p=${p#:}; p=${p:-kette,sarge,frueh,eisen,eisenv}; for t in ${p//,/ }; do case $t in
  kette) ao1 kette AGGRESSOR_4 $F/kette:grunt-tracks=l_trs,r_trs,l_shoulder,r_shoulder;; sarge) ao1 sarge AGGRESSOR_4 $F/sarge:aggressor-4-grunt-hand=hip,body;; frueh) ao1 frueh AGGRESSOR_4_V $F/frueh:early=body;;
  eisen) ao1 eisen AGGRESSOR_5 $F/eisen:aggressor-5-grunt-hand=hip,body;; eisenv) ao1 eisenv AGGRESSOR_5_V $F/eisenv:early=hip,body;; esac || exit 1; done;;
 bau=*) "$PY" rad/einheit.py $F $w || exit 1; p=${w#*:}; [ "$p" = "$w" ] && p="kette,sarge,frueh,eisen,eisenv"; for t in ${p//,/ }; do "$PY" rad/rein.py $F/$t || exit 1; done;;
 *) "$PY" rad/einheit.py $F $w || exit 1;;
esac; done
