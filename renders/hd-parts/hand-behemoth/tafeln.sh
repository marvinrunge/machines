#!/bin/bash
# tafeln.sh: the sheets and comparisons (the Studio pictures of one view share their scale, so 5 and Titan stand in true relative size)
cd /c/Projekte/machines/renders/hd-parts/hand-behemoth; Z="bash zeig.sh"
cp /c/Projekte/machines/renders/hd-parts/rad/bild/hand-behemoth-roh-0-35_25/behemoth/behemoth-4-races.png ../rad/bild/hand-behemoth-races-4.png; cp ../rad/bild/hand-behemoth-roh-0-35_25/behemoth/behemoth-5-races.png ../rad/bild/hand-behemoth-races-5.png
$Z hand-titan 4 760 760 hand-titan-a-35_25 hand-titan-a-215_20 hand-titan-a-0_5 hand-titan-a-90_5
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" ../rad/schwer.py log/paar.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P paar.py; grep RESULT log/paar.log
$Z hand-titan-vergleich 2 1400 950 hand-titan-ref hand-titan-v-35_25 hand-titan-a-35_25 hand-titan-paar
$Z hand-behemoth-vergleich 3 1000 800 hand-behemoth-o-4-35_25 hand-behemoth-v-4-35_25 hand-behemoth-4-a-35_25 hand-behemoth-o-5-35_25 hand-behemoth-v-5-35_25 hand-behemoth-5-a-35_25
$Z hand-behemoth-rassen 2 1000 1070 hand-behemoth-races-4 hand-behemoth-races-5
$Z hand-behemoth-posen 6 480 480 $(for l in 4 5 6; do for t in 0.2 0.62 0.85; do for v in 50_20 340_35; do echo hand-behemoth-pose-$l-$t-$v; done; done; done)
echo TAFELN
