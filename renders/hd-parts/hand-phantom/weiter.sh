#!/bin/bash
# weiter.sh <size> [pictures az_el ...]: everything that is older than its sources, step by step with stamps in log/, so that a stopped run goes on where it was. Says FERTIG at the end
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; R=C:/Projekte/machines/renders/hd-parts; cd /c/Projekte/machines/renders/hd-parts; L=hand-phantom/log; S=$1; shift
one() { t=$1; tex=$2; nodes=$3
 if [ ! $L/$t.bau-$S -nt hand-phantom/$t/modell.py ]; then cp hand-phantom/$t/modell.py $L/$t.py; touch $L/$t.start; "$PY" rad/einheit.py hand-phantom bau=$S:$t | cut -c1-220; [ hand-phantom/$t/bau/$4.npz -nt $L/$t.start ] || return; "$PY" rad/rein.py hand-phantom/$t | cut -c1-120; touch -r $L/$t.start $L/$t.bau-$S; touch $L/$t.neu; fi
 if [ ! $L/$t.ao -nt $L/$t.neu ] && [ $S = 2048 ]; then "$PY" hand-phantom/setzen.py ao; cp $L/ao.json $L/ao-$t.json; "$PY" rad/schwer.py $L/ao-$t.log "$BL" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- $R/$L/ao-$t.json 1.6 hand-phantom/$t:$tex=$nodes || { echo ao $t failed; return; }; grep "RESULT weit" $L/ao-$t.log; touch $L/$t.ao; rm -f $L/$t.lack; fi
 if [ ! $L/$t.lack -nt $L/$t.neu ]; then "$PY" rad/einheit.py hand-phantom lack:$t | cut -c1-80; [ $X/$tex/lack.png -nt $L/$t.neu ] || return; touch $L/$t.lack; fi; echo "$t ok"; }
X=/c/Projekte/machines/classic/meshy/textures
one rumpf spy-locator-6-hand hip,head kopf > $L/w-rumpf.txt 2>&1 & one mantel spy-locator-6-cloak-hand blatt,r_hv blatt > $L/w-mantel.txt 2>&1 & wait; cat $L/w-rumpf.txt $L/w-mantel.txt
grep -q "rumpf ok" $L/w-rumpf.txt && grep -q "mantel ok" $L/w-mantel.txt || exit 1
P=hand-phantom; M=probe-hand/SPY_LOCATOR_6.json; if [ ! $M -nt $L/rumpf.lack ] || [ ! $M -nt $L/mantel.lack ] || [ ! $M -nt $P/setzen.py ]; then "$PY" $P/setzen.py || exit 1; fi
for v in "$@"; do [ rad/bild/hand-phantom-neu-$v.png -nt $M ] || bash $P/s.sh neu Hd $v & done; wait
for v in "$@"; do [ rad/bild/hand-phantom-neu-$v.png -nt $M ] || exit 1; done; echo FERTIG
