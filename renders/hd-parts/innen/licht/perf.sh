PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts/innen; export NACH=90 MACHINES_PERF=16
for b in garrison-1:1 pod-1-ion:0; do for w in alt neu; do export W=$w; [ $w = alt ] && export W2=renders/hd-parts/innen/licht/alt || export W2=renders/hd-parts/innen/licht
timeout 150 "$PY" licht/perf.py ${b%:*} neu ${b#*:} >/dev/null; echo "$b $w $(grep -h '^perf: [0-9]' ${b%:*}/licht/perf-$w/*.log | tail -8 | cut -c1-105 | awk "{f+=\$2; g+=\$9; n++; print} END{print \"MITTEL gpu\", g/n}")"; done; done
unset MACHINES_PERF; sed 's#/licht/"; os#/licht/raus-"; os#' licht/spiel.py > licht/raus.py; NACH=4 MACHINES_SCREENSHOT_KEYS=W MACHINES_SCREENSHOT_FRAMES=4,3 timeout 120 "$PY" licht/raus.py garrison-1 alt 1
