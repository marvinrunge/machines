cd /c/Projekte/machines/renders/hd-parts; P="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
while ! grep -q FERTIG hand-sarge/log/kasten.txt; do sleep 3; done
"$P" rad/schwer.py hand-sarge/log/nah7.txt "$P" hand-sarge/waffen.py grunt@0 grunt@180 grunt@0@v grunt@180@v all-grunt4@0 all-grunt4@52 all-grunt4@-38 all-grunt4@0@v all-grunt4@-38@v x:g4-ec:grunt4,ELECTRIC_CHARGE,ELECTRIC_CHARGE,ELECTRIC_CHARGE:10@20 x:g4-leer:grunt4,-,-,-:0@30 x:g4-hb:grunt4,HEAVY_BOLTER1,HEAVY_BOLTER1,-:5@-3 x:g4-ft:grunt4,-,-,FLAME_THROWER2:35@110 x:g4-ecv:grunt4,ELECTRIC_CHARGE,ELECTRIC_CHARGE,-:0@-38
echo FERTIG >> hand-sarge/log/nah7.txt
