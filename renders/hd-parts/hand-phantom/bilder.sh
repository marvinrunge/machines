#!/bin/bash
# bilder.sh: every picture of the present model through stapel.py, one place in the queue for seven; go on until ALLES stands in log/st-*.txt
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; "$PY" hand-phantom/paar.py
s() { n=$1; shift; for i in 1 2; do "$PY" rad/schwer.py hand-phantom/log/st-$n.txt "$PY" hand-phantom/stapel.py "$@"; grep -q ALLES hand-phantom/log/st-$n.txt && break; done; cat hand-phantom/log/st-$n.txt; }
s a neu:35_25:races neu:0_5 neu:90_5 neu:180_10 neu:215_20 paar:35_25 HEAVY_BOLTER2+PLASMA_RIFLE:180 &
s b leer PLASMA_RIFLE PULSE_RIFLE AUTO_CANNON BOLTER ELECTRIC_CHARGE FLAME_THROWER2 HEAVY_BOLTER1 HEAVY_BOLTER2 PLASMA_CANNON1 PULSE_CANNON MULTI_LAUNCHER3 MULTI_LAUNCHER4 MULTI_LAUNCHER5 &
s c leer-vorn PLASMA_RIFLE-vorn PULSE_RIFLE-vorn AUTO_CANNON-vorn BOLTER-vorn ELECTRIC_CHARGE-vorn FLAME_THROWER2-vorn HEAVY_BOLTER1-vorn HEAVY_BOLTER2-vorn PLASMA_CANNON1-vorn PULSE_CANNON-vorn MULTI_LAUNCHER3-vorn MULTI_LAUNCHER4-vorn MULTI_LAUNCHER5-vorn & wait
