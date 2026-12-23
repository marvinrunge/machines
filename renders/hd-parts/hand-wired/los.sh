#!/bin/bash
# los.sh <size>: builds the mounts, soft shade, worn paint, puts the six machines together
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; H=C:/Projekte/machines/renders/hd-parts; A=dozer+builder+behemoth+spy3+spy5+geo3
"$PY" rad/einheit.py hand-wired bau=$1 && "$PY" hand-wired/wired.py ao && "$PY" rad/schwer.py hand-wired/log/ao.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P rad/weit_ao.py -- $H/hand-wired/log/ao.json 0.6 hand-wired/halter:wired-mount-hand=${A//+/,} with=$A && "$PY" rad/einheit.py hand-wired lack && "$PY" hand-wired/wired.py setzen || { echo FAILED; tail -n 5 hand-wired/log/ao.log; }
