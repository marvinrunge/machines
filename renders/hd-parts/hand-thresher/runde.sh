#!/bin/bash
# runde.sh <bau size> <views>...  build, paint, mount, photograph with plasma rifles
cd /c/Projekte/machines/renders/hd-parts/hand-thresher; n=$1; shift; bash bau.sh bau=$n ao lack setzen || exit 1
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" mass.py ../probe-hand/AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2.json | grep "all\|body\|legs"; bash s.sh plasma Hd "$@"
