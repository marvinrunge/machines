# second round, final: unused parts painted, factory, lab (one queue place at a time)
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
bash bau-teile/probe/lauf.sh > bau-teile/probe/log.txt 2>&1
"$P" bau-teile/bau.py bau-military-factory bau=2048:schlot setzen ao lack setzen sicht bild=35_25,35_40,215_30,0_8,90_10 rassen=35_40 > bau-military-factory/log.txt 2>&1; echo FERTIG >> bau-military-factory/log.txt
"$P" bau-teile/bau.py bau-civilian-lab bau=2048:hinten setzen ao lack setzen sicht bild=35_25,35_40,215_30,0_8,90_10 offen=0_8 rassen=35_40 > bau-civilian-lab/log.txt 2>&1; echo FERTIG >> bau-civilian-lab/log.txt
