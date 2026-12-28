#!/bin/bash
# rest.sh: the pictures of the present models, the armed ones, driving
cd /c/Projekte/machines/renders/hd-parts/hand-proto; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; M=C:/Projekte/machines/classic
"$PY" fotos.py alt 35_25,215_20,0_0 $M/wired/models/red/AGGRESSOR_1_GRUNT_PROTO.json $M/wired/models/red/AGGRESSOR_1_GRUNT_PROTO_QUAD.json $M/built/models/red/AGGRESSOR_1_GRUNT_R_BOLTER.json
"$PY" fotos.py mit 35_25,325_20 log/mit-two.json log/mit-quad.json; "$PY" fotos.py fahrt 60_15 ../probe-hand/AGGRESSOR_1_GRUNT_PROTO.json ../probe-hand/AGGRESSOR_1_GRUNT_PROTO_QUAD.json walk=8; echo ENDE
