#!/bin/bash
# everything after the last bake, one after the other -> log/alle.txt, ends with FERTIG
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/hand-manta
until grep -q ENDE log/fertig.txt; do sleep 5; done; "$PY" paar.py
bash s.sh haupt 35_25,215_20; bash s.sh haupt 0_5,90_5
(cd ..; "$PY" rad/schwer.py hand-manta/log/stoss.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P hand-manta/stoss.py; grep "RESULT\|Error" hand-manta/log/stoss.log)
RACES=1 bash s.sh haupt 35_25; bash s.sh leer 35_25,215_20; bash s.sh waffen2 35_25; bash s.sh paar 35_20
bash s.sh haupt 60_8 8; bash s.sh haupt 0_5 8; echo FERTIG
