#!/bin/bash
# ende.sh   the last round: build at 2048, Studio pictures, races, the sheets
cd /c/Projekte/machines/renders/hd-parts/hand-gorilla; bash bau.sh bau=2048:bein ao lack setzen || exit 1
bash s.sh Hd w 35_25 215_20 0_5 90_5; RACES=1 bash s.sh Hd rassen 35_25
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; H=C:/Projekte/machines/renders/hd-parts; B=$H/rad/bild; g=$B/hand-gorilla
k() { "$PY" $H/rad/schwer.py log/kacheln.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $H/rad/kacheln.py -- "$@"; grep "RESULT\|Error" log/kacheln.log; }
k $g.png 2 2048 $g-w-35_25.png $g-w-215_20.png $g-w-0_5.png $g-w-90_5.png
k $g-vergleich.png 3 1100 $(for v in 35_25 215_20 0_5 90_5; do echo $g-o-5-$v.png $g-jetzt-$v.png $g-w-$v.png; done)
k $g-rassen.png 2 1600 $(ls $B/hand-gorilla-roh-rassen-35_25/*/*-5-context.png)
echo FERTIG; ls -la $g.png $g-vergleich.png $g-rassen.png
