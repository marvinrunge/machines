# lauf.sh <views> <steps of einheit.py: bau=... ao lack ...>: builds, puts together, sets light and belt rate, takes pictures
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; V=$1; shift; F=hand-gruntwaffen
[ $# -gt 0 ] && { "$PY" rad/einheit.py $F "$@" || exit 1; }
"$PY" rad/einheit.py $F setzen && "$PY" $F/nach.py licht && "$PY" rad/einheit.py $F bild=$V
