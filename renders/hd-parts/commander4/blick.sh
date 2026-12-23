W=C:/Projekte/machines/renders/hd-parts/commander4; S=C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; F="-b --factory-startup --python-exit-code 1 -P"
"$B" $F $W/teile.py 2>&1 | grep -E "RESULT|Error|line"
"$B" $F $W/nah2.py -- $W/teile.glb $W/k 180,5 45,10 2>&1 | grep Error & "$B" $F $W/nah3.py -- $W/teile.glb $W/k 90,3 270,3 2>&1 | grep Error & "$B" $F $W/ganz.py -- $W/teile.glb $W/k 130,20 180,0 2>&1 | grep Error; wait
"$B" $F $S/tafel6.py -- $W/k.png 3 $W/k-{180_5,45_10,90_3,270_3,130_20,180_0}.png 2>&1 | grep Error
