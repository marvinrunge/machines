PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/innen
NACH=2 MACHINES_SCREENSHOT_KEYS=S MACHINES_SCREENSHOT_FRAMES=4,2.5 timeout 120 "$PY" licht/raus.py garrison-1 alt 0
RASSE=Red timeout 100 "$PY" licht/spiel_ein.py garrison-1 alt 1
W=neu W2=renders/hd-parts/innen/licht NACH=90 MACHINES_PERF=12 timeout 150 "$PY" licht/perf.py garrison-1 neu 1 >/dev/null; grep -h '^perf: [0-9]' garrison-1/licht/perf-neu/*.log | tail -3 | cut -c1-60
