#!/bin/bash
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" ../rad/schwer.py log/stoss.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P C:/Projekte/machines/renders/hd-parts/hand-laeufer/stoss.py -- "$@"; grep "RESULT\|Error" log/stoss.log
