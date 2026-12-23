# r.sh <folder> <steps...>: one call of bau.py into <folder>/log.txt, through sicher.py
cd C:/Projekte/machines/renders/hd-parts; d=$1; shift; "/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" bau-military-factory3/sicher.py bau-teile/bau.py $d "$@" > $d/log.txt 2>&1; echo "exit $?" >> $d/log.txt; tail -n 1 $d/log.txt
