PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/innen
for n in a b c d; do ZUSATZ=-f$n NACH=0.3 MACHINES_SCREENSHOT_FRAMES=12,0.4 timeout 90 "$PY" licht/spiel_ein.py garrison-1 alt 1 >/dev/null; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P licht/hell.py | grep HELL
