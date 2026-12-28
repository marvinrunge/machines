# blatt.sh <out.png> <cols> <w> <h> <files...>  : contact sheet, own helper
cd C:/Projekte/machines/renders/hd-parts; o=$1; c=$2; w=$3; h=$4; shift 4; j=bau-civilian-factory-1/blatt-$$.json
{ printf '{"aus":"%s","spalten":%s,"breite":%s,"hoehe":%s,"bilder":[' $o $c $w $h; s=""; for f in "$@"; do printf '%s["%s","%s"]' "$s" "$(basename $f .png)" "$f"; s=,; done; printf ']}'; } > $j
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P bau-teile/bau_tafel.py -- C:/Projekte/machines/renders/hd-parts/$j 2>&1 | grep -E "RESULT|Error"; rm $j
