#!/bin/bash
# lauf.sh <step>...: einheit.py's steps, with this family's own ones after lack (licht.py) and setzen (nachher.py); output in log/lauf.txt, which ends with ENDE
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; H=hand-commander
go() { for s in "$@"; do "$PY" rad/einheit.py $H $s 2>&1 | cut -c1-240; [ ${PIPESTATUS[0]} = 0 ] || return 1
 case $s in lack*) "$PY" $H/licht.py || return 1;; setzen) "$PY" $H/nachher.py || return 1;; esac; done; }
go "$@" > $H/log/lauf.txt 2>&1; rm -rf rad/bild/$H-roh-*/; echo ENDE >> $H/log/lauf.txt; cat $H/log/lauf.txt
