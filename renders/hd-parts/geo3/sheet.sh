#!/bin/bash
# sheet.sh <folder> <out> <columns> <names without .png ...>
S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad; W=C:/Projekte/machines/renders/hd-parts/$1
o=$2; c=$3; shift 3; a=(); for n in "$@"; do a+=("$W/$n.png"); done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S/tafel6.py -- $W/$o.png $c "${a[@]}" 2>&1 | grep -i error
