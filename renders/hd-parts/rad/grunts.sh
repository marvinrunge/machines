#!/bin/bash
# grunts.sh [modell <size>] [ao] : hand-built Grunts: model anew, soft shade of each part, paint, put together, pictures -> bild/gh-GRUNT-<n>-<az_el>.png
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; BP="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; Z=C:/Projekte/machines/renders/hd-parts/probe-grunts; F="grunt1 grunt2 grunt3 bolter hbolter"
if [ "$1" = modell ]; then bash rad/parallel.sh $2 grunt1 grunt2 bolter; bash rad/parallel.sh $2 grunt3 hbolter; shift 2; "$BP" rad/grunts.py ohne-arm > grunt1/bau/einbau.log 2>&1; fi
if [ "$1" = ao ]; then
 ao() { "$B" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- $Z/ao/$1.json $2 "${@:3}" > $Z/$1.log 2>&1 || tail -3 $Z/$1.log; }
 ao AGGRESSOR_1_GRUNT_R_BOLTER 1.1 grunt1:aggressor-1-grunt-hand=hip bolter:grunt-bolter-hand=bltr.cdf & ao AGGRESSOR_2_GRUNT_L_BOLTER 1.1 grunt2:aggressor-2-grunt-hand=hip,body,r_trs & ao AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2 1.4 grunt3:aggressor-3-grunt-hand=hip,body,r_trs hbolter:grunt-heavy-bolter-hand=r_shoulder,r_gun,recoil & wait; fi
bash rad/lackiere.sh -k $F zutaten | cut -c1-200; "$BP" rad/grunts.py | grep -v "^$"
MACHINES_HD_TRIAL=$Z RACES=1 bash rad/studio.sh GRUNT gh Hd 35_25 215_20 0_5 90_5 > /dev/null; echo "errors $(cat rad/bild/t-gh-*.log | grep -v "leaked\|RID" | grep -c ERROR)"
P=C:/Projekte/machines/renders/hd-parts/rad/bild; "$B" -b --factory-startup --python-exit-code 1 -P rad/kacheln.py -- $P/gh.png 3 1100 $P/gh-{1,2,3}-35_25.png $P/gh-{1,2,3}-215_20.png | grep Error; exit 0
