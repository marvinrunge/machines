#!/bin/bash
# reaper3_bild.sh: painted anew, then old and new side by side -> rad/bild/r3-1.png
cd /c/Projekte/machines/renders/hd-parts/rad; bash reaper3.sh karten | grep -v feet | cut -c1-260; bash reaper3.sh lack | grep -v "zutaten\|0$" | cut -c1-120
export MACHINES_HD_TRIAL=C:/Projekte/machines/renders/hd-parts/probe-modelle; RACES=1 bash studio.sh ASSASSIN r3neu Hd 35_25 215_20 0_5 > /dev/null; P=C:/Projekte/machines/renders/hd-parts/rad/bild; grep -c ERROR bild/t-r3neu-*.log
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 -P kacheln.py -- $P/r3-1.png 2 1100 $P/r3alt-3-35_25.png $P/r3neu-3-35_25.png $P/r3alt-3-215_20.png $P/r3neu-3-215_20.png 2>&1 | grep Error
