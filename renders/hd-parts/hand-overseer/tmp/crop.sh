# crop.sh <out name> <tile> <picture name:x0:y0:x1:y1>...   pictures from rad/bild without .png
cd /c/Projekte/machines/renders/hd-parts; R=C:/Projekte/machines/renders/hd-parts; o=$1; s=$2; shift 2; A=()
for q in "$@"; do A+=("$R/rad/bild/${q%%:*}.png:${q#*:}"); done
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" rad/schwer.py $R/hand-overseer/tmp/k.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P hand-overseer/tmp/crop.py -- $R/hand-overseer/tmp/$o.png $s "${A[@]}"
