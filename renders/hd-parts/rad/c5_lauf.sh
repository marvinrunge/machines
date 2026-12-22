#!/bin/bash
# c5_lauf.sh [bau]: Commander 5 trial in my own textures: (bau = hull modelled and baked anew), painted, assembled, five pictures, compared
cd /c/Projekte/machines/renders/hd-parts; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; H=administrator-5-commander-hand-2; P=C:/Projekte/machines/renders/hd-parts/rad/bild
[ "$1" = bau ] && { bash rad/modell.sh 2048 c5rumpf & bash rad/modell.sh 2048 c5duese & wait; }
own() { "$B" -b --factory-startup --python-exit-code 1 -P rad/c5_eigen.py -- $1 $2 2>&1 | grep -E "Error|painted"; }
own c5rumpf $H-eigen & own c5duese $H-hv-eigen & wait
[ -f $P/c5Alt-5-35_25.png ] || for a in 35_25 0_0 215_20 90_0 180_0; do cp $P/c5ZweiE-5-$a.png $P/c5Alt-5-$a.png; done
bash rad/c5_probe.sh c5ZweiE hand2-eigen -eigen
"$B" -b --factory-startup --python-exit-code 1 -P rad/vergleich.py -- $P/z-c5e.png 1200 35_25,215_20 "c5Original-5=Original" "c5Alt-5=vorher" "c5ZweiE-5=jetzt" 2>&1 | grep -E "RESULT|Error"
"$B" -b --factory-startup --python-exit-code 1 -P rad/nahbild.py -- $P/z-nah.png 1000 "0,.25,.55,.35;0,.58,.55,.42" $P/c5Hd-5-35_25.png $P/c5ZweiE-5-35_25.png 2>&1 | grep Error
git -C /c/Projekte/machines status --short classic/built/models/red/ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2.json
