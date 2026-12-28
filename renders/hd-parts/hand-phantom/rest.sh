#!/bin/bash
# rest.sh <since>: every loadout picture older than the file <since>, all waiting in the queue side by side; run it again until it says FERTIG
cd /c/Projekte/machines/renders/hd-parts/hand-phantom; B=../rad/bild/hand-phantom-held; n=0
while read name l r turn rise; do [ "$B-$name.png" -nt "$1" ] && continue; n=$((n+1)); bash h.sh $name $l $r $turn $rise < /dev/null & done <<'E'
leer - - 0 20
leer-vorn - - -35 3
plasma PLASMA_RIFLE PLASMA_RIFLE 0 20
plasma-vorn PLASMA_RIFLE PLASMA_RIFLE -35 3
puls PULSE_RIFLE PULSE_RIFLE 0 20
puls-vorn PULSE_RIFLE PULSE_RIFLE -35 3
auto AUTO_CANNON AUTO_CANNON 0 20
auto-vorn AUTO_CANNON AUTO_CANNON -35 3
bolter HEAVY_BOLTER1 HEAVY_BOLTER1 0 20
bolter-vorn HEAVY_BOLTER1 HEAVY_BOLTER1 -35 3
hinten PLASMA_RIFLE PULSE_RIFLE 180 20
E
wait; [ $n = 0 ] && echo FERTIG
