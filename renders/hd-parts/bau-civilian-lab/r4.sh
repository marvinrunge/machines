# the match scenes, after r3.sh; one queue place at a time
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
until grep -q FERTIG bau-civilian-lab/log.txt; do sleep 3; done; : > bau-civilian-lab/g.txt
g() { "$P" bau-teile/gefecht.py "$@" >> bau-civilian-lab/g.txt 2>&1; }
g bau-civilian-lab name=tor fokus=752,697,22,24,62 ab=4 n=16,0.5 rein="20,-3;22,2"
g bau-civilian-lab name=dach fokus=741,697,48,26,60 ab=8 n=3,1.5
g bau-military-factory name=halle fokus=745,697,27,46,58 ab=6 n=3,1.5 viel=3
g bau-military-factory name=hinten fokus=739,697,30,44,215 ab=10 n=2,2 viel=3
echo FERTIG >> bau-civilian-lab/g.txt
