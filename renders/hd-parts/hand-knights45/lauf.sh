#!/bin/bash
# lauf.sh <step>...: einheit.py's steps, with this family's own ones after lack (gruen.py) and setzen (nachher.py)
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; H=hand-knights45
for s in "$@"; do
 "$PY" rad/einheit.py $H $s 2>&1 | cut -c1-240; [ ${PIPESTATUS[0]} = 0 ] || exit 1
 case $s in
  lack|lack:*plasma*) "$PY" rad/schwer.py $H/log/gruen.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P $H/gruen.py || exit 1; grep RESULT $H/log/gruen.log;;
  setzen) "$PY" $H/nachher.py || exit 1;;
 esac
done
