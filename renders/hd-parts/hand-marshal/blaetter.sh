cd /c/Projekte/machines/renders/hd-parts; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; BL="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O=C:/Projekte/machines/renders/hd-parts/rad/bild
b() { "$PY" rad/schwer.py hand-marshal/log/blatt.log "$BL" -b --factory-startup --python-exit-code 1 -P hand-marshal/blatt.py -- "$@"; grep -a "RESULT\|Error" hand-marshal/log/blatt.log; }
m=hand-marshal
b $O/$m-waffen.png 3 900 $m-leer-325_25=ohne_Waffen,_Halterungen_geschlossen $m-w-1-325_25=Fünffachwerfer,_oben_Pulskanone $m-w-2-325_25=Superladung_und_Treachery,_oben_Vierfachwerfer $m-w-3-325_25=Plasmakanonen,_oben_schwerer_Bolter $m-w-4-325_25=große_Plasmakanonen,_oben_Raketenwerfer $m-r-0-325_25=Pulskanonen_im_vollen_Rückstoß_1,8_m
b $O/$m.png 2 1100 $m-haupt-35_25=Marshal_vorn_rechts $m-haupt-215_20=Marshal_hinten_links $m-haupt-0_5=Marshal_von_vorn $m-haupt-90_5=Marshal_von_der_Seite
b $O/$m-vergleich.png 4 1000 $m-zeichnung=Zeichnung $m-alt-35_25=Original $m-haupt-35_25=neu_gebaut $m-paar-35_20=neu,_neben_Commander_5
b $O/$m-rassen.png 2 1000 $m-roh-rassen@0,0,.5,.465=Rot $m-roh-rassen@.5,0,1,.465=Blau $m-roh-rassen@0,.505,.5,.965=Grün $m-roh-rassen@.5,.505,1,.965=Gelb
b $O/$m-pruef.png 3 900 $m-r-0-90_5=r0 $m-r-4-215_20=r4 $m-w-4-215_20=w4 $m-w-2-35_25=w2 $m-dreh-215_20=dreh $m-paar-35_20=paar
