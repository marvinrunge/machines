#!/bin/bash
# k.sh <out.png> <columns> <px> <pictures>...   tiles
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" /c/Projekte/machines/renders/hd-parts/rad/schwer.py - "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P C:/Projekte/machines/renders/hd-parts/rad/kacheln.py -- "$@" >/dev/null
