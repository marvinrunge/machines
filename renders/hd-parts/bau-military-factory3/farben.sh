# farben.sh: the pictures of the finished buildings again in the race colours of today, then the sheets
cd C:/Projekte/machines/renders/hd-parts
for f in factory3 factory4 lab1 lab3; do case $f in lab*) X="bild=35_40 rassen=35_40";; *) X="bild=35_25 rassen=35_25";; esac; bash bau-military-factory3/r.sh bau-military-$f $X; done; bash bau-military-factory3/tafeln.sh vergleich rassen
