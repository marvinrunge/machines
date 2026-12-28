#!/bin/bash
# los.sh <size> <views> [pieces]: builds, shades, paints, puts together, takes pictures as bild/neu-<1 two|2 quad>-<view>.png
cd /c/Projekte/machines/renders/hd-parts/hand-proto; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; P=${3:-zwei,vier,kette}
"$PY" proto.py bau=$1:$P ao lack:$P setzen && "$PY" fotos.py neu $2 ../probe-hand/AGGRESSOR_1_GRUNT_PROTO.json ../probe-hand/AGGRESSOR_1_GRUNT_PROTO_QUAD.json; echo ENDE
