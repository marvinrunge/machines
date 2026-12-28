#!/bin/bash
# tafel.sh <out.png> <columns> <tile px> <pictures in bild/, without .png>...
cd /c/Projekte/machines/renders/hd-parts/hand-proto; o=$1 c=$2 s=$3; shift 3; L=(); for p in "$@"; do case $p in *.png) L+=("$p");; *) L+=("C:/Projekte/machines/renders/hd-parts/hand-proto/bild/$p.png");; esac; done
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" ../rad/schwer.py log/tafel.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P ../rad/kacheln.py -- "C:/Projekte/machines/renders/hd-parts/hand-proto/$o" $c $s "${L[@]}"; ls -la $o
