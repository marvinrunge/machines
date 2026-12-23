#!/bin/bash
# tafel.sh <out.png> <columns> <pictures in rad/bild without .png>...
W=C:/Projekte/machines/renders/hd-parts/rad/bild; o=$1; c=$2; shift 2; L=""; for f in "$@"; do L="$L $W/$f.png"; done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad/tafel6.py -- $W/$o $c $L > /dev/null 2>&1
