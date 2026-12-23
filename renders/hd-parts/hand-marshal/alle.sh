cd /c/Projekte/machines/renders/hd-parts/hand-marshal
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$PY" ../rad/schwer.py log/pruef.log "$BL" -b --factory-startup --python-exit-code 1 -P pruef.py; grep -a "RESULT turn\|Error" log/pruef.log | cut -c1-100
for x in "w-1 325_25" "w-2 325_25,35_25" "w-3 325_25" "w-4 325_25,215_20" "r-0 90_5,325_25" "r-4 215_20" "leer 325_25"; do bash s.sh $x; done
RACES=1 bash s.sh haupt 35_25; bash s.sh paar 35_20; bash s.sh dreh 215_20; echo FERTIG
