# lauf.sh <views> <steps of einheit.py: bau=... ao lack ...>: builds, puts both machines together, pictures of both (hand-geo1.png, hand-geo1-wired-...), the walk
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; V=$1; shift; F=hand-geo1
[ $# -gt 0 ] && { "$PY" rad/einheit.py $F "$@" || exit 1; }
"$PY" rad/einheit.py $F setzen && "$PY" $F/wired.py && "$PY" rad/einheit.py $F bild=$V; mkdir -p $F/tmp/w; cp probe-hand/GEO_LOCATOR_1_WIRED.json $F/tmp/w/GEO_LOCATOR_1.json
"$PY" $F/studio.py GEO_LOCATOR hand-geo1-wired Hd ${V%%,*},215_20 C:/Projekte/machines/renders/hd-parts/$F/tmp/w | grep code
[ -n "$WALK" ] && "$PY" $F/studio.py GEO_LOCATOR hand-geo1-gang Hd 60_15 C:/Projekte/machines/renders/hd-parts/probe-hand/bild-hand-geo1-0 MACHINES_STUDIO_WALK=GEO_LOCATOR_1,16 | grep code; ls rad/bild/hand-geo1-gang-roh-60_15 2>/dev/null | head -40
