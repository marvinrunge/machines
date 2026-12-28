PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/innen
ZUSATZ=-x NACH=3 timeout 100 "$PY" licht/spiel_ein.py garrison-1 alt 1; ZUSATZ=-y NACH=7 timeout 100 "$PY" licht/spiel_ein.py garrison-1 alt 1
