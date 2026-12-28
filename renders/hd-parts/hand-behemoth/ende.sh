#!/bin/bash
# ende.sh: the building animation of all three (numbers and pictures)
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$PY" rad/schwer.py hand-behemoth/log/platte.log "$BL" -b --factory-startup --python-exit-code 1 -P hand-behemoth/platte.py; grep -E "RESULT|Error" hand-behemoth/log/platte.log
"$PY" rad/schwer.py hand-behemoth/log/abstand.log "$BL" -b --factory-startup --python-exit-code 1 -P hand-behemoth/abstand.py -- probe-hand/CONSTRUCTOR_{4,5,6}_BEHEMOTH.json; grep -E "RESULT|Error" hand-behemoth/log/abstand.log
for l in 6 5 4; do "$PY" hand-behemoth/pose.py CONSTRUCTOR_${l}_BEHEMOTH 50_20,340_35 0.2 0.4 0.62 0.85; done; echo ENDE
