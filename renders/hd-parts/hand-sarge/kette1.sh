P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts
until grep -q FERTIG hand-sarge/log/kaesten.txt; do sleep 3; done
[ -f hand-sarge/kaesten/bau/kern2.npz ] || { echo "no pieces"; echo FERTIG; exit; }
bash hand-sarge/bau.sh ao:kaesten lack:kaesten
rm -rf hand-sarge/log/probe-b; mkdir -p hand-sarge/log/probe-b; for f in probe-hand/*.json; do ln "$f" hand-sarge/log/probe-b/; done
"$P" hand-sarge/anbau.py C:/Projekte/machines/renders/hd-parts/hand-sarge/log/probe-b
until grep -q FERTIG hand-sarge/log/spielbau.txt; do sleep 3; done
"$P" rad/schwer.py hand-sarge/log/w1.txt "$P" hand-sarge/waffen.py all-reaper5@0@b all-reaper4@0@b all-gorilla5@0@b schwer@0@b reaper@0@b; cat hand-sarge/log/w1.txt; echo FERTIG
