#!/bin/bash
# zeig.sh <out name> <columns> <tile w> <tile h> <picture name>[@cut]...   names without .png in rad/bild
cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; B=C:/Projekte/machines/renders/hd-parts/rad/bild; o=$B/$1.png; c=$2; w=$3; h=$4; shift 4; L=()
for f in "$@"; do n=${f%%@*}; r=""; [[ $f == *@* ]] && r="@${f#*@}"; L+=("$B/$n.png$r"); done
"$PY" rad/schwer.py hand-behemoth/zeig.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P hand-bau/zeig.py -- "$o" $c $w $h "${L[@]}" || tail -5 hand-behemoth/zeig.log; echo "$o"
