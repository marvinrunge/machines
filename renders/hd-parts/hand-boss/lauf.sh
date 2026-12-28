# lauf.sh <bau step> [ao] [lack...] -- <setzen, bild>: the steps of einheit.py; the Boss 2's engines are turned out of the Boss 1's after bau, the bomb's blue light comes after lack
PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; cd /c/Projekte/machines/renders/hd-parts; A=(); while [ $# -gt 0 ] && [ "$1" != -- ]; do A+=("$1"); shift; done; shift
for a in "${A[@]}"; do "$PY" rad/einheit.py hand-boss "$a" || exit 1; case $a in bau*) "$PY" hand-boss/drehen.py > hand-boss/log/drehen.txt || exit 1;; esac; done
[ -f hand-boss/bombe/bau/karten.npz ] && [ -d ../../classic/meshy/textures/administrator-2-boss-bomb-hand ] && { "$PY" hand-boss/licht.py || exit 1; }
[ $# -gt 0 ] && "$PY" rad/einheit.py hand-boss "$@"
echo ENDE
