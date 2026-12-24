# bau.sh <size> [pieces]: build and bake;  bau.sh ao: soft shade;  bau.sh lack [pieces]: paint (KARTEN=1 first bakes its two maps). Run it through a.sh, which holds the queue
cd /c/Projekte/machines/renders/hd-parts; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; H=C:/Projekte/machines/renders/hd-parts; F=hand-spinne; mkdir -p $F/log $F/tmp
S=$1; shift; P=${@:-rumpf bein}
declare -A TX=([rumpf]=l7-spinne-hand [bein]=l7-spinne-leg-hand) MS=([rumpf]=0.27 [bein]=0.19) K1=([rumpf]=.046 [bein]=.032) K2=([rumpf]=.30 [bein]=.22)
run() { l=$F/log/$1.log; shift; "$BL" "$@" > $l 2>&1 || { echo "FAILED $l"; grep -E "Error|, line " $l | tail -4; exit 1; }; grep -E "RESULT (tri|panel|weit|lack|baked)" $l | cut -c1-230; }
case $S in
 ao) "$PY" $F/setzen.py $H/$F/tmp/ao.json; run ao -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- $H/$F/tmp/ao.json .9 $F/rumpf:l7-spinne-hand=hips,head $F/bein:l7-spinne-leg-hand=r1_thigh,r1_shin,r1_toe;;
 lack) for p in $P; do [ -n "$KARTEN" ] && run karten-$p -b $F/$p/bau/szene.blend --python-exit-code 1 -P rad/mehr_karten.py -- $H/$F/$p/bau ${K1[$p]} ${K2[$p]}
   echo "{\"textur\": \"${TX[$p]}\", \"mass\": ${MS[$p]}, \"toene\": {}}" > $F/$p/bau/lack.json; run lack-$p -b --factory-startup --python-exit-code 1 -P rad/lackiere.py -- $F/$p zutaten; done;;
 *) for p in $P; do mkdir -p $F/$p/bau; run bau-$p -b --factory-startup --python-exit-code 1 -P $F/$p/modell.py -- $S; done; "$PY" rad/rein.py $(for p in $P; do echo $F/$p; done);;
esac
