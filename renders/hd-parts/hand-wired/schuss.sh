#!/bin/bash
# schuss.sh <name> <turn> [race] [weapons 0..3]: all six, empty and with that many weapons, in one game run (the hero studio's "batteries" sheet, whose left half counts: 560 px, rows of 620 from 64)
#   -> rad/bild/hand-alle-roh/held-<name>.png     TRIAL=<folder> for other models
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; a=batteries
for c in dozer1 builder3 behemoth4 spy3 spy5 geo3; do
 case $c in behemoth4) W="BOLTER PLASMA_CANNON1 MULTI_LAUNCHER3";; spy3) W="BOLTER AUTO_CANNON PULSE_RIFLE";; *) W="BOLTER PLASMA_RIFLE PULSE_RIFLE";; esac
 a=$a,$c,-,-,-; for w in $(echo $W | cut -d' ' -f1-${4:-3}); do [ $c = spy5 ] && a=$a,$c,$w,$w,- || a=$a,$c,-,-,$w; done; done
"$PY" hand-alle/held.py "$1=$a@$2@${3:-red}"
