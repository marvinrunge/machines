# blatt.sh <out.png> <columns> <px> <pictures>...: a sheet
cd /c/Projekte/machines/renders/hd-parts; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P rad/kacheln.py -- "$@" > hand-spinne/log/blatt.log 2>&1; echo sheet $?
