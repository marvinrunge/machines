#!/bin/bash
# alles.sh   both machines at full size: build, soft shade, paint, every picture and sheet
cd /c/Projekte/machines/renders/hd-parts/hand-harvester; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
for m in h w; do
  "$PY" kette.py $m bau=2048 ao lack setzen; cat log/kette-$m.txt
  [ $m = h ] && P="pose=gang;1 0 0;5 0 0;0 0 .6" || P="pose=gang"
  "$PY" kette.py $m bild=35_25,215_20,0_5,90_5 ohne=35_25 paar=35_25 "$P"; cat log/kette-$m.txt
  "$PY" kette.py $m rassen=35_25 gang=60_10,200_5 blatt; cat log/kette-$m.txt
done; echo ALLES
