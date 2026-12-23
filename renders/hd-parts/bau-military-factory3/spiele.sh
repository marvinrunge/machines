# spiele.sh <log name> <set>... : spiele.py through sicher.py
cd C:/Projekte/machines/renders/hd-parts; l=bau-military-factory3/$1.txt; shift; "/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" bau-military-factory3/sicher.py bau-military-factory3/spiele.py "$@" > $l 2>&1; tail -n 1 $l
