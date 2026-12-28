# waits for a build that already runs (einheit.py, process id $1), then the rest of the round
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
while powershell -NoProfile -Command "if (Get-Process -Id $1 -ErrorAction SilentlyContinue) {exit 0} else {exit 1}"; do sleep 5; done
for t in rumpf schurze autos; do "$PY" rad/rein.py hand-commander7/$t; done; shift; bash hand-commander7/bau.sh "$@"
