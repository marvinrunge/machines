# kette2.sh   the last round: the skirt baked again (its map file was cut off), repaired, every map checked, shade, paint, machine, pictures
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; C=hand-commander7; L=$C/log/kette.txt; : > $L
ok=; for i in 1 2 3; do "$PY" rad/einheit.py $C bau=2048:schurze >> $L 2>&1 && { ok=1; break; }; done; [ -n "$ok" ] || { echo "STOPPED skirt" >> $L; exit 1; }
"$PY" rad/rein.py $C/schurze >> $L 2>&1 || { echo "STOPPED rein" >> $L; exit 1; }
"$PY" -c "
import numpy as np
for t in ('rumpf', 'schurze', 'autos'): z = np.load('$C/' + t + '/bau/karten.npz'); print('maps', t, len([z[k].shape for k in z.files]), 'whole')" >> $L 2>&1 || { echo "STOPPED maps" >> $L; exit 1; }
bash $C/bau.sh ao lack setzen; grep -q STOPPED $C/log/lauf.txt && { echo "STOPPED bau.sh" >> $L; exit 1; }
bash $C/bilder.sh > $C/log/bilder.txt 2>&1; echo "CHAIN DONE" >> $L
