# kette3.sh   paint in one place of the queue, machine, pictures
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; C=hand-commander7; L=$C/log/kette.txt; : > $L
ok=; for i in 1 2 3; do "$PY" rad/schwer.py $C/log/lackstapel.txt "$PY" $C/lackstapel.py && { ok=1; break; }; echo "paint try $i failed" >> $L; done; [ -n "$ok" ] || { echo "STOPPED paint" >> $L; exit 1; }
echo painted >> $L; "$PY" $C/setzen.py >> $L 2>&1 || { echo "STOPPED setzen" >> $L; exit 1; }
bash $C/bilder.sh > $C/log/bilder.txt 2>&1; echo "CHAIN DONE" >> $L
