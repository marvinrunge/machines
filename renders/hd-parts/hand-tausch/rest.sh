PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/hand-tausch
"$PY" bild.py neu 35_25,215_20,0_0 only=TECH_BOY; "$PY" bild.py neu 35_25,215_20,0_0 only=RESOURCE
"$PY" bild.py neu 35_25 races only=BOLTER_X2; "$PY" bild.py neu 35_25 races only=APC
until grep -q ENDE log/alt.txt; do sleep 5; done; "$PY" bild.py alt 35_25,215_20,0_0 only=TECH_BOY
"$PY" bild.py neu 0_-30,120_-10 only=TURRET; "$PY" bild.py neu 160_60 only=RESOURCE; echo FERTIG
