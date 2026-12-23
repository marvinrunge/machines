# lauf.sh <steps of einheit.py before the light> -- <steps after>
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; A=(); while [ $# -gt 0 ] && [ "$1" != -- ]; do A+=("$1"); shift; done; shift
[ ${#A[@]} -gt 0 ] && { "$PY" rad/einheit.py hand-overseer "${A[@]}" || exit 1; }
"$PY" hand-overseer/licht.py && [ $# -gt 0 ] && "$PY" rad/einheit.py hand-overseer "$@"
