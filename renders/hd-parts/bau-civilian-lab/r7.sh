# the lab's doors once more from their first movement, nothing selected; after r6.sh
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
until grep -q FERTIG bau-civilian-lab/g2.txt; do sleep 3; done
"$P" bau-teile/gefecht.py bau-civilian-lab name=tor fokus=752,697,30,27,62 ab=0.6 n=18,0.4 rein="20,-3;22,2" > bau-civilian-lab/g3.txt 2>&1
echo FERTIG >> bau-civilian-lab/g3.txt
