cd /c/Projekte/machines/renders/hd-parts/innen; o=$1; shift; F=""; for x in "$@"; do F="$F $PWD/${x%:*}/licht/neu-${x#*:}.png"; done
F=$(echo $F | sed 's#/c/#C:/#g')
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" ../rad/schwer.py - "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P C:/Projekte/machines/renders/hd-parts/innen/licht/dicht.py -- C:/Projekte/machines/renders/hd-parts/innen/licht/$o.png 2 1000 625 $F > /dev/null; ls -la licht/$o.png
