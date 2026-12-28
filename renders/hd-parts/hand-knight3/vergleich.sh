#!/bin/bash
# vergleich.sh: rad/bild/hand-knight3-vergleich.png, original | present | hand-built, bolter above, plasma below
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; W=C:/Projekte/machines/renders/hd-parts/rad/bild/hand-knight3
"$PY" rad/schwer.py hand-knight3/log/vergleich.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P C:/Projekte/machines/renders/hd-parts/rad/kacheln.py -- $W-vergleich.png 3 900 $W-orig-a-0_5.png $W-jetzt-a-0_5.png $W-3-a-0_5.png $W-orig-b-0_5.png $W-jetzt-b-0_5.png $W-3-b-0_5.png; echo code $?
