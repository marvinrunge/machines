# second round, first look: lab, then factory (one queue place at a time)
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
"$P" bau-teile/bau.py bau-civilian-lab bau=1024:hinten setzen ao lack setzen sicht=dach,hinten,ganz bild=35_40 > bau-civilian-lab/log.txt 2>&1
"$P" bau-teile/bau.py bau-military-factory bau=1024:schlot setzen ao lack setzen sicht=schlot,hinten bild=215_30 > bau-military-factory/log.txt 2>&1
echo FERTIG >> bau-military-factory/log.txt
