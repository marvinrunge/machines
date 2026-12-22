#!/bin/bash
# meshy.sh <folder> <sheet.png> [part of the sheet]: a hand-built machine (modell.sh at 2048 first) coloured by Meshy after its drawing, 10 credits.
# The answer stays in <folder>/bau/m-vier and is used again; -neu as fourth word asks for a new one (the old one is kept as m-vier-alt).
H=C:/Projekte/machines/renders/hd-parts; cd /c/Projekte/machines/renders/hd-parts; n=$1; b=$H/$n/bau; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; PY="$LOCALAPPDATA/Google/Cloud SDK/google-cloud-sdk/platform/bundledpython/python.exe"
[ "$4" = -neu ] && [ -d $n/bau/m-vier ] && mv $n/bau/m-vier $n/bau/m-vier-alt-$(date +%H%M%S)
[ "$2" = - ] || "$B" -b --factory-startup --python-exit-code 1 -P rad/ansichten.py -- $H/$2 $b $3 > $n/bau/an.log 2>&1 || { tail -5 $n/bau/an.log; exit 1; }
if [ ! -f $n/bau/m-vier/base_color.png ]; then
 "$B" -b $n/bau/szene.blend --python-exit-code 1 -P rad/hoch.py -- glb $b 2>&1 | grep -E "RESULT|Error"
 "$PY" $H/rad/meshy_farbe.py $b/m-vier $b/hoch.glb $b/v-vorn.png $b/v-seite.png $b/v-hinten.png $b/v-schraeg.png 2>&1 | tail -1 | cut -c1-300
fi
"$B" -b $n/bau/szene.blend --python-exit-code 1 -P rad/hoch.py -- bake $b $b/m-vier 2>&1 | grep -E "RESULT|Error"
"$B" -b --factory-startup --python-exit-code 1 -P $n/bau/modell.py -- paint 2>&1 | grep -E "RESULT|Error"
