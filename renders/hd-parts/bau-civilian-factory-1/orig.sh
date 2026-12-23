cd C:/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
for f in civilian-factory-1 civilian-factory-3 civilian-factory-5 civilian-lab-3 garrison-1; do "$PY" bau-teile/bau.py bau-$f original=35_25,35_40,215_30,0_8,90_10,270_10,180_10,0_89; rm -rf bau-$f/studio; done
