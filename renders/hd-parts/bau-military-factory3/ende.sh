# ende.sh <name>... : the buildings named (factory3, lab1 ...) at full size with their pictures, one call after another; stops when the disk runs low
cd C:/Projekte/machines/renders/hd-parts; N="bild=35_25,35_40,215_30,0_8,90_10"
for f in "$@"; do 
B="bau=2048"; X="rassen=35_25"; case $f in lab1) B="bau=2048:vorn,seite bau=1024:schlauch"; X="offen=0_8 rassen=35_40";; lab3) X="offen=0_8 rassen=35_40";; esac
bash bau-military-factory3/r.sh bau-military-$f $B lack setzen ao lack setzen sicht $N $X > /dev/null; echo "$f $(tail -1 bau-military-$f/log.txt)"; rm -f bau-military-$f/*/bau/karten.npz; done; echo FERTIG
