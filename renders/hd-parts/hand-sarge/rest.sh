#!/bin/bash
# rest.sh: line-up, turned bodies, races and the collision check of the finished models
cd /c/Projekte/machines/renders/hd-parts
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; P=C:/Projekte/machines/renders/hd-parts/probe-hand; I=GRUNT_LR_HEAVY_BOLTER1_X2
"$PY" hand-sarge/paar.py
bash hand-sarge/s.sh paar Hd 35_25 0_5; bash hand-sarge/s.sh dreh Hd 35_25 215_20; bash hand-sarge/s.sh drehv Hd 35_25 215_20
"$PY" rad/schwer.py hand-sarge/log/dreh.log "$BL" -b --factory-startup -P hand-sarge/drehung.py -- $P/AGGRESSOR_4_$I.json $P/AGGRESSOR_4_${I}_VORSTUFE.json $P/AGGRESSOR_5_$I.json $P/AGGRESSOR_5_${I}_VORSTUFE.json
grep RESULT hand-sarge/log/dreh.log | cut -c1-300
RACES=1 bash hand-sarge/s.sh haupt Hd 35_25; RACES=1 bash hand-sarge/s.sh vor Hd 35_25
bash hand-sarge/s.sh paarv Hd 35_25
bash hand-sarge/blatt.sh
