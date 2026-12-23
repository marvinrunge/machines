#!/bin/bash
# beide.sh <size> <n>...: model carriers, previews on one sheet rad/sicht-tafel.png
H=C:/Projekte/machines/renders/hd-parts; cd $H; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; s=$1; shift; L=""
for c in "$@"; do (cd carrier$c/bau; timeout 130 "$B" -b --factory-startup --python-exit-code 1 -P modell.py -- $s > lauf.log 2>&1); echo $c; grep -E "RESULT (tri|bak|pain|h)|Error|line [0-9]" carrier$c/bau/lauf.log | grep -v HIPEW; L="$L $H/carrier$c/bau/sicht.png"; done
"$B" -b --factory-startup -P C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad/tafel6.py -- $H/rad/sicht-tafel.png 1 $L >/dev/null 2>&1
