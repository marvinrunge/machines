cd C:/Projekte/machines/renders/hd-parts/bau-bunker
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" -u sicher.py "$@" > log.txt 2>&1
echo "exit $?" >> log.txt; grep -v RESULT log.txt | tail -n 20
