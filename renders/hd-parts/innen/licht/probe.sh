PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/innen
for x in "$@"; do timeout 170 "$PY" licht/spiel.py ${x%:*} neu ${x#*:}; done
