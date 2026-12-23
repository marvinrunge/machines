# fuller yellow: paint again, pictures again, after r4.sh
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
until grep -q FERTIG bau-civilian-lab/g.txt; do sleep 3; done
"$P" bau-teile/bau.py bau-civilian-lab lack:hinten sicht=dach,ganz bild=35_25,35_40,215_30 rassen=35_40 > bau-civilian-lab/log2.txt 2>&1
"$P" bau-teile/bau.py bau-military-factory lack:schlot,platz sicht bild=35_25,215_30 > bau-military-factory/log2.txt 2>&1
echo FERTIG >> bau-military-factory/log2.txt
