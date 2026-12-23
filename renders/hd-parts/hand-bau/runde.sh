#!/bin/bash
# runde.sh <size> : everything for both families, then two poses each and a sheet
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; V=35_25,215_20,0_5,90_5
bash hand-bau/los.sh hand-dozer bau=$1 ao lack setzen bild=$V > hand-bau/d.txt 2>&1 & bash hand-bau/los.sh hand-builder bau=$1 ao lack setzen bild=$V > hand-bau/b.txt 2>&1; wait
"$PY" hand-bau/pose.py CONSTRUCTOR_1_DOZER DOZER 35_25 0.3 0.6 > hand-bau/p.txt 2>&1; "$PY" hand-bau/pose.py CONSTRUCTOR_3_BUILDER BUILDER 35_25 0.3 0.6 >> hand-bau/p.txt 2>&1
for f in b d p; do cut -c1-200 hand-bau/$f.txt; done
