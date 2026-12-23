# the screen lies higher under a flatter grating; then the match scenes and the three sheets, after r5.sh
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
until grep -q FERTIG bau-military-factory/log2.txt; do sleep 3; done; : > bau-civilian-lab/g2.txt
"$P" bau-teile/bau.py bau-civilian-lab bau=2048:vorn setzen ao lack setzen sicht bild=35_25,35_40,215_30,0_8,90_10 offen=0_8 rassen=35_40 > bau-civilian-lab/log.txt 2>&1
g() { "$P" bau-teile/gefecht.py "$@" >> bau-civilian-lab/g2.txt 2>&1; }
g bau-civilian-lab name=tor fokus=752,697,30,27,62 ab=3 n=16,0.35 rein="20,-3;22,2"
g bau-civilian-lab name=arbeit fokus=741,697,40,30,60 ab=16 n=3,1.5 rein="20,-3"
g bau-military-factory name=halle fokus=745,697,30,50,58 ab=6 n=3,1.5 viel=3 rein="-60,-40"
g bau-military-factory name=hinten fokus=755,697,28,48,230 ab=8 n=2,2 viel=3 rein="60,-40"
for t in vergleich nah; do "$P" rad/schwer.py bau-military-factory/log/tafel-$t.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P bau-teile/bau_tafel.py -- C:/Projekte/machines/renders/hd-parts/bau-military-factory/tafel-$t.json; grep -E "RESULT|Error" bau-military-factory/log/tafel-$t.log >> bau-civilian-lab/g2.txt; done
echo FERTIG >> bau-civilian-lab/g2.txt
