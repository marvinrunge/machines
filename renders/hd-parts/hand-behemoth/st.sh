#!/bin/bash
# st.sh <look> <prefix> <az_el>...: Studio pictures through the queue
cd /c/Projekte/machines/renders/hd-parts; l=$1; p=$2; shift 2
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" rad/schwer.py - "C:/Program Files/Git/bin/bash.exe" rad/studio.sh BEHEMOTH $p $l "$@"
