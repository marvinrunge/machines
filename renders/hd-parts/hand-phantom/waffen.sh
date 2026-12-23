#!/bin/bash
# waffen.sh: every light and medium weapon on the bare chassis by the game's own seating, from 35_25 and from the front -> rad/bild/hand-phantom-held-<weapon>[-vorn].png; what is newer than probe-hand/SPY_LOCATOR_6.json stays
cd /c/Projekte/machines/renders/hd-parts/hand-phantom; B=../rad/bild/hand-phantom-held; S=../probe-hand/SPY_LOCATOR_6.json; n=0
for w in ${@:-leer PLASMA_RIFLE PULSE_RIFLE AUTO_CANNON BOLTER ELECTRIC_CHARGE FLAME_THROWER2 HEAVY_BOLTER1 HEAVY_BOLTER2 PLASMA_CANNON1 PULSE_CANNON MULTI_LAUNCHER3 MULTI_LAUNCHER4 MULTI_LAUNCHER5}; do while [ $(jobs -rp | wc -l) -ge 3 ]; do sleep 1; done; g=$w; [ $w = leer ] && g=-
 [ $B-$w.png -nt $S ] || { n=1; bash h.sh $w $g $g 0 22 < /dev/null & }; [ $B-$w-vorn.png -nt $S ] || { n=1; bash h.sh $w-vorn $g $g -35 3 < /dev/null & }; done; wait; [ $n = 0 ] && echo FERTIG
