cd /c/Projekte/machines/renders/hd-parts; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
for i in 1 2 3 4; do o=$("$P" hand-colossus/kette.py "$@" 2>&1); c=$?; echo "$o" | grep -q "no free slot" || break; done; echo "exit $c $o"
