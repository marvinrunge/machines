#!/bin/bash
# alles.sh: the last round at full size and every picture (long: run it in the background). blatt.sh makes the sheets
cd /c/Projekte/machines/renders/hd-parts/hand-phantom; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
if [ "$1" != bild ]; then bash bau.sh bau=2048 ao lack setzen || exit 1; fi
"$PY" paar.py; RACES=1 bash s.sh neu Hd 35_25; bash s.sh neu Hd 215_20 0_5 90_5; bash s.sh paar Hd 35_25
w() { bash h.sh $1 $2 $3 0 20; bash h.sh $1-vorn $2 $3 $V 3; }
V=${V:--35}; w leer - -; w plasma PLASMA_RIFLE PLASMA_RIFLE; w puls PULSE_RIFLE PULSE_RIFLE; w auto AUTO_CANNON AUTO_CANNON; w bolter HEAVY_BOLTER1 HEAVY_BOLTER1; echo FERTIG
