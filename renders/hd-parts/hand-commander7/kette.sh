# kette.sh   the last round: hull again, then the running build of the autos awaited, repair, shade, paint, machine, pictures
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; C=hand-commander7
for i in 1 2 3; do "$PY" rad/einheit.py $C bau=2048:rumpf > $C/log/rumpf.txt 2>&1 && break; done
until grep -q FERTIG $C/log/schurze.txt; do sleep 3; done
for t in rumpf schurze autos; do "$PY" rad/rein.py $C/$t; done >> $C/log/rumpf.txt 2>&1
bash $C/bau.sh ao lack setzen && bash $C/bilder.sh > $C/log/bilder.txt 2>&1
