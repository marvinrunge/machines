cd /c/Projekte/machines/renders/hd-parts; P=C:/Projekte/machines/renders/hd-parts/probe-hand; I=GRUNT_LR_HEAVY_BOLTER1_X2; rm -f hand-sarge/log/dreh.log
"/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" rad/schwer.py hand-sarge/log/dreh.log "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P hand-sarge/drehung.py -- $P/AGGRESSOR_4_$I.json $P/AGGRESSOR_4_${I}_VORSTUFE.json
echo FERTIG >> hand-sarge/log/dreh.log
