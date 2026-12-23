# bilder.sh   the pictures in three places of the queue, each asked for again when none came free; the sheets come from blaetter.ps1
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BA="C:/Program Files/Git/usr/bin/bash.exe"; C=hand-commander7
go() { local f=$C/log/$1.txt i; shift; rm -f $f; for i in 1 2 3 4; do "$PY" rad/schwer.py $f "$BA" -l $C/stapel.sh "$@"; [ -s $f ] && break; done; }
go st1 haupt:35_25:races haupt:215_20 leer:325_20 & go st2 haupt:35_-12 reihe:35_15 w-b:325_20 & go st3 haupt:0_5 haupt:90_5 w-c:325_20 & wait
