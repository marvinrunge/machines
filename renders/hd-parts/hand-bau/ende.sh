#!/bin/bash
# ende.sh: after bau and ao: paint, assemble, pictures, bent poses, close-ups, comparison
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
for f in hand-dozer hand-builder; do bash hand-bau/los.sh $f setzen bild=35_25,215_20,0_5,90_5 > hand-bau/$f-2.txt 2>&1 & done; wait
bash hand-bau/zeig.sh hand-bau-nah 3 800 750 hand-dozer-1-a-35_25@0,.0,.62,.62 hand-dozer-1-a-35_25@.45,.35,1,1 hand-dozer-1-a-215_20@.25,0,1,.6 hand-builder-3-a-35_25@0,0,.65,.5 hand-builder-3-a-35_25@.3,.4,1,.9 hand-builder-3-a-215_20@.2,0,1,.7
"$PY" hand-bau/pose.py CONSTRUCTOR_1_DOZER DOZER 35_25 0.6 > hand-bau/p.txt 2>&1 & "$PY" -c "import time; time.sleep(1)"; wait
"$PY" hand-bau/pose.py CONSTRUCTOR_3_BUILDER BUILDER 35_25 0.5 >> hand-bau/p.txt 2>&1
bash hand-bau/zeig.sh hand-bau-posen 2 1000 900 hand-bau-pose-DOZER-0.6 hand-bau-pose-BUILDER-0.5
bash hand-bau/zeig.sh hand-bau-vergleich 3 1000 800 hand-bau-oDOZER-1-35_25 hand-bau-vDOZER-1-35_25 hand-dozer-1-a-35_25 hand-bau-oBUILDER-3-35_25 hand-bau-vBUILDER-3-35_25 hand-builder-3-a-35_25
P="35_25 215_20 0_5 90_5"; l=""; for T in dozer-1 builder-3; do for v in $P; do l="$l hand-$T-a-$v"; done; done; bash hand-bau/zeig.sh hand-bau-blatt 4 900 840 $l
