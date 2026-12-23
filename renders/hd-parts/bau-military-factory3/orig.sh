cd C:/Projekte/machines/renders/hd-parts; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
for f in factory3 factory4 factory5 lab1 lab3; do "$P" bau-teile/bau.py bau-military-$f original=35_25,35_40,215_30,0_8,90_10 > bau-military-$f/orig.txt 2>&1; done
