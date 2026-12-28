# last round of the lab, after ../bau-military-factory/ende.sh; then both sheets
cd "$(dirname "$0")/.."; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
until grep -q FERTIG bau-military-factory/ende.txt; do sleep 3; done
"$P" bau-teile/bau.py bau-civilian-lab bau=2048:vorn setzen ao lack setzen sicht bild=35_25,35_40,215_30,0_8,90_10 offen=0_8,35_25 > bau-civilian-lab/log.txt 2>&1
for t in vergleich nah; do "$P" rad/schwer.py bau-military-factory/log/tafel-$t.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P bau-teile/bau_tafel.py -- C:/Projekte/machines/renders/hd-parts/bau-military-factory/tafel-$t.json; grep -E "RESULT|Error" bau-military-factory/log/tafel-$t.log; done
echo FERTIG
