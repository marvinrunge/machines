# dran.sh <log> <step>...   runde.py, in the queue again if no place came up in 50 minutes
cd /c/Projekte/machines/renders/hd-parts; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; export RUNDELOG=$1; shift; rm -f hand-sarge/log/$RUNDELOG
for i in 1 2 3 4; do o=$("$P" hand-sarge/runde.py "$@" 2>&1); c=$?; echo "$o" | grep -q "no free slot" || break; done; echo "ENDE $c $o" >> hand-sarge/log/$RUNDELOG
